"""
Login Controller
Handles authentication logic and validation
- Validates user credentials
- Communicates between LoginView and UserModel
- No GUI code, no SQL queries
"""

from model.user_model import UserModel
import logging


class LoginController:
    """Handle login business logic and delegate navigation to MainController"""

    def __init__(self, view, main_controller):
        logging.debug("LoginController.__init__ start")
        self.view = view
        self.user_model = UserModel()
        self.main_controller = main_controller
        logging.debug("LoginController.__init__ end")

    def login(self, username, password):
        """Main login handler"""

        # Basic input validation
        if not username or not password:
            self.view.show_error("Please enter username and password")
            return

        # Authenticate via model
        result = self.user_model.authenticate(username, password)

        if not result:
            self.view.show_error("Invalid username or password")
            return

        if "error" in result:
            code = result["error"]
            if code == "NOT_FOUND":
                self.view.show_error("Account does not exist")
            elif code == "INVALID_PASSWORD":
                self.view.show_error("Incorrect password")
            elif code == "INACTIVE":
                self.view.show_error("Your account is inactive. Contact registrar.")
            else:
                self.view.show_error("Login failed")
            return

        # Successful login — navigate via main controller
        user_id = result.get("user_id")
        role = result.get("role")

        # Normalize role comparisons to be case-insensitive because DB may store
        # roles in different letter-casing (e.g. 'REGISTRAR').
        role_norm = (role or "").strip().lower()

        # Delegate navigation to main controller based on normalized role
        try:
            if role_norm == "admin":
                self.main_controller.show_admin_dashboard(user_id)
                self.view.show_success("Welcome, Admin")
            elif role_norm == "registrar":
                self.main_controller.show_registrar_dashboard(user_id)
                # explicitly show Registrar welcome
                self.view.show_success("Welcome, Registrar")
            elif role_norm == "student":
                # For students, do not display the welcome popup (remove "Welcome, Student")
                self.main_controller.show_student_dashboard(user_id)
            else:
                self.view.show_error("Unknown user role")
        except Exception:
            # If dashboard creation fails, show the traceback in the login view
            import traceback
            tb = traceback.format_exc()
            try:
                self.view.show_error(f"Failed to open dashboard:\n{tb}")
            except Exception:
                # Fallback to printing if view not usable
                print("Failed to open dashboard:")
                print(tb)
