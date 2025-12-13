from __future__ import annotations

from dataclasses import dataclass

from PyQt6.QtWidgets import (
    QApplication,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QSpinBox,
    QTextEdit,
    QVBoxLayout,
)
from PyQt6.QtWidgets import QCheckBox
from crossword_app.services.app_settings import AppSettings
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

        app = QApplication.instance()
        if app is not None:
            self.setWindowIcon(app.windowIcon())

        self._clue = QTextEdit(clue)
        self._clue.setFixedHeight(90)

        self._plain = QLineEdit(answer_plain)
        self._display = QLineEdit(answer_display)

        self._vrow = QSpinBox()
        self._vrow.setMinimum(1)
        self._vrow.setMaximum(max(1, int(vertical_row_max)))
        self._vrow.setValue(int(vertical_row_1based))

        self._vidx = QSpinBox()
        self._vidx.setMinimum(1)
        self._vidx.setMaximum(max(1, int(vertical_letter_index_max)))
        self._vidx.setValue(int(vertical_letter_index_1based))

        form = QFormLayout()
        form.addRow("Câu hỏi", self._clue)
        form.addRow("Đáp án (không dấu)", self._plain)
        form.addRow("Hiển thị (có dấu)", self._display)
        form.addRow("Vị trí hàng dọc", self._vrow)
        form.addRow("Chữ thứ (đóng góp hàng dọc)", self._vidx)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        root = QVBoxLayout()
        root.addLayout(form)
        root.addWidget(buttons)
        self.setLayout(root)

    def result_value(self) -> QuestionDialogResult:
        """Return dialog result value."""
        return QuestionDialogResult(
            clue=self._clue.toPlainText().strip(),
            answer_plain=self._plain.text().strip(),
            answer_display=self._display.text().strip(),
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
                    "- Bàn phím ảo QWERTY ở sidebar (có thể ẩn/hiện).",
                    "- Phím tắt: Enter (trả lời), Esc (xóa nhanh), Ctrl+K (ẩn/hiện bàn phím), mũi tên (chuyển câu).",
                    "- Zoom: Ctrl + / Ctrl - hoặc nút +/- để phóng to/thu nhỏ (cả ô và chữ).",
                    "- Trình chiếu: mở cửa sổ trên màn hình thứ 2 để trình chiếu grid + câu hiện tại + ô chữ bí mật.",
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

        self._keep_on_2 = QCheckBox("Luôn giữ trình chiếu ở màn hình 2")
        self._keep_on_2.setChecked(bool(settings.presenter_keep_on_secondary))

        self._high_contrast = QCheckBox("High-contrast cho máy chiếu")
        self._high_contrast.setChecked(bool(settings.presenter_high_contrast))

        form = QFormLayout()
        form.addRow("Cỡ chữ cơ bản", self._base_font)
        form.addRow("Khoảng cách ô (grid)", self._gap)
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
