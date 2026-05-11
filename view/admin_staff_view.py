"""Staff Accounts View
UI for listing and managing staff accounts (registrars)
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QSizePolicy, QAbstractItemView
)
from PyQt6.QtCore import Qt
from functools import partial


class AdminStaffView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.controller = None
        self._staff = []
        self.init_ui()

    def set_controller(self, controller):
        self.controller = controller

    def init_ui(self):
        layout = QVBoxLayout()
        # reduce horizontal margins so the table uses the available width fully
        layout.setContentsMargins(8, 20, 8, 20)
        layout.setSpacing(12)

        title = QLabel('Staff Accounts')
        title.setObjectName('pageTitle')
        title.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(title)

        top_row = QHBoxLayout()
        top_row.setSpacing(8)
        self.add_btn = QPushButton('Add Staff')
        top_row.addWidget(self.add_btn)
        self.add_admin_btn = QPushButton('Add Admin')
        top_row.addWidget(self.add_admin_btn)
        top_row.addStretch()
        layout.addLayout(top_row)

        cols = ['Staff ID', 'Name', 'Role', 'Status', 'Actions']
        self.table = QTableWidget(0, len(cols))
        self.table.setHorizontalHeaderLabels(cols)
        self.table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        # Make the table read-only and disable row selection/highlighting
        try:
            self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
            self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
            self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        except Exception:
            pass

        try:
            from PyQt6.QtWidgets import QHeaderView
            header = self.table.horizontalHeader()
            header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
            header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
            header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
            header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
            # keep actions column sized to contents so buttons stay tightly packed
            header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
            # don't force the last section to stretch and create empty space
            try:
                header.setStretchLastSection(False)
            except Exception:
                pass
        except Exception:
            pass

        # hide the vertical header (row numbers)
        try:
            self.table.verticalHeader().setVisible(False)
        except Exception:
            pass

        layout.addWidget(self.table)
        try:
            # avoid wrapping widgets/buttons inside cells
            self.table.setWordWrap(False)
        except Exception:
            pass
        self.setLayout(layout)

    def load_staff(self, staff_list):
        self._staff = staff_list or []
        self.table.setRowCount(0)
        for idx, s in enumerate(self._staff):
            r = self.table.rowCount()
            self.table.insertRow(r)
            # Prefer explicit staff_code if available; otherwise compute REG-### by order
            role = s.get('role') or ''
            code_prefix = 'ADM' if str(role).strip().upper() == 'ADMIN' else 'REG'
            staff_code = s.get('staff_code') or f"{code_prefix}-{(idx + 1):03d}"
            # show display_name when available, otherwise fall back to username
            # Prefer a human-friendly display name. If display_name is empty,
            # derive a nicer name from the username (before @) and title-case it.
            raw_display = s.get('display_name') or ''
            username = s.get('username') or ''

            if raw_display and str(raw_display).strip():
                name = str(raw_display).strip()
            else:
                # derive from username local-part
                if username and '@' in username:
                    local = username.split('@', 1)[0]
                else:
                    local = username
                # replace dots/underscores with spaces and title-case
                name = str(local).replace('.', ' ').replace('_', ' ').strip().title()
            username = s.get('username') or ''
            role = s.get('role') or ''
            status = s.get('status') or ''

            try:
                it0 = QTableWidgetItem(str(staff_code))
                it0.setFlags(it0.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(r, 0, it0)
            except Exception:
                try:
                    self.table.setItem(r, 0, QTableWidgetItem(str(staff_code)))
                except Exception:
                    pass
            try:
                it1 = QTableWidgetItem(name)
                it1.setFlags(it1.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(r, 1, it1)
            except Exception:
                try:
                    self.table.setItem(r, 1, QTableWidgetItem(name))
                except Exception:
                    pass
            try:
                it2 = QTableWidgetItem(role)
                it2.setFlags(it2.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(r, 2, it2)
            except Exception:
                try:
                    self.table.setItem(r, 2, QTableWidgetItem(role))
                except Exception:
                    pass
            try:
                it3 = QTableWidgetItem(status)
                it3.setFlags(it3.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.table.setItem(r, 3, it3)
            except Exception:
                try:
                    self.table.setItem(r, 3, QTableWidgetItem(status))
                except Exception:
                    pass

            # actions: View, Edit, Toggle, Reset
            act_widget = QWidget()
            from PyQt6.QtWidgets import QHBoxLayout
            aw = QHBoxLayout()
            aw.setContentsMargins(0, 0, 0, 0)
            aw.setSpacing(4)
            try:
                from PyQt6.QtCore import Qt as _Qt
                aw.setAlignment(_Qt.AlignmentFlag.AlignLeft)
            except Exception:
                pass
            vbtn = QPushButton('View')
            ebtn = QPushButton('Edit')
            tbtn = QPushButton('Toggle')
            rbtn = QPushButton('Remove')
            try:
                # Make Remove visually match the other action buttons (rectangular) but red
                rbtn.setStyleSheet('background-color: #b71c1c; color: white; border: 1px solid #8e0000; border-radius:3px; padding:4px 8px;')
            except Exception:
                pass
            try:
                vbtn.clicked.connect(partial(self._on_view, s))
                ebtn.clicked.connect(partial(self._on_edit, s))
                tbtn.clicked.connect(partial(self._on_toggle, s))
                rbtn.clicked.connect(partial(self._on_remove, s))
            except Exception:
                try:
                    vbtn.clicked.connect(lambda _, ss=s: self._on_view(ss))
                    ebtn.clicked.connect(lambda _, ss=s: self._on_edit(ss))
                    tbtn.clicked.connect(lambda _, ss=s: self._on_toggle(ss))
                    rbtn.clicked.connect(lambda _, ss=s: self._on_remove(ss))
                except Exception:
                    pass
            aw.addWidget(vbtn)
            aw.addWidget(ebtn)
            aw.addWidget(tbtn)
            aw.addWidget(rbtn)
            act_widget.setLayout(aw)
            try:
                from PyQt6.QtWidgets import QSizePolicy
                act_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
            except Exception:
                pass
            self.table.setCellWidget(r, 4, act_widget)

    def _on_view(self, user):
        try:
            if self.controller:
                self.controller.show_staff_detail(user)
        except Exception:
            pass

    def _on_edit(self, user):
        try:
            if self.controller:
                self.controller.edit_staff(user)
        except Exception:
            pass

    def _on_toggle(self, user):
        try:
            if self.controller:
                self.controller.toggle_staff_status(user)
        except Exception:
            pass

    def _on_reset(self, user):
        try:
            if self.controller:
                self.controller.reset_password(user)
        except Exception:
            pass
    def _on_remove(self, user):
        try:
            if self.controller:
                # controller should implement remove_staff(user)
                try:
                    self.controller.remove_staff(user)
                except Exception:
                    # fallback to delete_user if named differently
                    try:
                        self.controller.delete_staff(user)
                    except Exception:
                        pass
        except Exception:
            pass