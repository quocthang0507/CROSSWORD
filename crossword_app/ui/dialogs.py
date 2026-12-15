from __future__ import annotations

from dataclasses import dataclass

from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QTextEdit,
    QVBoxLayout,
)
from crossword_app.services.app_settings import AppSettings
from crossword_app.services.text_utils import (
    display_to_plain_answer,
    has_disallowed_chars_in_clue,
    has_disallowed_chars_in_display_answer,
    is_valid_plain_word,
    normalize_display_pretty,
    normalize_plain_answer,
)
from crossword_app.services.validation import ValidationReport

from crossword_app.app_info import APP_NAME, APP_VERSION, AUTHOR


@dataclass(frozen=True)
class SetDialogResult:
    """Result model for creating/updating a puzzle set."""

    name: str
    description: str


class SetDialog(QDialog):
    """Dialog to create/edit a puzzle set."""

    def __init__(self, parent=None, *, title: str, name: str = "", description: str = "") -> None:
        """Create dialog."""
        super().__init__(parent)
        self.setWindowTitle(title)

        app = QApplication.instance()
        if app is not None:
            self.setWindowIcon(app.windowIcon())

        self._name = QLineEdit(name)
        self._desc = QTextEdit(description)
        self._desc.setFixedHeight(90)

        form = QFormLayout()
        form.addRow("Tên bộ đề", self._name)
        form.addRow("Mô tả", self._desc)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        root = QVBoxLayout()
        root.addLayout(form)
        root.addWidget(buttons)
        self.setLayout(root)

    def result_value(self) -> SetDialogResult:
        """Return dialog result value."""
        return SetDialogResult(name=self._name.text().strip(), description=self._desc.toPlainText().strip())


@dataclass(frozen=True)
class QuestionDialogResult:
    """Result model for creating/updating a question."""

    clue: str
    answer_plain: str
    answer_display: str
    vertical_row_1based: int
    vertical_letter_index_1based: int


class QuestionDialog(QDialog):
    """Dialog to create/edit a question."""

    def __init__(
        self,
        parent=None,
        *,
        title: str,
        clue: str = "",
        answer_plain: str = "",
        answer_display: str = "",
        vertical_row_1based: int = 1,
        vertical_letter_index_1based: int = 1,
        vertical_row_max: int = 999,
        vertical_letter_index_max: int = 999,
    ) -> None:
        """Create dialog."""
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(520)

        app = QApplication.instance()
        if app is not None:
            self.setWindowIcon(app.windowIcon())

        self._clue = QTextEdit(clue)
        self._clue.setFixedHeight(90)

        self._plain = QLineEdit(answer_plain)
        self._display = QLineEdit(answer_display)
        self._last_auto_plain = display_to_plain_answer(answer_display) if not answer_plain else ""

        self._btn_auto_plain = QPushButton("Tự tạo không dấu")
        self._btn_auto_plain.setToolTip("Chuyển từ 'Hiển thị (có dấu)' sang dạng A-Z không dấu")
        self._btn_auto_plain.clicked.connect(self._fill_auto_plain)

        plain_row = QHBoxLayout()
        plain_row.setSpacing(6)
        plain_row.addWidget(self._plain, 1)
        plain_row.addWidget(self._btn_auto_plain, 0)

        self._vrow = QSpinBox()
        self._vrow.setMinimum(1)
        self._vrow.setMaximum(max(1, int(vertical_row_max)))
        self._vrow.setValue(int(vertical_row_1based))

        self._vidx = QSpinBox()
        self._vidx.setMinimum(1)
        initial_plain = normalize_plain_answer(answer_plain)
        idx_max = len(initial_plain) if initial_plain else max(1, int(vertical_letter_index_max))
        self._vidx.setMaximum(max(1, idx_max))
        self._vidx.setValue(max(1, min(int(vertical_letter_index_1based), max(1, idx_max))))

        self._letter_preview = QLabel("")
        self._letter_preview.setWordWrap(True)
        self._letter_preview.setObjectName("Subtitle")

        self._error_label = QLabel("")
        self._error_label.setWordWrap(True)
        self._error_label.setStyleSheet("color: #ef4444; font-weight: 700;")
        self._error_label.setVisible(False)

        self._display.textChanged.connect(self._on_display_changed)
        self._plain.textChanged.connect(self._on_plain_changed)
        self._vidx.valueChanged.connect(self._update_letter_preview)

        form = QFormLayout()
        form.addRow("Câu hỏi", self._clue)
        form.addRow("Hiển thị (có dấu)", self._display)
        form.addRow("Đáp án (không dấu)", plain_row)
        form.addRow("Vị trí hàng dọc", self._vrow)
        form.addRow("Chữ thứ (đóng góp hàng dọc)", self._vidx)
        form.addRow("Xem trước ký tự", self._letter_preview)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        root = QVBoxLayout()
        root.setSpacing(10)
        root.addLayout(form)
        root.addWidget(self._error_label)
        root.addWidget(buttons)
        self.setLayout(root)

        self._update_letter_preview()

    def _fill_auto_plain(self) -> None:
        generated = display_to_plain_answer(self._display.text())
        self._plain.setText(generated)
        self._last_auto_plain = generated

    def _on_display_changed(self, text: str) -> None:
        current_plain = normalize_plain_answer(self._plain.text())
        if not current_plain or current_plain == self._last_auto_plain:
            generated = display_to_plain_answer(text)
            self._last_auto_plain = generated
            self._plain.setText(generated)

    def _on_plain_changed(self, _text: str) -> None:
        plain = normalize_plain_answer(self._plain.text())
        max_len = max(1, len(plain))
        self._vidx.setMaximum(max_len)
        if self._vidx.value() > max_len:
            self._vidx.setValue(max_len)
        self._update_letter_preview()

    def _update_letter_preview(self) -> None:
        plain = normalize_plain_answer(self._plain.text())
        if not plain:
            self._letter_preview.setText("Nhập đáp án không dấu để xem chỉ số từng chữ.")
            return
        selected = int(self._vidx.value())
        parts: list[str] = []
        for idx, ch in enumerate(plain, start=1):
            if idx == selected:
                parts.append(f"[{idx}:{ch}]")
            else:
                parts.append(f"{idx}:{ch}")
        self._letter_preview.setText("  ".join(parts))

    def _show_error(self, message: str) -> None:
        self._error_label.setText(message)
        self._error_label.setVisible(True)

    def accept(self) -> None:
        clue_clean = " ".join(self._clue.toPlainText().split())
        plain = normalize_plain_answer(self._plain.text())
        display = normalize_display_pretty(self._display.text())
        vidx = int(self._vidx.value())

        if not clue_clean:
            self._show_error("Nội dung câu hỏi không được để trống.")
            return
        if has_disallowed_chars_in_clue(clue_clean):
            self._show_error("Câu hỏi chứa ký tự đặc biệt không được phép.")
            return
        if not plain:
            self._show_error("Đáp án (không dấu) không được để trống.")
            return
        if not is_valid_plain_word(plain):
            self._show_error("Đáp án (không dấu) chỉ được chứa chữ cái A-Z (không dấu, không số/ký tự đặc biệt).")
            return
        if not display:
            self._show_error("Hiển thị (có dấu) không được để trống.")
            return
        if has_disallowed_chars_in_display_answer(display):
            self._show_error("Hiển thị (có dấu) chứa ký tự đặc biệt không được phép.")
            return
        if not (1 <= vidx <= len(plain)):
            self._show_error(f"Chữ thứ phải nằm trong khoảng [1..{len(plain)}].")
            return

        self._error_label.setVisible(False)
        super().accept()

    def result_value(self) -> QuestionDialogResult:
        """Return dialog result value."""
        return QuestionDialogResult(
            clue=self._clue.toPlainText().strip(),
            answer_plain=normalize_plain_answer(self._plain.text()),
            answer_display=normalize_display_pretty(self._display.text()),
            vertical_row_1based=int(self._vrow.value()),
            vertical_letter_index_1based=int(self._vidx.value()),
        )


class AboutDialog(QDialog):
    """About dialog: rules + author."""

    def __init__(self, parent=None) -> None:
        """Create the about dialog."""
        super().__init__(parent)
        self.setWindowTitle("Giới thiệu")

        app = QApplication.instance()
        if app is not None:
            self.setWindowIcon(app.windowIcon())

        # A moderate size that stays readable and fits most screens.
        self.setMinimumSize(560, 420)
        self.resize(720, 520)

        title = QLabel(f"{APP_NAME}  v{APP_VERSION}")
        title.setObjectName("Title")

        text = QTextEdit()
        text.setReadOnly(True)
        text.setMinimumHeight(320)
        text.setPlainText(
            "\n".join(
                [
                    "LUẬT CHƠI (TÓM TẮT)",
                    "- Chọn một bộ đề để bắt đầu.",
                    "- Mỗi hàng ngang tương ứng một câu hỏi.",
                    "- Bấm số thứ tự để xem câu hỏi rồi nhập đáp án KHÔNG DẤU.",
                    "- Trả lời đúng sẽ mở hàng ngang; chữ ở cột dọc đặc biệt sẽ ghép thành đáp án cuối.",
                    "- Hoàn thành tất cả hàng ngang để giải xong bộ đề.",
                    "",
                    "TÍNH NĂNG NHANH",
                    "- Gợi ý theo ô: bấm 'Gợi ý 1 ô' rồi click vào ô bất kỳ để mở 1 ký tự.",
                    "- Đoán từ khóa: bấm 'Đoán từ khóa' ở mục Ô chữ bí mật để trả lời nhanh cột dọc.",
                    "- Chơi lại bộ đề, bật/tắt âm thanh hiệu ứng, ẩn/hiện bàn phím ảo ngay trên thanh công cụ.",
                    "- Bàn phím ảo QWERTY ở sidebar (có thể ẩn/hiện).",
                    "- Phím tắt: Enter (trả lời), Esc (tắt gợi ý / xóa nhanh), Ctrl+K (ẩn/hiện bàn phím), mũi tên (chuyển câu).",
                    "- Zoom: Ctrl + / Ctrl - hoặc nút +/- để phóng to/thu nhỏ (cả ô và chữ).",
                    "- Trình chiếu: mở cửa sổ trên màn hình thứ 2 để trình chiếu grid + câu hiện tại + ô chữ bí mật.",
                    "",
                    "QUẢN LÝ BỘ ĐỀ",
                    "- Tạo/sửa/xóa bộ đề và câu hỏi, tự động tạo đáp án không dấu và xem trước vị trí chữ cột dọc.",
                    "- Đánh số hàng dọc 1..N nhanh, tìm kiếm câu hỏi, nhập/xuất bộ đề ra file JSON.",
                    "",
                    "GỢI Ý DỮ LIỆU",
                    "- answer_plain: không dấu, không khoảng trắng (A-Z).",
                    "- answer_display: có dấu, viết hoa, khoảng cách bình thường để hiển thị.",
                    "- Ứng dụng có validate khi đọc/lưu để chặn ký tự đặc biệt không hợp lệ.",
                    "",
                    f"TÁC GIẢ: {AUTHOR}",
                ]
            )
        )

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self.accept)

        root = QVBoxLayout()
        root.addWidget(title)
        root.addWidget(text)
        root.addWidget(buttons)
        self.setLayout(root)


@dataclass(frozen=True)
class SettingsDialogResult:
    base_font_pt: int
    grid_cell_gap_px: int
    presenter_keep_on_secondary: bool
    presenter_high_contrast: bool
    sound_enabled: bool


class SettingsDialog(QDialog):
    """Small settings dialog for UI/presenter preferences."""

    def __init__(self, parent=None, *, settings: AppSettings) -> None:
        super().__init__(parent)
        self.setWindowTitle("Tùy chỉnh")

        app = QApplication.instance()
        if app is not None:
            self.setWindowIcon(app.windowIcon())

        self._base_font = QSpinBox()
        self._base_font.setMinimum(8)
        self._base_font.setMaximum(24)
        self._base_font.setValue(int(settings.base_font_pt))

        self._gap = QSpinBox()
        self._gap.setMinimum(0)
        self._gap.setMaximum(20)
        self._gap.setValue(int(settings.grid_cell_gap_px))

        self._sound_enabled = QCheckBox("Bật âm thanh hiệu ứng")
        self._sound_enabled.setChecked(bool(settings.sound_enabled))

        self._keep_on_2 = QCheckBox("Luôn giữ trình chiếu ở màn hình 2")
        self._keep_on_2.setChecked(bool(settings.presenter_keep_on_secondary))

        self._high_contrast = QCheckBox("High-contrast cho máy chiếu")
        self._high_contrast.setChecked(bool(settings.presenter_high_contrast))

        form = QFormLayout()
        form.addRow("Cỡ chữ cơ bản", self._base_font)
        form.addRow("Khoảng cách ô (grid)", self._gap)
        form.addRow("", self._sound_enabled)
        form.addRow("", self._keep_on_2)
        form.addRow("", self._high_contrast)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        root = QVBoxLayout()
        root.addLayout(form)
        root.addWidget(buttons)
        self.setLayout(root)

    def result_value(self) -> SettingsDialogResult:
        return SettingsDialogResult(
            base_font_pt=int(self._base_font.value()),
            grid_cell_gap_px=int(self._gap.value()),
            presenter_keep_on_secondary=bool(self._keep_on_2.isChecked()),
            presenter_high_contrast=bool(self._high_contrast.isChecked()),
            sound_enabled=bool(self._sound_enabled.isChecked()),
        )


class ValidationReportDialog(QDialog):
    """Read-only report dialog for data validation results."""

    def __init__(self, parent=None, *, title: str, report: ValidationReport) -> None:
        super().__init__(parent)
        self.setWindowTitle(title)

        app = QApplication.instance()
        if app is not None:
            self.setWindowIcon(app.windowIcon())

        text = QTextEdit()
        text.setReadOnly(True)
        text.setMinimumHeight(360)

        lines: list[str] = []
        if report.errors:
            lines.append("LỖI")
            lines.extend([f"- {e}" for e in report.errors])
            lines.append("")
        if report.warnings:
            lines.append("CẢNH BÁO")
            lines.extend([f"- {w}" for w in report.warnings])
            lines.append("")
        if not report.errors and not report.warnings:
            lines.append("OK: Không phát hiện lỗi/cảnh báo.")

        text.setPlainText("\n".join(lines).strip())

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self.accept)

        root = QVBoxLayout()
        root.addWidget(text)
        root.addWidget(buttons)
        self.setLayout(root)
