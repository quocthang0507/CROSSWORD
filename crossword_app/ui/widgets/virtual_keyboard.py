from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QHBoxLayout, QPushButton, QSizePolicy, QVBoxLayout, QWidget


class VirtualKeyboardWidget(QWidget):
    """On-screen QWERTY keyboard widget for rapid answer input."""

    _ROWS: tuple[str, ...] = (
        "QWERTYUIOP",
        "ASDFGHJKL",
        "ZXCVBNM",
    )

    key_pressed = pyqtSignal(str)
    backspace_pressed = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._layout = QVBoxLayout()
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(6)
        self.setLayout(self._layout)

        self._buttons: list[QPushButton] = []
        self._backspace: QPushButton | None = None
        self._build()

    def _build(self) -> None:
        while self._layout.count():
            item = self._layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()

        self._buttons = []
        self._backspace = None

        for row_index, row_text in enumerate(self._ROWS):
            row_host = QWidget()
            row_layout = QHBoxLayout()
            row_layout.setContentsMargins(0, 0, 0, 0)
            row_layout.setSpacing(6)
            row_layout.addStretch(1)

            for ch in row_text:
                btn = QPushButton(ch)
                btn.setAccessibleName(f"Phím {ch}")
                btn.setToolTip(f"Nhập chữ {ch}")
                btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
                btn.clicked.connect(lambda _checked=False, c=ch: self.key_pressed.emit(c))
                row_layout.addWidget(btn)
                self._buttons.append(btn)

            if row_index == len(self._ROWS) - 1:
                back = QPushButton("Xóa")
                back.setAccessibleName("Xóa ký tự")
                back.setToolTip("Xóa một ký tự vừa nhập")
                back.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
                back.clicked.connect(self.backspace_pressed.emit)
                row_layout.addWidget(back)
                self._backspace = back

            row_layout.addStretch(1)
            row_host.setLayout(row_layout)
            self._layout.addWidget(row_host)

        self.update_button_sizes()

    def update_button_sizes(self, available_width: int | None = None) -> None:
        """Keep keyboard buttons proportional to the available container width."""
        if not self._buttons:
            return

        w = max(1, int(available_width if available_width is not None else self.width()))
        spacing = 6
        cols = 10
        key_w = int((w - (cols - 1) * spacing - 24) / cols)
        key_w = max(30, min(52, key_w))
        key_h = max(34, min(50, int(key_w * 0.95)))

        for btn in self._buttons:
            btn.setFixedSize(key_w, key_h)

        if self._backspace is not None:
            self._backspace.setFixedSize(int(key_w * 2.1 + spacing), key_h)

    def resizeEvent(self, event) -> None:  # noqa: N802
        super().resizeEvent(event)
        self.update_button_sizes(self.width())
