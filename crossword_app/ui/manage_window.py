from __future__ import annotations

from collections.abc import Callable

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)
from PyQt6.QtWidgets import QHeaderView

from crossword_app.app_info import APP_NAME
from crossword_app.models.entities import PuzzleSet, Question
from crossword_app.services.puzzle_service import PuzzleService
from crossword_app.ui.dialogs import QuestionDialog, SetDialog


class ManageWindow(QWidget):
    """Window for managing puzzle sets and questions."""

    def __init__(self, service: PuzzleService, *, on_toggle_theme: Callable[[], None]) -> None:
        """Create the management window."""
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} - Quản lý câu hỏi")

        app = QApplication.instance()
        if app is not None:
            self.setWindowIcon(app.windowIcon())

        self._service = service
        self._on_toggle_theme = on_toggle_theme

        self._set_list = QListWidget()
        self._set_list.setAlternatingRowColors(True)
        self._set_list.currentItemChanged.connect(self._on_set_selected)

        self._questions = QTableWidget(0, 6)
        self._questions.setHorizontalHeaderLabels(
            ["#", "Câu hỏi", "Đáp án (không dấu)", "Hiển thị", "Hàng dọc", "Chữ thứ"]
        )
        self._questions.setAlternatingRowColors(True)
        self._questions.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._questions.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._questions.horizontalHeader().setStretchLastSection(True)
        self._questions.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)

        # Set buttons
        btn_add_set = QPushButton("Thêm bộ đề")
        btn_edit_set = QPushButton("Sửa bộ đề")
        btn_del_set = QPushButton("Xóa bộ đề")

        btn_add_set.clicked.connect(self._add_set)
        btn_edit_set.clicked.connect(self._edit_set)
        btn_del_set.clicked.connect(self._delete_set)

        set_btns = QHBoxLayout()
        set_btns.setSpacing(8)
        set_btns.addWidget(btn_add_set)
        set_btns.addWidget(btn_edit_set)
        set_btns.addWidget(btn_del_set)

        # Question buttons
        btn_add_q = QPushButton("Thêm câu")
        btn_edit_q = QPushButton("Sửa câu")
        btn_del_q = QPushButton("Xóa câu")
        btn_up = QPushButton("Lên")
        btn_down = QPushButton("Xuống")
        btn_save = QPushButton("Lưu JSON")

        btn_add_q.clicked.connect(self._add_question)
        btn_edit_q.clicked.connect(self._edit_question)
        btn_del_q.clicked.connect(self._delete_question)
        btn_up.clicked.connect(lambda: self._move_question(-1))
        btn_down.clicked.connect(lambda: self._move_question(+1))
        btn_save.clicked.connect(self._save)

        q_btns = QHBoxLayout()
        q_btns.setSpacing(8)
        for b in [btn_add_q, btn_edit_q, btn_del_q, btn_up, btn_down, btn_save]:
            q_btns.addWidget(b)

        title_left = QLabel("Quản lý")
        title_left.setObjectName("Title")
        btn_theme = QPushButton("Sáng/Tối")
        btn_theme.setFixedWidth(110)
        btn_theme.clicked.connect(self._on_toggle_theme)

        topbar = QHBoxLayout()
        topbar.addWidget(title_left, 1)
        topbar.addWidget(btn_theme, 0)

        left = QVBoxLayout()
        left.setSpacing(8)
        left.addLayout(topbar)
        left.addWidget(QLabel("Bộ đề"))
        left.addWidget(self._set_list)
        left.addLayout(set_btns)

        right = QVBoxLayout()
        right.setSpacing(8)
        right.addWidget(QLabel("Câu hỏi"))
        right.addWidget(self._questions)
        right.addLayout(q_btns)

        root = QHBoxLayout()
        root.setSpacing(12)
        root.setContentsMargins(12, 12, 12, 12)
        root.addLayout(left, 2)
        root.addLayout(right, 5)
        self.setLayout(root)

        self.reload()

    def refresh_theme(self) -> None:
        """Refresh the window after a theme change."""
        self._questions.viewport().update()
        self._set_list.viewport().update()
        self.update()

    def reload(self) -> None:
        """Reload UI from current document."""
        self._set_list.clear()
        for s in self._service.list_sets():
            item = QListWidgetItem(s.name)
            item.setData(Qt.ItemDataRole.UserRole, s.id)
            self._set_list.addItem(item)

        if self._set_list.count() > 0:
            self._set_list.setCurrentRow(0)
        else:
            self._render_questions(None)

    def _current_set_id(self) -> str | None:
        """Return selected set id or None."""
        item = self._set_list.currentItem()
        if not item:
            return None
        return str(item.data(Qt.ItemDataRole.UserRole))

    def _current_question_id(self) -> str | None:
        """Return selected question id or None."""
        row = self._questions.currentRow()
        if row < 0:
            return None
        cell = self._questions.item(row, 0)
        if not cell:
            return None
        return str(cell.data(Qt.ItemDataRole.UserRole))

    def _on_set_selected(self) -> None:
        """Handle set selection change."""
        set_id = self._current_set_id()
        if not set_id:
            self._render_questions(None)
            return
        puzzle_set = self._service.get_set(set_id)
        self._render_questions(puzzle_set)

    def _render_questions(self, puzzle_set: PuzzleSet | None) -> None:
        """Render questions table for the given set."""
        self._questions.setRowCount(0)
        if not puzzle_set:
            return

        for idx, q in enumerate(puzzle_set.questions, start=1):
            row = self._questions.rowCount()
            self._questions.insertRow(row)

            c0 = QTableWidgetItem(str(idx))
            c0.setData(Qt.ItemDataRole.UserRole, q.id)
            self._questions.setItem(row, 0, c0)
            self._questions.setItem(row, 1, QTableWidgetItem(q.clue))
            self._questions.setItem(row, 2, QTableWidgetItem(q.answer_plain))
            self._questions.setItem(row, 3, QTableWidgetItem(q.answer_display))
            self._questions.setItem(row, 4, QTableWidgetItem(str(q.vertical_row_1based)))
            self._questions.setItem(row, 5, QTableWidgetItem(str(q.vertical_letter_index_1based)))

        self._questions.resizeColumnsToContents()

    def _add_set(self) -> None:
        """Add a new set."""
        dlg = SetDialog(self, title="Thêm bộ đề")
        if dlg.exec() != dlg.DialogCode.Accepted:
            return
        result = dlg.result_value()
        if not result.name:
            QMessageBox.warning(self, "Thiếu dữ liệu", "Tên bộ đề không được trống.")
            return
        self._service.add_set(result.name, result.description)
        self.reload()

    def _edit_set(self) -> None:
        """Edit selected set."""
        set_id = self._current_set_id()
        if not set_id:
            return
        s = self._service.get_set(set_id)
        dlg = SetDialog(self, title="Sửa bộ đề", name=s.name, description=s.description)
        if dlg.exec() != dlg.DialogCode.Accepted:
            return
        result = dlg.result_value()
        if not result.name:
            QMessageBox.warning(self, "Thiếu dữ liệu", "Tên bộ đề không được trống.")
            return
        self._service.update_set(set_id, result.name, result.description)
        self.reload()

    def _delete_set(self) -> None:
        """Delete selected set."""
        set_id = self._current_set_id()
        if not set_id:
            return
        confirm = QMessageBox.question(self, "Xác nhận", "Xóa bộ đề này?")
        if confirm != QMessageBox.StandardButton.Yes:
            return
        self._service.delete_set(set_id)
        self.reload()

    def _add_question(self) -> None:
        """Add a question to selected set."""
        set_id = self._current_set_id()
        if not set_id:
            QMessageBox.information(self, "Chọn bộ đề", "Hãy chọn một bộ đề trước.")
            return
        dlg = QuestionDialog(self, title="Thêm câu")
        if dlg.exec() != dlg.DialogCode.Accepted:
            return
        r = dlg.result_value()
        self._service.add_question(
            set_id,
            r.clue,
            r.answer_plain,
            r.answer_display,
            r.vertical_row_1based,
            r.vertical_letter_index_1based,
        )
        self._on_set_selected()

    def _edit_question(self) -> None:
        """Edit selected question."""
        set_id = self._current_set_id()
        qid = self._current_question_id()
        if not set_id or not qid:
            return
        s = self._service.get_set(set_id)
        q = next((x for x in s.questions if x.id == qid), None)
        if not q:
            return
        dlg = QuestionDialog(
            self,
            title="Sửa câu",
            clue=q.clue,
            answer_plain=q.answer_plain,
            answer_display=q.answer_display,
            vertical_row_1based=q.vertical_row_1based,
            vertical_letter_index_1based=q.vertical_letter_index_1based,
        )
        if dlg.exec() != dlg.DialogCode.Accepted:
            return
        r = dlg.result_value()
        self._service.update_question(
            set_id,
            qid,
            r.clue,
            r.answer_plain,
            r.answer_display,
            r.vertical_row_1based,
            r.vertical_letter_index_1based,
        )
        self._on_set_selected()

    def _delete_question(self) -> None:
        """Delete selected question."""
        set_id = self._current_set_id()
        qid = self._current_question_id()
        if not set_id or not qid:
            return
        confirm = QMessageBox.question(self, "Xác nhận", "Xóa câu hỏi này?")
        if confirm != QMessageBox.StandardButton.Yes:
            return
        self._service.delete_question(set_id, qid)
        self._on_set_selected()

    def _move_question(self, direction: int) -> None:
        """Move selected question up/down."""
        set_id = self._current_set_id()
        qid = self._current_question_id()
        if not set_id or not qid:
            return
        self._service.move_question(set_id, qid, direction)
        self._on_set_selected()

    def _save(self) -> None:
        """Save current document to JSON."""
        try:
            self._service.save()
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Lỗi", f"Không thể lưu JSON: {exc}")
            return
        QMessageBox.information(self, "OK", "Đã lưu JSON.")
