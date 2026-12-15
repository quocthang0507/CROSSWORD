from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from crossword_app.models.entities import DataDocument, PuzzleSet, Question
from crossword_app.repository.json_repo import (
    JsonPuzzleSetRepository,
    ensure_sample_data_from_default,
)
from crossword_app.services.app_settings import AppSettings, load_settings, save_settings
from crossword_app.services.crossword_engine import build_layout
from crossword_app.services.puzzle_service import PuzzleService
from crossword_app.services.text_utils import (
    display_to_plain_answer,
    has_disallowed_chars_in_clue,
    has_disallowed_chars_in_display_answer,
    normalize_display_pretty,
    normalize_plain_answer,
    sanitize_filename,
    strip_diacritics,
)
from crossword_app.services.validation import validate_document


class TestTextUtils(unittest.TestCase):
    def test_strip_diacritics_vietnamese_including_d_stroke(self) -> None:
        self.assertEqual(strip_diacritics("Tự động hóa"), "Tu dong hoa")
        self.assertEqual(strip_diacritics("Đà Nẵng đê"), "Da Nang de")

    def test_display_to_plain_answer(self) -> None:
        self.assertEqual(display_to_plain_answer("VI XỬ LÝ"), "VIXULY")
        self.assertEqual(display_to_plain_answer("Công dân số"), "CONGDANSO")
        self.assertEqual(display_to_plain_answer("Tự động hóa"), "TUDONGHOA")

    def test_clue_allowed_punctuation(self) -> None:
        self.assertFalse(has_disallowed_chars_in_clue('Thiết bị "thông minh" — 100% tự động, đúng không?'))
        self.assertFalse(has_disallowed_chars_in_clue("Nhiệt độ 37°C & độ ẩm 80%"))
        self.assertTrue(has_disallowed_chars_in_clue("Invalid @ symbol"))

    def test_display_answer_validation_and_normalization(self) -> None:
        self.assertEqual(normalize_plain_answer(" vi xu ly "), "VIXULY")
        self.assertEqual(normalize_display_pretty("  vi   xử   lý "), "VI XỬ LÝ")
        self.assertFalse(has_disallowed_chars_in_display_answer("VI XỬ LÝ"))
        self.assertTrue(has_disallowed_chars_in_display_answer("VI XỬ LÝ!"))

    def test_sanitize_filename_edge_and_abuse_cases(self) -> None:
        traversal = sanitize_filename("../../etc/passwd")
        self.assertNotIn("/", traversal)
        self.assertNotIn("\\", traversal)
        self.assertNotIn("..", traversal)

        win_bad = sanitize_filename('Set<>:"/\\|?*Name\x00')
        for bad in '<>:"/\\|?*\x00':
            self.assertNotIn(bad, win_bad)

        self.assertEqual(sanitize_filename("   ...  "), "puzzle_set")
        self.assertEqual(sanitize_filename(""), "puzzle_set")
        self.assertEqual(len(sanitize_filename("A" * 200)), 100)


class TestCrosswordEngineAndValidation(unittest.TestCase):
    def _sample_set(self) -> PuzzleSet:
        return PuzzleSet(
            id="set-1",
            name="Test Set",
            description="",
            questions=[
                Question("q1", "Clue 1", "HANOI", "HÀ NỘI", 1, 1),
                Question("q2", "Clue 2", "ROBOT", "ROBOT", 2, 3),
                Question("q3", "Clue 3", "VIXULY", "VI XỬ LÝ", 3, 2),
            ],
        )

    def test_layout_and_vertical_masking(self) -> None:
        ps = self._sample_set()
        layout = build_layout(ps)
        self.assertEqual(layout.rows, 3)
        self.assertEqual(layout.vertical_answer_full(), "HBI")
        self.assertEqual(layout.vertical_answer_masked(set()), "___")
        self.assertEqual(layout.vertical_answer_masked({"q1"}), "H__")
        self.assertEqual(layout.vertical_answer_masked({"q1"}, {"q2": {2}}), "HB_")
        self.assertEqual(layout.vertical_answer_masked({"q1", "q2", "q3"}), "HBI")

    def test_layout_empty_and_fallback_placements(self) -> None:
        empty_layout = build_layout(PuzzleSet(id="empty", name="Empty", questions=[]))
        self.assertEqual(empty_layout.rows, 0)
        self.assertEqual(empty_layout.vertical_answer_full(), "")
        self.assertEqual(empty_layout.vertical_answer_masked(set()), "")

        fallback_set = PuzzleSet(
            id="set-fb",
            name="Fallback",
            questions=[
                Question("q1", "C1", "ALPHA", "ALPHA", 1, 99),
                Question("q2", "C2", "BETA", "BETA", 1, 2),
                Question("q3", "C3", "GAMMA", "GAMMA", 0, 1),
            ],
        )
        fb_layout = build_layout(fallback_set)
        self.assertEqual(fb_layout.rows, 3)
        self.assertEqual(set(fb_layout.question_row0_by_id.keys()), {"q1", "q2", "q3"})
        # Out-of-bounds vertical_letter_index_1based falls back to first plain letter ('A')
        self.assertEqual(fb_layout.vertical_answer_masked({"q1"})[0], "A")

    def test_validation_detects_duplicates_and_bounds(self) -> None:
        ps = PuzzleSet(
            id="set-1",
            name="Bad Set",
            questions=[
                Question("q1", "Clue 1", "HANOI", "HÀ NỘI", 1, 1),
                Question("q1", "Clue 2", "ROBOT", "ROBOT", 1, 9),
            ],
        )
        report = validate_document(DataDocument(version=1, sets=[ps]))
        self.assertFalse(report.ok)
        joined = "\n".join(report.errors)
        self.assertIn("duplicate question id", joined)
        self.assertIn("duplicate vertical_row=1", joined)
        self.assertIn("vertical_letter_index", joined)

    def test_bundled_puzzles_json_is_valid(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        data_path = repo_root / "data" / "puzzles.json"
        doc, report = JsonPuzzleSetRepository(data_path).load()
        self.assertTrue(report.ok, msg=f"Errors: {report.errors}")
        self.assertGreaterEqual(len(doc.sets), 1)


class TestRepositoryAndSettings(unittest.TestCase):
    def test_repository_missing_corrupt_and_non_dict_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)

            missing_repo = JsonPuzzleSetRepository(tmp_dir / "missing.json")
            doc_missing, rep_missing = missing_repo.load()
            self.assertTrue(rep_missing.ok)
            self.assertTrue(rep_missing.warnings)
            self.assertEqual(doc_missing.sets, [])

            corrupt_path = tmp_dir / "corrupt.json"
            corrupt_path.write_text("{invalid json", encoding="utf-8")
            _, rep_corrupt = JsonPuzzleSetRepository(corrupt_path).load()
            self.assertFalse(rep_corrupt.ok)

            list_root_path = tmp_dir / "list.json"
            list_root_path.write_text("[1, 2, 3]", encoding="utf-8")
            _, rep_list = JsonPuzzleSetRepository(list_root_path).load()
            self.assertFalse(rep_list.ok)

    def test_ensure_sample_data_from_default(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            default_src = tmp_dir / "default.json"
            default_src.write_text('{"version": 1, "sets": []}\n', encoding="utf-8")

            target1 = tmp_dir / "out1.json"
            ensure_sample_data_from_default(target1, default_src)
            self.assertEqual(target1.read_text(encoding="utf-8"), '{"version": 1, "sets": []}\n')

            target2 = tmp_dir / "out2.json"
            ensure_sample_data_from_default(target2, tmp_dir / "nonexistent.json")
            doc2, rep2 = JsonPuzzleSetRepository(target2).load()
            self.assertTrue(rep2.ok)
            self.assertEqual(len(doc2.sets), 1)

    def test_settings_roundtrip_clamping_and_corrupt_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "settings.json"
            s = AppSettings(
                base_font_pt=14,
                grid_cell_gap_px=6,
                presenter_keep_on_secondary=False,
                presenter_high_contrast=True,
                is_dark=True,
                sound_enabled=False,
            )
            save_settings(path, s)
            loaded = load_settings(path)
            self.assertEqual(loaded, s)

            path.write_text(
                json.dumps(
                    {
                        "base_font_pt": 99,
                        "grid_cell_gap_px": -5,
                        "is_dark": "yes",
                        "sound_enabled": "0",
                        "presenter_keep_on_secondary": "true",
                    }
                ),
                encoding="utf-8",
            )
            clamped = load_settings(path)
            self.assertEqual(clamped.base_font_pt, 24)
            self.assertEqual(clamped.grid_cell_gap_px, 0)
            self.assertTrue(clamped.is_dark)
            self.assertFalse(clamped.sound_enabled)
            self.assertTrue(clamped.presenter_keep_on_secondary)

            path.write_text("{corrupt", encoding="utf-8")
            self.assertEqual(load_settings(path), AppSettings())


class TestPuzzleService(unittest.TestCase):
    def test_service_crud_move_renumber_export_import(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            data_path = Path(tmp) / "puzzles.json"
            svc = PuzzleService(data_path)
            svc.load()

            ps = svc.add_set("Bộ đề A", "Mô tả")
            svc.update_set(ps.id, "Bộ đề A1", "Mô tả mới")
            self.assertEqual(svc.get_set(ps.id).name, "Bộ đề A1")

            q1 = svc.add_question(ps.id, "Câu 1", "HANOI", "HÀ NỘI", 3, 1)
            q2 = svc.add_question(ps.id, "Câu 2", "XOAI", "XOÀI", 1, 2)

            # Boundary moves should be no-ops
            svc.move_question(ps.id, q1.id, -1)
            self.assertEqual([q.id for q in svc.get_set(ps.id).questions], [q1.id, q2.id])
            svc.move_question(ps.id, q2.id, +1)
            self.assertEqual([q.id for q in svc.get_set(ps.id).questions], [q1.id, q2.id])

            # Swap and update
            svc.move_question(ps.id, q1.id, +1)
            self.assertEqual([q.id for q in svc.get_set(ps.id).questions], [q2.id, q1.id])
            svc.update_question(ps.id, q1.id, "Câu 1 mới", "HANOI", "HÀ NỘI", 2, 1)
            self.assertEqual(svc.get_set(ps.id).questions[1].clue, "Câu 1 mới")

            svc.renumber_vertical_rows(ps.id)
            self.assertEqual([q.vertical_row_1based for q in svc.get_set(ps.id).questions], [1, 2])

            svc.save()
            self.assertTrue(data_path.exists())
            self.assertEqual(list(Path(tmp).glob(".puzzles_*.tmp")), [])

            # Export & import wrapped DataDocument dict
            exported = svc.export_set_to_dict(ps.id)
            imported = svc.import_set_from_dict(exported)
            self.assertNotEqual(imported.id, ps.id)
            self.assertNotEqual(imported.questions[0].id, q2.id)

            # Import single-set dict directly
            single_set_dict = exported["sets"][0]
            imported_single = svc.import_set_from_dict(single_set_dict)
            self.assertNotEqual(imported_single.id, ps.id)

            # Invalid import cases
            with self.assertRaises(ValueError):
                svc.import_set_from_dict("not a dict")  # type: ignore[arg-type]
            with self.assertRaises(ValueError):
                svc.import_set_from_dict({"version": 1, "sets": []})
            with self.assertRaises(ValueError):
                svc.import_set_from_dict(
                    {
                        "name": "Bad",
                        "questions": [
                            {
                                "clue": "",
                                "answer_plain": "123",
                                "answer_display": "123",
                                "vertical_row": 1,
                                "vertical_letter_index": 1,
                            }
                        ],
                    }
                )

            # Delete question & set
            svc.delete_question(ps.id, q2.id)
            svc.renumber_vertical_rows(ps.id)
            self.assertEqual([q.id for q in svc.get_set(ps.id).questions], [q1.id])
            svc.delete_set(imported_single.id)
            self.assertEqual(len(svc.list_sets()), 2)

            svc.save()
            svc2 = PuzzleService(data_path)
            doc2, report2 = svc2.load()
            self.assertTrue(report2.ok, msg=f"Errors: {report2.errors}")
            self.assertEqual(len(doc2.sets), 2)


if __name__ == "__main__":
    unittest.main()
