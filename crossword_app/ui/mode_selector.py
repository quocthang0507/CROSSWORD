from __future__ import annotations

from collections.abc import Callable

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from crossword_app.app_info import APP_NAME, APP_VERSION


class ModeSelectorWindow(QWidget):
    """Initial window allowing user to choose a mode."""

    play_requested = pyqtSignal()
    manage_requested = pyqtSignal()

    def __init__(self, *, on_toggle_theme: Callable[[], None], on_about: Callable[[], None]) -> None:
        """Create the mode selector window."""
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} - Chọn chế độ")
        self.setMinimumSize(460, 380)

        app = QApplication.instance()
        if app is not None:
            self.setWindowIcon(app.windowIcon())

        self._on_toggle_theme = on_toggle_theme
        self._on_about = on_about

        title = QLabel(APP_NAME)
        title.setObjectName("Title")

        version_badge = QLabel(f"v{APP_VERSION}")
        version_badge.setObjectName("Badge")

        btn_theme = QPushButton("Sáng/Tối")
        btn_theme.setFixedWidth(110)
        btn_theme.clicked.connect(self._on_toggle_theme)

        header = QHBoxLayout()
        header.setSpacing(8)
        header.addWidget(title, 0)
        header.addWidget(version_badge, 0, Qt.AlignmentFlag.AlignVCenter)
        header.addStretch(1)
        header.addWidget(btn_theme, 0)

        subtitle = QLabel("Trò chơi ô chữ tương tác & trình chiếu")
        subtitle.setObjectName("Subtitle")

        self._summary_badge = QLabel("0 bộ đề • 0 câu hỏi")
        self._summary_badge.setObjectName("Badge")

        stats_row = QHBoxLayout()
        stats_row.addWidget(subtitle, 1)
        stats_row.addWidget(self._summary_badge, 0)

        card = QFrame()
        card.setObjectName("Card")
        card_layout = QVBoxLayout()
        card_layout.setContentsMargins(18, 18, 18, 18)
        card_layout.setSpacing(12)

        card_title = QLabel("Chọn chế độ")
        card_title.setObjectName("SectionTitle")

        btn_play = QPushButton("Chơi ngay")
        btn_play.setProperty("variant", "primary")
        btn_play.setMinimumHeight(48)
        btn_play.clicked.connect(self.play_requested.emit)

        btn_manage = QPushButton("Quản lý câu hỏi")
        btn_manage.setMinimumHeight(44)
        btn_manage.clicked.connect(self.manage_requested.emit)

        card_layout.addWidget(card_title)
        card_layout.addWidget(btn_play)
        card_layout.addWidget(btn_manage)
        card.setLayout(card_layout)

        btn_about = QPushButton("Giới thiệu & Hướng dẫn")
        btn_about.clicked.connect(self._on_about)

        footer = QHBoxLayout()
        footer.addStretch(1)
        footer.addWidget(btn_about, 0)

        layout = QVBoxLayout()
        layout.setSpacing(14)
        layout.setContentsMargins(22, 20, 22, 20)
        layout.addLayout(header)
        layout.addLayout(stats_row)
        layout.addWidget(card)
        layout.addStretch(1)
        layout.addLayout(footer)
        self.setLayout(layout)

    def set_summary(self, set_count: int, question_count: int) -> None:
        """Update the dataset summary pill."""
        self._summary_badge.setText(f"{int(set_count)} bộ đề • {int(question_count)} câu hỏi")

    def refresh_theme(self) -> None:
        """Refresh the window after a theme change."""
        self.update()
