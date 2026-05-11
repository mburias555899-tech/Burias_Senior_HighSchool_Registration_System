"""Controller for Registrar Add Popup (logic-only)
Handles collecting form data and calling model to create a registration.
✅ FIXED/UPDATED: saves Strand/Track/Year Level into registrations table AFTER create_registration
"""
from typing import Optional
from model.registration_model import RegistrationModel
from model.student_model import StudentModel
from model.user_model import UserModel
from datetime import date
import secrets
from PyQt6.QtWidgets import QMessageBox


class RegistrarRegAddPopupController:
    def __init__(self, parent_controller, user_id: Optional[int] = None):
        self.parent_controller = parent_controller

        # ✅ FIX: if user_id not explicitly provided, inherit from parent controller
        if user_id is None:
            try:
                user_id = getattr(parent_controller, 'user_id', None)
            except Exception:
                user_id = None

        self.user_id = user_id
        self.registration_model = RegistrationModel()
        self.view = None
        # simple reentrancy guard to avoid double-submit/race conditions
        self._submitting = False

    def open_view(self, parent=None):
        from view.registrar_RegAddPopUP_view import RegistrarRegAddPopupView

        self.view = RegistrarRegAddPopupView(parent)
        self.view.set_controller(self)
        return self.view

    def submit(self, data: dict):
        """Receive form data dict and attempt to create registration via model."""
        try:
            # prevent re-entrant submissions
            if self._submitting:
                return False
            self._submitting = True

            # 1) Lookup the user by the provided email (student should have signed up)
            user_model = UserModel()
            email = data.get('email')
            if not email:
                try:
                    if self.view:
                        QMessageBox.warning(self.view, 'Error', 'Email is required.')
                    elif self.parent_controller and getattr(self.parent_controller, 'view', None):
                        QMessageBox.warning(self.parent_controller.view, 'Error', 'Email is required.')
                except Exception:
                    pass
                return False

            found_user = user_model.get_user_by_username(email)
            created_user_id = None
            if not found_user:
                # Create a minimal user account automatically so registrar can add registration
                try:
                    temp_password = secrets.token_urlsafe(8)
                    # default role for students
                    new_user_id = user_model.create_user(email, temp_password, role='student', status='ACTIVE')
                    if not new_user_id:
                        try:
                            if self.view:
                                QMessageBox.warning(self.view, 'Error', 'Failed to create user account for provided email.')
                            elif self.parent_controller and getattr(self.parent_controller, 'view', None):
                                QMessageBox.warning(self.parent_controller.view, 'Error', 'Failed to create user account for provided email.')
                        except Exception:
                            pass
                        return False
                    created_user_id = new_user_id
                except Exception:
                    try:
                        if self.view:
                            QMessageBox.warning(self.view, 'Error', 'Failed to create user account for provided email.')
                        elif self.parent_controller and getattr(self.parent_controller, 'view', None):
                            QMessageBox.warning(self.parent_controller.view, 'Error', 'Failed to create user account for provided email.')
                    except Exception:
                        pass
                    return False
            else:
                created_user_id = found_user.get('user_id') or found_user.get('id')

            # compute age from birth_date string (ISO) if provided
            try:
                birth_str = data.get('birth_date')
                if birth_str:
                    try:
                        dob = date.fromisoformat(birth_str)
                        today = date.today()
                        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
                        # store computed age back into data so update_student can use it
                        data['age'] = age
                    except Exception:
                        pass
            except Exception:
                pass

            # 2) Find existing student linked to this user/email, or create one
            student_model = StudentModel()
            student_id = None
            try:
                existing = None
                try:
                    existing = student_model.get_student_by_user_id(created_user_id)
                except Exception:
                    existing = None
                if not existing:
                    try:
                        existing = student_model.get_student_by_email(email)
                    except Exception:
                        existing = None

                if existing and existing.get('student_id'):
                    student_id = existing.get('student_id')
                else:
                    # double-check immediately before creating to avoid race duplicates
                    try:
                        by_email = student_model.get_student_by_email(email)
                        if by_email and by_email.get('student_id'):
                            student_id = by_email.get('student_id')
                        else:
                            student_id = student_model.create_student(
                                created_user_id,
                                data.get('first_name'),
                                data.get('last_name'),
                                data.get('email'),
                                phone=data.get('phone'),
                                address=data.get('address'),
                                birth_date=data.get('birth_date'),
                                gender=data.get('gender'),
                                lrn=data.get('lrn')
                            )
                    except Exception:
                        # fallback to direct create if re-check fails
                        student_id = student_model.create_student(
                            created_user_id,
                            data.get('first_name'),
                            data.get('last_name'),
                            data.get('email'),
                            phone=data.get('phone'),
                            address=data.get('address'),
                            birth_date=data.get('birth_date'),
                            gender=data.get('gender'),
                            lrn=data.get('lrn')
                        )
            except Exception:
                student_id = None

            if not student_id:
                if self.parent_controller and getattr(self.parent_controller, 'view', None):
                    self.parent_controller.view.show_error('Failed to create or locate student record.')
                return False

            # Ensure the student record contains any additional fields submitted
            try:
                profile_updates = {}
                # Only add values that are non-empty (don't overwrite with blank strings)
                for key in (
                    'lrn', 'age', 'birth_date', 'gender', 'phone', 'address',
                    'first_name', 'middle_name', 'last_name',
                    'guardian_name', 'guardian_phone'
                ):
                    v = data.get(key)
                    if v is not None:
                        sv = str(v).strip()
                        if sv:
                            profile_updates[key] = v
                if profile_updates:
                    try:
                        student_model.update_student(student_id, profile_updates)
                    except Exception:
                        pass
            except Exception:
                pass

            # 3) Create registration for the new student
            registration_date = date.today()
            registration_id = None
            try:
                if hasattr(self.registration_model, 'create_registration'):
                    registration_id = self.registration_model.create_registration(student_id, registration_date)
            except Exception:
                registration_id = None

            if not registration_id:
                if self.parent_controller and getattr(self.parent_controller, 'view', None):
                    self.parent_controller.view.show_error('Failed to create registration record.')
                return False

            # ✅ record who created this registration (best-effort)
            try:
                if hasattr(self.registration_model, 'set_registration_creator'):
                    self.registration_model.set_registration_creator(registration_id, self.user_id)
            except Exception:
                pass

            # ✅✅ IMPORTANT FIX:
            # Save Strand / Track / Year Level INTO registrations table (not students table)
            # This makes the Admin dashboard bar chart correct.
            try:
                if hasattr(self.registration_model, 'update_registration_program'):
                    self.registration_model.update_registration_program(
                        registration_id,
                        strand=data.get('strand'),
                        track=data.get('track'),
                        year_level=data.get('year_level')
                    )
            except Exception:
                pass

            # (Optional) if you still want these saved on student profile too, keep it (won't break)
            try:
                extra = {}
                if data.get('strand') and not str(data.get('strand')).startswith('Select'):
                    extra['strand'] = data.get('strand')
                if data.get('track') and not str(data.get('track')).startswith('Select'):
                    extra['track'] = data.get('track')
                if data.get('year_level') and not str(data.get('year_level')).startswith('Select'):
                    extra['year_level'] = data.get('year_level')
                if extra:
                    try:
                        student_model.update_student(student_id, extra)
                    except Exception:
                        pass
            except Exception:
                pass

            if self.parent_controller and getattr(self.parent_controller, 'view', None):
                try:
                    self.parent_controller.view.show_success('Registration added')
                except Exception:
                    pass

            # After successful creation, navigate to Validation so registrar can approve immediately.
            try:
                pc = self.parent_controller
                host = None
                if pc is not None:
                    # resolve likely host/view
                    host = getattr(pc, 'host', None) or getattr(pc, 'view', None)

                    # 1) if parent controller exposes an embedded helper, prefer it
                    if hasattr(pc, 'open_validation_embedded'):
                        try:
                            pc.open_validation_embedded()
                            return True
                        except Exception:
                            pass

                    # 2) if parent controller can directly show validation, call it
                    if hasattr(pc, 'show_validation'):
                        try:
                            try:
                                pc.show_validation(self.user_id, parent=host)
                            except TypeError:
                                pc.show_validation(self.user_id)
                            return True
                        except Exception:
                            pass

                    # 3) if parent has a main_controller, ask it to show validation
                    mc = getattr(pc, 'main_controller', None)
                    if mc is not None and hasattr(mc, 'show_validation'):
                        try:
                            try:
                                mc.show_validation(self.user_id, parent=host)
                            except TypeError:
                                mc.show_validation(self.user_id)
                            return True
                        except Exception:
                            pass

                # 4) last-resort: try to find a global MainController on the view hierarchy
                try:
                    if getattr(self, 'view', None) is not None:
                        parent_widget = self.view.parent()
                        if parent_widget is not None and hasattr(parent_widget, 'main_controller'):
                            try:
                                mc2 = getattr(parent_widget, 'main_controller')
                                if mc2 and hasattr(mc2, 'show_validation'):
                                    mc2.show_validation(self.user_id)
                                    return True
                            except Exception:
                                pass
                except Exception:
                    pass
            except Exception:
                pass

            return True

        except Exception as e:
            if self.parent_controller and getattr(self.parent_controller, 'view', None):
                self.parent_controller.view.show_error(f'Error adding registration: {e}')
            return False

        finally:
            # release submission lock
            try:
                self._submitting = False
            except Exception:
                pass

    def close(self):
        if self.view:
            try:
                self.view.close()
            except Exception:
                pass