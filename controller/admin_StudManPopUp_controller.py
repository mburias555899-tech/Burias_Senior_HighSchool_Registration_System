"""
Popup controller (logic only) for Admin Student Management Add Student dialog.

This controller adapts the new Add-Student form (profile fields) to the
existing `AdminStudentManagementController.add_student` method which expects
an account creation flow (email+password). Simplified version without threading.
"""

from typing import Optional

class AdminStudManPopUpController:
    def __init__(self, parent_sm_controller, view):
        self.parent = parent_sm_controller
        self.view = view
        self.last_added = None

        # wire view buttons to controller handlers
        # keep connections here (logic) — view remains UI-only
        self.view.submit_btn.clicked.connect(self.handle_submit)

    def handle_submit(self):
        # Collect form data safely
        try:
            data = self.view.get_form_data()
        except Exception as e:
            try:
                self._write_log(f'handle_submit: get_form_data failed: {e}')
            except Exception:
                pass
            try:
                from PyQt6.QtWidgets import QMessageBox
                QMessageBox.critical(self.view, 'Error', f'Failed to read form data: {e}')
            except Exception:
                print('Failed to read form data:', e)
            return

        try:
            self._write_log('handle_submit: clicked')
        except Exception:
            pass

        try:
            # disable submit button
            self.view.submit_btn.setEnabled(False)
            self.view.submit_btn.setText('Saving...')

            try:
                self.view.show_progress(True)
            except Exception:
                pass

            # Process immediately (no threading)
            from PyQt6.QtWidgets import QApplication
            QApplication.processEvents()  # Allow UI to update

            success = self._create_student(data)

            if success:
                try:
                    self.view.accept()
                except Exception:
                    try:
                        self.view.close()
                    except Exception:
                        pass

        except Exception as e:
            import traceback
            traceback.print_exc()

            try:
                from PyQt6.QtWidgets import QMessageBox
                QMessageBox.critical(self.view, 'Error', f'Failed to add student: {e}')
            except Exception:
                print('Failed to show error dialog:', e)

        finally:
            try:
                self.view.show_progress(False)
            except Exception:
                pass

            try:
                self.view.submit_btn.setEnabled(True)
                self.view.submit_btn.setText('Save')
            except Exception:
                pass

    def _create_student(self, data: dict):
        """Create user account, student record and registration."""
        try:
            self._write_log('_create_student: started')

            from model.user_model import UserModel
            from model.student_model import StudentModel
            from model.registration_model import RegistrationModel
            import secrets

            user_model = UserModel()
            student_model = StudentModel()
            registration_model = RegistrationModel()

            email = data.get('email')
            self._write_log(f'_create_student: email={email}')

            if not email:
                raise Exception('Email is required')

            # lookup existing user
            found = user_model.get_user_by_username(email)
            self._write_log(f'_create_student: found_user={bool(found)}')

            password = data.get('password') or None
            status = (data.get('status') or 'ACTIVE').upper()

            if found:
                user_id = found.get('user_id') or found.get('id')
                # if admin provided a password, update the existing user
                if password:
                    try:
                        user_model.update_user(user_id, password=password)
                    except Exception:
                        pass
            else:
                # create a new user with provided password (or a temp one if missing)
                if not password:
                    temp_password = secrets.token_urlsafe(8)
                    password_to_use = temp_password
                else:
                    password_to_use = password

                created = user_model.create_user(email, password_to_use, role='STUDENT', status=status)
                if not created:
                    raise Exception('Failed to create user account')
                user_id = created

            self._write_log(f'_create_student: user_id={user_id}')

            # Check if a student record already exists for this user
            existing_student = student_model.get_student_by_user_id(user_id)
            if existing_student:
                student_id = existing_student.get('student_id')
                self._write_log(f'_create_student: existing_student_id={student_id}')
            else:
                # create student record linked to user_id — we have minimal profile data
                student_id = student_model.create_student(
                    user_id,
                    None,
                    None,
                    email,
                    phone=None,
                    address=None,
                    birth_date=None,
                    gender=None,
                    lrn=None
                )

                # If creation failed, try to find by email (race or duplicate)
                if not student_id:
                    self._write_log('_create_student: create_student returned None, trying lookup by email')
                    maybe = student_model.get_student_by_email(email)
                    if maybe:
                        student_id = maybe.get('student_id')
                        self._write_log(f'_create_student: found student by email student_id={student_id}')

            if not student_id:
                raise Exception('Failed to create student record (no student_id)')

            self._write_log(f'_create_student: student_id={student_id}')

            # create registration for student
            from datetime import date as _date
            registration_id = registration_model.create_registration(student_id, _date.today())
            self._write_log(f'_create_student: registration_id={registration_id}')

            # attempt to save extra profile fields if available
            try:
                extra = {}
                if data.get('strand') and not data.get('strand').startswith('Select'):
                    extra['strand'] = data.get('strand')
                if data.get('track') and not data.get('track').startswith('Select'):
                    extra['track'] = data.get('track')
                if data.get('year_level') and not data.get('year_level').startswith('Select'):
                    extra['year_level'] = data.get('year_level')
                if extra:
                    student_model.update_student(student_id, extra)
            except Exception:
                pass

            # populate last_added with minimal info
            self.last_added = {'user_id': user_id, 'student_id': student_id}
            self._write_log('_create_student: success')

            return True

        except Exception as e:
            import traceback, os
            tb = traceback.format_exc()

            try:
                logs_dir = os.path.join(os.path.dirname(__file__), '..', 'logs')
                logs_dir = os.path.abspath(logs_dir)
                os.makedirs(logs_dir, exist_ok=True)
                log_path = os.path.join(logs_dir, 'admin_add_student_error.log')
                with open(log_path, 'a', encoding='utf-8') as f:
                    f.write('\n---\n')
                    f.write(tb)
            except Exception:
                pass

            raise

    def _write_log(self, msg: str):
        try:
            import os, time
            logs_dir = os.path.join(os.path.dirname(__file__), '..', 'logs')
            logs_dir = os.path.abspath(logs_dir)
            os.makedirs(logs_dir, exist_ok=True)
            log_path = os.path.join(logs_dir, 'admin_add_student_trace.log')
            with open(log_path, 'a', encoding='utf-8') as f:
                f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
        except Exception:
            pass