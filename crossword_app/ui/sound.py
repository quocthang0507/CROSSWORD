from __future__ import annotations

import atexit
import math
import shutil
import sys
import tempfile
import wave
from dataclasses import dataclass
from pathlib import Path


@dataclass
class SoundManager:
    """Simple sound manager using QSoundEffect (with safe fallbacks)."""

    enabled: bool = True

    def __post_init__(self) -> None:
        self._available = False
        self._correct = None
        self._wrong = None
        self._win = None
        self._tmp_dir: Path | None = None

        # Prefer user-provided sounds.
        self._external_dir = _get_external_sound_dir()

        try:
            from PyQt6.QtCore import QUrl
            from PyQt6.QtMultimedia import QSoundEffect
        except Exception:  # noqa: BLE001
            self._available = False
            return

        self._available = True
        correct_path, wrong_path, win_path, created_tmp = _resolve_sound_paths(self._external_dir)
        self._tmp_dir = created_tmp

        self._correct = QSoundEffect()
        self._correct.setSource(QUrl.fromLocalFile(str(correct_path)))
        self._correct.setVolume(0.25)

        self._wrong = QSoundEffect()
        self._wrong.setSource(QUrl.fromLocalFile(str(wrong_path)))
        self._wrong.setVolume(0.25)

        self._win = QSoundEffect()
        self._win.setSource(QUrl.fromLocalFile(str(win_path)))
        self._win.setVolume(0.3)

    def play_correct(self) -> None:
        """Play a short 'correct' sound."""
        if not self.enabled:
            return
        if self._available and self._correct is not None:
            self._correct.play()
            return
        _fallback_beep()

    def play_wrong(self) -> None:
        """Play a short 'wrong' sound."""
        if not self.enabled:
            return
        if self._available and self._wrong is not None:
            self._wrong.play()
            return
        _fallback_beep()

    def play_win(self) -> None:
        """Play a short 'win' sound."""
        if not self.enabled:
            return
        if self._available and self._win is not None:
            self._win.play()
            return
        _fallback_beep()


def _fallback_beep() -> None:
    """Fallback beep if multimedia backend is unavailable."""
    try:
        import winsound

        winsound.MessageBeep(winsound.MB_ICONASTERISK)
    except Exception:  # noqa: BLE001
        return


def _write_beep_wav(path: Path, *, freq_hz: int, duration_ms: int, sample_rate: int = 22050) -> None:
    """Generate a tiny sine-wave WAV file (copyright-free)."""
    samples = int(sample_rate * (duration_ms / 1000.0))
    amplitude = 0.35

    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)  # 16-bit
        wf.setframerate(sample_rate)

        frames = bytearray()
        for n in range(samples):
            t = n / sample_rate
            value = amplitude * math.sin(2 * math.pi * freq_hz * t)
            i16 = int(max(-1.0, min(1.0, value)) * 32767)
            frames += int(i16).to_bytes(2, byteorder="little", signed=True)

        wf.writeframes(bytes(frames))


def _get_external_sound_dir() -> Path:
    """Return assets/sounds directory (project root relative)."""
    # In a packaged build, prefer a user-editable location.
    # Candidate locations (first existing wins):
    # - <exe_dir>/assets/sounds
    # - (macOS .app) <folder_containing_.app>/assets/sounds
    # - <sys._MEIPASS>/assets/sounds
    if getattr(sys, "frozen", False):
        exe_path = Path(sys.executable).resolve()
        candidates: list[Path] = [exe_path.parent / "assets" / "sounds"]

        # macOS: sys.executable is inside .../MyApp.app/Contents/MacOS/
        # Put user-provided sounds next to the .app (one folder above MyApp.app).
        if sys.platform == "darwin":
            try:
                candidates.append(exe_path.parents[3] / "assets" / "sounds")
            except Exception:  # noqa: BLE001
                pass

        if hasattr(sys, "_MEIPASS"):
            try:
                candidates.append(Path(getattr(sys, "_MEIPASS")).resolve() / "assets" / "sounds")  # type: ignore[arg-type]
            except Exception:  # noqa: BLE001
                pass

        for c in candidates:
            if c.exists():
                return c
        return candidates[0]

    # In source/dev mode: project root.
    # sound.py -> ui -> crossword_app -> <project root>
    root = Path(__file__).resolve().parents[2]
    return root / "assets" / "sounds"


def _resolve_sound_paths(external_dir: Path) -> tuple[Path, Path, Path, Path | None]:
    """Resolve sound file paths individually, generating only missing WAVs."""
    specs = [
        ("correct.wav", 880, 120),
        ("wrong.wav", 220, 160),
        ("win.wav", 660, 260),
    ]

    tmp_dir: Path | None = None
    resolved: list[Path] = []
    for filename, freq_hz, duration_ms in specs:
        ext_path = external_dir / filename
        if ext_path.exists():
            resolved.append(ext_path)
            continue

        if tmp_dir is None:
            tmp_dir = Path(tempfile.mkdtemp(prefix="crossword_sfx_"))
            atexit.register(shutil.rmtree, tmp_dir, True)

        gen_path = tmp_dir / filename
        _write_beep_wav(gen_path, freq_hz=freq_hz, duration_ms=duration_ms)
        resolved.append(gen_path)

    return resolved[0], resolved[1], resolved[2], tmp_dir
