from __future__ import annotations

import os
import sys
from pathlib import Path
import platform

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QGuiApplication, QIcon
from PyQt6.QtWidgets import QApplication

from crossword_app.app_info import APP_NAME
from crossword_app.ui.app_controller import AppController
from crossword_app.ui.theme import apply_light_theme


def _is_frozen() -> bool:
	"""Return True when running from a packaged executable (e.g. PyInstaller)."""
	return bool(getattr(sys, "frozen", False))


def _get_resource_root() -> Path:
	"""Return the root directory for bundled resources.

	For PyInstaller builds, this prefers sys._MEIPASS (works for onefile and onedir).
	For source/dev runs, this is the project root directory.
	"""
	if _is_frozen() and hasattr(sys, "_MEIPASS"):
		return Path(getattr(sys, "_MEIPASS")).resolve()  # type: ignore[arg-type]
	return Path(__file__).resolve().parent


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


def _get_asset_dir() -> Path:
	"""Return the assets directory.

	- Dev/source: <project_root>/assets
	- Frozen:     <bundle_resource_root>/assets
	"""
	return _get_resource_root() / "assets"


def _get_default_data_file() -> Path:
	"""Return the bundled default puzzles.json (if present)."""
	return _get_resource_root() / "data" / "puzzles.json"


def _apply_app_icon(app: QApplication) -> None:
	"""Apply the application icon from assets/icon.ico (fallback to icon.png)."""
	assets = _get_asset_dir()
	icon_ico = assets / "icon.ico"
	icon_png = assets / "icon.png"
	if icon_ico.exists():
		app.setWindowIcon(QIcon(str(icon_ico)))
	elif icon_png.exists():
		app.setWindowIcon(QIcon(str(icon_png)))


def _set_windows_app_user_model_id(app_id: str) -> None:
	"""Set Windows AppUserModelID so taskbar icon isn't taken from python.exe."""
	if platform.system().lower().startswith("windows"):
		try:
			import ctypes

			ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(str(app_id))
		except Exception:
			pass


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
	app.setApplicationName(APP_NAME)
	app.setApplicationDisplayName(APP_NAME)
	_set_windows_app_user_model_id(APP_NAME.replace(" ", "."))
	_apply_app_icon(app)
	apply_light_theme(app)

	data_file = _get_writable_data_file()
	controller = AppController(app, data_file, default_data_file=_get_default_data_file())
	controller.start()

	return app.exec()


if __name__ == "__main__":
	raise SystemExit(main())
