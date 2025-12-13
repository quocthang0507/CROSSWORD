from __future__ import annotations

import os
import sys
from pathlib import Path
import platform

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QGuiApplication
from PyQt6.QtWidgets import QApplication

from crossword_app.ui.app_controller import AppController
from crossword_app.ui.theme import apply_light_theme


def _is_frozen() -> bool:
	"""Return True when running from a packaged executable (e.g. PyInstaller)."""
	return bool(getattr(sys, "frozen", False))


def _get_writable_data_file() -> Path:
	r"""Choose a writable puzzles.json path.

	- When frozen:
	  - Windows: %APPDATA%\Crossword\puzzles.json
	  - macOS:   ~/Library/Application Support/Crossword/puzzles.json
	  - Linux:   ~/.local/share/Crossword/puzzles.json
	"""
	if not _is_frozen():
		return Path(__file__).resolve().parent / "data" / "puzzles.json"

	system = platform.system().lower()

	if system.startswith("windows"):
		appdata = os.environ.get("APPDATA")
		base = Path(appdata) if appdata else (Path.home() / ".crossword")
		return base / "Crossword" / "puzzles.json"

	if system == "darwin":
		base = Path.home() / "Library" / "Application Support"
		return base / "Crossword" / "puzzles.json"

	# Linux and other POSIX
	base = Path(os.environ.get("XDG_DATA_HOME", ""))
	if not str(base):
		base = Path.home() / ".local" / "share"
	return base / "Crossword" / "puzzles.json"


def main() -> int:
	"""Application entrypoint."""
	# HiDPI friendliness: keep scaling consistent on different monitors.
	os.environ.setdefault("QT_ENABLE_HIGHDPI_SCALING", "1")
	os.environ.setdefault("QT_AUTO_SCREEN_SCALE_FACTOR", "1")
	os.environ.setdefault("QT_SCALE_FACTOR_ROUNDING_POLICY", "PassThrough")

	try:
		QGuiApplication.setHighDpiScaleFactorRoundingPolicy(
			Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
		)
	except Exception:
		pass
	# Qt6: AA_UseHighDpiPixmaps was a Qt5 attribute and may not exist.
	if hasattr(Qt.ApplicationAttribute, "AA_UseHighDpiPixmaps"):
		QApplication.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)

	app = QApplication(sys.argv)
	apply_light_theme(app)

	data_file = _get_writable_data_file()
	controller = AppController(app, data_file)
	controller.start()

	return app.exec()


if __name__ == "__main__":
	raise SystemExit(main())
