"""
Admin Student Management Controller (repurposed for account management)
Controller-only: handles add account, list accounts, delete and update via UserModel.
"""
from model.user_model import UserModel


class AdminStudentManagementController:
    """Controller for admin account management (student accounts)

    Note: to minimize changes across the codebase, public method names
    such as `get_all_students_for_view` and `load_students` remain used
    by the views/controllers that embed this module.
    """

    def __init__(self, main_controller):
        self.main_controller = main_controller
        self.user_model = UserModel()

    def add_student(self, data: dict):
        """Create a new student account.

        Expected data keys: `email` (username), `password`.
        Role is fixed to 'student' and status is fixed to 'ACTIVE' when creating.
        Returns a user dict on success or None on failure.
        """
        username = (data.get("email") or "").strip()
        password = data.get("password") or ""

        if not username or not password:
            raise ValueError("Email and password are required")

        created_id = self.user_model.create_user(username, password, role="STUDENT", status="ACTIVE")
        if not created_id:
            return None

        # Refresh parent controller data (dashboard, charts) when a new student is created
        try:
            if hasattr(self, 'main_controller') and self.main_controller is not None and hasattr(self.main_controller, 'load_all_data'):
                try:
                    self.main_controller.load_all_data()
                except Exception:
                    pass
        except Exception:
            pass

        return {
            "user_id": created_id,
            "username": username,
            "role": "STUDENT",
            "status": "ACTIVE"
        }

    def get_all_students_for_view(self):
        """Return a list of user dicts suitable for the view."""
        try:
            users = self.user_model.get_all_users() or []
        except Exception:
            users = []

        normalized = []
        for u in users:
            # Only include users whose role is student (case-insensitive).
            try:
                role_val = (u.get('role') or '').strip().lower()
            except Exception:
                role_val = ''
            if role_val and role_val != 'student':
                continue
            # derive a student_code for display (prefer existing, else STU-### from user_id)
            stu_code = u.get('student_code') or None
            if not stu_code:
                try:
                    uid = u.get('user_id')
                    if uid is None:
                        stu_code = ''
                    else:
                        stu_code = f"STU-{int(uid):03d}"
                except Exception:
                    stu_code = str(u.get('user_id') or '')

            normalized.append({
                "user_id": u.get("user_id"),
                "username": u.get("username"),
                "role": u.get("role"),
                "status": u.get("status"),
                "created_at": u.get("created_at"),
                "student_code": stu_code
            })

        return normalized

    def delete_student(self, user_id):
        """Archive (soft-delete) a user account by `user_id`.

        This marks the user as inactive instead of removing the DB row so the
        account can be restored later. Returns True on success.
        """
        try:
            ok = self.user_model.update_user(user_id, status='INACTIVE')
            # refresh parent controller data if operation succeeded
            if ok:
                try:
                    if hasattr(self, 'main_controller') and self.main_controller is not None and hasattr(self.main_controller, 'load_all_data'):
                        try:
                            self.main_controller.load_all_data()
                        except Exception:
                            pass
                except Exception:
                    pass
            return ok
        except Exception:
            return False

    def update_student(self, user_id, data: dict):
        """Update user account fields. data may include `username`, `password`, `status`.
        Role is not expected to change here.
        Returns True on success.
        """
        try:
            ok = self.user_model.update_user(
                user_id,
                username=data.get("email"),
                password=data.get("password") if data.get("password") else None,
                status=data.get("status")
            )
            # refresh parent controller data if update succeeded
            if ok:
                try:
                    if hasattr(self, 'main_controller') and self.main_controller is not None and hasattr(self.main_controller, 'load_all_data'):
                        try:
                            self.main_controller.load_all_data()
                        except Exception:
                            pass
                except Exception:
                    pass
            return ok
        except Exception:
            return False

    def open_add_popup(self, parent_view=None):
        """Open the add-account popup and refresh parent view on success."""
        try:
            from view.admin_StudManPopUp_view import AdminStudManPopUpView
            from controller.admin_StudManPopUp_controller import AdminStudManPopUpController

            dialog = AdminStudManPopUpView()
            popup_ctrl = AdminStudManPopUpController(self, dialog)

            result = dialog.exec()
            if getattr(popup_ctrl, "last_added", None):
                view_to_refresh = parent_view if parent_view is not None else getattr(self, "view", None)
                if view_to_refresh and hasattr(view_to_refresh, "load_students"):
                    accounts = self.get_all_students_for_view()
                    view_to_refresh.load_students(accounts)
                return popup_ctrl.last_added
            return None
        except Exception:
            import traceback
            traceback.print_exc()
            return None

    def open_edit_popup(self, user, parent_view=None):
        """Open the edit-account popup for `user` (dict with user_id)."""
        try:
            from view.admin_ManagementEdit_view import AdminManagementEditView
            from controller.admin_ManagementEdit_controller import AdminManagementEditController

            dialog = AdminManagementEditView(user)
            edit_ctrl = AdminManagementEditController(self, dialog, user)

            result = dialog.exec()
            if getattr(edit_ctrl, "last_updated", None):
                view_to_refresh = parent_view if parent_view is not None else getattr(self, "view", None)
                if view_to_refresh and hasattr(view_to_refresh, "load_students"):
                    accounts = self.get_all_students_for_view()
                    view_to_refresh.load_students(accounts)
                return edit_ctrl.last_updated
            return None
        except Exception:
            import traceback
            traceback.print_exc()
            return None
