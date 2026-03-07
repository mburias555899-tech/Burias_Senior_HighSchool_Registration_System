"""Admin Staff Controller
Controller for managing staff (registrar) user accounts.
"""
from model.user_model import UserModel
from datetime import datetime


class AdminStaffController:
    def __init__(self, main_controller=None):
        self.main_controller = main_controller
        self.user_model = UserModel()
        self.view = None
        self._staff = []

    def open_view(self, parent=None):
        from view.admin_staff_view import AdminStaffView

        self.view = AdminStaffView(parent)
        self.view.set_controller(self)

        try:
            self.view.add_btn.clicked.connect(self.add_staff)
        except Exception:
            pass

        self.refresh()
        return self.view

    def refresh(self):
        try:
            users = self.user_model.get_all_users() or []
        except Exception:
            users = []

        # consider only staff/registrars (role match)
        staff = [u for u in users if (u.get('role') or '').upper() in ('REGISTRAR', 'STAFF')]
        # Prefer sorting by registration time (created_at) ascending so
        # the first-registered staff appear first. Fall back to numeric
        # user_id when created_at is missing or unparsable.
        def _created_key(u):
            c = u.get('created_at')
            if c is None:
                # put unknown dates at the end
                return datetime.max
            if isinstance(c, datetime):
                return c
            try:
                # try ISO format first
                return datetime.fromisoformat(str(c))
            except Exception:
                # try common datetime formats
                fmts = ["%Y-%m-%d %H:%M:%S", "%Y-%m-%d"]
                for f in fmts:
                    try:
                        return datetime.strptime(str(c), f)
                    except Exception:
                        pass
            # last resort: sort by user_id numeric
            try:
                return datetime.fromtimestamp(int(u.get('user_id') or 0))
            except Exception:
                return datetime.max

        try:
            staff = sorted(staff, key=_created_key)
        except Exception:
            # if sorting fails, keep original order
            pass
        self._staff = staff
        try:
            self.view.load_staff(staff)
        except Exception:
            pass

    def add_staff(self):
        # show a simple dialog to collect username and password
        try:
            from PyQt6.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QLineEdit, QPushButton, QLabel
            dlg = QDialog(self.view)
            dlg.setWindowTitle('Add Staff')
            layout = QVBoxLayout()
            form = QFormLayout()
            name_input = QLineEdit()
            username = QLineEdit()
            password = QLineEdit()
            password.setEchoMode(password.EchoMode.Password)
            # add a small show/hide toggle for the password
            try:
                from PyQt6.QtWidgets import QWidget, QHBoxLayout
                pw_widget = QWidget()
                pw_layout = QHBoxLayout()
                pw_layout.setContentsMargins(0, 0, 0, 0)
                pw_layout.addWidget(password)
                show_pw_btn = QPushButton('Show')
                show_pw_btn.setCheckable(True)

                def _toggle(checked):
                    try:
                        if checked:
                            password.setEchoMode(password.EchoMode.Normal)
                            show_pw_btn.setText('Hide')
                        else:
                            password.setEchoMode(password.EchoMode.Password)
                            show_pw_btn.setText('Show')
                    except Exception:
                        pass

                show_pw_btn.clicked.connect(_toggle)
                pw_layout.addWidget(show_pw_btn)
                pw_widget.setLayout(pw_layout)
            except Exception:
                pw_widget = password
            # show a plain label for role so there is no dropdown arrow
            role = QLabel('REGISTRAR')
            form.addRow('Name', name_input)
            form.addRow('Username (email)', username)
            # add password input (with toggle) into the form
            form.addRow('Password', pw_widget)
            form.addRow('Role', role)
            layout.addLayout(form)
            btn_row = QVBoxLayout()
            submit = QPushButton('Create')
            cancel = QPushButton('Cancel')
            btn_row.addWidget(submit)
            btn_row.addWidget(cancel)
            layout.addLayout(btn_row)
            dlg.setLayout(layout)

            def _on_cancel():
                try:
                    dlg.reject()
                except Exception:
                    pass

            def _on_create():
                display_name = (name_input.text() or '').strip()
                u = (username.text() or '').strip()
                p = password.text() or ''
                # role is a QLabel in this dialog, read its text
                try:
                    r = role.text()
                except Exception:
                    r = 'REGISTRAR'
                if not u or not p:
                    try:
                        from PyQt6.QtWidgets import QMessageBox
                        QMessageBox.warning(dlg, 'Missing', 'Username and password are required')
                    except Exception:
                        pass
                    return
                try:
                    # Create user first without preallocating staff_code to avoid race conditions.
                    created = self.user_model.create_user(u, p, r, status='ACTIVE', display_name=display_name, staff_code=None)
                    if created:
                        # fetch the created record to get staff_code (if available)
                        try:
                            created_rec = None
                            try:
                                created_rec = self.user_model.get_user_by_username(u)
                            except Exception:
                                created_rec = None

                            # prefer persisted staff_code
                            display_code = None
                            if created_rec and created_rec.get('staff_code'):
                                display_code = created_rec.get('staff_code')
                            else:
                                # allocate and set a staff_code now (after insert) to reduce ordering races
                                try:
                                    next_code = self.user_model.get_next_staff_code()
                                except Exception:
                                    next_code = None
                                if next_code:
                                    try:
                                        target_id = (created_rec.get('user_id') if created_rec and created_rec.get('user_id') else created)
                                        ok = self.user_model.update_staff_code(target_id, next_code)
                                        if ok:
                                            display_code = next_code
                                    except Exception:
                                        display_code = None
                            # ensure display_name was saved; if not and admin provided one, try to set it now
                            try:
                                if display_name and (not created_rec or not created_rec.get('display_name')):
                                    target_id = (created_rec.get('user_id') if created_rec and created_rec.get('user_id') else created)
                                    try:
                                        self.user_model.update_display_name(target_id, display_name)
                                    except Exception:
                                        pass
                            except Exception:
                                pass
                                # fallback to id-based REG if we couldn't compute/set a code
                                if not display_code:
                                    try:
                                        display_code = f"REG-{int(created):03d}"
                                    except Exception:
                                        display_code = None

                            from PyQt6.QtWidgets import QMessageBox
                            if display_code:
                                QMessageBox.information(dlg, 'Created', f'Staff account created ({display_code})')
                            else:
                                QMessageBox.information(dlg, 'Created', f'Staff account created (id={created})')
                        except Exception:
                            pass
                        dlg.accept()
                        self.refresh()
                        return
                    # creation returned falsy: check if username exists to give a helpful message
                    try:
                        existing = self.user_model.get_user_by_username(u)
                        if existing:
                            from PyQt6.QtWidgets import QMessageBox
                            QMessageBox.warning(dlg, 'Error', 'Username already exists')
                            return
                    except Exception:
                        pass
                    # If model recorded a last error, show it to the user for easier debugging
                    try:
                        if getattr(self.user_model, 'last_error', None):
                            from PyQt6.QtWidgets import QMessageBox
                            QMessageBox.warning(dlg, 'Error', f'Failed to create staff account: {self.user_model.last_error}')
                            return
                    except Exception:
                        pass
                except Exception as e:
                    # surface exception message to the user for easier debugging
                    try:
                        from PyQt6.QtWidgets import QMessageBox
                        QMessageBox.warning(dlg, 'Error', f'Failed to create staff account: {e}')
                    except Exception:
                        pass
                    import traceback
                    traceback.print_exc()
                    return
                # generic failure fallback
                try:
                    from PyQt6.QtWidgets import QMessageBox
                    QMessageBox.warning(dlg, 'Error', 'Failed to create staff account')
                except Exception:
                    pass

            submit.clicked.connect(_on_create)
            cancel.clicked.connect(_on_cancel)
            dlg.exec()
        except Exception:
            pass

    def show_staff_detail(self, user):
        try:
            from PyQt6.QtWidgets import QMessageBox
            parent = self.view if self.view is not None else None
            title = f"Staff {user.get('user_id') or ''}"
            lines = [f"Username: {user.get('username') or ''}"]
            lines.append(f"Role: {user.get('role') or ''}")
            lines.append(f"Status: {user.get('status') or ''}")
            try:
                created = user.get('created_at')
                if created is not None:
                    lines.append(f"Created: {created}")
            except Exception:
                pass
            QMessageBox.information(parent, title, "\n".join(lines))
        except Exception:
            pass

    def edit_staff(self, user):
        # simple edit dialog for username and status
        try:
            from PyQt6.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QLineEdit, QPushButton, QComboBox, QMessageBox
            dlg = QDialog(self.view)
            dlg.setWindowTitle('Edit Staff')
            layout = QVBoxLayout()
            form = QFormLayout()
            username = QLineEdit(user.get('username') or '')
            status = QComboBox()
            status.addItems(['ACTIVE', 'INACTIVE'])
            try:
                idx = 0 if (user.get('status') or '').upper() == 'ACTIVE' else 1
                status.setCurrentIndex(idx)
            except Exception:
                pass
            form.addRow('Username', username)
            form.addRow('Status', status)
            layout.addLayout(form)
            btn_row = QVBoxLayout()
            save = QPushButton('Save')
            cancel = QPushButton('Cancel')
            btn_row.addWidget(save)
            btn_row.addWidget(cancel)
            layout.addLayout(btn_row)
            dlg.setLayout(layout)

            def _on_cancel():
                try:
                    dlg.reject()
                except Exception:
                    pass

            def _on_save():
                u = (username.text() or '').strip()
                s = status.currentText()
                try:
                    ok = self.user_model.update_user(user.get('user_id'), username=u if u else None, status=s)
                    if ok:
                        QMessageBox.information(dlg, 'Saved', 'Staff account updated')
                        dlg.accept()
                        self.refresh()
                        return
                except Exception:
                    pass
                QMessageBox.warning(dlg, 'Error', 'Failed to update staff account')

            save.clicked.connect(_on_save)
            cancel.clicked.connect(_on_cancel)
            dlg.exec()
        except Exception:
            pass

    def toggle_staff_status(self, user):
        try:
            uid = user.get('user_id')
            cur = (user.get('status') or '').upper()
            target = 'ACTIVE' if cur != 'ACTIVE' else 'INACTIVE'
            ok = False
            try:
                ok = self.user_model.update_user(uid, status=target)
            except Exception:
                ok = False
            try:
                from PyQt6.QtWidgets import QMessageBox
                if ok:
                    QMessageBox.information(self.view, 'Updated', f'Status set to {target}')
                    self.refresh()
                else:
                    QMessageBox.warning(self.view, 'Error', 'Failed to update status')
            except Exception:
                pass
        except Exception:
            pass

    def reset_password(self, user):
        try:
            from PyQt6.QtWidgets import QMessageBox, QApplication
            parent = self.view if self.view is not None else None
            # Prefer resetting to the staff_code if present (so registrars can use that),
            # otherwise generate a secure random password and show it to the admin.
            new_pw = None
            try:
                sc = user.get('staff_code') or ''
                if sc:
                    new_pw = sc
            except Exception:
                new_pw = None

            if not new_pw:
                try:
                    import secrets, string
                    alphabet = string.ascii_letters + string.digits
                    new_pw = ''.join(secrets.choice(alphabet) for _ in range(10))
                except Exception:
                    # fallback simple random
                    import random, string
                    new_pw = ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(8))

            try:
                success = self.user_model.update_user(user.get('user_id'), password=new_pw)
            except Exception as e:
                success = False
                print(f"Error updating password: {e}")

            try:
                if success:
                    # copy to clipboard and show to admin
                    try:
                        cb = QApplication.clipboard()
                        cb.setText(new_pw)
                        copied = True
                    except Exception:
                        copied = False
                    msg = f"Password reset successfully.\nNew password: {new_pw}"
                    if copied:
                        msg += "\n(The password was copied to the clipboard)"
                    QMessageBox.information(parent, 'Reset', msg)
                else:
                    QMessageBox.warning(parent, 'Error', 'Failed to reset password')
            except Exception:
                pass
        except Exception:
            pass
    def remove_staff(self, user):
        """Delete a staff user after confirmation."""
        try:
            from PyQt6.QtWidgets import QMessageBox
            parent = self.view if self.view is not None else None
            uname = user.get('username') or ''
            uid = user.get('user_id')
            # if user_id is missing, try resolving by username
            if not uid:
                try:
                    rec = self.user_model.get_user_by_username(uname)
                    if rec and rec.get('user_id'):
                        uid = rec.get('user_id')
                except Exception:
                    uid = None
            # Prevent deleting the currently logged-in admin/staff
            try:
                if hasattr(self, 'main_controller') and getattr(self.main_controller, 'user_id', None) == uid:
                    QMessageBox.warning(parent, 'Error', "You cannot remove the currently logged-in account")
                    return
            except Exception:
                pass
            ok = QMessageBox.question(parent, 'Confirm Remove', f"Are you sure you want to remove '{uname}'? This action cannot be undone.", QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if ok != QMessageBox.StandardButton.Yes:
                return
            if not uid:
                QMessageBox.warning(parent, 'Error', 'Unable to determine user id for deletion')
                return
            try:
                print(f"Attempting to delete user_id={uid} username={uname}")
                deleted = self.user_model.delete_user(uid)
                print(f"delete_user returned: {deleted}")
            except Exception as e:
                deleted = False
                print(f"Error deleting user: {e}")

            try:
                if deleted:
                    QMessageBox.information(parent, 'Removed', f"User '{uname}' removed")
                    self.refresh()
                    return

                # If deletion failed, surface the error and offer soft-delete fallback
                err = getattr(self.user_model, 'last_error', None)
                if err:
                    # If it's likely a FK / constraint issue, offer soft-delete
                    fk_keywords = ['foreign key', 'constraint', 'cannot delete', 'a foreign key constraint fails']
                    if any(k.lower() in err.lower() for k in fk_keywords):
                        resp = QMessageBox.question(parent, 'Hard Delete Failed',
                            f"Hard delete failed for '{uname}' due to DB constraints.\nError: {err}\n\nDo you want to perform a soft-delete (mark account inactive and removed)?",
                            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                        if resp == QMessageBox.StandardButton.Yes:
                            try:
                                ok = self.user_model.update_user(uid, status='INACTIVE', role='REMOVED')
                                if ok:
                                    QMessageBox.information(parent, 'Removed (soft)', f"User '{uname}' marked inactive/removed")
                                    self.refresh()
                                else:
                                    QMessageBox.warning(parent, 'Error', f"Soft-delete failed: {getattr(self.user_model, 'last_error', '')}")
                            except Exception as e:
                                QMessageBox.warning(parent, 'Error', f"Soft-delete failed: {e}")
                        else:
                            QMessageBox.information(parent, 'Aborted', 'Remove aborted')
                        return

                # otherwise show generic or specific error
                if err:
                    QMessageBox.warning(parent, 'Error', f"Failed to remove '{uname}': {err}")
                else:
                    QMessageBox.warning(parent, 'Error', f"Failed to remove '{uname}'")
            except Exception:
                pass
        except Exception:
            pass
