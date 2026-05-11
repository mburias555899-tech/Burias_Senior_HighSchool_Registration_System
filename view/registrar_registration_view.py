"""Registrar Registration View (UI-only)
Displays a sidebar and a registrations table with Add/Edit/Delete actions.
This file is UI-only; controller wires behavior via `set_controller`.
"""
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QFrame,
    QTableWidget, QTableWidgetItem, QSizePolicy, QHeaderView, QAbstractItemView, QMessageBox
)
from PyQt6.QtCore import Qt


class RegistrarRegistrationView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.controller = None
        self.init_ui()

    def set_controller(self, controller):
        self.controller = controller

    def init_ui(self):
        root = QHBoxLayout()

        # Sidebar (reuse styles from dashboard)
        sidebar = QFrame()
        sb_layout = QVBoxLayout()
        sb_layout.setContentsMargins(12, 12, 12, 12)
        sb_layout.setSpacing(16)

        logo = QLabel()
        logo.setFixedSize(48, 48)
        logo.setStyleSheet("border-radius:24px; background:#f0f0f0;")
        sb_layout.addWidget(logo, alignment=Qt.AlignmentFlag.AlignLeft)

        self.dashboard_btn = QPushButton("Dashboard")
        self.validation_btn = QPushButton("Registration Validation")
        self.student_mgmt_btn = QPushButton("Student Registration")
        self.reports_btn = QPushButton("Reports")
        self.logout_btn = QPushButton("Logout")

        # Order: Dashboard, Student Registration, Registration Validation, Reports, Logout
        for b in (self.dashboard_btn, self.student_mgmt_btn, self.validation_btn, self.reports_btn):
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            try:
                b.setFixedHeight(56)
            except Exception:
                pass
            b.setObjectName("navButton")
            sb_layout.addWidget(b)

        try:
            self.logout_btn.setObjectName("logoutButton")
            self.logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            self.logout_btn.setFixedHeight(56)
        except Exception:
            pass
        sb_layout.addWidget(self.logout_btn)

        # Make logout button visually distinct (red)
        try:
            self.logout_btn.setObjectName("logoutButton")
            self.logout_btn.setStyleSheet("border-radius:14px; background:#b71c1c; color: white; text-align:left; padding-left:18px; font-size:15px;")
        except Exception:
            pass

        sb_layout.addStretch()
        sidebar.setLayout(sb_layout)
        sidebar.setFixedWidth(220)

        # Main area
        content = QFrame()
        content.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        c_layout = QVBoxLayout()
        c_layout.setContentsMargins(8, 8, 8, 8)

        title = QLabel('Student Registration')
        title.setObjectName('pageTitle')
        title.setAlignment(Qt.AlignmentFlag.AlignLeft)
        c_layout.addWidget(title)

        # Add button
        self.add_btn = QPushButton("Add Student")
        self.add_btn.setFixedSize(90, 22)
        self.add_btn.clicked.connect(self._on_add_clicked)
        c_layout.addWidget(self.add_btn, alignment=Qt.AlignmentFlag.AlignLeft)

        # Table (removed serial '#' column) - include guardian info
        self.table = QTableWidget(0, 10)
        self.table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        headers = ["LRN", "Name", "Age", "Birthdate", "Gender", "Email", "Guardian Name", "Guardian Phone", "Status", "Actions"]
        self.table.setHorizontalHeaderLabels(headers)
        self.table.verticalHeader().setVisible(False)

        # Adjust header resize modes so the table stretches horizontally
        header = self.table.horizontalHeader()
        try:
            # Let Name and Email take remaining space and stretch
            header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
            header.setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
            # Make Guardian Name take remaining space as well
            header.setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)
            # Keep Actions fixed width so buttons don't collapse
            header.setSectionResizeMode(9, QHeaderView.ResizeMode.Fixed)
            self.table.setColumnWidth(9, 320)
            # Make compact columns resize to contents where appropriate
            for idx in (0, 2, 3, 4, 7, 8):
                try:
                    header.setSectionResizeMode(idx, QHeaderView.ResizeMode.ResizeToContents)
                except Exception:
                    pass
            # Disable inline editing and row selection/highlight
            try:
                self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
                self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
                self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            except Exception:
                pass
            # Adjust default widths for better visibility
            try:
                self.table.setColumnWidth(0, 140)  # LRN
                self.table.setColumnWidth(1, 240)  # Name
                self.table.setColumnWidth(5, 240)  # Email
            except Exception:
                pass
        except Exception:
            pass
        c_layout.addWidget(self.table)

        content.setLayout(c_layout)
        # expose content area so other controllers can embed views into it
        try:
            self.content_frame = content
            self.content_layout = c_layout
        except Exception:
            pass

        root.addWidget(sidebar)
        root.addWidget(content)
        # Make content expand to fill the window while keeping sidebar fixed
        root.setStretch(0, 0)
        root.setStretch(1, 1)
        self.setLayout(root)
        # Start maximized if shown as a standalone window (still resizable)
        try:
            self.showMaximized()
        except Exception:
            pass

        # apply consistent nav styles (capsule look, larger font & spacing)
        try:
            self.setStyleSheet('''
                #sidebar { background-color: #f5f5f5; }
                #navButton {
                    background-color: #c4c4c4;
                    border: none;
                    border-radius: 14px;
                    padding: 14px 18px;
                    font-size: 15px;
                    font-weight: 500;
                    color: #000000;
                    text-align: left;
                    min-height: 56px;
                    margin-bottom: 16px;
                }
                #navButton:hover { background-color: #bdbdbd; }
                #logoutButton {
                    background-color: #b71c1c;
                    color: white;
                    border: none;
                    border-radius: 14px;
                    padding: 14px 18px;
                    text-align: left;
                    font-size: 15px;
                    min-height: 56px;
                    margin-top: 20px;
                    margin-bottom: 0px;
                }
                #logoutButton:hover { background-color: #8e0000; }
            ''')
        except Exception:
            pass

    # --- view helpers used by controller ---
    def populate_table(self, registrations):
        self.table.setRowCount(0)
        for i, r in enumerate(registrations, start=1):
            row = self.table.rowCount()
            self.table.insertRow(row)
            # LRN may exist on the student record
            lrn = r.get('lrn') or r.get('student_lrn') or ''
            self.table.setItem(row, 0, QTableWidgetItem(str(lrn)))

            # build name
            name_parts = [r.get('first_name') or '', r.get('middle_name') or '', r.get('last_name') or '']
            name = ' '.join([p for p in name_parts if p]).strip()
            self.table.setItem(row, 1, QTableWidgetItem(name))

            # age, birthdate, gender - try multiple possible keys
            age = r.get('age') or r.get('student_age') or ''
            birth = r.get('birth_date') or r.get('dob') or r.get('student_birth_date') or ''
            gender = r.get('gender') or r.get('sex') or ''

            # if age missing but birthdate present, compute age
            try:
                if (not age or str(age).strip() == '') and birth:
                    try:
                        from datetime import date as _date
                        _dob = _date.fromisoformat(str(birth))
                        _today = _date.today()
                        age = _today.year - _dob.year - ((_today.month, _today.day) < (_dob.month, _dob.day))
                    except Exception:
                        age = ''
            except Exception:
                pass

            self.table.setItem(row, 2, QTableWidgetItem(str(age)))
            self.table.setItem(row, 3, QTableWidgetItem(str(birth)))
            self.table.setItem(row, 4, QTableWidgetItem(str(gender)))

            email_val = r.get('email') or r.get('student_email') or ''
            self.table.setItem(row, 5, QTableWidgetItem(str(email_val)))
            # guardian fields
            guardians_name = r.get('guardian_name') or r.get('guardian') or ''
            guardians_phone = r.get('guardian_phone') or r.get('guardian_phone_number') or ''
            self.table.setItem(row, 6, QTableWidgetItem(str(guardians_name)))
            self.table.setItem(row, 7, QTableWidgetItem(str(guardians_phone)))

            self.table.setItem(row, 8, QTableWidgetItem(str(r.get('status', ''))))

            # actions: show different buttons when status is Pending
            status_val = (r.get('status') or '').strip().lower()
            action_widget = QWidget()
            action_layout = QHBoxLayout()
            action_layout.setContentsMargins(0, 0, 0, 0)
            action_layout.setSpacing(6)

            reg_id = r.get('registration_id') or r.get('id') or r.get('student_id')

            if status_val == 'pending':
                # In Student Registration view, pending registrations are editable but not approvable here.
                edit_btn = QPushButton('Edit')
                delete_btn = QPushButton('Delete')
                for b in (edit_btn, delete_btn):
                    b.setFixedWidth(90)

                if self.controller:
                    try:
                        edit_btn.clicked.connect(lambda _, rid=reg_id: self.controller.show_edit_popup(rid))
                        delete_btn.clicked.connect(lambda _, rid=reg_id: self._on_delete_clicked(rid))
                    except Exception:
                        pass

                action_layout.addWidget(edit_btn)
                action_layout.addWidget(delete_btn)
            else:
                # not pending -> show textual status only (no buttons)
                action_layout.addWidget(QLabel(str(r.get('status', ''))))

            action_widget.setLayout(action_layout)
            # Actions column is index 9
            try:
                self.table.setCellWidget(row, 9, action_widget)
            except Exception:
                # fallback to last column
                try:
                    self.table.setCellWidget(row, self.table.columnCount() - 1, action_widget)
                except Exception:
                    pass

    def _on_add_clicked(self):
        if self.controller:
            try:
                self.controller.show_add_popup()
            except Exception:
                pass

    def _on_delete_clicked(self, registration_id):
        # confirmation dialog before deletion
        try:
            resp = QMessageBox.question(
                self,
                'Confirm Delete',
                'Are you sure you want to delete this registration?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if resp == QMessageBox.StandardButton.Yes:
                try:
                    if self.controller:
                        self.controller.delete_registration(registration_id)
                except Exception:
                    pass
        except Exception:
            pass

    def set_main_content(self, widget):
        """Embed `widget` into the main content area (replace existing content).

        Controllers call this to embed child views instead of opening new windows.
        """
        try:
            # clear existing content layout
            if getattr(self, 'content_layout', None) is not None:
                while self.content_layout.count():
                    item = self.content_layout.takeAt(0)
                    w = item.widget()
                    if w is not None:
                        try:
                            w.setParent(None)
                        except Exception:
                            pass
            # add the new widget
            if widget is not None:
                try:
                    # if widget is a controller/view tuple, try to extract widget
                    if hasattr(widget, 'widget') and callable(getattr(widget, 'widget')):
                        widget = widget.widget()
                except Exception:
                    pass
                try:
                    self.content_layout.addWidget(widget)
                except Exception:
                    try:
                        # fallback: add as layout's only item
                        self.content_frame.layout().addWidget(widget)
                    except Exception:
                        pass
        except Exception:
            pass

    def show_error(self, msg: str):
        # simple placeholder - controllers may call this
        print("ERROR:", msg)

    def show_success(self, msg: str):
        print("SUCCESS:", msg)
