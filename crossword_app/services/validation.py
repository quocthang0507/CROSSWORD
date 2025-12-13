from __future__ import annotations

from dataclasses import dataclass, field

from crossword_app.models.entities import DataDocument, PuzzleSet, Question
from crossword_app.services.text_utils import (
    has_disallowed_chars_in_clue,
    has_disallowed_chars_in_display_answer,
    is_valid_plain_word,
    normalize_display_answer,
    normalize_plain_answer,
    display_to_grid_text,
)


@dataclass
class ValidationReport:
    """Collect validation errors/warnings while reading data."""

    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def add_error(self, message: str) -> None:
        """Add a validation error message."""
        self.errors.append(message)

    def add_warning(self, message: str) -> None:
        """Add a validation warning message."""
        self.warnings.append(message)

    @property
    def ok(self) -> bool:
        """Return True if there are no errors."""
        return len(self.errors) == 0


def validate_document(doc: DataDocument) -> ValidationReport:
    """Validate a loaded DataDocument and return a report."""
    report = ValidationReport()

    if doc.version != 1:
        report.add_warning(f"Unsupported version={doc.version}; trying to load anyway.")

    if not isinstance(doc.sets, list):
        report.add_error("Field 'sets' must be a list.")
        return report

    # Duplicate set IDs
    set_ids: list[str] = [str(s.id or "") for s in doc.sets]
    seen: set[str] = set()
    dup_set_ids: set[str] = set()
    for sid in set_ids:
        if not sid:
            continue
        if sid in seen:
            dup_set_ids.add(sid)
        seen.add(sid)
    for sid in sorted(dup_set_ids):
        report.add_error(f"Duplicate set id='{sid}'.")

    # Duplicate question IDs across all sets (helps debugging cross-set copy/paste)
    q_seen: set[str] = set()
    q_dups: set[str] = set()
    for puzzle_set in doc.sets:
        for q in getattr(puzzle_set, "questions", []) or []:
            qid = str(getattr(q, "id", "") or "")
            if not qid:
                continue
            if qid in q_seen:
                q_dups.add(qid)
            q_seen.add(qid)
    for qid in sorted(q_dups):
        report.add_error(f"Duplicate question id='{qid}' across sets.")

    for s_index, puzzle_set in enumerate(doc.sets, start=1):
        _validate_set(puzzle_set, s_index, report)

    return report


def _validate_set(puzzle_set: PuzzleSet, s_index: int, report: ValidationReport) -> None:
    """Validate a single puzzle set."""
    if not puzzle_set.id:
        report.add_error(f"Set#{s_index}: missing 'id'.")

    if not puzzle_set.name.strip():
        report.add_error(f"Set#{s_index}: missing/empty 'name'.")

    if not isinstance(puzzle_set.questions, list):
        report.add_error(f"Set '{puzzle_set.name}': 'questions' must be a list.")
        return

    used_rows: set[int] = set()
    question_count = len(puzzle_set.questions)

    # Duplicate question IDs within the set
    q_ids: list[str] = [str(q.id or "") for q in puzzle_set.questions]
    q_seen: set[str] = set()
    q_dups: set[str] = set()
    for qid in q_ids:
        if not qid:
            continue
        if qid in q_seen:
            q_dups.add(qid)
        q_seen.add(qid)
    for qid in sorted(q_dups):
        report.add_error(f"Set '{puzzle_set.name}': duplicate question id='{qid}'.")

    for q_index, q in enumerate(puzzle_set.questions, start=1):
        _validate_question(puzzle_set, q, q_index, question_count, used_rows, report)

    # Warn on missing rows if some are unused.
    if question_count > 0:
        missing = [r for r in range(1, question_count + 1) if r not in used_rows]
        if missing:
            report.add_warning(
                f"Set '{puzzle_set.name}': some vertical_row positions unused: {missing}."
            )


def _validate_question(
    puzzle_set: PuzzleSet,
    q: Question,
    q_index: int,
    question_count: int,
    used_rows: set[int],
    report: ValidationReport,
) -> None:
    """Validate a single question."""
    prefix = f"Set '{puzzle_set.name}', Q#{q_index}:"

    if not q.id:
        report.add_error(f"{prefix} missing 'id'.")

    if not q.clue.strip():
        report.add_error(f"{prefix} missing/empty 'clue'.")
    elif has_disallowed_chars_in_clue(q.clue):
        report.add_error(f"{prefix} clue contains disallowed special characters.")

    plain = normalize_plain_answer(q.answer_plain)
    display = normalize_display_answer(q.answer_display)

    if not plain:
        report.add_error(f"{prefix} missing/empty 'answer_plain'.")
    elif not is_valid_plain_word(plain):
        report.add_error(
            f"{prefix} answer_plain must be A-Z (no spaces/diacritics). Got: '{q.answer_plain}'."
        )

    if not display:
        report.add_error(f"{prefix} missing/empty 'answer_display'.")
    elif has_disallowed_chars_in_display_answer(display):
        report.add_error(f"{prefix} answer_display contains disallowed special characters.")

    if plain and display:
        # Length check (heuristic): helps grid rendering (ignore spaces).
        display_grid = display_to_grid_text(display)
        if len(display_grid) != len(plain):
            report.add_warning(
                f"{prefix} answer_display length ({len(display_grid)}) != answer_plain length ({len(plain)}) after removing spaces."
            )

    if not (1 <= int(q.vertical_row_1based) <= max(1, question_count)):
        report.add_error(
            f"{prefix} vertical_row must be in [1..{max(1, question_count)}]. Got {q.vertical_row_1based}."
        )
    else:
        if q.vertical_row_1based in used_rows:
            report.add_error(f"{prefix} duplicate vertical_row={q.vertical_row_1based}.")
        used_rows.add(q.vertical_row_1based)

    if plain:
        if not (1 <= int(q.vertical_letter_index_1based) <= len(plain)):
            report.add_error(
                f"{prefix} vertical_letter_index must be in [1..{len(plain)}]. Got {q.vertical_letter_index_1based}."
            )
