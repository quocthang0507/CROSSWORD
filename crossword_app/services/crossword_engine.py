from __future__ import annotations

from dataclasses import dataclass

from crossword_app.models.entities import PuzzleSet, Question
from crossword_app.services.text_utils import display_to_grid_text, normalize_display_pretty, normalize_plain_answer


@dataclass(frozen=True)
class CrosswordLayout:
    """Computed layout for a puzzle set."""

    # Rows correspond to vertical slots 1..N
    rows: int
    grid_cols: int
    vertical_col: int
    # row_index (0-based) -> question
    row_to_question: dict[int, Question]
    # row_index (0-based) -> start column for the horizontal word
    row_start_cols: dict[int, int]
    # question_id -> row_index (0-based)
    question_row0_by_id: dict[str, int]

    def vertical_answer_masked(
        self,
        revealed: set[str] | frozenset[str],
        hinted: dict[str, set[int]] | dict[str, frozenset[int]] | None = None,
    ) -> str:
        """Return the vertical final answer, masking unrevealed letters with '_'."""
        out: list[str] = []
        for row in range(self.rows):
            q = self.row_to_question.get(row)
            if not q:
                out.append("_")
                continue
            if q.id in revealed:
                out.append(_get_vertical_display_char(q))
                continue
            if hinted is not None:
                idx0 = int(q.vertical_letter_index_1based) - 1
                if idx0 in hinted.get(q.id, ()):
                    out.append(_get_vertical_display_char(q))
                    continue
            out.append("_")
        return "".join(out)

    def vertical_answer_full(self) -> str:
        """Return the full unmasked vertical keyword ('_' for empty/missing rows)."""
        out: list[str] = []
        for row in range(self.rows):
            q = self.row_to_question.get(row)
            if not q:
                out.append("_")
                continue
            out.append(_get_vertical_display_char(q))
        return "".join(out)


def build_layout(puzzle_set: PuzzleSet) -> CrosswordLayout:
    """Build layout: each row is a horizontal answer, aligned to a shared vertical column."""
    questions = list(puzzle_set.questions)
    max_row = 0
    for q in questions:
        max_row = max(max_row, int(q.vertical_row_1based or 0))
    rows = max(len(questions), max_row)

    # Place questions strictly by vertical_row_1based when possible.
    row_to_question: dict[int, Question] = {}
    question_row0_by_id: dict[str, int] = {}
    used: set[int] = set()
    remaining: list[Question] = []

    for q in questions:
        row0 = int(q.vertical_row_1based) - 1
        if 0 <= row0 < rows and row0 not in used:
            row_to_question[row0] = q
            question_row0_by_id[q.id] = row0
            used.add(row0)
        else:
            remaining.append(q)

    # Put remaining questions into the first available rows to keep the grid playable.
    if remaining:
        for row0 in range(rows):
            if row0 in used:
                continue
            if not remaining:
                break
            q = remaining.pop(0)
            row_to_question[row0] = q
            question_row0_by_id[q.id] = row0
            used.add(row0)

    # Choose a shared vertical column so every row can align its selected letter.
    max_before = 0
    for q in row_to_question.values():
        max_before = max(max_before, max(0, int(q.vertical_letter_index_1based) - 1))
    vertical_col = max_before

    row_start_cols: dict[int, int] = {}
    grid_cols = 0
    for row0, q in row_to_question.items():
        plain = normalize_plain_answer(q.answer_plain)
        before = max(0, int(q.vertical_letter_index_1based) - 1)
        start = max(0, vertical_col - before)
        row_start_cols[row0] = start
        grid_cols = max(grid_cols, start + len(plain))

    # Ensure the special vertical column is always within grid bounds.
    grid_cols = max(grid_cols, vertical_col + 1)

    return CrosswordLayout(
        rows=rows,
        grid_cols=grid_cols,
        vertical_col=vertical_col,
        row_to_question=row_to_question,
        row_start_cols=row_start_cols,
        question_row0_by_id=question_row0_by_id,
    )


def get_row_question_number(puzzle_set: PuzzleSet, question: Question) -> int:
    """Return the 1-based question number according to set.questions ordering."""
    for idx, q in enumerate(puzzle_set.questions, start=1):
        if q.id == question.id:
            return idx
    return 0


def get_horizontal_display_letters(question: Question) -> list[str]:
    """Return list of letters to fill into the crossword grid.

    Important: Grid letters always come from `answer_plain`.
    `answer_display` is reserved for showing the answer text elsewhere.
    """
    return list(normalize_plain_answer(question.answer_plain))


def get_horizontal_display_pretty(question: Question) -> str:
    """Return display answer for UI (uppercase, diacritics, normal spacing)."""
    pretty = normalize_display_pretty(question.answer_display)
    return pretty or normalize_plain_answer(question.answer_plain)


def _get_vertical_display_char(question: Question) -> str:
    """Return the display character contributed to the vertical answer."""
    letters = get_horizontal_display_letters(question)
    idx0 = int(question.vertical_letter_index_1based) - 1
    if 0 <= idx0 < len(letters):
        return letters[idx0]
    # Fallback if the index is out-of-range.
    plain = normalize_plain_answer(question.answer_plain)
    if plain:
        return plain[0]
    return "_"
