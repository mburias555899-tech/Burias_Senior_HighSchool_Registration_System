"""Student Status List View
Simple view to show students filtered by status (ACTIVE / INACTIVE)
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QPushButton, QHBoxLayout,
    QMessageBox, QAbstractItemView
)
from PyQt6.QtCore import Qt


class StudentStatusListView(QWidget):
    def __init__(self, status: str = 'ACTIVE', parent=None):
        # Allow embedding in a parent (dialog) when provided; otherwise
        # behave as a top-level window for standalone usage.
        super().__init__(parent)
        self.controller = None
        self.status = (status or '').upper()
        self._students = []
        self.init_ui()

    def set_controller(self, controller):
        self.controller = controller

    def init_ui(self):
        # IMPORTANT: make it show as a separate window
        try:
            self.setWindowTitle(f"{self.status.title()} Students")
        except Exception:
            pass
        # Only force top-level window behavior when no parent was provided
        try:
            if self.parent() is None:
                try:
                    self.setWindowFlag(Qt.WindowType.Window, True)
                except Exception:
                    pass
        except Exception:
            pass

        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        title = QLabel(f"{self.status.title()} Students")
        title.setAlignment(Qt.AlignmentFlag.AlignLeft)
        title.setStyleSheet("font-size:20px; font-weight:700;")
        layout.addWidget(title)

        # back row
        row = QHBoxLayout()
        row.addStretch()
        self.back_btn = QPushButton("Back")
        self.back_btn.setFixedWidth(100)
        self.back_btn.clicked.connect(self._on_back)
        row.addWidget(self.back_btn)
        layout.addLayout(row)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Student Code", "Name", "Email", "Status"])
        self.table.horizontalHeader().setStretchLastSection(True)

        # FIX: proper selection behavior enum in PyQt6
        try:
            self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        except Exception:
            pass

        try:
            self.table.cellDoubleClicked.connect(self._on_row_activated)
        except Exception:
            try:
                self.table.itemDoubleClicked.connect(self._on_row_activated)
            except Exception:
                pass

        layout.addWidget(self.table)
        self.setLayout(layout)

    def load_students(self, students_list):
        """students_list: list of dicts. Each dict can contain keys: student_code, first_name, last_name, email, status"""
        try:
            self._students = students_list or []
            self.table.setRowCount(0)
            for s in self._students:
                r = self.table.rowCount()
                self.table.insertRow(r)
                sid = s.get('student_code') or s.get('student_id') or ''
                name = ((s.get('first_name') or '') + ' ' + (s.get('last_name') or '')).strip()
                email = s.get('email') or s.get('username') or s.get('user_email') or ''
                status = (s.get('status') or self.status or '').upper()

                self.table.setItem(r, 0, QTableWidgetItem(str(sid)))
                self.table.setItem(r, 1, QTableWidgetItem(name))
                self.table.setItem(r, 2, QTableWidgetItem(email))
                self.table.setItem(r, 3, QTableWidgetItem(status))
        except Exception:
            pass

    def _on_back(self):
        # If embedded inside a QDialog, close the dialog; otherwise close self.
        try:
            from PyQt6.QtWidgets import QDialog
            p = self.parent()
            if p is not None and isinstance(p, QDialog):
                try:
                    p.accept()
                    return
                except Exception:
                    try:
                        p.close()
                        return
                    except Exception:
                        pass
            # fallback: close this widget
            try:
                self.close()
            except Exception:
                pass
        except Exception:
            try:
                self.close()
            except Exception:
                pass

    def _on_row_activated(self, row, col=None):
        try:
            # support both cellDoubleClicked (row, col) and itemDoubleClicked (item)
            if isinstance(row, int):
                r = row
            else:
                try:
                    r = row.row()
                except Exception:
                    return

            try:
                student = self._students[r]
            except Exception:
                student = None

            if not student:
                return

            # Delegate to controller if available
            try:
                if self.controller and hasattr(self.controller, 'show_student_detail'):
                    self.controller.show_student_detail(student)
                    return
            except Exception:
                pass

            # Fallback: show a simple details dialog
            try:
                lines = []
                name = ((student.get('first_name') or '') + ' ' + (student.get('last_name') or '')).strip()
                lines.append(f"Name: {name}")
                lines.append(f"Email: {student.get('email') or student.get('username') or ''}")
                lines.append(f"Status: {(student.get('status') or '').upper()}")
                track = student.get('track') or student.get('student_track') or student.get('course') or ''
                strand = student.get('strand') or student.get('student_strand') or ''
                if track:
                    lines.append(f"Track: {track}")
                if strand:
                    lines.append(f"Strand: {strand}")
                QMessageBox.information(
                    self,
                    f"Student {student.get('student_code') or student.get('student_id') or ''}",
                    "\n".join(lines)
                )
            except Exception:
                pass
        except Exception:
            pass
