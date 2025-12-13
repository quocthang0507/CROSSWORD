from __future__ import annotations

from collections.abc import Callable

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QComboBox,
    QGridLayout,
    QHBoxLayout,
    QFrame,
    QApplication,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QProgressBar,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)
from PyQt6.QtGui import QPalette
from PyQt6.QtGui import QFont

from crossword_app.app_info import APP_NAME
from crossword_app.models.entities import PuzzleSet, Question
from crossword_app.services.crossword_engine import (
    build_layout,
    get_horizontal_display_letters,
    get_horizontal_display_pretty,
    get_row_question_number,
)
from crossword_app.services.puzzle_service import PuzzleService
from crossword_app.services.text_utils import normalize_plain_answer
from crossword_app.ui.effects import flash_background, shake_widget
from crossword_app.ui.sound import SoundManager


class PlayWindow(QWidget):
    """Window for playing a selected crossword puzzle set."""

    def __init__(self, service: PuzzleService, *, on_toggle_theme: Callable[[], None]) -> None:
        """Create play window."""
        super().__init__()
        self.setWindowTitle(APP_NAME)

        app = QApplication.instance()
        if app is not None:
            self.setWindowIcon(app.windowIcon())

        self._service = service
        self._on_toggle_theme = on_toggle_theme
        self._current_set: PuzzleSet | None = None
        self._current_question: Question | None = None
        self._revealed: set[str] = set()
        self._attempts: dict[str, int] = {}

        self._sound = SoundManager(enabled=True)

        self._combo = QComboBox()
        self._combo.currentIndexChanged.connect(self._on_set_changed)

        self._set_name = QLabel("")
        self._set_name.setObjectName("PlaySetName")
        self._progress_text = QLabel("")
        self._progress_text.setObjectName("PlayProgressText")
        self._progress_bar = QProgressBar()
        self._progress_bar.setObjectName("PlayProgressBar")
        self._progress_bar.setTextVisible(False)
        self._progress_bar.setFixedHeight(16)

        self._grid_host = QWidget()
        self._grid = QGridLayout()
        self._grid.setHorizontalSpacing(4)
        self._grid.setVerticalSpacing(4)
        self._grid.setContentsMargins(8, 8, 8, 8)
        self._grid.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._grid_host.setLayout(self._grid)

        self._grid_scroll = QScrollArea()
        self._grid_scroll.setWidgetResizable(True)
        self._grid_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._grid_scroll.setWidget(self._grid_host)

        self._last_layout = None
        self._cell_size = 56
        self._render_timer = None

        self._clue = QLabel("Chọn một câu hỏi...")
        self._clue.setObjectName("ClueText")
        self._clue.setWordWrap(True)

        self._status = QLabel("")
        self._status.setObjectName("StatusText")
        self._status.setWordWrap(True)

        clue_panel = QFrame()
        clue_panel.setObjectName("CluePanel")
        clue_panel.setFrameShape(QFrame.Shape.StyledPanel)
        clue_layout = QVBoxLayout()
        clue_layout.setContentsMargins(0, 0, 0, 0)
        clue_layout.setSpacing(0)
        clue_layout.addWidget(self._clue)
        clue_layout.addWidget(self._status)
        clue_panel.setLayout(clue_layout)

        self._answer_display = QLabel("")
        self._answer_display.setObjectName("AnswerReveal")
        self._answer_display.setWordWrap(True)

        self._answer = QLineEdit()
        self._answer.setPlaceholderText("Nhập đáp án (không dấu)")
        self._answer.setMinimumHeight(44)

        self._btn_submit = QPushButton("Trả lời")
        self._btn_submit.clicked.connect(self._submit)

        self._vertical_label = QLabel("")
        self._vertical_label.setStyleSheet("font-weight: 900; font-size: 26px;")

        right = QVBoxLayout()
        right.setSpacing(8)
        right.addWidget(QLabel("Câu hỏi"))
        right.addWidget(clue_panel)
        right.addWidget(QLabel("Đáp án"))
        right.addWidget(self._answer)
        right.addWidget(self._btn_submit)
        right.addWidget(self._answer_display)
        right.addSpacing(8)
        right.addWidget(QLabel("Đáp án hàng dọc"))
        right.addWidget(self._vertical_label)
        right.addStretch(1)

        btn_theme = QPushButton("Sáng/Tối")
        btn_theme.setFixedWidth(110)
        btn_theme.clicked.connect(self._on_toggle_theme)

        header = QFrame()
        header.setObjectName("PlayHeader")
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(12, 10, 12, 10)
        header_layout.setSpacing(10)
        left_header = QVBoxLayout()
        left_header.setSpacing(2)
        left_header.addWidget(self._set_name)
        left_header.addWidget(self._progress_text)
        header_layout.addLayout(left_header, 2)
        header_layout.addWidget(self._progress_bar, 3)
        header_layout.addWidget(btn_theme, 0)
        header.setLayout(header_layout)

        chooser = QHBoxLayout()
        chooser.setSpacing(8)
        chooser.addWidget(QLabel("Bộ đề:"))
        chooser.addWidget(self._combo, 1)

        root = QHBoxLayout()
        root.setSpacing(12)
        left = QVBoxLayout()
        left.setSpacing(8)
        left.addWidget(header)
        left.addLayout(chooser)
        left.addWidget(self._grid_scroll, 1)
        root.addLayout(left, 3)
        root.addLayout(right, 2)
        self.setLayout(root)

        self.reload_sets()

    def reload_sets(self) -> None:
        """Reload the set combobox."""
        self._combo.blockSignals(True)
        self._combo.clear()
        sets = self._service.list_sets()
        for s in sets:
            self._combo.addItem(s.name, s.id)
        self._combo.blockSignals(False)

        if sets:
            self._combo.setCurrentIndex(0)
            self._on_set_changed(0)
        else:
            self._current_set = None
            self._clear_grid()

    def _on_set_changed(self, index: int) -> None:
        """Handle selected set changes."""
        set_id = self._combo.itemData(index)
        if not set_id:
            self._current_set = None
            self._clear_grid()
            return
        self._current_set = self._service.get_set(str(set_id))
        self._revealed = set()
        self._current_question = None
        self._attempts = {}
        self._update_header()
        self._clue.setText("Chọn số thứ tự để xem câu hỏi.")
        self._status.setText("")
        self._answer_display.setText("")
        self._answer.setText("")
        self._answer.setEnabled(True)
        self._btn_submit.setEnabled(True)
        self._render_grid()

    def _update_header(self) -> None:
        """Update set name and progress UI."""
        if not self._current_set:
            self._set_name.setText("Ô chữ")
            self._progress_text.setText("")
            self._progress_bar.setRange(0, 1)
            self._progress_bar.setValue(0)
            return
        total = len(self._current_set.questions)
        solved = len(self._revealed)
        self._set_name.setText(self._current_set.name)
        self._progress_text.setText(f"Tiến độ: {solved}/{total} hàng")
        self._progress_bar.setRange(0, max(1, total))
        self._progress_bar.setValue(min(solved, total))

    def _clear_grid(self) -> None:
        """Remove all widgets from grid."""
        while self._grid.count():
            item = self._grid.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()

    def _render_grid(self) -> None:
        """Render the crossword grid for current set."""
        self._clear_grid()
        if not self._current_set:
            return

        layout = build_layout(self._current_set)
        self._last_layout = layout

        self._row_cells: dict[int, list[QLabel]] = {}

        highlight = self.palette().color(QPalette.ColorRole.Highlight)
        highlight_text = self.palette().color(QPalette.ColorRole.HighlightedText)
        alternate_base = self.palette().color(QPalette.ColorRole.AlternateBase)
        base = self.palette().color(QPalette.ColorRole.Base)
        text_color = self.palette().color(QPalette.ColorRole.Text)

        selected_row0 = None
        if self._current_question is not None:
            selected_row0 = layout.question_row0_by_id.get(self._current_question.id)

        self._cell_size = self._calculate_cell_size(layout)
        cell_size = self._cell_size

        # Scale fonts with cell size for readability.
        cell_font = QFont(self.font())
        cell_font.setBold(True)
        cell_font.setPixelSize(max(16, int(cell_size * 0.72)))

        button_font = QFont(self.font())
        button_font.setBold(True)
        button_font.setPixelSize(max(14, int(cell_size * 0.55)))

        # Special vertical column styling (use QSS background so it always paints)
        vertical_border = f"3px solid {highlight.name()}"

        # Header row spacer
        self._grid.addWidget(QLabel(""), 0, 0)
        for col in range(layout.grid_cols):
            lbl = QLabel("")
            lbl.setFixedSize(cell_size, 8)
            self._grid.addWidget(lbl, 0, col + 1)

        for row0 in range(layout.rows):
            q = layout.row_to_question.get(row0)

            # Left question-number column (only if row has a question)
            if q is not None:
                qnum = get_row_question_number(self._current_set, q)
                btn = QPushButton(str(qnum))
                btn.setFont(button_font)
                btn.setFixedSize(max(60, cell_size + 18), cell_size)
                if q.id in self._revealed:
                    btn.setEnabled(False)
                btn.clicked.connect(lambda checked=False, qq=q: self._select_question(qq))
                self._grid.addWidget(btn, row0 + 1, 0)
            else:
                spacer = QLabel("")
                spacer.setFixedSize(max(60, cell_size + 18), cell_size)
                self._grid.addWidget(spacer, row0 + 1, 0)

            start_col = layout.row_start_cols.get(row0, 0)
            plain_len = len(normalize_plain_answer(q.answer_plain)) if q is not None else 0
            row_cells: list[QLabel] = []

            for col in range(layout.grid_cols):
                in_word = q is not None and (start_col <= col < start_col + plain_len)
                is_vertical = col == layout.vertical_col
                is_selected_row = selected_row0 is not None and row0 == selected_row0

                # Only crossword boxes have frames; background placeholders are borderless.
                if in_word or is_vertical:
                    cell = QLabel(" ")
                    cell.setFont(cell_font)
                    cell.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    cell.setFixedSize(cell_size, cell_size)
                    cell.setFrameShape(QFrame.Shape.Box)
                    cell.setLineWidth(1)
                else:
                    cell = QLabel("")
                    cell.setFixedSize(cell_size, cell_size)
                    self._grid.addWidget(cell, row0 + 1, col + 1)
                    continue

                if in_word:
                    if q.id in self._revealed:
                        letters = get_horizontal_display_letters(q)
                        cell.setText(letters[col - start_col] if col - start_col < len(letters) else " ")
                    else:
                        cell.setText("_")
                        cell.setStyleSheet("color: palette(dark);")
                    pal = cell.palette()
                    pal.setColor(QPalette.ColorRole.Window, base)
                    cell.setAutoFillBackground(True)
                    cell.setPalette(pal)
                    row_cells.append(cell)

                # The special vertical column is always visible and distinct.
                if is_vertical:
                    if q is not None and q.id in self._revealed:
                        # Ensure vertical cell shows the correct character.
                        try:
                            idx0 = int(q.vertical_letter_index_1based) - 1
                            cell.setText(get_horizontal_display_letters(q)[idx0])
                        except Exception:  # noqa: BLE001
                            pass
                    elif q is None:
                        cell.setText("_")
                        cell.setStyleSheet("color: palette(dark);")
                    else:
                        # Unsolved question row: keep masked
                        if cell.text().strip() == "":
                            cell.setText("_")
                            cell.setStyleSheet("color: palette(dark);")

                    # Base (always readable): alternate-base background + normal text.
                    bg = highlight.name() if is_selected_row else alternate_base.name()
                    fg = highlight_text.name() if is_selected_row else text_color.name()
                    cell.setStyleSheet(
                        " ".join(
                            [
                                f"border: {vertical_border};",
                                "border-radius: 4px;",
                                f"background: {bg};",
                                f"color: {fg};",
                                "font-weight: 900;",
                            ]
                        )
                    )

                self._grid.addWidget(cell, row0 + 1, col + 1)

            self._row_cells[row0] = row_cells

        self._vertical_label.setText(layout.vertical_answer_masked(self._revealed))
        self._update_header()

    def _calculate_cell_size(self, layout) -> int:
        """Compute a reasonable cell size based on available viewport space."""
        viewport = self._grid_scroll.viewport()
        w = max(1, viewport.width())
        h = max(1, viewport.height())
        cols_total = max(1, int(layout.grid_cols) + 1)  # +1 for question-number column
        rows_total = max(1, int(layout.rows) + 1)       # +1 header spacer row

        # Conservative spacing estimate.
        spacing = self._grid.horizontalSpacing() * (cols_total - 1)
        usable_w = max(1, w - spacing - 30)
        usable_h = max(1, h - (self._grid.verticalSpacing() * (rows_total - 1)) - 30)

        size_w = usable_w // cols_total
        size_h = usable_h // rows_total

        # For projector/large screens, keep cells big.
        proposed = int(min(size_w, size_h))
        return max(40, min(88, proposed))

    def resizeEvent(self, event) -> None:  # noqa: N802
        """Re-render grid on resize so cells remain aligned and sized."""
        super().resizeEvent(event)
        if self._current_set:
            # Debounce re-render.
            from PyQt6.QtCore import QTimer

            if self._render_timer is None:
                self._render_timer = QTimer(self)
                self._render_timer.setSingleShot(True)
                self._render_timer.timeout.connect(self._render_grid)
            self._render_timer.start(80)

    def _select_question(self, question: Question) -> None:
        """Select a question to answer."""
        self._current_question = question
        self._clue.setText(question.clue)
        self._status.setText("")
        self._answer.setText("")

        if question.id in self._revealed:
            self._answer.setEnabled(False)
            self._btn_submit.setEnabled(False)
            self._status.setStyleSheet("font-weight: 800; color: palette(dark);")
            self._status.setText("Hàng này đã giải xong (đã khóa).")
            self._answer_display.setText(f"Đáp án: {get_horizontal_display_pretty(question)}")
            return

        self._answer.setEnabled(True)
        self._btn_submit.setEnabled(True)
        self._answer_display.setText("")
        self._answer.setFocus()

    def _submit(self) -> None:
        """Check answer and reveal word if correct."""
        if not self._current_set or not self._current_question:
            return

        user = normalize_plain_answer(self._answer.text())
        correct = normalize_plain_answer(self._current_question.answer_plain)

        if user and user == correct:
            self._revealed.add(self._current_question.id)
            self._attempts[self._current_question.id] = 0
            self._answer.setText("")
            self._answer.setEnabled(False)
            self._btn_submit.setEnabled(False)
            self._render_grid()

            self._sound.play_correct()
            self._status.setText("Đúng rồi!")
            self._status.setStyleSheet("font-weight: 700; color: palette(highlight);")
            self._answer_display.setText(f"Đáp án: {get_horizontal_display_pretty(self._current_question)}")

            # Flash the solved row for a small visual reward.
            solved_row0 = None
            if self._last_layout is not None:
                solved_row0 = self._last_layout.question_row0_by_id.get(self._current_question.id)
            if solved_row0 is not None and hasattr(self, "_row_cells") and solved_row0 in self._row_cells:
                flash_background(
                    self._row_cells[solved_row0],
                    color=self.palette().color(QPalette.ColorRole.Highlight),
                    times=2,
                )

            if self._revealed == {q.id for q in self._current_set.questions}:
                self._sound.play_win()
                QMessageBox.information(self, "Chúc mừng", "Bạn đã giải xong bộ đề!")
        else:
            qid = self._current_question.id
            self._attempts[qid] = self._attempts.get(qid, 0) + 1

            self._sound.play_wrong()
            shake_widget(self._answer)

            # Flash input background (theme-safe)
            flash_background(
                [self._answer],
                color=self.palette().color(QPalette.ColorRole.AlternateBase),
                times=1,
                on_ms=140,
                off_ms=120,
            )

            attempt = self._attempts[qid]
            self._status.setStyleSheet("font-weight: 700; color: palette(dark);")
            self._status.setText(f"Chưa đúng. Thử lại (lần {attempt}).")

            # Small fun hint after a few wrong tries
            if attempt >= 3:
                self._answer_display.setText(f"Gợi ý đáp án: {get_horizontal_display_pretty(self._current_question)}")

    def refresh_theme(self) -> None:
        """Refresh the window after a theme change."""
        # Re-render grid so highlight colors update correctly.
        if self._current_set:
            self._render_grid()
        self.update()
