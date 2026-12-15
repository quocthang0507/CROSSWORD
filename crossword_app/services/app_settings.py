from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AppSettings:
    """User-tunable application settings.

    Kept intentionally small and UI-focused.
    """

    base_font_pt: int = 11
    grid_cell_gap_px: int = 4

    presenter_keep_on_secondary: bool = True
    presenter_high_contrast: bool = False
    is_dark: bool = False
    sound_enabled: bool = True


def load_settings(path: Path) -> AppSettings:
    """Load settings from JSON; return defaults if missing/invalid."""
    try:
        if not path.exists():
            return AppSettings()
        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            return AppSettings()

        def as_int(key: str, default: int) -> int:
            try:
                return int(raw.get(key, default))
            except Exception:  # noqa: BLE001
                return int(default)

        def as_bool(key: str, default: bool) -> bool:
            try:
                val = raw.get(key, default)
                if isinstance(val, bool):
                    return val
                if isinstance(val, str):
                    return val.strip().lower() in {"1", "true", "yes", "on"}
                return bool(val)
            except Exception:  # noqa: BLE001
                return bool(default)

        base_font_pt = as_int("base_font_pt", 11)
        base_font_pt = max(8, min(24, base_font_pt))

        grid_cell_gap_px = as_int("grid_cell_gap_px", 4)
        grid_cell_gap_px = max(0, min(20, grid_cell_gap_px))

        return AppSettings(
            base_font_pt=base_font_pt,
            grid_cell_gap_px=grid_cell_gap_px,
            presenter_keep_on_secondary=as_bool("presenter_keep_on_secondary", True),
            presenter_high_contrast=as_bool("presenter_high_contrast", False),
            is_dark=as_bool("is_dark", False),
            sound_enabled=as_bool("sound_enabled", True),
        )
    except Exception:  # noqa: BLE001
        return AppSettings()


def save_settings(path: Path, settings: AppSettings) -> None:
    """Persist settings to JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "base_font_pt": int(settings.base_font_pt),
        "grid_cell_gap_px": int(settings.grid_cell_gap_px),
        "presenter_keep_on_secondary": bool(settings.presenter_keep_on_secondary),
        "presenter_high_contrast": bool(settings.presenter_high_contrast),
        "is_dark": bool(settings.is_dark),
        "sound_enabled": bool(settings.sound_enabled),
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
