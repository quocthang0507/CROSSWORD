from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPalette
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget


class SecretWordView(QWidget):
    """Boxed cells view displaying the vertical secret keyword progress."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._layout = QVBoxLayout()
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(5)
        self._layout.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.setLayout(self._layout)
        self._last_masked: str = ""

    def render_masked(self, masked_text: str, *, cell_size: int, zoom: float) -> None:
        """Render the masked vertical answer as wrapped rows of boxed cells."""
        self._last_masked = masked_text or ""

        while self._layout.count():
            item = self._layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()

        text = (masked_text or "").strip().replace(" ", "")
        if not text:
            return

        highlight = self.palette().color(QPalette.ColorRole.Highlight)
        highlighted_text = self.palette().color(QPalette.ColorRole.HighlightedText)
        alt_base = self.palette().color(QPalette.ColorRole.AlternateBase)
        text_color = self.palette().color(QPalette.ColorRole.Text)

        secret_size = max(28, min(80, int(cell_size * 0.85 * zoom)))
        host_w = max(1, self.width())
        spacing = 8
        per_cell = secret_size + spacing
        cols = max(1, min(12, host_w // max(1, per_cell)))

        font = QFont(self.font())
        font.setBold(True)
        font.setPixelSize(max(14, int(secret_size * 0.62)))

        fully_solved = "_" not in text

        def make_cell(ch: str) -> QLabel:
            cell = QLabel(ch if ch else "_")
            cell.setFont(font)
            cell.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cell.setFixedSize(secret_size, secret_size)

            bg = highlight.name() if fully_solved else alt_base.name()
            fg = highlighted_text.name() if fully_solved else text_color.name()
            border = f"3px solid {highlight.name()}"
            cell.setStyleSheet(
                " ".join(
                    [
                        f"border: {border};",
                        "border-radius: 10px;",
                        f"background: {bg};",
                        f"color: {fg};",
                        "font-weight: 900;",
                    ]
                )
            )

            pal = cell.palette()
            pal.setColor(QPalette.ColorRole.Window, highlight if fully_solved else alt_base)
            pal.setColor(QPalette.ColorRole.WindowText, highlighted_text if fully_solved else text_color)
            cell.setAutoFillBackground(True)
            cell.setPalette(pal)
            return cell

        for start in range(0, len(text), cols):
            row_text = text[start : start + cols]
            row_host = QWidget()
            row_host.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
            row_host.setFixedHeight(secret_size)
            row_layout = QHBoxLayout()
            row_layout.setContentsMargins(0, 0, 0, 0)
            row_layout.setSpacing(spacing)
            row_layout.addStretch(1)
            for ch in row_text:
                row_layout.addWidget(make_cell(ch))
            row_layout.addStretch(1)
            row_host.setLayout(row_layout)
            self._layout.addWidget(row_host)

    def refresh(self, *, cell_size: int, zoom: float) -> None:
        """Re-render the last masked text if present."""
        if self._last_masked:
            self.render_masked(self._last_masked, cell_size=cell_size, zoom=zoom)
