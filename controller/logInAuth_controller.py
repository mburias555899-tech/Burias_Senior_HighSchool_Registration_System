"""
Authentication Controller
Controller Layer - Handles authentication and login flow
"""

from model.user_model import UserModel


class AuthController:
    """Handles authentication logic"""

    def __init__(self, login_view):
        self.login_view = login_view
        self.user_model = UserModel()
        self.current_user = None

    def login(self, username, password):
        """Authenticate user"""
        result = self.user_model.authenticate(username, password)

        # Database error
        if result is None:
            self.login_view.show_error("System error. Please try again later.")
            return None

        # Known authentication errors
        if isinstance(result, dict) and "error" in result:
            error_code = result["error"]

            if error_code == "NOT_FOUND":
                self.login_view.show_error("Account not found.")
            elif error_code == "INACTIVE":
                self.login_view.show_error("Account is inactive. Please contact the administrator.")
            elif error_code == "INVALID_PASSWORD":
                self.login_view.show_error("Incorrect password.")
            else:
                self.login_view.show_error("Login failed.")

            return None

        # Successful login
        self.current_user = result
        return result

    def get_current_user(self):
        """Get current logged-in user"""
        return self.current_user
