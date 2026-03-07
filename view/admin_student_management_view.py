"""
Admin Student Management View
UI for adding students and viewing the student table.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QFormLayout, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QHBoxLayout, QLabel, QDateEdit, QComboBox
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtWidgets import QPushButton, QWidget, QHBoxLayout, QMessageBox


class AdminStudentManagementView(QWidget):
    def __init__(self):
        super().__init__()
        self.controller = None
        self.init_ui()

    def set_controller(self, controller):
        self.controller = controller

    def init_ui(self):
        self.setWindowTitle("Student Management")
        layout = QVBoxLayout()

        # (Add Account button removed) table shown directly

        # Table to display accounts: hide User ID column and row numbers
        self.table = QTableWidget(0, 4)
        headers = [
            "Email", "Role", "Status", "Actions"
        ]
        self.table.setHorizontalHeaderLabels(headers)
        # Make Email column take remaining horizontal space, keep Role/Status compact
        try:
            header = self.table.horizontalHeader()
            from PyQt6.QtWidgets import QHeaderView
            # disable inline editing (prevent double-click to edit rows)
            try:
                self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
            except Exception:
                pass
            header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
            header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
            header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
            header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
            # give Actions a fixed width so buttons fit
            self.table.setColumnWidth(3, 220)
        except Exception:
            try:
                self.table.horizontalHeader().setStretchLastSection(True)
            except Exception:
                pass
        # hide the vertical header (row numbers)
        try:
            self.table.verticalHeader().setVisible(False)
        except Exception:
            pass
        # Disable row selection highlight since edits are performed via the Edit button
        try:
            self.table.setSelectionMode(self.table.SelectionMode.NoSelection)
            self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        except Exception:
            pass
        layout.addWidget(QLabel("Students"))
        layout.addWidget(self.table)

        self.setLayout(layout)

        # Start maximized if shown as a standalone window
        try:
            self.showMaximized()
        except Exception:
            pass

    def handle_add_student(self):
        if not self.controller:
            return
        # deprecated - add flow handled via popup; UI actions wired elsewhere
        return

    def load_students(self, students):
        """Load a list of student dicts into the table (replaces contents)."""
        self.table.setRowCount(0)
        for student in students:
            row = self.table.rowCount()
            self.table.insertRow(row)

            user_id = student.get("user_id")
            username = student.get("username") or ""
            role = student.get("role") or ""
            status = student.get("status") or ""
            # Do not display user_id in the table; show email, role, status
            self.table.setItem(row, 0, QTableWidgetItem(str(username)))
            self.table.setItem(row, 1, QTableWidgetItem(str(role)))
            self.table.setItem(row, 2, QTableWidgetItem(str(status)))

            # Actions: Edit and Archive buttons
            actions_widget = QWidget()
            actions_layout = QHBoxLayout()
            actions_layout.setContentsMargins(0, 0, 0, 0)

            edit_btn = QPushButton("Edit")
            del_btn = QPushButton("Archive")
            try:
                del_btn.setObjectName("archiveButton")
            except Exception:
                pass
            # bind callbacks with default args to capture the full student dict
            edit_btn.clicked.connect(lambda _checked, u=student: self.controller.open_edit_popup(u, parent_view=self) if self.controller else None)
            del_btn.clicked.connect(lambda _checked, u=user_id: self._handle_delete(u))

            actions_layout.addWidget(edit_btn)
            actions_layout.addWidget(del_btn)
            actions_widget.setLayout(actions_layout)

            self.table.setCellWidget(row, 3, actions_widget)

    def _handle_delete(self, user_id):
        if not self.controller:
            return
        reply = QMessageBox.question(
            self,
            "Confirm Archive",
            "Confirm archive this user? This will mark the account inactive.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            ok = False
            try:
                ok = self.controller.delete_student(user_id)
            except Exception:
                ok = False
            if ok:
                accounts = self.controller.get_all_students_for_view()
                self.load_students(accounts)
            else:
                QMessageBox.warning(self, "Archive Failed", "Failed to archive user.")
