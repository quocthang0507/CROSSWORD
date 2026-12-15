from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace

from PyQt6.QtCore import QEvent, Qt, QTimer
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)
from PyQt6.QtGui import QFont, QKeySequence, QPalette, QShortcut

from crossword_app.app_info import APP_NAME
from crossword_app.models.entities import PuzzleSet, Question
from crossword_app.services.crossword_engine import (
    build_layout,
    get_horizontal_display_letters,
    get_horizontal_display_pretty,
    get_row_question_number,
)
from crossword_app.services.puzzle_service import PuzzleService
from crossword_app.services.app_settings import AppSettings
from crossword_app.services.text_utils import display_to_plain_answer, normalize_plain_answer
from crossword_app.ui.effects import flash_background, shake_widget
from crossword_app.ui.font_fitting import dpi_scale, fit_font_to_label
from crossword_app.ui.presenter_window import PresenterWindow
from crossword_app.ui.dialogs import SettingsDialog
from crossword_app.ui.sound import SoundManager
from crossword_app.ui.theme import set_widget_property
from crossword_app.ui.widgets.secret_word_view import SecretWordView
from crossword_app.ui.widgets.virtual_keyboard import VirtualKeyboardWidget


class PlayWindow(QWidget):
    """Window for playing a selected crossword puzzle set."""

    def __init__(
        self,
        service: PuzzleService,
        *,
        settings: AppSettings,
        on_toggle_theme: Callable[[], None],
        on_update_settings: Callable[[AppSettings], None],
    ) -> None:
        """Create play window."""
        super().__init__()
        self.setWindowTitle(APP_NAME)

        app = QApplication.instance()
        if app is not None:
            self.setWindowIcon(app.windowIcon())

        self._service = service
        self._settings = settings
        self._on_toggle_theme = on_toggle_theme
        self._on_update_settings = on_update_settings
        self._current_set: PuzzleSet | None = None
        self._current_question: Question | None = None
        self._revealed: set[str] = set()
        self._attempts: dict[str, int] = {}
        self._hint_revealed: dict[str, set[int]] = {}
        self._hints_used: int = 0
        self._hint_mode: bool = False
        self._keyboard_visible: bool = True
        self._presentation_mode: bool = False
        self._presenter: PresenterWindow | None = None

        self._zoom: float = 1.0
        self._zoom_min: float = 0.6
        self._zoom_max: float = 1.8

        self._sound = SoundManager(enabled=bool(self._settings.sound_enabled))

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
        gap = int(self._settings.grid_cell_gap_px)
        self._grid.setHorizontalSpacing(gap)
        self._grid.setVerticalSpacing(gap)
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

        self._clue_meta = QLabel("")
        self._clue_meta.setObjectName("Badge")
        self._clue_meta.setVisible(False)

        self._clue = QLabel("Chọn một câu hỏi...")
        self._clue.setObjectName("ClueText")
        self._clue.setWordWrap(True)
        self._clue.setAlignment(
            Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter
        )

        self._status = QLabel("")
        self._status.setObjectName("StatusText")
        self._status.setWordWrap(True)
        self._status.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        clue_panel = QFrame()
        clue_panel.setObjectName("CluePanel")
        clue_panel.setFrameShape(QFrame.Shape.StyledPanel)
        clue_panel.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        clue_panel.setMaximumHeight(320)
        clue_layout = QVBoxLayout()
        clue_layout.setContentsMargins(10, 8, 10, 8)
        clue_layout.setSpacing(4)
        clue_layout.addWidget(self._clue_meta, 0, Qt.AlignmentFlag.AlignHCenter)
        clue_layout.addStretch(1)
        clue_layout.addWidget(self._clue)
        clue_layout.addWidget(self._status)
        clue_layout.addStretch(1)
        clue_panel.setLayout(clue_layout)
        self._clue_panel = clue_panel

        self._answer_display = QLabel("")
        self._answer_display.setObjectName("AnswerReveal")
        self._answer_display.setWordWrap(True)
        self._answer_display.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        self._answer = QLineEdit()
        self._answer.setPlaceholderText("Nhập đáp án (không dấu hoặc có dấu)")
        self._answer.setMinimumHeight(44)
        self._answer.returnPressed.connect(self._submit)
        self._answer.installEventFilter(self)

        self._btn_submit = QPushButton("Trả lời")
        self._btn_submit.setProperty("variant", "primary")
        self._btn_submit.clicked.connect(self._submit)

        self._btn_hint = QPushButton("Gợi ý 1 ô")
        self._btn_hint.setCheckable(True)
        self._btn_hint.setAccessibleName("Gợi ý một ô chữ")
        self._btn_hint.setToolTip("Bật chế độ gợi ý, sau đó bấm vào một ô chưa mở để xem ký tự")
        self._btn_hint.toggled.connect(self._on_hint_toggled)

        self._btn_reveal_row = QPushButton("Hiện đáp án")
        self._btn_reveal_row.clicked.connect(self._reveal_current_row)
        self._btn_reveal_row.setVisible(False)

        # "Secret" vertical answer shown as boxed cells that can wrap when too long.
        self._secret_view = SecretWordView()

        # On-screen QWERTY keyboard (sidebar)
        self._keyboard = VirtualKeyboardWidget()
        self._keyboard.key_pressed.connect(self._on_keyboard_key)
        self._keyboard.backspace_pressed.connect(self._on_keyboard_backspace)

        # Right sidebar split into 3 balanced sections.
        right_top = QFrame()
        right_top.setFrameShape(QFrame.Shape.NoFrame)
        right_top_layout = QVBoxLayout()
        right_top_layout.setContentsMargins(0, 0, 0, 0)
        right_top_layout.setSpacing(8)
        right_top_layout.addWidget(QLabel("Câu hỏi"))
        right_top_layout.addWidget(clue_panel)
        right_top_layout.addWidget(QLabel("Đáp án"))
        right_top_layout.addWidget(self._answer)
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)
        btn_row.addWidget(self._btn_submit, 2)
        btn_row.addWidget(self._btn_hint, 1)
        btn_row.addWidget(self._btn_reveal_row, 1)
        right_top_layout.addLayout(btn_row)
        right_top_layout.addWidget(self._answer_display)
        right_top.setLayout(right_top_layout)

        right_mid = QFrame()
        right_mid.setFrameShape(QFrame.Shape.NoFrame)
        right_mid_layout = QVBoxLayout()
        right_mid_layout.setContentsMargins(0, 0, 0, 0)
        right_mid_layout.setSpacing(8)

        secret_header = QHBoxLayout()
        secret_header.setSpacing(8)
        secret_header.addWidget(QLabel("Ô chữ bí mật"), 1)
        self._btn_guess_secret = QPushButton("Đoán từ khóa")
        self._btn_guess_secret.setAccessibleName("Đoán từ khóa hàng dọc")
        self._btn_guess_secret.setToolTip("Nhập trực tiếp từ khóa của cột dọc bí mật")
        self._btn_guess_secret.clicked.connect(self._guess_vertical_keyword)
        secret_header.addWidget(self._btn_guess_secret, 0)
        right_mid_layout.addLayout(secret_header)
        right_mid_layout.addWidget(self._secret_view, 1)
        right_mid.setLayout(right_mid_layout)

        right_bottom = QFrame()
        right_bottom.setFrameShape(QFrame.Shape.NoFrame)
        right_bottom_layout = QVBoxLayout()
        right_bottom_layout.setContentsMargins(0, 0, 0, 18)
        right_bottom_layout.setSpacing(6)
        right_bottom_layout.addWidget(self._keyboard)
        right_bottom.setLayout(right_bottom_layout)

        self._right_bottom = right_bottom

        right = QVBoxLayout()
        right.setSpacing(12)
        right.addWidget(right_top, 3)
        right.addWidget(right_mid, 2)
        right.addWidget(right_bottom, 0)

        btn_theme = QPushButton("Sáng/Tối")
        btn_theme.setFixedWidth(96)
        btn_theme.setAccessibleName("Đổi giao diện Sáng hoặc Tối")
        btn_theme.setToolTip("Chuyển đổi giao diện Sáng / Tối")
        btn_theme.clicked.connect(self._on_toggle_theme)

        btn_settings = QPushButton("Tùy chỉnh")
        btn_settings.setFixedWidth(96)
        btn_settings.setAccessibleName("Mở hộp thoại tùy chỉnh")
        btn_settings.setToolTip("Tùy chỉnh cỡ chữ, khoảng cách ô, âm thanh và trình chiếu")
        btn_settings.clicked.connect(self._open_settings)

        self._btn_sound = QPushButton("Âm thanh")
        self._btn_sound.setCheckable(True)
        self._btn_sound.setChecked(bool(self._settings.sound_enabled))
        self._btn_sound.setFixedWidth(96)
        self._btn_sound.setAccessibleName("Bật hoặc tắt âm thanh hiệu ứng")
        self._btn_sound.setToolTip("Bật / tắt âm thanh khi trả lời và hoàn thành")
        self._btn_sound.toggled.connect(self._on_sound_toggled)

        self._btn_keyboard = QPushButton("Bàn phím")
        self._btn_keyboard.setCheckable(True)
        self._btn_keyboard.setChecked(self._keyboard_visible)
        self._btn_keyboard.setFixedWidth(96)
        self._btn_keyboard.setAccessibleName("Ẩn hoặc hiện bàn phím ảo")
        self._btn_keyboard.setToolTip("Ẩn / hiện bàn phím ảo (Ctrl+K)")
        self._btn_keyboard.toggled.connect(self._set_keyboard_visibility)

        btn_restart = QPushButton("Chơi lại")
        btn_restart.setFixedWidth(90)
        btn_restart.setAccessibleName("Chơi lại bộ đề hiện tại")
        btn_restart.setToolTip("Đặt lại tiến độ của bộ đề đang chơi")
        btn_restart.clicked.connect(self._restart_set)

        btn_present = QPushButton("Trình chiếu")
        btn_present.setCheckable(True)
        btn_present.setFixedWidth(104)
        btn_present.setAccessibleName("Mở hoặc đóng cửa sổ trình chiếu")
        btn_present.setToolTip("Mở cửa sổ trình chiếu trên màn hình phụ")
        btn_present.toggled.connect(self._toggle_presentation_mode)
        self._btn_present = btn_present

        btn_zoom_out = QPushButton("-")
        btn_zoom_out.setFixedWidth(36)
        btn_zoom_out.setAccessibleName("Thu nhỏ ô chữ")
        btn_zoom_out.setToolTip("Thu nhỏ ô chữ (Ctrl+-)")
        btn_zoom_out.clicked.connect(self._zoom_out)

        btn_zoom_in = QPushButton("+")
        btn_zoom_in.setFixedWidth(36)
        btn_zoom_in.setAccessibleName("Phóng to ô chữ")
        btn_zoom_in.setToolTip("Phóng to ô chữ (Ctrl++)")
        btn_zoom_in.clicked.connect(self._zoom_in)

        header = QFrame()
        header.setObjectName("PlayHeader")
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(12, 10, 12, 10)
        header_layout.setSpacing(8)
        left_header = QVBoxLayout()
        left_header.setSpacing(2)
        left_header.addWidget(self._set_name)
        left_header.addWidget(self._progress_text)
        header_layout.addLayout(left_header, 2)
        header_layout.addWidget(self._progress_bar, 3)
        header_layout.addWidget(self._btn_sound, 0)
        header_layout.addWidget(self._btn_keyboard, 0)
        header_layout.addWidget(btn_present, 0)
        header_layout.addWidget(btn_settings, 0)
        header_layout.addWidget(btn_theme, 0)
        header.setLayout(header_layout)

        chooser = QHBoxLayout()
        chooser.setSpacing(8)
        chooser.addWidget(QLabel("Bộ đề:"))
        chooser.addWidget(self._combo, 1)
        chooser.addWidget(btn_zoom_out, 0)
        chooser.addWidget(btn_zoom_in, 0)
        chooser.addWidget(btn_restart, 0)

        root = QHBoxLayout()
        root.setSpacing(12)
        left = QVBoxLayout()
        left.setSpacing(8)
        left.addWidget(header)
        left.addLayout(chooser)
        left.addWidget(self._grid_scroll, 1)
        # Keep a stable 2/3 (center) vs 1/3 (sidebar) ratio on resize.
        root.addLayout(left, 2)
        root.addLayout(right, 1)
        self.setLayout(root)

        # UX shortcuts (work even when focus is in the answer box)
        QShortcut(QKeySequence("Ctrl+K"), self, activated=self._toggle_keyboard_visibility)
        QShortcut(QKeySequence(Qt.Key.Key_Escape), self, activated=self._handle_escape)
        QShortcut(QKeySequence(Qt.Key.Key_Up), self, activated=self._select_prev_question)
        QShortcut(QKeySequence(Qt.Key.Key_Down), self, activated=self._select_next_question)

        QShortcut(QKeySequence("Ctrl++"), self, activated=self._zoom_in)
        QShortcut(QKeySequence("Ctrl+="), self, activated=self._zoom_in)
        QShortcut(QKeySequence("Ctrl+-"), self, activated=self._zoom_out)

        self.reload_sets()

        # Ensure the question text is fitted once the layout has real geometry.
        QTimer.singleShot(0, self._update_question_text_fonts)

    def apply_settings(self, settings: AppSettings) -> None:
        """Apply settings updates at runtime."""
        self._settings = settings
        self._sound.enabled = bool(settings.sound_enabled)
        if getattr(self, "_btn_sound", None) is not None:
            self._btn_sound.blockSignals(True)
            self._btn_sound.setChecked(bool(settings.sound_enabled))
            self._btn_sound.blockSignals(False)
        gap = int(self._settings.grid_cell_gap_px)
        self._grid.setHorizontalSpacing(gap)
        self._grid.setVerticalSpacing(gap)
        if self._presenter is not None:
            self._presenter.apply_settings(settings)
        if self._current_set:
            self._render_grid()
        self._secret_view.refresh(cell_size=self._cell_size, zoom=self._zoom)
        self._update_question_text_fonts()
        self._sync_presenter()

    def _open_settings(self) -> None:
        dlg = SettingsDialog(self, settings=self._settings)
        if dlg.exec() != dlg.DialogCode.Accepted:
            return
        r = dlg.result_value()
        self._on_update_settings(
            replace(
                self._settings,
                base_font_pt=int(r.base_font_pt),
                grid_cell_gap_px=int(r.grid_cell_gap_px),
                presenter_keep_on_secondary=bool(r.presenter_keep_on_secondary),
                presenter_high_contrast=bool(r.presenter_high_contrast),
                sound_enabled=bool(r.sound_enabled),
            )
        )

    def _set_status(self, text: str, tone: str = "muted") -> None:
        """Update the status label using semantic theme tones."""
        set_widget_property(self._status, "tone", tone)
        self._status.setText(text)

    def _on_sound_toggled(self, enabled: bool) -> None:
        self._sound.enabled = bool(enabled)
        self._on_update_settings(replace(self._settings, sound_enabled=bool(enabled)))

    def _update_question_text_fonts(self) -> None:
        """Auto-fit fonts for clue/status/answer display so they never clip."""
        # Activate layouts to ensure label geometries are up-to-date.
        try:
            if self.layout() is not None:
                self.layout().activate()
            if getattr(self, "_clue_panel", None) is not None and self._clue_panel.layout() is not None:
                self._clue_panel.layout().activate()
        except Exception:  # noqa: BLE001
            pass

        # If the widgets still have no real size (early startup), retry next tick.
        if self._clue.contentsRect().height() <= 2:
            QTimer.singleShot(0, self._update_question_text_fonts)
            return

        h = max(1, self.height())
        w = max(1, self.width())
        base = max(1, int(min(h, w)))
        scale = dpi_scale(self)

        # Upper bounds depend on window size; the fitter clamps to actual label geometry.
        clue_max = int(max(18, min(64, base * 0.050)) * scale)
        status_max = int(max(14, min(40, base * 0.032)) * scale)
        answer_max = int(max(14, min(44, base * 0.036)) * scale)

        self._clue.setFont(
            fit_font_to_label(
                self.font(),
                self._clue,
                text=self._clue.text() or " ",
                bold=True,
                min_px=14,
                max_px=clue_max,
            )
        )

        # Re-activate layout in case clue height changes after font assignment.
        try:
            if getattr(self, "_clue_panel", None) is not None and self._clue_panel.layout() is not None:
                self._clue_panel.layout().activate()
        except Exception:  # noqa: BLE001
            pass

        self._status.setFont(
            fit_font_to_label(
                self.font(),
                self._status,
                text=self._status.text() or " ",
                bold=True,
                min_px=12,
                max_px=status_max,
            )
        )

        self._answer_display.setFont(
            fit_font_to_label(
                self.font(),
                self._answer_display,
                text=self._answer_display.text() or " ",
                bold=True,
                min_px=12,
                max_px=answer_max,
            )
        )

        return

    def _ensure_presenter(self) -> PresenterWindow:
        if self._presenter is None:
            self._presenter = PresenterWindow(settings=self._settings)
            self._presenter.closed.connect(self._on_presenter_closed)
        return self._presenter

    def _on_presenter_closed(self) -> None:
        """Sync toggle state when the presenter window is closed directly."""
        self._presentation_mode = False
        if getattr(self, "_btn_reveal_row", None) is not None:
            self._btn_reveal_row.setVisible(False)
        btn = getattr(self, "_btn_present", None)
        if btn is None:
            return
        if btn.isChecked():
            btn.blockSignals(True)
            btn.setChecked(False)
            btn.blockSignals(False)

    def _sync_presenter(self) -> None:
        if self._presenter is None or not self._presenter.isVisible():
            return
        self._presenter.set_state(
            puzzle_set=self._current_set,
            revealed=set(self._revealed),
            hinted={k: set(v) for k, v in self._hint_revealed.items()},
            current_question=self._current_question,
            answer_display_text=self._answer_display.text(),
        )

    def _handle_escape(self) -> None:
        if self._hint_mode:
            self._set_hint_mode(False)
            self._status.setText("")
            return
        self._clear_answer_input()

    def _clear_answer_input(self) -> None:
        if self._answer.isEnabled():
            self._answer.clear()

    def _set_keyboard_visibility(self, visible: bool) -> None:
        self._keyboard_visible = bool(visible)
        if getattr(self, "_right_bottom", None) is not None:
            self._right_bottom.setVisible(self._keyboard_visible)
        if getattr(self, "_btn_keyboard", None) is not None:
            self._btn_keyboard.blockSignals(True)
            self._btn_keyboard.setChecked(self._keyboard_visible)
            self._btn_keyboard.blockSignals(False)
        self._keyboard.update_button_sizes()

    def _toggle_keyboard_visibility(self) -> None:
        self._set_keyboard_visibility(not self._keyboard_visible)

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
        if self._current_set:
            self._render_grid()
        self._secret_view.refresh(cell_size=self._cell_size, zoom=self._zoom)
        self._keyboard.update_button_sizes()
        self._sync_presenter()

    def _toggle_presentation_mode(self, enabled: bool) -> None:
        """PowerPoint-style presenter mode.

        Main window stays fully featured; second screen shows only the presenter view.
        """
        self._presentation_mode = bool(enabled)

        if getattr(self, "_btn_reveal_row", None) is not None:
            self._btn_reveal_row.setVisible(self._presentation_mode)

        if self._presentation_mode:
            presenter = self._ensure_presenter()
            presenter.show_on_secondary_screen()
            self._sync_presenter()
        else:
            if self._presenter is not None:
                self._presenter.close()

        if self._current_set:
            self._render_grid()

    def _reveal_current_row(self) -> None:
        """Reveal the current horizontal answer row without typing."""
        if not self._current_set or not self._current_question:
            return

        if self._current_question.id in self._revealed:
            return

        self._revealed.add(self._current_question.id)
        self._attempts[self._current_question.id] = 0
        self._answer.setText("")
        self._answer.setEnabled(False)
        self._btn_submit.setEnabled(False)
        if getattr(self, "_btn_reveal_row", None) is not None:
            self._btn_reveal_row.setEnabled(False)

        self._render_grid()
        self._sound.play_correct()
        self._set_status("Đã hiện đáp án.", tone="muted")
        self._answer_display.setText(f"Đáp án: {get_horizontal_display_pretty(self._current_question)}")
        self._update_question_text_fonts()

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
            self._sync_presenter()
            QMessageBox.information(self, "Chúc mừng", "Bạn đã giải xong bộ đề!")
            return
        self._sync_presenter()

    def _on_keyboard_key(self, ch: str) -> None:
        """Handle a keyboard letter button press."""
        if not self._answer.isEnabled():
            return
        self._answer.setFocus()
        self._answer.insert(str(ch).upper())

    def _on_keyboard_backspace(self) -> None:
        """Handle the delete/backspace button."""
        if not self._answer.isEnabled():
            return
        self._answer.setFocus()
        # QLineEdit provides backspace().
        try:
            self._answer.backspace()
        except Exception:  # noqa: BLE001
            # Fallback: remove last character.
            txt = self._answer.text()
            self._answer.setText(txt[:-1])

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
            self._show_empty_state()

    def _on_set_changed(self, index: int) -> None:
        """Handle selected set changes."""
        set_id = self._combo.itemData(index)
        if not set_id:
            self._show_empty_state()
            return
        self._current_set = self._service.get_set(str(set_id))
        self._reset_play_state()

    def _show_empty_state(self) -> None:
        """Show a helpful empty state when no puzzle sets are available."""
        self._current_set = None
        self._current_question = None
        self._revealed = set()
        self._hint_revealed = {}
        self._hints_used = 0
        self._set_hint_mode(False, rerender=False)
        self._clear_grid()
        self._secret_view.render_masked("", cell_size=self._cell_size, zoom=self._zoom)
        self._update_header()
        self._clue_meta.setVisible(False)
        self._clue.setText(
            "Chưa có bộ đề nào. Hãy quay lại và mở 'Quản lý câu hỏi' để tạo bộ đề đầu tiên."
        )
        self._set_status("", tone="muted")
        self._answer_display.setText("")
        self._answer.setText("")
        self._answer.setEnabled(False)
        self._btn_submit.setEnabled(False)
        self._btn_hint.setEnabled(False)
        self._btn_guess_secret.setEnabled(False)
        self._update_question_text_fonts()
        self._sync_presenter()

    def _reset_play_state(self) -> None:
        """Reset game progress for the currently loaded set."""
        self._revealed = set()
        self._current_question = None
        self._attempts = {}
        self._hint_revealed = {}
        self._hints_used = 0
        self._set_hint_mode(False, rerender=False)
        self._update_header()
        self._clue_meta.setVisible(False)
        self._clue_meta.setText("")
        self._clue.setText("Chọn số thứ tự để xem câu hỏi.")
        self._set_status("", tone="muted")
        self._answer_display.setText("")
        self._answer.setText("")
        self._answer.setEnabled(True)
        self._btn_submit.setEnabled(True)
        self._btn_hint.setEnabled(bool(self._current_set and self._current_set.questions))
        self._btn_guess_secret.setEnabled(bool(self._current_set and self._current_set.questions))
        if getattr(self, "_btn_reveal_row", None) is not None:
            self._btn_reveal_row.setEnabled(False)
        self._render_grid()
        self._update_question_text_fonts()
        self._sync_presenter()

    def _restart_set(self) -> None:
        """Restart the current puzzle set after optional confirmation."""
        if not self._current_set:
            return
        if self._revealed or self._hints_used > 0:
            reply = QMessageBox.question(
                self,
                "Chơi lại bộ đề",
                "Đặt lại toàn bộ tiến độ của bộ đề hiện tại?",
            )
            if reply != QMessageBox.StandardButton.Yes:
                return
        self._reset_play_state()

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
        hint_suffix = f" • Gợi ý: {self._hints_used}" if self._hints_used > 0 else ""
        self._progress_text.setText(f"Tiến độ: {solved}/{total} hàng{hint_suffix}")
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
                is_solved_q = q.id in self._revealed
                is_selected_q = selected_row0 is not None and row0 == selected_row0
                btn = QPushButton(str(qnum))
                btn.setFont(button_font)
                btn.setFixedSize(max(60, cell_size + 18), cell_size)
                if is_selected_q:
                    btn.setProperty("variant", "primary")
                elif is_solved_q:
                    btn.setProperty("state", "solved")
                btn.setAccessibleName(f"Câu {qnum}" + (" đã giải" if is_solved_q else ""))
                btn.setToolTip(f"Câu {qnum} (đã giải)" if is_solved_q else f"Chọn câu {qnum}")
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

                    # Support click-to-hint on crossword boxes.
                    cell.installEventFilter(self)
                    cell.setProperty("hint_row0", int(row0))
                    cell.setProperty("hint_col0", int(col))
                    cell.setProperty("hint_qid", q.id if q is not None else "")
                    # Index within the horizontal word (0-based). For vertical column, map to the contributing index.
                    if q is not None and in_word:
                        cell.setProperty("hint_idx0", int(col - start_col))
                    elif q is not None and is_vertical:
                        cell.setProperty("hint_idx0", int(q.vertical_letter_index_1based) - 1)
                    else:
                        cell.setProperty("hint_idx0", -1)
                    if self._hint_mode and q is not None:
                        cell.setCursor(Qt.CursorShape.PointingHandCursor)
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
                        idx0 = int(col - start_col)
                        hinted = idx0 in self._hint_revealed.get(q.id, set())
                        if hinted:
                            letters = get_horizontal_display_letters(q)
                            cell.setText(letters[idx0] if idx0 < len(letters) else "_")
                        else:
                            cell.setText("_")
                            cell.setStyleSheet("color: palette(dark);")
                    pal = cell.palette()
                    pal.setColor(QPalette.ColorRole.Window, base)
                    cell.setAutoFillBackground(True)
                    cell.setPalette(pal)
                    if is_selected_row and not is_vertical:
                        cell.setStyleSheet(
                            " ".join(
                                [
                                    f"border: {vertical_border};",
                                    "border-radius: 4px;",
                                    "font-weight: 900;",
                                ]
                            )
                        )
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
                    elif q is not None and (int(q.vertical_letter_index_1based) - 1) in self._hint_revealed.get(q.id, set()):
                        # Show hinted vertical contribution even before the row is solved.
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

        self._secret_view.render_masked(
            layout.vertical_answer_masked(self._revealed, self._hint_revealed),
            cell_size=self._cell_size,
            zoom=self._zoom,
        )
        self._update_header()
        self._sync_presenter()

    def _on_hint_toggled(self, checked: bool) -> None:
        self._set_hint_mode(checked)

    def _set_hint_mode(self, enabled: bool, *, rerender: bool = True) -> None:
        """Enable or disable one-shot hint mode."""
        if enabled and not self._current_set:
            enabled = False
        self._hint_mode = bool(enabled)
        if getattr(self, "_btn_hint", None) is not None:
            self._btn_hint.blockSignals(True)
            self._btn_hint.setChecked(self._hint_mode)
            self._btn_hint.blockSignals(False)
        if self._hint_mode:
            self._set_status("Chọn một ô chưa mở để xem gợi ý (Esc để hủy).", tone="info")
        if rerender and self._current_set:
            self._render_grid()
            self._sync_presenter()

    def eventFilter(self, obj, event):  # noqa: N802
        """Handle answer box arrow navigation when empty, and hint clicks on grid cells."""
        if obj is self._answer and event.type() == QEvent.Type.KeyPress:
            key = event.key()
            if key in (Qt.Key.Key_Left, Qt.Key.Key_Right) and self._answer.text() == "":
                if key == Qt.Key.Key_Left:
                    self._select_prev_question()
                else:
                    self._select_next_question()
                return True
            return super().eventFilter(obj, event)

        if self._hint_mode and event.type() == QEvent.Type.MouseButtonPress:
            try:
                qid = str(obj.property("hint_qid") or "")
                idx0 = int(obj.property("hint_idx0"))
            except Exception:  # noqa: BLE001
                qid = ""
                idx0 = -1

            if qid and idx0 >= 0 and self._current_set is not None:
                if qid in self._revealed:
                    self._set_status("Hàng này đã giải xong. Hãy chọn ô ở hàng khác.", tone="warning")
                    return True
                q = next((qq for qq in self._current_set.questions if qq.id == qid), None)
                if q is not None:
                    letters = get_horizontal_display_letters(q)
                    if 0 <= idx0 < len(letters):
                        if idx0 in self._hint_revealed.get(qid, set()):
                            self._set_status("Ô này đã mở rồi. Hãy chọn ô khác chưa mở.", tone="warning")
                            return True
                        self._hint_revealed.setdefault(qid, set()).add(idx0)
                        self._hints_used += 1
                        self._set_hint_mode(False, rerender=False)
                        self._set_status("Đã mở 1 ô gợi ý.", tone="info")
                        self._render_grid()
                        self._sync_presenter()
                        return True

            # Clicked outside a usable cell; keep hint mode on.
            return True

        return super().eventFilter(obj, event)

    def keyPressEvent(self, event) -> None:  # noqa: N802
        """Support arrow navigation and Enter submission when answer box is not focused."""
        key = event.key()
        if not self._answer.hasFocus():
            if key == Qt.Key.Key_Left:
                self._select_prev_question()
                return
            if key == Qt.Key.Key_Right:
                self._select_next_question()
                return
            if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                self._submit()
                return
        super().keyPressEvent(event)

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

        proposed = int(min(size_w, size_h))
        base = max(40, min(88, proposed))
        scaled = int(base * self._zoom)
        return max(24, min(140, scaled))

    def resizeEvent(self, event) -> None:  # noqa: N802
        """Re-render grid on resize so cells remain aligned and sized."""
        super().resizeEvent(event)
        self._keyboard.update_button_sizes()
        self._update_question_text_fonts()
        self._secret_view.refresh(cell_size=self._cell_size, zoom=self._zoom)
        self._sync_presenter()
        if self._current_set:
            # Debounce re-render.
            if self._render_timer is None:
                self._render_timer = QTimer(self)
                self._render_timer.setSingleShot(True)
                self._render_timer.timeout.connect(self._render_grid)
            self._render_timer.start(80)

    def closeEvent(self, event) -> None:  # noqa: N802
        if self._presenter is not None:
            self._presenter.close()
        super().closeEvent(event)

    def _select_next_question(self) -> None:
        if not self._current_set or not self._current_set.questions:
            return
        questions = list(self._current_set.questions)
        if self._current_question is None:
            self._select_question(questions[0])
            return
        idx = next((i for i, q in enumerate(questions) if q.id == self._current_question.id), 0)
        self._select_question(questions[(idx + 1) % len(questions)])

    def _select_prev_question(self) -> None:
        if not self._current_set or not self._current_set.questions:
            return
        questions = list(self._current_set.questions)
        if self._current_question is None:
            self._select_question(questions[0])
            return
        idx = next((i for i, q in enumerate(questions) if q.id == self._current_question.id), 0)
        self._select_question(questions[(idx - 1) % len(questions)])

    def _select_question(self, question: Question) -> None:
        """Select a question to answer."""
        self._current_question = question
        if self._current_set is not None:
            qnum = get_row_question_number(self._current_set, question)
            plain_len = len(normalize_plain_answer(question.answer_plain))
            self._clue_meta.setText(f"Câu {qnum} • {plain_len} chữ cái")
            self._clue_meta.setVisible(True)
        self._clue.setText(question.clue)
        self._status.setText("")
        self._answer.setText("")
        self._answer_display.setText("")
        self._update_question_text_fonts()

        # Re-render to show selected-row styling immediately.
        if self._current_set:
            self._render_grid()
            self._sync_presenter()

        if question.id in self._revealed:
            self._answer.setEnabled(False)
            self._btn_submit.setEnabled(False)
            if getattr(self, "_btn_reveal_row", None) is not None:
                self._btn_reveal_row.setEnabled(False)
            self._set_status("Hàng này đã giải xong (đã khóa).", tone="muted")
            self._answer_display.setText(f"Đáp án: {get_horizontal_display_pretty(question)}")
            self._update_question_text_fonts()
            return

        self._answer.setEnabled(True)
        self._btn_submit.setEnabled(True)
        if getattr(self, "_btn_reveal_row", None) is not None:
            self._btn_reveal_row.setEnabled(self._presentation_mode)
        self._answer_display.setText("")
        self._answer.setFocus()

    def _guess_vertical_keyword(self) -> None:
        """Allow the player to guess the secret vertical keyword directly."""
        if not self._current_set or not self._current_set.questions:
            return
        all_ids = {q.id for q in self._current_set.questions}
        if self._revealed == all_ids:
            QMessageBox.information(self, "Đã hoàn thành", "Bộ đề này đã được giải xong hoàn toàn!")
            return

        layout = build_layout(self._current_set)
        target_raw = layout.vertical_answer_full()
        target_plain = normalize_plain_answer(target_raw)
        if not target_plain or "_" in target_raw:
            QMessageBox.warning(
                self,
                "Không thể đoán từ khóa",
                "Bộ đề hiện chưa ghép đủ từ khóa hàng dọc hợp lệ.",
            )
            return

        guess, ok = QInputDialog.getText(
            self,
            "Đoán từ khóa hàng dọc",
            "Nhập từ khóa ô chữ bí mật (có dấu hoặc không dấu):",
        )
        if not ok:
            return
        guess_plain = display_to_plain_answer(guess)
        if not guess_plain:
            return

        if guess_plain == target_plain:
            self._revealed = all_ids
            self._answer.setText("")
            self._answer.setEnabled(False)
            self._btn_submit.setEnabled(False)
            if getattr(self, "_btn_reveal_row", None) is not None:
                self._btn_reveal_row.setEnabled(False)
            if self._current_question is not None:
                self._answer_display.setText(f"Đáp án: {get_horizontal_display_pretty(self._current_question)}")
            self._set_status("Chính xác! Bạn đã đoán đúng từ khóa bí mật!", tone="success")
            self._render_grid()
            self._update_question_text_fonts()
            self._sound.play_win()
            self._sync_presenter()
            QMessageBox.information(
                self,
                "Chúc mừng",
                f"Chính xác! Từ khóa bí mật là: {target_plain}",
            )
        else:
            self._sound.play_wrong()
            self._set_status("Từ khóa bí mật chưa đúng. Hãy thử lại!", tone="error")
            self._update_question_text_fonts()
            self._sync_presenter()

    def _submit(self) -> None:
        """Check answer and reveal word if correct."""
        if not self._current_set or not self._current_question:
            return
        if self._current_question.id in self._revealed:
            return

        user = display_to_plain_answer(self._answer.text())
        if not user:
            self._set_status("Vui lòng nhập đáp án.", tone="warning")
            self._update_question_text_fonts()
            return

        correct = normalize_plain_answer(self._current_question.answer_plain)

        if user == correct:
            self._revealed.add(self._current_question.id)
            self._attempts[self._current_question.id] = 0
            self._answer.setText("")
            self._answer.setEnabled(False)
            self._btn_submit.setEnabled(False)
            if getattr(self, "_btn_reveal_row", None) is not None:
                self._btn_reveal_row.setEnabled(False)
            self._render_grid()

            self._sound.play_correct()
            self._set_status("Đúng rồi!", tone="success")
            self._answer_display.setText(f"Đáp án: {get_horizontal_display_pretty(self._current_question)}")
            self._update_question_text_fonts()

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
                self._sync_presenter()
                QMessageBox.information(self, "Chúc mừng", "Bạn đã giải xong bộ đề!")
                return
            self._sync_presenter()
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
            self._set_status(f"Chưa đúng. Thử lại (lần {attempt}).", tone="error")

            # Small fun hint after a few wrong tries
            if attempt >= 3:
                self._answer_display.setText(f"Gợi ý đáp án: {get_horizontal_display_pretty(self._current_question)}")
            self._update_question_text_fonts()
            self._sync_presenter()

    def refresh_theme(self) -> None:
        """Refresh the window after a theme change."""
        # Re-render grid so highlight colors update correctly.
        if self._current_set:
            self._render_grid()
        if self._presenter is not None and self._presenter.isVisible():
            self._presenter.refresh_theme()
            self._sync_presenter()
        self.update()
