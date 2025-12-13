from __future__ import annotations

from collections.abc import Iterable

from PyQt6.QtCore import QEasingCurve, QPoint, QPropertyAnimation, QTimer
from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtWidgets import QWidget


def shake_widget(widget: QWidget, *, amplitude_px: int = 8, duration_ms: int = 220) -> None:
    """Shake a widget horizontally (used for wrong answers)."""
    start = widget.pos()
    anim = QPropertyAnimation(widget, b"pos", widget)
    anim.setDuration(duration_ms)
    anim.setEasingCurve(QEasingCurve.Type.OutQuad)

    # Keyframes: left-right-left-right-back
    anim.setKeyValueAt(0.00, start)
    anim.setKeyValueAt(0.15, start + QPoint(-amplitude_px, 0))
    anim.setKeyValueAt(0.30, start + QPoint(amplitude_px, 0))
    anim.setKeyValueAt(0.45, start + QPoint(-amplitude_px, 0))
    anim.setKeyValueAt(0.60, start + QPoint(amplitude_px, 0))
    anim.setKeyValueAt(0.75, start + QPoint(-amplitude_px // 2, 0))
    anim.setKeyValueAt(1.00, start)

    # Keep a reference so it doesn't get GC'ed.
    widget._shake_anim = anim  # type: ignore[attr-defined]
    anim.start()


def flash_background(
    widgets: Iterable[QWidget],
    *,
    color: QColor,
    times: int = 2,
    on_ms: int = 120,
    off_ms: int = 120,
) -> None:
    """Flash widget background using palette Window role (theme-safe)."""
    widgets_list = [w for w in widgets if w is not None]
    if not widgets_list:
        return

    base_palettes = [w.palette() for w in widgets_list]

    def set_on() -> None:
        # NOTE: zip(strict=...) is Python 3.10+. Keep compatibility with 3.9.
        for w, pal in zip(widgets_list, base_palettes):
            p = QPalette(pal)
            p.setColor(QPalette.ColorRole.Window, color)
            w.setAutoFillBackground(True)
            w.setPalette(p)
            w.update()

    def set_off() -> None:
        for w, pal in zip(widgets_list, base_palettes):
            w.setAutoFillBackground(True)
            w.setPalette(pal)
            w.update()

    total_steps = times * 2

    def step(i: int) -> None:
        if i >= total_steps:
            set_off()
            return
        if i % 2 == 0:
            set_on()
            QTimer.singleShot(on_ms, lambda: step(i + 1))
        else:
            set_off()
            QTimer.singleShot(off_ms, lambda: step(i + 1))

    step(0)
