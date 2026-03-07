"""Strand Student List View
Shows students filtered by strand.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget, QTableWidgetItem, QPushButton, QHBoxLayout
)
from PyQt6.QtCore import Qt


class StrandStudentListView(QWidget):
    def __init__(self, strand: str = '', parent=None):
        super().__init__(parent)
        self.controller = None
        self.strand = (strand or '').upper()
        self._students = []
        self.init_ui()

    def set_controller(self, controller):
        self.controller = controller

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        title = QLabel(f"Students — {self.strand}")
        title.setAlignment(Qt.AlignmentFlag.AlignLeft)
        title.setStyleSheet("font-size:20px; font-weight:700;")
        layout.addWidget(title)

        # back / refresh row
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
        self.table.setHorizontalHeaderLabels(["Student Code", "Name", "Email", "Strand"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(self.table.SelectionBehavior.SelectRows)
        layout.addWidget(self.table)

        self.setLayout(layout)

    def load_students(self, students_list):
        """students_list: list of dicts. Each dict can contain keys: student_code, first_name, last_name, email, strand"""
        try:
            self._students = students_list or []
            self.table.setRowCount(0)
            for s in self._students:
                r = self.table.rowCount()
                self.table.insertRow(r)
                sid = s.get('student_code') or s.get('student_id') or ''
                name = ((s.get('first_name') or '') + ' ' + (s.get('last_name') or '')).strip()
                email = s.get('email') or s.get('username') or s.get('user_email') or ''
                strand = s.get('strand') or s.get('program') or s.get('track') or self.strand

                self.table.setItem(r, 0, QTableWidgetItem(str(sid)))
                self.table.setItem(r, 1, QTableWidgetItem(name))
                self.table.setItem(r, 2, QTableWidgetItem(email))
                self.table.setItem(r, 3, QTableWidgetItem(str(strand)))
        except Exception:
            pass

    def _on_back(self):
        try:
            if self.controller and hasattr(self.controller, 'back_to_dashboard'):
                self.controller.back_to_dashboard()
        except Exception:
            pass
