from __future__ import annotations

from pathlib import Path

from PyQt6.QtCore import QObject, Qt
from PyQt6.QtWidgets import QMessageBox
from PyQt6.QtWidgets import QApplication

from crossword_app.repository.json_repo import ensure_sample_data_from_default
from crossword_app.services.puzzle_service import PuzzleService
from crossword_app.services.app_settings import AppSettings, load_settings, save_settings
from crossword_app.ui.manage_window import ManageWindow
from crossword_app.ui.mode_selector import ModeSelectorWindow
from crossword_app.ui.play_window import PlayWindow
from crossword_app.ui.theme import ThemeManager
from crossword_app.ui.dialogs import AboutDialog


class AppController(QObject):
    """Orchestrates window navigation and shared services."""

    def __init__(self, app: QApplication, data_file: Path, *, default_data_file: Path | None = None) -> None:
        """Create controller with data file path.

        default_data_file is used only when data_file doesn't exist yet (first run).
        """
        super().__init__()
        self._app = app
        self._data_file = data_file
        self._default_data_file = default_data_file
        self._service = PuzzleService(data_file)
        self._settings_path = data_file.parent / "settings.json"
        self._settings: AppSettings = load_settings(self._settings_path)
        self._theme = ThemeManager(is_dark=False, base_font_pt=self._settings.base_font_pt)

        self._mode: ModeSelectorWindow | None = None
        self._manage: ManageWindow | None = None
        self._play: PlayWindow | None = None

    def start(self) -> None:
        """Load data and show the mode selector window."""
        # Reload settings in case file changed externally.
        self._settings = load_settings(self._settings_path)
        self._theme.base_font_pt = self._settings.base_font_pt
        self._theme.apply(self._app)
        ensure_sample_data_from_default(self._data_file, self._default_data_file)
        _, report = self._service.load()
        self._show_report_if_needed(report)

        self._mode = ModeSelectorWindow(on_toggle_theme=self._toggle_theme, on_about=self._open_about)
        self._mode.play_requested.connect(self._open_play)
        self._mode.manage_requested.connect(self._open_manage)
        self._mode.show()

    def _open_about(self) -> None:
        """Open the About dialog (rules + author)."""
        dlg = AboutDialog(self._mode)
        dlg.exec()

    def _open_manage(self) -> None:
        """Open Manage window."""
        if not self._mode:
            return
        win = ManageWindow(
            self._service,
            settings=self._settings,
            on_toggle_theme=self._toggle_theme,
            on_update_settings=self._update_settings,
        )
        self._manage = win
        win.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        win.destroyed.connect(lambda: self._on_child_closed("manage"))
        self._mode.hide()
        win.show()

    def _open_play(self) -> None:
        """Open Play window."""
        if not self._mode:
            return
        win = PlayWindow(
            self._service,
            settings=self._settings,
            on_toggle_theme=self._toggle_theme,
            on_update_settings=self._update_settings,
        )
        self._play = win
        win.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
        win.destroyed.connect(lambda: self._on_child_closed("play"))
        self._mode.hide()
        win.showMaximized()

    def _on_child_closed(self, which: str) -> None:
        """Return to mode selector when a child window closes."""
        if which == "manage":
            self._manage = None
        elif which == "play":
            self._play = None
        if self._mode:
            self._mode.show()

    def _toggle_theme(self) -> None:
        """Toggle application theme and refresh open windows."""
        self._theme.toggle(self._app)
        if self._mode:
            self._mode.refresh_theme()
        if self._manage:
            self._manage.refresh_theme()
        if self._play:
            self._play.refresh_theme()

    def _update_settings(self, settings: AppSettings) -> None:
        """Persist settings and refresh running UI."""
        self._settings = settings
        save_settings(self._settings_path, settings)

        # Apply base font size globally.
        self._theme.base_font_pt = settings.base_font_pt
        self._theme.apply(self._app)

        if self._mode:
            self._mode.refresh_theme()
        if self._manage:
            self._manage.apply_settings(settings)
        if self._play:
            self._play.apply_settings(settings)

    def _show_report_if_needed(self, report) -> None:
        """Show validation results if the JSON structure has anomalies."""
        if getattr(report, "errors", None):
            QMessageBox.critical(
                None,
                "Lỗi dữ liệu",
                "File JSON có lỗi cấu trúc:\n\n- " + "\n- ".join(report.errors),
            )
        elif getattr(report, "warnings", None):
            QMessageBox.warning(
                None,
                "Cảnh báo dữ liệu",
                "File JSON có cảnh báo:\n\n- " + "\n- ".join(report.warnings),
            )
