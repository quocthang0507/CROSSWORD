from __future__ import annotations

from collections.abc import Callable

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QApplication, QPushButton, QVBoxLayout, QWidget, QLabel, QHBoxLayout

from crossword_app.app_info import APP_NAME


class ModeSelectorWindow(QWidget):
    """Initial window allowing user to choose a mode."""

    play_requested = pyqtSignal()
    manage_requested = pyqtSignal()

    def __init__(self, *, on_toggle_theme: Callable[[], None], on_about: Callable[[], None]) -> None:
        """Create the mode selector window."""
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} - Chọn chế độ")

        app = QApplication.instance()
        if app is not None:
            self.setWindowIcon(app.windowIcon())

        self._on_toggle_theme = on_toggle_theme
        self._on_about = on_about

        title = QLabel("Chọn chế độ")
        title.setObjectName("Title")

        btn_play = QPushButton("Chơi ngay")
        btn_manage = QPushButton("Quản lý câu hỏi")
        btn_about = QPushButton("Giới thiệu")

        btn_theme = QPushButton("Sáng/Tối")
        btn_theme.setFixedWidth(110)
        btn_theme.clicked.connect(self._on_toggle_theme)

        btn_about.clicked.connect(self._on_about)

        btn_play.clicked.connect(self.play_requested.emit)
        btn_manage.clicked.connect(self.manage_requested.emit)

        header = QHBoxLayout()
        header.addWidget(title, 1)
        header.addWidget(btn_theme, 0)

        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.addLayout(header)
        layout.addWidget(btn_play)
        layout.addWidget(btn_manage)
        layout.addWidget(btn_about)
        layout.addStretch(1)
        self.setLayout(layout)

    def refresh_theme(self) -> None:
        """Refresh the window after a theme change."""
        self.update()
