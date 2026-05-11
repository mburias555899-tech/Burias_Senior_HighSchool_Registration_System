"""
Student Records View
UI for listing and searching student records (read-only)

✅ UPDATED (minimal changes only):
1) FIX TVL/track not showing:
   - When falling back to registrations, ALWAYS query using students.student_id
     (NOT user_id / NOT id), because registrations.student_id references students.student_id.

2) FIX indentation bug inside remove_student() refresh block (was causing broken logic / possible crash).
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox,
    QTableWidget, QTableWidgetItem, QPushButton, QSizePolicy, QAbstractItemView
)
from PyQt6.QtCore import Qt
from functools import partial
from PyQt6.QtWidgets import QMessageBox
from datetime import datetime

try:
    from model.student_model import StudentModel
except Exception:
    StudentModel = None


class AdminStudentRecordsView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.controller = None
        self._students = []
        self.init_ui()

    def set_controller(self, controller):
        self.controller = controller

    def init_ui(self):
        self.setObjectName('studentRecords')
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        title = QLabel('Student Records')
        title.setObjectName('pageTitle')
        title.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(title)

        # search + filter row
        row = QHBoxLayout()
        row.setSpacing(8)
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('Search by name, track, or strand')
        row.addWidget(self.search_input)

        self.status_filter = QComboBox()
        self.status_filter.addItems(['ALL', 'ACTIVE', 'INACTIVE'])
        self.status_filter.setFixedWidth(140)
        row.addWidget(self.status_filter)
        try:
            # default to showing ACTIVE students only in the main records list
            self.status_filter.setCurrentIndex(1)
        except Exception:
            pass

        # Button to open archived students in a separate view/window
        try:
            self.show_archived_btn = QPushButton('Archived')
            self.show_archived_btn.setFixedWidth(100)
            row.addWidget(self.show_archived_btn)
        except Exception:
            pass

        layout.addLayout(row)

        # visual separator between filters and records area
        try:
            from PyQt6.QtWidgets import QFrame
            sep = QFrame()
            sep.setFrameShape(QFrame.Shape.HLine)
            sep.setFrameShadow(QFrame.Shadow.Sunken)
            sep.setObjectName('recordsSeparator')
            sep.setFixedHeight(2)
            sep.setStyleSheet('margin-top:6px; margin-bottom:12px; background-color: #dcdcdc;')
            layout.addWidget(sep)
        except Exception:
            pass

        # Student records table (read-only) with actions
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["Student Code", "Name", "Track", "Strand", "Email", "Status", "Actions"])
        try:
            self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        except Exception:
            try:
                self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
            except Exception:
                pass
        try:
            self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        except Exception:
            try:
                self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
            except Exception:
                pass
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)

        # fallback placeholder / summary for cases where table was intentionally removed
        self.records_placeholder = QLabel('')
        self.records_placeholder.setObjectName('recordsPlaceholder')
        self.records_placeholder.setWordWrap(True)
        layout.addWidget(self.records_placeholder)

        self.setLayout(layout)

    def load_students(self, students):
        # students: list of dicts
        try:
            self._students = students or []
            self.table.setRowCount(0)
            for s in self._students:
                r = self.table.rowCount()
                self.table.insertRow(r)

                sid = s.get('student_code') or s.get('student_id') or s.get('user_id') or ''
                name = ((s.get('first_name') or '') + ' ' + (s.get('last_name') or '')).strip()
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

                # Actions column: View / Archive buttons
                try:
                    btns_widget = QWidget()
                    btns_layout = QHBoxLayout()
                    btns_layout.setContentsMargins(0, 0, 0, 0)
                    btns_layout.setSpacing(6)
                    view_btn = QPushButton('View')
                    view_btn.setFixedWidth(60)
                    remove_btn = QPushButton('Archive')
                    try:
                        remove_btn.setObjectName('archiveButton')
                    except Exception:
                        pass
                    remove_btn.setFixedWidth(70)

                    try:
                        view_btn.clicked.connect(partial(self._on_view_clicked, s))
                    except Exception:
                        pass
                    try:
                        remove_btn.clicked.connect(partial(self._on_remove_clicked, s))
                    except Exception:
                        pass

                    btns_layout.addWidget(view_btn)
                    btns_layout.addWidget(remove_btn)
                    btns_layout.addStretch()
                    btns_widget.setLayout(btns_layout)
                    self.table.setCellWidget(r, 6, btns_widget)
                except Exception:
                    pass

            # update placeholder summary
            try:
                count = len(self._students)
                self.records_placeholder.setText(f"{count} student(s) available.")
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

    def _on_remove_clicked(self, student):
        try:
            if self.controller:
                try:
                    self.controller.remove_student(student)
                except Exception:
                    try:
                        self.controller.delete_student(student)
                    except Exception:
                        pass
        except Exception:
            pass


class AdminStudentRecordsController:
    """Lightweight controller wrapper so other code can import
    `AdminStudentRecordsController` from this module.
    """

    def __init__(self, parent_controller=None):
        self.parent_controller = parent_controller
        self.view = AdminStudentRecordsView()
        self.view.set_controller(self)

        # cached students for filtering/search
        self._students = []

        # wire view controls to controller handlers
        try:
            self.view.search_input.textChanged.connect(lambda *_: self.handle_search())
        except Exception:
            pass
        try:
            self.view.status_filter.currentIndexChanged.connect(lambda *_: self.handle_status_filter())
        except Exception:
            pass
        try:
            self.view.show_archived_btn.clicked.connect(lambda: self.open_archived_view())
        except Exception:
            pass

        # load students from parent controller if available, else from model
        students = []
        try:
            if parent_controller is not None and hasattr(parent_controller, 'student_model'):
                students = parent_controller.student_model.get_all_students() or []
            elif StudentModel is not None:
                students = StudentModel().get_all_students() or []
        except Exception:
            students = []

        # normalize/annotate students for display (track/strand/status/email)
        try:
            self._students = self._normalize_students(students)
        except Exception:
            self._students = students or []

        try:
            self.view.load_students(self._filtered_students())
        except Exception:
            pass

    def open_view(self, parent=None):
        try:
            if parent is not None:
                self.view.setParent(parent)
            return self.view
        except Exception:
            return self.view

    def _filtered_students(self):
        """Return students filtered by current status filter and search query"""
        try:
            students = self._students or []

            try:
                sf = (self.view.status_filter.currentText() or 'ALL').strip().upper()
            except Exception:
                sf = 'ALL'

            if sf == 'ALL':
                by_status = students
            else:
                by_status = [s for s in students if (s.get('status') or '').strip().upper() == sf]

            try:
                q = (self.view.search_input.text() or '').strip().lower()
            except Exception:
                q = ''

            if not q:
                return by_status

            def match(s):
                name = ((s.get('first_name') or '') + ' ' + (s.get('last_name') or '')).strip().lower()
                email = (s.get('email') or s.get('username') or '').lower()
                track = (s.get('track') or s.get('student_track') or s.get('track_name') or '').lower()
                strand = (s.get('strand') or s.get('student_strand') or s.get('strand_name') or '').lower()
                code = (s.get('student_code') or '')
                return q in name or q in email or q in track or q in strand or q in str(code).lower()

            return [s for s in by_status if match(s)]
        except Exception:
            return self._students or []

    def _normalize_students(self, students):
        """Ensure each student dict has friendly `track`, `strand`, `email`, and `status` keys for display."""
        out = []
        try:
            users = []
            users_by_id = {}

            if self.parent_controller is not None and hasattr(self.parent_controller, 'user_model'):
                try:
                    users = self.parent_controller.user_model.get_all_users() or []
                except Exception:
                    users = []

            for u in users:
                try:
                    users_by_id[u.get('user_id')] = u
                except Exception:
                    pass

            # lazily import RegistrationModel for fallback track/strand lookup
            try:
                from model.registration_model import RegistrationModel
            except Exception:
                RegistrationModel = None

            for s in (students or []):
                try:
                    ns = dict(s) if isinstance(s, dict) else {}

                    # normalize track: prefer student fields, normalize casing and map VOCATIONAL -> TVL
                    track = (
                        ns.get('track')
                        or ns.get('student_track')
                        or ns.get('track_name')
                        or ns.get('course')
                        or ns.get('program')
                        or ''
                    )
                    try:
                        tval = (str(track) if track is not None else '').strip().upper()
                        if tval == 'VOCATIONAL':
                            tval = 'TVL'
                    except Exception:
                        tval = (track or '')
                    ns['track'] = tval or ''

                    # normalize strand
                    strand = (
                        ns.get('strand')
                        or ns.get('student_strand')
                        or ns.get('strand_name')
                        or ''
                    )
                    ns['strand'] = strand or ''

                    # normalize email
                    ns['email'] = ns.get('email') or ns.get('username') or ''

                    # determine status (prefer user.status, but student status can override ARCHIVED)
                    user_status = (users_by_id.get(ns.get('user_id')) or {}).get('status') or ''
                    student_status = ns.get('status') or ''
                    us = (user_status or '').strip().upper()
                    ss = (student_status or '').strip().upper()
                    if ss == 'ARCHIVED':
                        display_status = 'ARCHIVED'
                    else:
                        display_status = us or ss or ''
                    ns['status'] = display_status

                    # ✅ FIX: If track/strand missing, try to get from latest registration
                    # IMPORTANT: query registrations using students.student_id ONLY
                    try:
                        if (not ns.get('track') or not ns.get('strand')) and RegistrationModel is not None:
                            student_id = ns.get('student_id')  # ✅ correct key
                            if student_id:
                                try:
                                    rm = RegistrationModel()
                                    regs = rm.get_registrations_by_student_id(student_id) or []
                                    if regs:
                                        r = regs[0]
                                        if not ns.get('track'):
                                            try:
                                                fallback = r.get('track') or r.get('student_track') or r.get('track_name') or r.get('program') or r.get('course') or ''
                                                fallback = (str(fallback) if fallback is not None else '').strip().upper()
                                                if fallback == 'VOCATIONAL':
                                                    fallback = 'TVL'
                                            except Exception:
                                                fallback = r.get('track') or r.get('program') or r.get('course') or ''
                                            ns['track'] = fallback or ''
                                        if not ns.get('strand'):
                                            ns['strand'] = r.get('strand') or r.get('student_strand') or r.get('strand_name') or ns.get('strand') or ''
                                except Exception:
                                    pass
                    except Exception:
                        pass

                    out.append(ns)
                except Exception:
                    try:
                        out.append(s)
                    except Exception:
                        pass
        except Exception:
            return students or []
        return out

    def handle_search(self):
        try:
            self.view.load_students(self._filtered_students())
        except Exception:
            pass

    def handle_status_filter(self):
        try:
            self.view.load_students(self._filtered_students())
        except Exception:
            pass

    def open_archived_view(self):
        try:
            from controller.admin_archived_student_records_controller import AdminArchivedStudentRecordsController

            ctrl = AdminArchivedStudentRecordsController(self.parent_controller)
            view = ctrl.open_view(parent=self.view)

            # if parent has a `set_main_content` (AdminView), embed the archived view
            try:
                if (
                    self.parent_controller is not None
                    and hasattr(self.parent_controller, 'view')
                    and hasattr(self.parent_controller.view, 'set_main_content')
                ):
                    self.parent_controller.view.set_main_content(view)
                    return
            except Exception:
                pass

            try:
                view.show()
            except Exception:
                pass
        except Exception:
            try:
                QMessageBox.warning(None, 'Error', 'Unable to open Archived Students')
            except Exception:
                pass

    def show(self):
        try:
            self.view.show()
        except Exception:
            pass

    def show_student_detail(self, student):
        try:
            info = []
            try:
                info.append(f"Name: {(student.get('first_name','') + ' ' + student.get('last_name','')).strip()}")
            except Exception:
                pass
            try:
                info.append(f"ID: {student.get('student_code') or student.get('student_id') or ''}")
            except Exception:
                pass
            QMessageBox.information(None, 'Student Detail', '\n'.join(info) or 'No details')
        except Exception:
            pass

    def remove_student(self, student):
        # Confirm archiving
        try:
            parent = self.view
            sid = student.get('student_id')
            uid = student.get('user_id')
            uname = student.get('email') or student.get('username') or ''

            ok = QMessageBox.question(
                parent,
                'Confirm Archive',
                f"Archive student {sid} ({uname})?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if ok != QMessageBox.StandardButton.Yes:
                return

            updated = False

            # update user status to INACTIVE
            try:
                if self.parent_controller is not None and hasattr(self.parent_controller, 'user_model'):
                    um = self.parent_controller.user_model
                    current_user_id = getattr(self.parent_controller, 'current_user_id', None)
                    updated = um.update_user(uid, status='INACTIVE', performed_by=current_user_id) or updated
            except Exception:
                pass

            # update student row status/archived metadata
            try:
                if self.parent_controller is not None and hasattr(self.parent_controller, 'student_model'):
                    sm = self.parent_controller.student_model
                    updates = {
                        'status': 'ARCHIVED',
                        'archived_reason': 'Archived via admin',
                        'archived_at': datetime.now().isoformat()
                    }
                    ok2 = sm.update_student(sid, updates)
                    updated = ok2 or updated
            except Exception:
                pass

            if updated:
                QMessageBox.information(parent, 'Archived', 'Student archived.')

                # ✅ FIXED indentation + refresh cache properly
                try:
                    if self.parent_controller is not None and hasattr(self.parent_controller, 'student_model'):
                        students = self.parent_controller.student_model.get_all_students() or []
                    elif StudentModel is not None:
                        students = StudentModel().get_all_students() or []
                    else:
                        students = []

                    try:
                        self._students = self._normalize_students(students)
                    except Exception:
                        self._students = students or []

                    self.view.load_students(self._filtered_students())
                except Exception:
                    pass
                return

            QMessageBox.warning(parent, 'Error', 'Failed to archive student.')
        except Exception:
            pass

    def delete_student(self, student):
        try:
            parent = self.view
            sid = student.get('student_id')
            uid = student.get('user_id')

            ok = QMessageBox.question(
                parent,
                'Confirm Delete',
                'Permanently delete this student and associated user? This cannot be undone.',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if ok != QMessageBox.StandardButton.Yes:
                return

            deleted = False
            try:
                if self.parent_controller is not None and hasattr(self.parent_controller, 'student_model'):
                    sm = self.parent_controller.student_model
                    deleted = sm.delete_student(sid) or deleted
            except Exception:
                pass

            try:
                if self.parent_controller is not None and hasattr(self.parent_controller, 'user_model'):
                    um = self.parent_controller.user_model
                    if uid:
                        current_user_id = getattr(self.parent_controller, 'current_user_id', None)
                        deleted = um.delete_user(uid, performed_by=current_user_id) or deleted
            except Exception:
                pass

            if deleted:
                QMessageBox.information(parent, 'Deleted', 'Student deleted.')
                try:
                    if self.parent_controller is not None and hasattr(self.parent_controller, 'student_model'):
                        students = self.parent_controller.student_model.get_all_students() or []
                    elif StudentModel is not None:
                        students = StudentModel().get_all_students() or []
                    else:
                        students = []

                    try:
                        self._students = self._normalize_students(students)
                    except Exception:
                        self._students = students or []

                    self.view.load_students(self._filtered_students())
                except Exception:
                    pass
                return

            QMessageBox.warning(parent, 'Error', 'Failed to delete student.')
        except Exception:
            pass