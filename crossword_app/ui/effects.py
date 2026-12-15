from __future__ import annotations

from collections.abc import Iterable

from PyQt6.QtCore import QEasingCurve, QPoint, QPropertyAnimation, QTimer
from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtWidgets import QWidget


def shake_widget(widget: QWidget, *, amplitude_px: int = 8, duration_ms: int = 220) -> None:
    """Shake a widget horizontally (used for wrong answers)."""
    prev_anim = getattr(widget, "_shake_anim", None)
    if prev_anim is not None:
        try:
            prev_anim.stop()
        except RuntimeError:
            pass

    orig_pos = getattr(widget, "_shake_orig_pos", None)
    if orig_pos is None:
        orig_pos = widget.pos()
        widget._shake_orig_pos = orig_pos  # type: ignore[attr-defined]
    else:
        widget.move(orig_pos)

    anim = QPropertyAnimation(widget, b"pos", widget)
    anim.setDuration(duration_ms)
    anim.setEasingCurve(QEasingCurve.Type.OutQuad)

    # Keyframes: left-right-left-right-back
    anim.setKeyValueAt(0.00, orig_pos)
    anim.setKeyValueAt(0.15, orig_pos + QPoint(-amplitude_px, 0))
    anim.setKeyValueAt(0.30, orig_pos + QPoint(amplitude_px, 0))
    anim.setKeyValueAt(0.45, orig_pos + QPoint(-amplitude_px, 0))
    anim.setKeyValueAt(0.60, orig_pos + QPoint(amplitude_px, 0))
    anim.setKeyValueAt(0.75, orig_pos + QPoint(-amplitude_px // 2, 0))
    anim.setKeyValueAt(1.00, orig_pos)

    def _cleanup() -> None:
        try:
            widget.move(orig_pos)
            if getattr(widget, "_shake_orig_pos", None) is orig_pos:
                delattr(widget, "_shake_orig_pos")
        except (RuntimeError, AttributeError):
            pass

    anim.finished.connect(_cleanup)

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

    try:
        from PyQt6 import sip
    except Exception:  # noqa: BLE001
        sip = None

    def _is_alive(w: QWidget) -> bool:
        if sip is not None:
            try:
                if sip.isdeleted(w):
                    return False
            except Exception:  # noqa: BLE001
                pass
        return True

    base_palettes: list[QPalette] = []
    for w in widgets_list:
        try:
            base_palettes.append(w.palette())
        except RuntimeError:
            return

    def set_on() -> None:
        for w, pal in zip(widgets_list, base_palettes):
            if not _is_alive(w):
                continue
            try:
                p = QPalette(pal)
                p.setColor(QPalette.ColorRole.Window, color)
                w.setAutoFillBackground(True)
                w.setPalette(p)
                w.update()
            except RuntimeError:
                continue

    def set_off() -> None:
        for w, pal in zip(widgets_list, base_palettes):
            if not _is_alive(w):
                continue
            try:
                w.setAutoFillBackground(True)
                w.setPalette(pal)
                w.update()
            except RuntimeError:
                continue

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
