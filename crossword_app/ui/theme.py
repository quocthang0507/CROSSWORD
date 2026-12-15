from __future__ import annotations

from dataclasses import dataclass

from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtWidgets import QApplication


_BASE_QSS_REST = """

QLabel#Title {
    font-size: 20pt;
    font-weight: 800;
    padding: 4px 0px;
}

QLabel#Subtitle {
    color: palette(dark);
    font-weight: 500;
}

QLabel#SectionTitle {
    font-weight: 700;
    color: palette(dark);
}

QLabel#Badge {
    background: palette(alternate-base);
    border: 1px solid palette(mid);
    border-radius: 10px;
    padding: 4px 10px;
    font-weight: 700;
}

QFrame#Card {
    background: palette(base);
    border: 1px solid palette(mid);
    border-radius: 14px;
}

QFrame#CluePanel {
    background: palette(alternate-base);
    border: 1px solid palette(mid);
    border-radius: 12px;
}

QLabel#ClueText {
    font-size: 18pt;
    font-weight: 800;
    padding: 10px;
}

QLabel#StatusText {
    font-size: 14pt;
    font-weight: 700;
    padding: 0px 10px 10px 10px;
}

QLabel#AnswerReveal {
    font-size: 16pt;
    font-weight: 800;
    padding: 8px 0px;
}

QFrame#PlayHeader {
    background: palette(alternate-base);
    border: 1px solid palette(mid);
    border-radius: 14px;
}

QLabel#PlaySetName {
    font-size: 14pt;
    font-weight: 900;
}

QLabel#PlayProgressText {
    font-size: 11pt;
    font-weight: 700;
    color: palette(dark);
}

QProgressBar#PlayProgressBar {
    border: 1px solid palette(mid);
    border-radius: 8px;
    background: palette(base);
}

QProgressBar#PlayProgressBar::chunk {
    background: palette(highlight);
    border-radius: 8px;
}

QPushButton {
    padding: 8px 12px;
    border: 1px solid palette(mid);
    border-radius: 8px;
    background: palette(base);
    font-weight: 600;
}
QPushButton:hover { border-color: palette(dark); }
QPushButton:focus { border: 2px solid palette(highlight); }
QPushButton:pressed { background: palette(alternate-base); }
QPushButton:disabled {
    color: palette(mid);
    background: palette(alternate-base);
}
QPushButton:checked {
    background: palette(alternate-base);
    border: 2px solid palette(highlight);
    color: palette(window-text);
    font-weight: 700;
}
QPushButton[variant="primary"] {
    background: palette(highlight);
    color: palette(highlighted-text);
    border: 1px solid palette(highlight);
    font-weight: 700;
}
QPushButton[variant="primary"]:hover {
    border-color: palette(window-text);
}
QPushButton[variant="primary"]:disabled {
    background: palette(mid);
    border-color: palette(mid);
    color: palette(base);
}
QPushButton[variant="danger"] {
    border: 1px solid #ef4444;
    color: #ef4444;
}
QPushButton[variant="danger"]:hover {
    background: rgba(239, 68, 68, 0.12);
}

QLineEdit, QTextEdit, QSpinBox, QComboBox {
    padding: 6px 8px;
    border: 1px solid palette(mid);
    border-radius: 8px;
    background: palette(base);
    color: palette(window-text);
}
QLineEdit:focus, QTextEdit:focus, QSpinBox:focus, QComboBox:focus {
    border: 2px solid palette(highlight);
}

QComboBox:hover {
    border-color: palette(dark);
}

QComboBox:on {
    background: palette(base);
    color: palette(window-text);
}

QLineEdit, QTextEdit {
    selection-background-color: palette(highlight);
    selection-color: palette(highlighted-text);
}

/* Make all item views (combo popups, lists, tables) readable on hover/selection */
QAbstractItemView {
    selection-background-color: palette(highlight);
    selection-color: palette(highlighted-text);
}
QAbstractItemView::item:hover {
    background: palette(mid);
    color: palette(window-text);
}
QAbstractItemView::item:selected {
    background: palette(highlight);
    color: palette(highlighted-text);
}

/* Specifically ensure QComboBox popup items stay readable */
QComboBox QAbstractItemView {
    background: palette(base);
    color: palette(window-text);
    outline: 0;
}
QComboBox QAbstractItemView::item:hover {
    background: palette(mid);
    color: palette(window-text);
}
QComboBox QAbstractItemView::item:selected {
    background: palette(highlight);
    color: palette(highlighted-text);
}

QListWidget, QTableWidget {
    border: 1px solid palette(mid);
    border-radius: 10px;
    background: palette(base);
    alternate-background-color: palette(alternate-base);
}

QHeaderView::section {
    background: palette(alternate-base);
    border: 0px;
    border-bottom: 1px solid palette(mid);
    padding: 8px;
    font-weight: 600;
}

QScrollBar:vertical {
    background: transparent;
    width: 10px;
    margin: 2px;
}
QScrollBar::handle:vertical {
    background: palette(mid);
    border-radius: 5px;
    min-height: 24px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
QScrollBar:horizontal {
    background: transparent;
    height: 10px;
    margin: 2px;
}
QScrollBar::handle:horizontal {
    background: palette(mid);
    border-radius: 5px;
    min-width: 24px;
}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}
"""


def _build_base_qss(*, base_font_pt: int) -> str:
    base_font_pt = int(base_font_pt)
    base_font_pt = max(8, min(24, base_font_pt))
    return "\n".join([f"QWidget {{ font-size: {base_font_pt}pt; }}", _BASE_QSS_REST.lstrip("\n")])


def apply_light_theme(app: QApplication) -> None:
    """Apply a pleasant light theme using Fusion style + palette + a small stylesheet."""
    app.setStyle("Fusion")

    palette = QPalette()

    # Neutral light palette
    window = QColor(248, 250, 252)
    base = QColor(255, 255, 255)
    alt_base = QColor(241, 245, 249)
    text = QColor(15, 23, 42)
    disabled_text = QColor(148, 163, 184)
    placeholder = QColor(148, 163, 184)

    # Accent
    highlight = QColor(59, 130, 246)
    highlighted_text = QColor(255, 255, 255)

    mid = QColor(203, 213, 225)
    dark = QColor(100, 116, 139)

    palette.setColor(QPalette.ColorRole.Window, window)
    palette.setColor(QPalette.ColorRole.Base, base)
    palette.setColor(QPalette.ColorRole.AlternateBase, alt_base)
    palette.setColor(QPalette.ColorRole.Text, text)
    palette.setColor(QPalette.ColorRole.WindowText, text)
    palette.setColor(QPalette.ColorRole.Button, base)
    palette.setColor(QPalette.ColorRole.ButtonText, text)
    palette.setColor(QPalette.ColorRole.Highlight, highlight)
    palette.setColor(QPalette.ColorRole.HighlightedText, highlighted_text)
    palette.setColor(QPalette.ColorRole.Mid, mid)
    palette.setColor(QPalette.ColorRole.Dark, dark)
    if hasattr(QPalette.ColorRole, "PlaceholderText"):
        palette.setColor(QPalette.ColorRole.PlaceholderText, placeholder)

    # Disabled state colors
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text, disabled_text)
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.WindowText, disabled_text)
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText, disabled_text)

    app.setPalette(palette)

    base_font_pt = int(getattr(app, "_crossword_base_font_pt", 11))
    app.setStyleSheet(_build_base_qss(base_font_pt=base_font_pt))


def apply_dark_theme(app: QApplication) -> None:
    """Apply a dark theme using Fusion style + palette + the same control QSS."""
    app.setStyle("Fusion")

    palette = QPalette()

    window = QColor(15, 23, 42)          # slate-900
    base = QColor(30, 41, 59)            # slate-800
    alt_base = QColor(51, 65, 85)        # slate-700
    text = QColor(226, 232, 240)         # slate-200
    disabled_text = QColor(148, 163, 184)
    placeholder = QColor(148, 163, 184)

    highlight = QColor(96, 165, 250)     # blue-400
    # Keep highlighted text high-contrast on the accent background.
    highlighted_text = QColor(255, 255, 255)

    mid = QColor(71, 85, 105)
    dark = QColor(148, 163, 184)

    palette.setColor(QPalette.ColorRole.Window, window)
    palette.setColor(QPalette.ColorRole.Base, base)
    palette.setColor(QPalette.ColorRole.AlternateBase, alt_base)
    palette.setColor(QPalette.ColorRole.Text, text)
    palette.setColor(QPalette.ColorRole.WindowText, text)
    palette.setColor(QPalette.ColorRole.Button, base)
    palette.setColor(QPalette.ColorRole.ButtonText, text)
    palette.setColor(QPalette.ColorRole.Highlight, highlight)
    palette.setColor(QPalette.ColorRole.HighlightedText, highlighted_text)
    palette.setColor(QPalette.ColorRole.Mid, mid)
    palette.setColor(QPalette.ColorRole.Dark, dark)
    if hasattr(QPalette.ColorRole, "PlaceholderText"):
        palette.setColor(QPalette.ColorRole.PlaceholderText, placeholder)

    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text, disabled_text)
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.WindowText, disabled_text)
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText, disabled_text)

    app.setPalette(palette)

    base_font_pt = int(getattr(app, "_crossword_base_font_pt", 11))
    app.setStyleSheet(_build_base_qss(base_font_pt=base_font_pt))


@dataclass
class ThemeManager:
    """Runtime theme toggle (light/dark)."""

    is_dark: bool = False
    base_font_pt: int = 11

    def apply(self, app: QApplication) -> None:
        """Apply current theme to the QApplication."""
        # Stash on app so apply_light_theme/apply_dark_theme can stay stateless.
        setattr(app, "_crossword_base_font_pt", int(self.base_font_pt))
        if self.is_dark:
            apply_dark_theme(app)
        else:
            apply_light_theme(app)

    def toggle(self, app: QApplication) -> None:
        """Toggle theme and apply to the QApplication."""
        self.is_dark = not self.is_dark
        self.apply(app)
