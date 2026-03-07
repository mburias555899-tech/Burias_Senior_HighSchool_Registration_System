"""Controller for Registrar Edit Popup (logic-only)
Loads existing registration data and updates via model.
"""
from typing import Optional
from datetime import date
from model.registration_model import RegistrationModel
from model.student_model import StudentModel


class RegistrarRegEditController:
    def __init__(self, parent_controller, registration_id, user_id: Optional[int] = None):
        self.parent_controller = parent_controller
        self.registration_id = registration_id
        self.user_id = user_id
        self.registration_model = RegistrationModel()
        self.student_model = StudentModel()
        self.view = None

    def open_view(self, parent=None):
        from view.registrar_RegEdit_view import RegistrarRegEditView

        self.view = RegistrarRegEditView(parent)
        self.view.set_controller(self)
        # prefill from model
        try:
            data = self.registration_model.get_registration_by_id(self.registration_id)
            if data and hasattr(self.view, 'set_data'):
                self.view.set_data(data)
        except Exception:
            pass
        return self.view

    def submit(self, data: dict):
        try:
            # Prefetch registration to obtain student_id
            reg = None
            try:
                reg = self.registration_model.get_registration_by_id(self.registration_id)
            except Exception:
                reg = None

            if not reg:
                if self.parent_controller and getattr(self.parent_controller, 'view', None):
                    self.parent_controller.view.show_error('Registration not found')
                return False

            # Try to determine the correct student_id. Registrations and students
            # schemas may use different key names; try multiple fallbacks.
            student_id = reg.get('student_id') or reg.get('student_id')
            # if student_id appears missing or invalid, try user_id or email lookup
            student = None
            if student_id:
                try:
                    student = self.student_model.get_student_by_id(student_id)
                except Exception:
                    student = None

            if not student:
                # try by user_id if present
                user_id = reg.get('user_id') or reg.get('registrar_id') or reg.get('student_user_id')
                if user_id:
                    try:
                        student = self.student_model.get_student_by_user_id(user_id)
                        if student:
                            student_id = student.get('student_id') or student.get('id')
                    except Exception:
                        student = None

            if not student:
                # try by email
                email = reg.get('email')
                if email:
                    try:
                        student = self.student_model.get_student_by_email(email)
                        if student:
                            student_id = student.get('student_id') or student.get('id')
                    except Exception:
                        student = None

            if not student and not student_id:
                if self.parent_controller and getattr(self.parent_controller, 'view', None):
                    self.parent_controller.view.show_error('Associated student not found')
                return False

            # final sanity check: ensure student exists
            try:
                if not student:
                    student = self.student_model.get_student_by_id(student_id)
            except Exception:
                student = None

            if not student:
                if self.parent_controller and getattr(self.parent_controller, 'view', None):
                    self.parent_controller.view.show_error(f'Associated student not found for id={student_id}')
                return False

            # Compute age from birth_date if provided (age stored, not edited manually)
            try:
                bd = data.get('birth_date')
                if bd:
                    try:
                        dob = date.fromisoformat(str(bd))
                        today = date.today()
                        data['age'] = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
                    except Exception:
                        pass
            except Exception:
                pass

            # Update student record with provided data (only include non-empty values)
            try:
                profile_updates = {}
                for key in ('lrn', 'age', 'birth_date', 'gender', 'phone', 'address', 'first_name', 'middle_name', 'last_name', 'guardian_name', 'guardian_phone', 'strand', 'track', 'year_level'):
                    v = data.get(key)
                    if v is not None:
                        sv = str(v).strip()
                        if sv:
                            profile_updates[key] = v
                if not profile_updates:
                    # nothing to update
                    ok = True
                else:
                    ok = self.student_model.update_student(student_id, profile_updates)
            except Exception as e:
                ok = False
                err = str(e)
                if self.parent_controller and getattr(self.parent_controller, 'view', None):
                    self.parent_controller.view.show_error(f'Error updating registration: {err}')
                return False

            if ok:
                try:
                    if self.parent_controller and getattr(self.parent_controller, 'view', None):
                        self.parent_controller.view.show_success('Registration updated')
                except Exception:
                    pass
                # Ensure listing is refreshed when possible so UI reflects changes immediately
                try:
                    if self.parent_controller and hasattr(self.parent_controller, 'refresh'):
                        self.parent_controller.refresh()
                except Exception:
                    pass
                return True
            else:
                # attempt to show detailed DB error if available
                err_msg = getattr(self.student_model, 'last_error', None)
                if not err_msg:
                    err_msg = 'Failed to update registration'
                if self.parent_controller and getattr(self.parent_controller, 'view', None):
                    self.parent_controller.view.show_error(err_msg)
                return False
        except Exception as e:
            if self.parent_controller and getattr(self.parent_controller, 'view', None):
                self.parent_controller.view.show_error(f'Error updating registration: {e}')
            return False

    def close(self):
        if self.view:
            try:
                self.view.close()
            except Exception:
                pass
