"""
Compatibility stub: Student Controller
Minimal placeholder so `from controller.student_controller import StudentController`
succeeds. Replace with real logic as needed.
"""

class StudentController:
    def __init__(self, main_controller=None, user_id=None):
        self.main_controller = main_controller
        self.user_id = user_id
        try:
            print(f"StudentController initialized for user_id={user_id}")
        except Exception:
            pass

    def show_profile(self):
        try:
            print("StudentController stub: show_profile() called")
        except Exception:
            pass
