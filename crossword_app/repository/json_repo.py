from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

from crossword_app.models.entities import DataDocument
from crossword_app.repository.interfaces import PuzzleSetRepository
from crossword_app.services.validation import ValidationReport, validate_document


class JsonPuzzleSetRepository(PuzzleSetRepository):
    """JSON-file repository with validation and basic anomaly detection."""

    def __init__(self, file_path: Path) -> None:
        """Create repository targeting the given JSON file path."""
        self._file_path = file_path

    def load(self) -> tuple[DataDocument, ValidationReport]:
        """Load JSON data from disk, returning (doc, report)."""
        if not self._file_path.exists():
            doc = DataDocument(version=1, sets=[])
            report = ValidationReport()
            report.add_warning(
                f"Data file not found: {self._file_path}. A new file will be created on save."
            )
            return doc, report

        try:
            raw_text = self._file_path.read_text(encoding="utf-8")
            raw = json.loads(raw_text) if raw_text.strip() else {}
        except Exception as exc:  # noqa: BLE001
            doc = DataDocument(version=1, sets=[])
            report = ValidationReport(errors=[f"Failed to read/parse JSON: {exc}"])
            return doc, report

        if not isinstance(raw, dict):
            doc = DataDocument(version=1, sets=[])
            report = ValidationReport(errors=["Root JSON must be an object."])
            return doc, report

        doc = DataDocument.from_dict(raw)
        report = validate_document(doc)
        return doc, report

    def save(self, doc: DataDocument) -> None:
        """Save JSON data to disk atomically (pretty-printed)."""
        self._file_path.parent.mkdir(parents=True, exist_ok=True)
        data = doc.to_dict()
        text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        tmp_name: str | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self._file_path.parent,
                prefix=".puzzles_",
                suffix=".tmp",
                delete=False,
            ) as tf:
                tmp_name = tf.name
                tf.write(text)
                tf.flush()
            os.replace(tmp_name, self._file_path)
            tmp_name = None
        finally:
            if tmp_name is not None:
                try:
                    os.unlink(tmp_name)
                except OSError:
                    pass


def ensure_sample_data(file_path: Path) -> None:
    """Create a small sample dataset if the file does not exist.

    If a packaged build includes a default puzzles.json, callers should prefer
    passing that file into ensure_sample_data_from_default().
    """
    if file_path.exists():
        return

    sample: dict[str, Any] = {
        "version": 1,
        "sets": [
            {
                "id": "set-sample-1",
                "name": "Bộ đề mẫu",
                "description": "Demo nhanh để thử chơi.",
                "questions": [
                    {
                        "id": "q1",
                        "clue": "Thủ đô Việt Nam?",
                        "answer_plain": "HANOI",
                        "answer_display": "HÀNỘI",
                        "vertical_row": 1,
                        "vertical_letter_index": 1,
                    },
                    {
                        "id": "q2",
                        "clue": "Thành phố lớn nhất Việt Nam (tên không dấu)?",
                        "answer_plain": "HOCHIMINH",
                        "answer_display": "HỒ CHÍ MINH",
                        "vertical_row": 2,
                        "vertical_letter_index": 1,
                    },
                    {
                        "id": "q3",
                        "clue": "Một loại quả màu vàng, chua ngọt?",
                        "answer_plain": "XOAI",
                        "answer_display": "XOÀI",
                        "vertical_row": 3,
                        "vertical_letter_index": 1,
                    },
                ],
            }
        ],
    }

    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(json.dumps(sample, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def ensure_sample_data_from_default(file_path: Path, default_source: Path | None) -> None:
    """Ensure the target data file exists.

    - If file_path already exists: do nothing.
    - Else if default_source exists: copy it.
    - Else: create a small built-in sample dataset.
    """
    if file_path.exists():
        return

    if default_source is not None and default_source.exists():
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(default_source.read_text(encoding="utf-8"), encoding="utf-8")
        return

    ensure_sample_data(file_path)
