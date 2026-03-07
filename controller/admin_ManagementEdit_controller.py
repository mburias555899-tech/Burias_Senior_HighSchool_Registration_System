"""Admin Management Edit Controller (logic-only)
Handles updating a user account when the edit dialog is submitted.
"""


class AdminManagementEditController:
    def __init__(self, parent_sm_controller, view, user):
        self.parent = parent_sm_controller
        self.view = view
        self.user = user or {}
        self.last_updated = None

        # wire submit
        try:
            self.view.submit_btn.clicked.connect(self.handle_submit)
        except Exception:
            pass

    def handle_submit(self):
        data = self.view.get_form_data()
        user_id = self.user.get("user_id")
        # Treat the masked placeholder as "no change" for password
        try:
            pw = data.get("password")
            # Empty password (or None) or the masked placeholder means "no change" —
            # only update when admin types a new password. We use '********' as mask.
            if pw is None or pw == "" or pw == "********":
                data["password"] = None

            ok = self.parent.update_student(user_id, data)
        except Exception:
            ok = False

        if ok:
            self.last_updated = True
            try:
                self.view.accept()
            except Exception:
                try:
                    self.view.close()
                except Exception:
                    pass