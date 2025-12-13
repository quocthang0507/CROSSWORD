from __future__ import annotations

from PyQt6.QtCore import QRect, Qt
from PyQt6.QtGui import QFont, QFontMetrics
from PyQt6.QtWidgets import QLabel, QWidget


def dpi_scale(widget: QWidget) -> float:
    """Approximate scaling factor from the widget's current screen logical DPI.

    Qt geometry is already DPI-aware, but this factor is useful when translating
    pixel clamps (min/max) so they behave consistently on high-DPI displays.

    Baseline: 96 DPI (Windows traditional default).
    """

    try:
        screen = widget.screen()
        if screen is None:
            return 1.0
        dpi = float(screen.logicalDotsPerInch())
        if dpi <= 0:
            return 1.0
        return max(0.75, min(3.0, dpi / 96.0))
    except Exception:  # noqa: BLE001
        return 1.0


def fit_font_to_label(
    base_font: QFont,
    label: QLabel,
    *,
    text: str,
    bold: bool,
    min_px: int,
    max_px: int,
) -> QFont:
    """Choose the largest pixel font size that fits inside the label.

    Uses QFontMetrics.boundingRect under the label's current geometry.

    Notes:
    - For word-wrapped labels we fit by height (width is constrained by layout).
    - For single-line labels we fit by both width and height.
    """

    rect = label.contentsRect()
    w = max(1, rect.width())
    h = max(1, rect.height())

    flags = Qt.TextFlag.TextWordWrap if label.wordWrap() else Qt.TextFlag.TextSingleLine
    qt_flags = int(label.alignment() | flags)

    # Give extra vertical room for wrapping calculation; final acceptance checks height.
    measure_rect = QRect(0, 0, w, h * 10)

    base = QFont(base_font)
    base.setBold(bold)

    for px in range(int(max_px), int(min_px) - 1, -1):
        f = QFont(base)
        f.setPixelSize(int(px))
        fm = QFontMetrics(f)
        br = fm.boundingRect(measure_rect, qt_flags, text)
        if br.height() <= h:
            if not label.wordWrap() and br.width() > w:
                continue
            return f

    f = QFont(base)
    f.setPixelSize(int(min_px))
    return f


def fit_cell_font(
    base_font: QFont,
    *,
    cell_size: int,
    bold: bool,
    min_px: int,
    max_px: int,
    padding_px: int = 10,
) -> QFont:
    """Choose a font that fits vertically into a square cell."""

    cell_size = max(1, int(cell_size))
    usable_h = max(1, cell_size - int(padding_px))

    base = QFont(base_font)
    base.setBold(bold)

    for px in range(int(max_px), int(min_px) - 1, -1):
        f = QFont(base)
        f.setPixelSize(int(px))
        if QFontMetrics(f).height() <= usable_h:
            return f

    f = QFont(base)
    f.setPixelSize(int(min_px))
    return f
