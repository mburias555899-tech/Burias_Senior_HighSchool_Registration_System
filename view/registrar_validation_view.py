"""Registrar Validation View
Lists only pending registrations for registrar validation (read-only review).
"""
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel,
    QTableWidget, QTableWidgetItem, QSizePolicy, QHeaderView, QMessageBox
)
from PyQt6.QtCore import Qt


class RegistrarValidationView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.controller = None
        self.init_ui()

    def set_controller(self, controller):
        self.controller = controller

    def init_ui(self):
        # Simplified layout: no sidebar for validation page — only show the pending registrations table
        root = QVBoxLayout()
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(8)

        title = QLabel('Registration Validation')
        title.setObjectName('pageTitle')
        title.setAlignment(Qt.AlignmentFlag.AlignLeft)
        root.addWidget(title)

        # Table of pending registrations (full width) - removed 'Track' and 'Strand' columns
        cols = ['Registration ID', 'LRN', 'Name', 'Email', 'Status', 'Actions']
        self.table = QTableWidget(0, len(cols))
        self.table.setHorizontalHeaderLabels(cols)
        self.table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        try:
            header = self.table.horizontalHeader()
            # Make `Name` expand to take available space
            header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
            # Keep `Email` sized to contents and `Status` sized to contents
            try:
                header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
            except Exception:
                pass
            for idx in (0, 1, 4):
                try:
                    header.setSectionResizeMode(idx, QHeaderView.ResizeMode.ResizeToContents)
                except Exception:
                    pass
            # Reserve a fixed width for the Actions column (buttons)
            try:
                header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
                self.table.setColumnWidth(5, 260)
            except Exception:
                pass
        except Exception:
            pass

        root.addWidget(self.table)
        self.setLayout(root)

    def populate_table(self, registrations):
        self.table.setRowCount(0)
        registrations = registrations or []
        if not registrations:
            # Show an informative empty state row so the panel is clearly functional
            self.table.setRowCount(1)
            item = QTableWidgetItem('No pending registrations')
            item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.table.setItem(0, 0, item)
            try:
                self.table.setSpan(0, 0, 1, self.table.columnCount())
            except Exception:
                pass
            return

        for r in registrations:
            row = self.table.rowCount()
            self.table.insertRow(row)
            reg_id = r.get('registration_id') or r.get('id')
            lrn = r.get('lrn') or r.get('student_lrn') or ''
            name = ' '.join([r.get('first_name') or '', r.get('middle_name') or '', r.get('last_name') or '']).strip()
            email = r.get('email') or r.get('student_email') or ''
            status = r.get('registration_status') or r.get('status') or ''

            self.table.setItem(row, 0, QTableWidgetItem(str(reg_id)))
            self.table.setItem(row, 1, QTableWidgetItem(str(lrn)))
            self.table.setItem(row, 2, QTableWidgetItem(name))
            self.table.setItem(row, 3, QTableWidgetItem(email))
            self.table.setItem(row, 4, QTableWidgetItem(status))

            # actions: View (read-only), Approve, Reject
            aw = QWidget()
            layout = QHBoxLayout()
            layout.setContentsMargins(0,0,0,0)
            layout.setSpacing(6)
            view_btn = QPushButton('View')
            approve_btn = QPushButton('Approve')
            reject_btn = QPushButton('Reject')
            reject_btn.setStyleSheet("background:#b71c1c; color:white; border:none; border-radius:6px;")
            for b in (view_btn, approve_btn, reject_btn):
                b.setFixedWidth(80)
                b.setFixedHeight(28)

            reg_status = str(r.get('registration_status') or r.get('status') or '').strip()
            if reg_status.lower() != 'pending':
                approve_btn.setEnabled(False)
                reject_btn.setEnabled(False)
            try:
                if self.controller:
                    # View details (read-only)
                    view_btn.clicked.connect(lambda _, rec=r: self.controller.show_registration_detail(rec))

                    # Approve with confirmation
                    def _approve(rid=reg_id):
                        from PyQt6.QtWidgets import QMessageBox
                        resp = QMessageBox.question(self, 'Confirm Approve', 'Approve this registration?', QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                        if resp == QMessageBox.StandardButton.Yes:
                            try:
                                self.controller.approve_registration(rid)
                            except Exception:
                                pass

                    approve_btn.clicked.connect(lambda _, fn=_approve: fn())

                    # Reject with notes prompt
                    def _reject(rid=reg_id):
                        from PyQt6.QtWidgets import QInputDialog, QMessageBox
                        reasons = [
                            'Incomplete requirements',
                            'Invalid information',
                            'Duplicate registration',
                            'Not eligible',
                            'Other',
                        ]
                        reason, ok = QInputDialog.getItem(
                            self,
                            'Reject Registration',
                            'Select rejection reason:',
                            reasons,
                            0,
                            False,
                        )
                        if not ok:
                            return
                        reason = (reason or '').strip()
                        if not reason:
                            return

                        notes = reason
                        if reason == 'Other':
                            notes, ok = QInputDialog.getText(self, 'Reject Registration', 'Enter rejection notes:')
                            if not ok:
                                return
                            notes = (notes or '').strip()

                        # confirm
                        resp = QMessageBox.question(
                            self,
                            'Confirm Reject',
                            f'Reject this registration?\nReason: {notes or reason}',
                            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                        )
                        if resp == QMessageBox.StandardButton.Yes:
                            try:
                                self.controller.reject_registration(rid, notes if notes is not None else '')
                            except Exception:
                                pass

                    reject_btn.clicked.connect(lambda _, fn=_reject: fn())
            except Exception:
                pass
            layout.addWidget(view_btn)
            layout.addWidget(approve_btn)
            layout.addWidget(reject_btn)
            aw.setLayout(layout)
            self.table.setCellWidget(row, 5, aw)

    def show_error(self, msg: str):
        try:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.warning(self, 'Error', msg)
        except Exception:
            print('ERROR:', msg)

    def show_success(self, msg: str):
        try:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.information(self, 'Success', msg)
        except Exception:
            print('SUCCESS:', msg)

    def show_warning(self, msg: str):
        try:
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.warning(self, 'Warning', msg)
        except Exception:
            print('WARNING:', msg)


class ValidationDetailDialog(QMessageBox):
    """A small dialog that shows a registration's details and allows
    navigating previous/next among a provided list.
    """
    def __init__(self, parent, registrations, index, controller=None):
        super().__init__(parent)
        self.registrations = registrations or []
        self.index = max(0, min(index, len(self.registrations) - 1))
        self.controller = controller
        self.setWindowTitle('Registration Detail')
        # Buttons: Prev, Next, Approve, Reject, Close
        try:
            from PyQt6.QtWidgets import QPushButton
            self.prev_btn = QPushButton('Prev')
            self.next_btn = QPushButton('Next')
            self.approve_btn = QPushButton('Approve')
            self.reject_btn = QPushButton('Reject')
            self.reject_btn.setStyleSheet("background:#b71c1c; color:white; border:none; border-radius:6px;")
            self.close_btn = QPushButton('Close')
            for b in (self.prev_btn, self.next_btn, self.approve_btn, self.reject_btn, self.close_btn):
                b.setFixedHeight(28)
            # add buttons to the QMessageBox custom buttons area
            self.addButton(self.prev_btn, QMessageBox.ButtonRole.ActionRole)
            self.addButton(self.next_btn, QMessageBox.ButtonRole.ActionRole)
            self.addButton(self.approve_btn, QMessageBox.ButtonRole.ActionRole)
            self.addButton(self.reject_btn, QMessageBox.ButtonRole.ActionRole)
            self.addButton(self.close_btn, QMessageBox.ButtonRole.RejectRole)
        except Exception:
            # fallback: use standard buttons
            try:
                self.setStandardButtons(QMessageBox.StandardButton.Close)
            except Exception:
                pass

        # wire actions
        try:
            self.prev_btn.clicked.connect(self._on_prev)
            self.next_btn.clicked.connect(self._on_next)
            self.approve_btn.clicked.connect(self._on_approve)
            self.reject_btn.clicked.connect(self._on_reject)
            self.close_btn.clicked.connect(self.reject)
        except Exception:
            pass

        self._refresh_display()

    def _refresh_display(self):
        if not self.registrations:
            self.setText('No registrations')
            return
        r = self.registrations[self.index]
        name = ' '.join([r.get('first_name') or '', r.get('middle_name') or '', r.get('last_name') or '']).strip()
        email_val = r.get('email') or r.get('student_email') or ''
        lines = [f"Name: {name}", f"LRN: {r.get('lrn') or ''}", f"Email: {email_val}"]
        lines.append(f"Track: {r.get('track') or ''}")
        lines.append(f"Strand: {r.get('strand') or ''}")
        lines.append(f"Status: {r.get('status') or ''}")
        lines.append(f"Registration ID: {r.get('registration_id') or r.get('id') or ''}")
        self.setText('\n'.join(lines))
        # enable/disable prev/next
        try:
            self.prev_btn.setEnabled(self.index > 0)
            self.next_btn.setEnabled(self.index < len(self.registrations) - 1)
        except Exception:
            pass

    def _on_prev(self):
        if self.index > 0:
            self.index -= 1
            self._refresh_display()

    def _on_next(self):
        if self.index < len(self.registrations) - 1:
            self.index += 1
            self._refresh_display()

    def _on_approve(self):
        try:
            reg = self.registrations[self.index]
            rid = reg.get('registration_id') or reg.get('id')
            if rid and self.controller:
                self.controller.approve_registration(rid)
                # refresh local copy
                try:
                    self.registrations = self.controller.registration_model.get_all_registrations(status='Pending') or []
                except Exception:
                    pass
                # clamp index and refresh
                if self.index >= len(self.registrations):
                    self.index = max(0, len(self.registrations) - 1)
                self._refresh_display()
        except Exception:
            pass

    def _on_reject(self):
        try:
            reg = self.registrations[self.index]
            rid = reg.get('registration_id') or reg.get('id')
            if rid and self.controller:
                from PyQt6.QtWidgets import QInputDialog, QMessageBox
                reasons = [
                    'Incomplete requirements',
                    'Invalid information',
                    'Duplicate registration',
                    'Not eligible',
                    'Other',
                ]
                reason, ok = QInputDialog.getItem(
                    self,
                    'Reject Registration',
                    'Select rejection reason:',
                    reasons,
                    0,
                    False,
                )
                if not ok:
                    return
                reason = (reason or '').strip()
                if not reason:
                    return

                notes = reason
                if reason == 'Other':
                    notes, ok = QInputDialog.getText(self, 'Reject Registration', 'Enter rejection notes:')
                    if not ok:
                        return
                    notes = (notes or '').strip()

                resp = QMessageBox.question(
                    self,
                    'Confirm Reject',
                    f'Reject this registration?\nReason: {notes or reason}',
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                )
                if resp == QMessageBox.StandardButton.Yes:
                    self.controller.reject_registration(rid, notes if notes is not None else '')
                    try:
                        self.registrations = self.controller.registration_model.get_all_registrations(status='Pending') or []
                    except Exception:
                        pass
                    if self.index >= len(self.registrations):
                        self.index = max(0, len(self.registrations) - 1)
                    self._refresh_display()
        except Exception:
            pass
