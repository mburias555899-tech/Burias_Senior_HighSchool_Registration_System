"""
Compatibility stub: Student Dashboard Controller
Provides a minimal implementation so imports succeed when the full student
controllers/views are not present. This keeps the app from crashing and
prints simple log messages; you can replace with the full implementation later.
"""

class StudentDashboardController:
    def __init__(self, main_controller=None, user_id=None):
        self.main_controller = main_controller
        self.user_id = user_id
        try:
            print(f"StudentDashboardController initialized for user_id={user_id}")
        except Exception:
            pass

    def show(self):
        try:
            print("Student dashboard stub: show() called")
        except Exception:
            pass
