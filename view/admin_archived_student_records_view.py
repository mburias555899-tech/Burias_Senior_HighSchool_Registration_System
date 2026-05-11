"""Archived Student Records View
UI for listing archived/inactive student records with actions to view,
reprint receipts, and restore records.
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QTableWidget, QTableWidgetItem, QPushButton, QAbstractItemView
)
from PyQt6.QtCore import Qt
from functools import partial


class AdminArchivedStudentRecordsView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.controller = None
        self._students = []
        self.init_ui()

    def set_controller(self, controller):
        self.controller = controller

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        title = QLabel('Archived Students')
        title.setObjectName('pageTitle')
        title.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(title)

        # search row
        row = QHBoxLayout()
        row.setSpacing(8)

        # Back button to return to Student Records
        try:
            self.back_btn = QPushButton('Back')
            self.back_btn.setFixedWidth(80)
            row.addWidget(self.back_btn)
        except Exception:
            self.back_btn = None

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('Search archived by name, email, track, or strand')
        row.addWidget(self.search_input)

        layout.addLayout(row)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        headers = [
            "Student Code", "Name", "Track", "Strand", "Email", "Status",
            "Actions"
        ]
        self.table.setHorizontalHeaderLabels(headers)

        try:
            self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        except Exception:
            pass
        try:
            self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        except Exception:
            pass

        # better column behavior
        try:
            hdr = self.table.horizontalHeader()
            hdr.setStretchLastSection(True)
            # Keep actions column visible
            try:
                hdr.setSectionResizeMode(6, hdr.ResizeMode.ResizeToContents)
            except Exception:
                pass
        except Exception:
            pass

        self.table.setAlternatingRowColors(True)
        layout.addWidget(self.table)

        self.records_placeholder = QLabel('')
        self.records_placeholder.setObjectName('recordsPlaceholder')
        self.records_placeholder.setWordWrap(True)
        layout.addWidget(self.records_placeholder)

        self.setLayout(layout)

    def load_students(self, students):
        try:
            self._students = students or []
            self.table.setRowCount(0)

            for s in self._students:
                r = self.table.rowCount()
                self.table.insertRow(r)

                sid = s.get('student_code') or s.get('student_id') or s.get('user_id') or ''
                name = ((s.get('first_name') or '') + ' ' + (s.get('last_name') or '')).strip()

                # normalize track/strand like your active records view
                track = (
                    s.get('track')
                    or s.get('student_track')
                    or s.get('track_name')
                    or s.get('course')
                    or s.get('program')
                    or ''
                )
                strand = (
                    s.get('strand')
                    or s.get('student_strand')
                    or s.get('strand_name')
                    or ''
                )

                email = s.get('email') or s.get('username') or ''
                status = (s.get('status') or '').upper()

                self.table.setItem(r, 0, QTableWidgetItem(str(sid)))
                self.table.setItem(r, 1, QTableWidgetItem(name))
                self.table.setItem(r, 2, QTableWidgetItem(track))
                self.table.setItem(r, 3, QTableWidgetItem(strand))
                self.table.setItem(r, 4, QTableWidgetItem(email))
                self.table.setItem(r, 5, QTableWidgetItem(status))

                # Actions: View, Reprint, Restore
                try:
                    btns_widget = QWidget()

                    btns_layout = QHBoxLayout()
                    btns_layout.setContentsMargins(4, 2, 4, 2)
                    btns_layout.setSpacing(8)
                    btns_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

                    view_btn = QPushButton('View')
                    view_btn.setFixedSize(78, 28)

                    reprint_btn = QPushButton('Reprint')
                    reprint_btn.setFixedSize(78, 28)

                    restore_btn = QPushButton('Restore')
                    restore_btn.setFixedSize(78, 28)
                    try:
                        restore_btn.setObjectName('restoreButton')
                    except Exception:
                        pass

                    # Delete button (same visual style as restore)
                    delete_btn = QPushButton('Delete')
                    delete_btn.setFixedSize(78, 28)
                    try:
                        # reuse same objectName so stylesheet matches archive/restore coloring
                        delete_btn.setObjectName('restoreButton')
                    except Exception:
                        pass

                    try:
                        view_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                        reprint_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                        restore_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                        delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                    except Exception:
                        pass

                    try:
                        view_btn.clicked.connect(partial(self._on_view_clicked, s))
                    except Exception:
                        pass
                    try:
                        reprint_btn.clicked.connect(partial(self._on_reprint_clicked, s))
                    except Exception:
                        pass
                    try:
                        restore_btn.clicked.connect(partial(self._on_restore_clicked, s))
                    except Exception:
                        pass
                    try:
                        delete_btn.clicked.connect(partial(self._on_delete_clicked, s))
                    except Exception:
                        pass

                    btns_layout.addWidget(view_btn)
                    btns_layout.addWidget(reprint_btn)
                    btns_layout.addWidget(restore_btn)
                    btns_layout.addWidget(delete_btn)
                    btns_widget.setLayout(btns_layout)

                    self.table.setCellWidget(r, 6, btns_widget)
                    self.table.setRowHeight(r, 36)
                except Exception:
                    pass

            # footer
            try:
                count = len(self._students)
                self.records_placeholder.setText(f"{count} archived student(s).")
            except Exception:
                try:
                    self.records_placeholder.setText('')
                except Exception:
                    pass

        except Exception:
            pass

    def _on_view_clicked(self, student):
        try:
            if self.controller:
                self.controller.show_student_detail(student)
        except Exception:
            pass

    def _on_reprint_clicked(self, student):
        try:
            if self.controller:
                self.controller.reprint_latest_receipt(student)
        except Exception:
            pass

    def _on_restore_clicked(self, student):
        try:
            if self.controller:
                self.controller.restore_student(student)
        except Exception:
            pass

    def _on_delete_clicked(self, student):
        try:
            if self.controller:
                # delegate deletion to controller
                self.controller.delete_student(student)
        except Exception:
            pass