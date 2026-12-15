from __future__ import annotations

from dataclasses import dataclass

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QKeySequence
from PyQt6.QtGui import QPalette, QShortcut
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from crossword_app.app_info import APP_NAME
from crossword_app.models.entities import PuzzleSet, Question
from crossword_app.services.crossword_engine import build_layout, get_horizontal_display_letters
from crossword_app.services.text_utils import normalize_plain_answer
from crossword_app.services.app_settings import AppSettings
from crossword_app.ui.font_fitting import dpi_scale, fit_cell_font, fit_font_to_label


@dataclass(frozen=True)
class PresenterState:
    puzzle_set: PuzzleSet | None
    revealed: frozenset[str]
    hinted: dict[str, frozenset[int]]
    current_question_id: str | None
    answer_display_text: str


class PresenterWindow(QWidget):
    """Second-screen presenter window (projector view).

    Shows only the crossword grid + current clue/answer text.
    """

    closed = pyqtSignal()

    def __init__(self, *, settings: AppSettings) -> None:
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} - Trình chiếu")

        app = QApplication.instance()
        if app is not None:
            self.setWindowIcon(app.windowIcon())

        self._settings = settings
        self._state: PresenterState | None = None
        self._cell_size = 72
        self._auto_placed = False
        self._placing = False

        self._zoom: float = 1.0
        self._zoom_min: float = 0.6
        self._zoom_max: float = 2.0

        self._title = QLabel("")
        self._title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._title.setObjectName("Title")

        self._progress_badge = QLabel("")
        self._progress_badge.setObjectName("Badge")

        self._btn_exit = QPushButton("Thoát")
        self._btn_exit.setAccessibleName("Thoát chế độ trình chiếu")
        self._btn_exit.setToolTip("Đóng cửa sổ trình chiếu (Esc)")
        self._btn_exit.clicked.connect(self.close)
        QShortcut(QKeySequence(Qt.Key.Key_Escape), self, activated=self.close)

        self._zoom_label = QLabel("100%")
        self._zoom_label.setObjectName("Badge")

        self._btn_zoom_out = QPushButton("-")
        self._btn_zoom_out.setFixedWidth(36)
        self._btn_zoom_out.setAccessibleName("Thu nhỏ màn hình trình chiếu")
        self._btn_zoom_out.setToolTip("Thu nhỏ (Ctrl+-)")
        self._btn_zoom_out.clicked.connect(self._zoom_out)

        self._btn_zoom_in = QPushButton("+")
        self._btn_zoom_in.setFixedWidth(36)
        self._btn_zoom_in.setAccessibleName("Phóng to màn hình trình chiếu")
        self._btn_zoom_in.setToolTip("Phóng to (Ctrl++)")
        self._btn_zoom_in.clicked.connect(self._zoom_in)

        QShortcut(QKeySequence("Ctrl++"), self, activated=self._zoom_in)
        QShortcut(QKeySequence("Ctrl+="), self, activated=self._zoom_in)
        QShortcut(QKeySequence("Ctrl+-"), self, activated=self._zoom_out)

        self._clue = QLabel("")
        self._clue.setWordWrap(True)
        self._clue.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._clue.setObjectName("ClueText")

        self._answer = QLabel("")
        self._answer.setWordWrap(True)
        self._answer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._answer.setObjectName("AnswerReveal")

        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)
        header.setSpacing(8)
        header.addWidget(self._progress_badge, 0)
        header.addWidget(self._title, 1)
        header.addWidget(self._zoom_label, 0)
        header.addWidget(self._btn_zoom_out, 0)
        header.addWidget(self._btn_zoom_in, 0)
        header.addWidget(self._btn_exit, 0)

        top = QVBoxLayout()
        top.setSpacing(6)
        top.addLayout(header)
        top.addWidget(self._clue)
        top.addWidget(self._answer)

        top_frame = QFrame()
        top_frame.setFrameShape(QFrame.Shape.StyledPanel)
        top_frame.setObjectName("CluePanel")
        top_frame.setLayout(top)
        self._top_frame = top_frame

        self._grid_host = QWidget()
        self._grid = QGridLayout()
        gap = int(self._settings.grid_cell_gap_px)
        self._grid.setHorizontalSpacing(gap)
        self._grid.setVerticalSpacing(gap)
        self._grid.setContentsMargins(12, 12, 12, 12)
        self._grid.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._grid_host.setLayout(self._grid)

        self._grid_scroll = QScrollArea()
        # Important: keep the grid host sized to its content so the scroll area
        # can show scrollbars when there are many rows.
        self._grid_scroll.setWidgetResizable(False)
        self._grid_scroll.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._grid_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._grid_scroll.setWidget(self._grid_host)

        root = QVBoxLayout()
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)
        root.addWidget(top_frame, 0)
        root.addWidget(self._grid_scroll, 1)
        self.setLayout(root)

        self._apply_presenter_style()
        self._update_top_frame_height()

        # Re-apply placement if screens change (e.g., projector unplug/plug).
        app = QApplication.instance()
        if app is not None:
            try:
                app.screenAdded.connect(self._on_screens_changed)
                app.screenRemoved.connect(self._on_screens_changed)
            except Exception:  # noqa: BLE001
                pass

    def refresh_theme(self) -> None:
        """Refresh styling and colors immediately when theme changes."""
        self._apply_presenter_style()
        self._render()
        self.update()

    def apply_settings(self, settings: AppSettings) -> None:
        self._settings = settings
        gap = int(self._settings.grid_cell_gap_px)
        self._grid.setHorizontalSpacing(gap)
        self._grid.setVerticalSpacing(gap)
        self._apply_presenter_style()
        self._update_top_frame_height()
        if self.isVisible():
            QTimer.singleShot(0, self._render)
            self._on_screens_changed()

    def _apply_presenter_style(self) -> None:
        # Keep it palette-based (no hard-coded colors).
        if bool(getattr(self._settings, "presenter_high_contrast", False)):
            self.setStyleSheet(
                "\n".join(
                    [
                        "QFrame#CluePanel { border: 2px solid palette(mid); }",
                        "QLabel#ClueText { font-weight: 900; }",
                        "QLabel#AnswerReveal { font-weight: 900; }",
                    ]
                )
            )
        else:
            self.setStyleSheet("")

    def _on_screens_changed(self, _screen=None) -> None:
        if not self.isVisible():
            return
        if not bool(getattr(self._settings, "presenter_keep_on_secondary", True)):
            return
        QTimer.singleShot(0, self._ensure_on_secondary_screen)

    def _update_top_frame_height(self) -> None:
        """Keep the top clue panel fixed and readable on projector screens."""
        if getattr(self, "_top_frame", None) is None:
            return
        h = max(1, self.height())
        scale = dpi_scale(self)
        # Fixed-ish header height: ~28% of window height.
        # Clamp using DPI-aware bounds to avoid clipping on high-DPI projectors.
        header_h = int(h * 0.28)
        min_h = int(160 * scale)
        max_h = int(min(h * 0.45, 420 * scale))
        header_h = max(min_h, min(max_h, header_h))
        self._top_frame.setFixedHeight(header_h)

    def show_on_secondary_screen(self) -> None:
        """Show this window full-screen on screen #2 when available.

        Uses a small retry loop because on some platforms the window handle/screen
        binding isn't reliable until after the first show.
        """
        self._auto_placed = False
        self.show()
        QTimer.singleShot(0, self._ensure_on_secondary_screen)

    def _ensure_on_secondary_screen(self) -> None:
        if self._placing:
            return
        self._placing = True
        try:
            self._apply_secondary_screen(tries_left=8)
        finally:
            self._placing = False

    def _apply_secondary_screen(self, *, tries_left: int) -> None:
        screens = QApplication.screens()
        if len(screens) < 2:
            return

        target = screens[1]

        # Ensure we have a native window handle before binding screen.
        if self.windowHandle() is None:
            if tries_left > 0:
                QTimer.singleShot(0, lambda: self._apply_secondary_screen(tries_left=tries_left - 1))
            return

        try:
            self.windowHandle().setScreen(target)
        except Exception:  # noqa: BLE001
            pass

        geo = target.availableGeometry()
        self.setWindowState(Qt.WindowState.WindowNoState)
        self.setGeometry(geo)
        self.move(geo.topLeft())
        self.show()
        self.raise_()
        self.activateWindow()
        self.showFullScreen()
        QTimer.singleShot(0, self._render)

        # Verify; if still not on target, retry.
        try:
            current = self.screen()
        except Exception:  # noqa: BLE001
            current = None

        if current is not None and current != target and tries_left > 0:
            QTimer.singleShot(60, lambda: self._apply_secondary_screen(tries_left=tries_left - 1))

    def set_state(
        self,
        *,
        puzzle_set: PuzzleSet | None,
        revealed: set[str],
        hinted: dict[str, set[int]],
        current_question: Question | None,
        answer_display_text: str,
    ) -> None:
        state = PresenterState(
            puzzle_set=puzzle_set,
            revealed=frozenset(revealed),
            hinted={k: frozenset(v) for k, v in hinted.items()},
            current_question_id=current_question.id if current_question else None,
            answer_display_text=answer_display_text or "",
        )
        if state == self._state:
            return
        self._state = state
        self._render()

    def _zoom_in(self) -> None:
        self._set_zoom(self._zoom * 1.1)

    def _zoom_out(self) -> None:
        self._set_zoom(self._zoom / 1.1)

    def _set_zoom(self, value: float) -> None:
        value = float(value)
        value = max(self._zoom_min, min(self._zoom_max, value))
        if abs(value - self._zoom) < 1e-6:
            return
        self._zoom = value
        self._zoom_label.setText(f"{int(round(self._zoom * 100))}%")
        self._render()

    def _clear_grid(self) -> None:
        while self._grid.count():
            item = self._grid.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()

    def _render(self) -> None:
        self._clear_grid()
        self._zoom_label.setText(f"{int(round(self._zoom * 100))}%")
        if not self._state or not self._state.puzzle_set:
            self._title.setText(APP_NAME)
            self._progress_badge.setText("")
            self._clue.setText("")
            self._answer.setText("")
            return

        puzzle_set = self._state.puzzle_set
        self._title.setText(puzzle_set.name)

        current = None
        if self._state.current_question_id:
            current = next((q for q in puzzle_set.questions if q.id == self._state.current_question_id), None)

        self._clue.setText(current.clue if current else "Chọn số thứ tự để xem câu hỏi.")
        self._answer.setText(self._state.answer_display_text)

        layout = build_layout(puzzle_set)
        total_q = len(puzzle_set.questions)
        solved_q = len(self._state.revealed)
        secret_masked = layout.vertical_answer_masked(self._state.revealed, self._state.hinted)
        secret_spaced = " ".join(secret_masked) if secret_masked else ""
        self._progress_badge.setText(f"{solved_q}/{total_q} • {secret_spaced}" if total_q else "")

        highlight = self.palette().color(QPalette.ColorRole.Highlight)
        highlight_text = self.palette().color(QPalette.ColorRole.HighlightedText)
        alternate_base = self.palette().color(QPalette.ColorRole.AlternateBase)
        base = self.palette().color(QPalette.ColorRole.Base)
        text_color = self.palette().color(QPalette.ColorRole.Text)

        selected_row0 = None
        if current is not None:
            selected_row0 = layout.question_row0_by_id.get(current.id)

        self._cell_size = self._calculate_cell_size(rows=layout.rows, cols=layout.grid_cols)
        cell_size = self._cell_size

        # Auto-fit non-grid text based on available geometry (screen size + DPI aware).
        try:
            if self._top_frame is not None and self._top_frame.layout() is not None:
                self._top_frame.layout().activate()
        except Exception:  # noqa: BLE001
            pass

        h = max(1, self.height())
        w = max(1, self.width())
        min_dim = max(1, int(min(h, w)))

        title_max = max(16, min(52, int(min_dim * 0.045)))
        clue_max = max(18, min(72, int(min_dim * 0.060)))
        answer_max = max(18, min(72, int(min_dim * 0.055)))

        self._title.setFont(
            fit_font_to_label(
                self.font(),
                self._title,
                text=self._title.text() or " ",
                bold=True,
                min_px=14,
                max_px=title_max,
            )
        )
        try:
            if self._top_frame is not None and self._top_frame.layout() is not None:
                self._top_frame.layout().activate()
        except Exception:  # noqa: BLE001
            pass

        # Requirement: clue bigger than set name.
        self._clue.setFont(
            fit_font_to_label(
                self.font(),
                self._clue,
                text=self._clue.text() or " ",
                bold=True,
                min_px=16,
                max_px=clue_max,
            )
        )
        try:
            if self._top_frame is not None and self._top_frame.layout() is not None:
                self._top_frame.layout().activate()
        except Exception:  # noqa: BLE001
            pass

        self._answer.setFont(
            fit_font_to_label(
                self.font(),
                self._answer,
                text=self._answer.text() or " ",
                bold=True,
                min_px=16,
                max_px=answer_max,
            )
        )

        left_w = max(60, cell_size + 18)

        cell_font = fit_cell_font(
            self.font(),
            cell_size=cell_size,
            bold=True,
            min_px=12,
            max_px=max(14, int(cell_size * 0.78)),
        )

        border_px = 4 if bool(getattr(self._settings, "presenter_high_contrast", False)) else 3
        vertical_border = f"{border_px}px solid {highlight.name()}"

        # Spacer row
        header_left = QLabel("")
        header_left.setFixedSize(left_w, 8)
        self._grid.addWidget(header_left, 0, 0)
        for col in range(layout.grid_cols):
            lbl = QLabel("")
            lbl.setFixedSize(cell_size, 8)
            self._grid.addWidget(lbl, 0, col + 1)

        for row0 in range(layout.rows):
            q = layout.row_to_question.get(row0)

            # Left column: show question index (as label, not clickable)
            left = QLabel("")
            left.setAlignment(Qt.AlignmentFlag.AlignCenter)
            left.setFixedSize(left_w, cell_size)
            if q is not None:
                # Use row number within set (1..n)
                try:
                    qnum = puzzle_set.questions.index(q) + 1
                except ValueError:
                    qnum = 0
                left.setText(str(qnum) if qnum else "")
                left.setStyleSheet("font-weight: 900;")
            self._grid.addWidget(left, row0 + 1, 0)

            start_col = layout.row_start_cols.get(row0, 0)
            plain_len = len(normalize_plain_answer(q.answer_plain)) if q is not None else 0

            for col in range(layout.grid_cols):
                in_word = q is not None and (start_col <= col < start_col + plain_len)
                is_vertical = col == layout.vertical_col
                is_selected_row = selected_row0 is not None and row0 == selected_row0

                if not (in_word or is_vertical):
                    spacer = QLabel("")
                    spacer.setFixedSize(cell_size, cell_size)
                    self._grid.addWidget(spacer, row0 + 1, col + 1)
                    continue

                cell = QLabel(" ")
                cell.setFont(cell_font)
                cell.setAlignment(Qt.AlignmentFlag.AlignCenter)
                cell.setFixedSize(cell_size, cell_size)
                cell.setFrameShape(QFrame.Shape.Box)
                cell.setLineWidth(2 if bool(getattr(self._settings, "presenter_high_contrast", False)) else 1)

                if in_word and q is not None:
                    idx0 = col - start_col
                    if q.id in self._state.revealed:
                        letters = get_horizontal_display_letters(q)
                        cell.setText(letters[idx0] if 0 <= idx0 < len(letters) else " ")
                    else:
                        hinted = idx0 in self._state.hinted.get(q.id, frozenset())
                        if hinted:
                            letters = get_horizontal_display_letters(q)
                            cell.setText(letters[idx0] if 0 <= idx0 < len(letters) else "_")
                        else:
                            cell.setText("_")
                            cell.setStyleSheet("color: palette(dark);")

                    pal = cell.palette()
                    pal.setColor(QPalette.ColorRole.Window, base)
                    cell.setAutoFillBackground(True)
                    cell.setPalette(pal)

                if is_vertical:
                    # Vertical secret column: show the vertical letter for this row if solved/hinted.
                    if q is not None:
                        try:
                            idx0 = int(q.vertical_letter_index_1based) - 1
                            if q.id in self._state.revealed:
                                cell.setText(get_horizontal_display_letters(q)[idx0])
                            else:
                                hinted = idx0 in self._state.hinted.get(q.id, frozenset())
                                if hinted:
                                    cell.setText(get_horizontal_display_letters(q)[idx0])
                        except Exception:  # noqa: BLE001
                            pass

                    if cell.text().strip() == "":
                        cell.setText("_")
                        cell.setStyleSheet("color: palette(dark);")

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

                elif is_selected_row:
                    cell.setStyleSheet(
                        " ".join(
                            [
                                f"border: {vertical_border};",
                                "border-radius: 4px;",
                                "font-weight: 900;",
                            ]
                        )
                    )

                self._grid.addWidget(cell, row0 + 1, col + 1)

        # Size the grid host to ensure vertical scrolling works.
        cols_total = layout.grid_cols + 1
        rows_total = layout.rows + 1
        margins = self._grid.contentsMargins()
        total_w = (
            margins.left()
            + margins.right()
            + left_w
            + (layout.grid_cols * cell_size)
            + (self._grid.horizontalSpacing() * (cols_total - 1))
        )
        total_h = (
            margins.top()
            + margins.bottom()
            + 8
            + (layout.rows * cell_size)
            + (self._grid.verticalSpacing() * (rows_total - 1))
        )
        self._grid_host.setFixedSize(max(1, int(total_w)), max(1, int(total_h)))

    def _calculate_cell_size(self, *, rows: int, cols: int) -> int:
        viewport = self._grid_scroll.viewport()
        w = max(1, viewport.width())
        h = max(1, viewport.height())
        cols_total = max(1, int(cols) + 1)
        rows_total = max(1, int(rows) + 1)

        spacing = self._grid.horizontalSpacing() * (cols_total - 1)
        usable_w = max(1, w - spacing - 30)
        usable_h = max(1, h - (self._grid.verticalSpacing() * (rows_total - 1)) - 30)

        size_w = usable_w // cols_total
        size_h = usable_h // rows_total

        proposed = int(min(size_w, size_h))
        base = max(28, min(140, proposed))
        scaled = int(base * self._zoom)
        return max(18, min(220, scaled))

    def showEvent(self, event) -> None:  # noqa: N802
        super().showEvent(event)
        self._update_top_frame_height()
        if self._auto_placed:
            return

        screens = QApplication.screens()
        if len(screens) < 2:
            self._auto_placed = True
            return

        self._auto_placed = True
        QTimer.singleShot(0, self._ensure_on_secondary_screen)

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        self._update_top_frame_height()
        # Re-render so cell size and grid host sizing adapt to the new viewport.
        if self._state and self._state.puzzle_set:
            QTimer.singleShot(0, self._render)

    def closeEvent(self, event) -> None:  # noqa: N802
        app = QApplication.instance()
        if app is not None:
            try:
                app.screenAdded.disconnect(self._on_screens_changed)
            except Exception:  # noqa: BLE001
                pass
            try:
                app.screenRemoved.disconnect(self._on_screens_changed)
            except Exception:  # noqa: BLE001
                pass
        self.closed.emit()
        super().closeEvent(event)
