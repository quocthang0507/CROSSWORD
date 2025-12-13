from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Question:
    """Domain entity: a single crossword question."""

    id: str
    clue: str
    answer_plain: str
    answer_display: str
    vertical_row_1based: int
    vertical_letter_index_1based: int

    def normalized_plain(self) -> str:
        """Return the normalized plain answer used for comparisons."""
        return "".join(self.answer_plain.strip().upper().split())


@dataclass
class PuzzleSet:
    """Domain entity: a puzzle set is a collection of questions."""

    id: str
    name: str
    description: str = ""
    questions: list[Question] = field(default_factory=list)


@dataclass
class DataDocument:
    """Root document stored in JSON file."""

    version: int
    sets: list[PuzzleSet]

    @staticmethod
    def from_dict(data: dict[str, Any]) -> DataDocument:
        """Create a document from a raw dict (no validation here)."""
        version = int(data.get("version", 1))
        sets_raw = data.get("sets", [])
        puzzle_sets: list[PuzzleSet] = []
        if isinstance(sets_raw, list):
            for s in sets_raw:
                if not isinstance(s, dict):
                    continue
                questions_raw = s.get("questions", [])
                questions: list[Question] = []
                if isinstance(questions_raw, list):
                    for q in questions_raw:
                        if not isinstance(q, dict):
                            continue
                        questions.append(
                            Question(
                                id=str(q.get("id", "")),
                                clue=str(q.get("clue", "")),
                                answer_plain=str(q.get("answer_plain", "")),
                                answer_display=str(q.get("answer_display", "")),
                                vertical_row_1based=int(q.get("vertical_row", 0) or 0),
                                vertical_letter_index_1based=int(q.get("vertical_letter_index", 0) or 0),
                            )
                        )

                puzzle_sets.append(
                    PuzzleSet(
                        id=str(s.get("id", "")),
                        name=str(s.get("name", "")),
                        description=str(s.get("description", "")),
                        questions=questions,
                    )
                )

        return DataDocument(version=version, sets=puzzle_sets)

    def to_dict(self) -> dict[str, Any]:
        """Convert the document back to a JSON-serializable dict."""
        return {
            "version": int(self.version),
            "sets": [
                {
                    "id": s.id,
                    "name": s.name,
                    "description": s.description,
                    "questions": [
                        {
                            "id": q.id,
                            "clue": q.clue,
                            "answer_plain": q.answer_plain,
                            "answer_display": q.answer_display,
                            "vertical_row": int(q.vertical_row_1based),
                            "vertical_letter_index": int(q.vertical_letter_index_1based),
                        }
                        for q in s.questions
                    ],
                }
                for s in self.sets
            ],
        }
