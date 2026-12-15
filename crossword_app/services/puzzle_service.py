from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Any

from crossword_app.models.entities import DataDocument, PuzzleSet, Question
from crossword_app.repository.json_repo import JsonPuzzleSetRepository
from crossword_app.services.ids import new_id
from crossword_app.services.text_utils import (
    has_disallowed_chars_in_clue,
    has_disallowed_chars_in_display_answer,
    normalize_display_pretty,
    normalize_plain_answer,
)
from crossword_app.services.validation import ValidationReport, validate_document


class PuzzleService:
    """Application service providing CRUD operations for puzzle sets/questions."""

    def __init__(self, data_file: Path) -> None:
        """Initialize service with a JSON data file path."""
        self._repo = JsonPuzzleSetRepository(data_file)
        self._doc: DataDocument | None = None
        self._last_report: ValidationReport | None = None

    def load(self) -> tuple[DataDocument, ValidationReport]:
        """Load the document from repository and cache it."""
        doc, report = self._repo.load()
        self._doc = doc
        self._last_report = report
        return doc, report

    def last_report(self) -> ValidationReport | None:
        """Return the last validation report (if any)."""
        return self._last_report

    def get_document(self) -> DataDocument:
        """Get the current in-memory document (load first)."""
        if self._doc is None:
            raise RuntimeError("Document not loaded. Call load() first.")
        return self._doc

    def save(self) -> None:
        """Save current document."""
        doc = self.get_document()

        report = validate_document(doc)
        self._last_report = report
        if report.errors:
            raise ValueError("Không thể lưu vì dữ liệu không hợp lệ:\n- " + "\n- ".join(report.errors))

        self._repo.save(doc)

    def list_sets(self) -> list[PuzzleSet]:
        """Return all puzzle sets."""
        return list(self.get_document().sets)

    def add_set(self, name: str, description: str) -> PuzzleSet:
        """Add a new puzzle set."""
        doc = self.get_document()
        new_set = PuzzleSet(id=new_id("set"), name=name.strip(), description=description.strip(), questions=[])
        doc.sets.append(new_set)
        return new_set

    def update_set(self, set_id: str, name: str, description: str) -> None:
        """Update set metadata."""
        s = self.get_set(set_id)
        s.name = name.strip()
        s.description = description.strip()

    def delete_set(self, set_id: str) -> None:
        """Delete a puzzle set by id."""
        doc = self.get_document()
        doc.sets = [s for s in doc.sets if s.id != set_id]

    def get_set(self, set_id: str) -> PuzzleSet:
        """Find a set by id."""
        for s in self.get_document().sets:
            if s.id == set_id:
                return s
        raise KeyError(f"PuzzleSet not found: {set_id}")

    def add_question(
        self,
        set_id: str,
        clue: str,
        answer_plain: str,
        answer_display: str,
        vertical_row_1based: int,
        vertical_letter_index_1based: int,
    ) -> Question:
        """Add a question into a set."""
        s = self.get_set(set_id)

        clue_clean = " ".join((clue or "").split())
        display_clean = normalize_display_pretty(answer_display)
        if clue_clean and has_disallowed_chars_in_clue(clue_clean):
            raise ValueError("Câu hỏi chứa ký tự đặc biệt không được phép.")
        if display_clean and has_disallowed_chars_in_display_answer(display_clean):
            raise ValueError("Hiển thị (có dấu) chứa ký tự đặc biệt không được phép.")

        q = Question(
            id=new_id("q"),
            clue=clue_clean,
            answer_plain=normalize_plain_answer(answer_plain),
            answer_display=display_clean,
            vertical_row_1based=int(vertical_row_1based),
            vertical_letter_index_1based=int(vertical_letter_index_1based),
        )
        s.questions.append(q)
        return q

    def update_question(
        self,
        set_id: str,
        question_id: str,
        clue: str,
        answer_plain: str,
        answer_display: str,
        vertical_row_1based: int,
        vertical_letter_index_1based: int,
    ) -> None:
        """Update a question in a set."""
        s = self.get_set(set_id)

        clue_clean = " ".join((clue or "").split())
        display_clean = normalize_display_pretty(answer_display)
        if clue_clean and has_disallowed_chars_in_clue(clue_clean):
            raise ValueError("Câu hỏi chứa ký tự đặc biệt không được phép.")
        if display_clean and has_disallowed_chars_in_display_answer(display_clean):
            raise ValueError("Hiển thị (có dấu) chứa ký tự đặc biệt không được phép.")

        for idx, q in enumerate(s.questions):
            if q.id == question_id:
                s.questions[idx] = replace(
                    q,
                    clue=clue_clean,
                    answer_plain=normalize_plain_answer(answer_plain),
                    answer_display=display_clean,
                    vertical_row_1based=int(vertical_row_1based),
                    vertical_letter_index_1based=int(vertical_letter_index_1based),
                )
                return
        raise KeyError(f"Question not found: {question_id}")

    def delete_question(self, set_id: str, question_id: str) -> None:
        """Delete a question by id."""
        s = self.get_set(set_id)
        s.questions = [q for q in s.questions if q.id != question_id]

    def move_question(self, set_id: str, question_id: str, direction: int) -> None:
        """Move a question up (-1) or down (+1) in the questions order."""
        s = self.get_set(set_id)
        idx = next((i for i, q in enumerate(s.questions) if q.id == question_id), None)
        if idx is None:
            return
        new_idx = idx + int(direction)
        if not (0 <= new_idx < len(s.questions)):
            return
        s.questions[idx], s.questions[new_idx] = s.questions[new_idx], s.questions[idx]

    def renumber_vertical_rows(self, set_id: str) -> None:
        """Assign vertical_row_1based = 1..N sequentially for all questions in the set."""
        s = self.get_set(set_id)
        for idx, q in enumerate(s.questions, start=1):
            s.questions[idx - 1] = replace(q, vertical_row_1based=idx)

    def export_set_to_dict(self, set_id: str) -> dict[str, Any]:
        """Export a single puzzle set as a standalone DataDocument dict."""
        s = self.get_set(set_id)
        temp_doc = DataDocument(version=1, sets=[s])
        return temp_doc.to_dict()

    def import_set_from_dict(self, raw: dict[str, Any]) -> PuzzleSet:
        """Import a puzzle set from a JSON dict, regenerating unique IDs and validating."""
        if not isinstance(raw, dict):
            raise ValueError("Dữ liệu JSON không hợp lệ (gốc phải là object).")

        if "sets" in raw:
            parsed_doc = DataDocument.from_dict(raw)
            if not parsed_doc.sets:
                raise ValueError("File JSON không chứa bộ đề nào.")
            source_set = parsed_doc.sets[0]
        else:
            parsed_doc = DataDocument.from_dict({"version": 1, "sets": [raw]})
            if not parsed_doc.sets:
                raise ValueError("Không thể đọc bộ đề từ dữ liệu JSON.")
            source_set = parsed_doc.sets[0]

        new_questions: list[Question] = []
        for q in source_set.questions:
            clue_clean = " ".join((q.clue or "").split())
            display_clean = normalize_display_pretty(q.answer_display)
            new_questions.append(
                Question(
                    id=new_id("q"),
                    clue=clue_clean,
                    answer_plain=normalize_plain_answer(q.answer_plain),
                    answer_display=display_clean,
                    vertical_row_1based=int(q.vertical_row_1based),
                    vertical_letter_index_1based=int(q.vertical_letter_index_1based),
                )
            )

        imported = PuzzleSet(
            id=new_id("set"),
            name=(source_set.name or "").strip() or "Bộ đề nhập",
            description=(source_set.description or "").strip(),
            questions=new_questions,
        )

        report = validate_document(DataDocument(version=1, sets=[imported]))
        if report.errors:
            raise ValueError("Bộ đề nhập không hợp lệ:\n- " + "\n- ".join(report.errors))

        self.get_document().sets.append(imported)
        return imported
