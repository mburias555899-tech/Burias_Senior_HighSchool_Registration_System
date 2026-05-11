"""
Login View - Matching Sample UI Design
View Layer - PyQt6 UI for login window
"""

from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QLineEdit, QPushButton, QMessageBox, QFrame, QApplication, QGraphicsDropShadowEffect)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QPixmap, QIcon, QColor
import os
import logging


class LoginView(QMainWindow):
    """Login window UI matching sample design"""

    def __init__(self):
        logging.debug("LoginView.__init__ start")
        super().__init__()
        self.error_label = None
        self.login_button = None
        self.controller = None
        try:
            logging.debug("LoginView.init_ui start")
            self.init_ui()
            logging.debug("LoginView.init_ui end")
        except Exception:
            logging.exception("LoginView.init_ui failed")
        try:
            self.apply_styles()
        except Exception:
            logging.exception("LoginView.apply_styles failed")
        logging.debug("LoginView.__init__ end")

    def set_controller(self, controller):
        """Set the controller for this view"""
        self.controller = controller

    def init_ui(self):
        """Initialize the UI components"""
        self.setWindowTitle("SHS Registration System")
        # allow resizing and provide an initial size
        self.resize(1200, 700)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Left side - Logo and branding
        left_panel = QWidget()
        left_panel.setObjectName("leftPanel")
        left_panel.setFixedWidth(500)

        left_layout = QVBoxLayout()
        left_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.setContentsMargins(50, 50, 50, 50)

        # Logo section
        logo_container = QFrame()
        logo_container.setObjectName("logoContainer")
        logo_container.setFixedSize(350, 350)

        logo_layout = QVBoxLayout()
        logo_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        logo_path = "EduReg logo.png"
        if os.path.exists(logo_path):
            logo_label = QLabel()
            pixmap = QPixmap(logo_path)
            scaled_pixmap = pixmap.scaled(250, 250, Qt.AspectRatioMode.KeepAspectRatio,
                                          Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(scaled_pixmap)
            logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            logo_layout.addWidget(logo_label)

        logo_container.setLayout(logo_layout)
        left_layout.addWidget(logo_container)
        # App title below logo
        title_label = QLabel("EduReg")
        title_label.setObjectName("titleLabel")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setFont(QFont("Segoe UI", 36, QFont.Weight.DemiBold))
        title_label.setStyleSheet("color: #000000;")
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(12)
        shadow.setOffset(0, 3)
        shadow.setColor(QColor(0, 0, 0, 100))
        title_label.setGraphicsEffect(shadow)
        left_layout.addWidget(title_label)
        left_layout.addSpacing(10)

        left_panel.setLayout(left_layout)
        main_layout.addWidget(left_panel)

        # Right side - Login form
        right_panel = QWidget()
        right_panel.setObjectName("rightPanel")

        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(80, 40, 80, 40)
        right_layout.setSpacing(20)

        right_layout.addSpacing(20)  # reduce top gap so Welcome appears higher

        # Top header with logo and welcome
        header_layout = QHBoxLayout()
        header_layout.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        header_layout.setSpacing(10)


        # header: welcome text (hidden)
        welcome_label = QLabel("")
        welcome_label.setObjectName("welcomeLabel")
        welcome_label.setStyleSheet("font-size:28px; font-weight:bold;")
        header_layout.addWidget(welcome_label)
        header_layout.addStretch()

        right_layout.addLayout(header_layout)
        right_layout.addSpacing(0)
        welcome_label.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        # Large welcome text placed above the instruction
        welcome_big = QLabel("Welcome")
        welcome_big.setObjectName("welcomeBig")
        welcome_big.setStyleSheet("font-size:32px; font-weight:bold;")
        # left-align the welcome header to match layout requirements
        welcome_big.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        right_layout.addWidget(welcome_big, alignment=Qt.AlignmentFlag.AlignLeft)
        right_layout.addSpacing(5)

        # Form instruction
        instruction_label = QLabel("Please enter your details")
        instruction_label.setObjectName("instructionLabel")
        right_layout.addWidget(instruction_label)
        right_layout.addSpacing(20)

        # Email field (used as username)
        email_label = QLabel("Email")
        email_label.setObjectName("fieldLabel")
        right_layout.addWidget(email_label)

        self.email_input = QLineEdit()
        self.email_input.setObjectName("underlineInput")
        self.email_input.setPlaceholderText("")
        right_layout.addWidget(self.email_input)
        right_layout.addSpacing(15)

        # Password field
        password_label = QLabel("Password")
        password_label.setObjectName("fieldLabel")
        right_layout.addWidget(password_label)

        password_container = QHBoxLayout()
        password_container.setSpacing(0)

        self.password_input = QLineEdit()
        self.password_input.setObjectName("underlineInput")
        self.password_input.setPlaceholderText("")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        password_container.addWidget(self.password_input)

        # Password visibility toggle using icons (fallback to emoji)
        self.show_password_btn = QPushButton()
        self.show_password_btn.setObjectName("eyeButton")
        self.show_password_btn.setFixedSize(40, 40)
        self.show_password_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.show_password_btn.setFlat(True)
        # try load SVG icons from assets
        eye_path = os.path.join("assets", "eye.svg")
        eye_slash_path = os.path.join("assets", "eye-slash.svg")
        if os.path.exists(eye_path) and os.path.exists(eye_slash_path):
            try:
                # load as pixmap and scale to ensure the SVG (or PNG) renders fully
                pix = QPixmap(eye_path)
                pix_slash = QPixmap(eye_slash_path)
                if not pix.isNull() and not pix_slash.isNull():
                    pix = pix.scaled(28, 28, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                    pix_slash = pix_slash.scaled(28, 28, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                    self._eye_icon = QIcon(pix)
                    self._eye_slash_icon = QIcon(pix_slash)
                    self.show_password_btn.setIcon(self._eye_slash_icon)
                    self.show_password_btn.setIconSize(QSize(28, 28))
                    self.show_password_btn.setText("")
                else:
                    # fallback emoji when pixmap failed
                    self.show_password_btn.setText("🚫👁")
            except Exception:
                # fallback emoji
                self.show_password_btn.setText("🚫👁")
        else:
            # fallback emoji when assets missing
            self.show_password_btn.setText("🚫👁")

        self.show_password_btn.clicked.connect(self.toggle_password_visibility)
        password_container.addWidget(self.show_password_btn)
        password_container.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        right_layout.addLayout(password_container)
        right_layout.setSpacing(10)

        # Error message label (UX feedback)
        self.error_label = QLabel("")
        self.error_label.setObjectName("errorLabel")
        self.error_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.error_label.setWordWrap(True)
        right_layout.addWidget(self.error_label)

        # (forgot password removed)

        # Login button
        self.login_button = QPushButton("Log In")
        self.login_button.setObjectName("loginButton")
        self.login_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.login_button.clicked.connect(self.handle_login)
        right_layout.addWidget(self.login_button)

        # Sign Up button removed per request

        right_layout.addStretch()

        # (help link removed)

        right_panel.setLayout(right_layout)
        main_layout.addWidget(right_panel)

        central_widget.setLayout(main_layout)

        # Enter key support
        self.password_input.returnPressed.connect(self.handle_login)
        self.email_input.returnPressed.connect(self.handle_login)

        # start maximized but remain resizable
        try:
            self.showMaximized()
        except Exception:
            # fallback to centering if maximize not possible
            try:
                self.center_window()
            except Exception:
                pass

    def apply_styles(self):
        """Apply styles matching sample UI"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }

            #leftPanel {
                background-color: #f5f5f5;
            }

            #logoContainer {
                background-color: #c4c4c4;
                border-radius: 175px;
            }

            #titleLabel {
                font-family: 'Segoe UI', Arial;
                font-size: 32px;
                font-weight: bold;
                color: #000000;
                margin-top: 30px;
            }

            #subtitleLabel {
                font-family: 'Segoe UI', Arial;
                font-size: 14px;
                color: #000000;
                margin-top: 5px;
            }

            #rightPanel {
                background-color: #ffffff;
            }

            #welcomeLabel {
                font-family: 'Segoe UI', Arial;
                font-size: 18px;
                color: #000000;
                margin-left: 15px;
            }

            #instructionLabel {
                font-family: 'Segoe UI', Arial;
                font-size: 13px;
                color: #666666;
            }

            #fieldLabel {
                font-family: 'Segoe UI', Arial;
                font-size: 16px;
                font-weight: 500;
                color: #000000;
                margin-bottom: 5px;
            }

            #underlineInput {
                border: none;
                border-bottom: 2px solid #cccccc;
                background-color: transparent;
                font-size: 16px;
                padding: 8px 2px;
                color: #000000;
            }

            #underlineInput {
                border: none;
                border-bottom: 2px solid #cccccc;
                background-color: transparent;
                font-size: 16px;
                padding: 10px 2px;
                color: #000000;
            }
            
            #underlineInput:focus {
                border-bottom: 2px solid #2d2d2d;
            }


            #eyeButton {
                border: none;
                background-color: transparent;
                font-size: 16px;
                margin-left: 10px;
            }

            #forgotLabel {
                font-family: 'Segoe UI', Arial;
                font-size: 13px;
                color: #666666;
            }

            #forgotLabel:hover {
                color: #000000;
            }

            #loginButton {
                background-color: #2d2d2d;
                color: white;
                border: none;
                border-radius: 25px;
                padding: 15px;
                font-family: 'Segoe UI', Arial;
                font-size: 16px;
                font-weight: bold;
            }

            #loginButton:hover {
                background-color: #1a1a1a;
            }

            #loginButton:pressed {
                background-color: #000000;
            }

            #emailButton {
                background-color: #e8e8e8;
                color: #000000;
                border: none;
                border-radius: 25px;
                padding: 15px;
                font-family: 'Segoe UI', Arial;
                font-size: 16px;
                font-weight: 500;
            }

            #emailButton:hover {
                background-color: #d8d8d8;
            }

            #helpLabel {
                font-family: 'Segoe UI', Arial;
                font-size: 14px;
                color: #000000;
                font-weight: 500;
            }

            #helpLabel:hover {
                text-decoration: underline;
            }
            
            #errorLabel {
                color: #d32f2f;
                font-family: 'Segoe UI', Arial;
                font-size: 12px;
                margin-top: 5px;
                margin-bottom: 10px;
            }

        """)

    def toggle_password_visibility(self):
        """Toggle password visibility"""
        if self.password_input.echoMode() == QLineEdit.EchoMode.Password:
            # currently hidden -> show password and display open-eye icon
            self.password_input.setEchoMode(QLineEdit.EchoMode.Normal)
            try:
                if hasattr(self, '_eye_icon'):
                    self.show_password_btn.setIcon(self._eye_icon)
                else:
                    self.show_password_btn.setText("👁")
            except Exception:
                pass
        else:
            # currently visible -> hide password and display slashed-eye icon
            self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
            try:
                if hasattr(self, '_eye_slash_icon'):
                    self.show_password_btn.setIcon(self._eye_slash_icon)
                else:
                    self.show_password_btn.setText("🚫👁")
            except Exception:
                pass

    def center_window(self):
        """Center the window on screen"""
        from PyQt6.QtWidgets import QApplication
        screen = QApplication.primaryScreen().geometry()
        window = self.geometry()
        self.move((screen.width() - window.width()) // 2, (screen.height() - window.height()) // 2)

    def open_register(self):
        """Open the registration popup form."""
        try:
            from controller.registration_form_controller import RegistrationFormController
            main_ctrl = None
            if self.controller and hasattr(self.controller, 'main_controller'):
                main_ctrl = getattr(self.controller, 'main_controller')
            ctrl = RegistrationFormController(main_controller=main_ctrl)
            dlg = ctrl.open_view(parent=self)
            # If the view is a QDialog, exec it; otherwise show maximized
            try:
                dlg.exec()
            except Exception:
                try:
                    dlg.showMaximized()
                except Exception:
                    dlg.show()
        except Exception as e:
            try:
                QMessageBox.critical(self, "Error", f"Failed to open registration form:\n{e}")
            except Exception:
                print("Failed to open registration form:", e)

    def open_signup(self):
        """Open the Sign Up popup form using SignupController."""
        try:
            from controller.signup_controller import SignupController
            main_ctrl = None
            if self.controller and hasattr(self.controller, 'main_controller'):
                main_ctrl = getattr(self.controller, 'main_controller')
            ctrl = SignupController(main_controller=main_ctrl)
            dlg = ctrl.open_view(parent=self)
            try:
                dlg.exec()
            except Exception:
                try:
                    dlg.showMaximized()
                except Exception:
                    dlg.show()
        except Exception as e:
            try:
                QMessageBox.critical(self, "Error", f"Failed to open sign up form:\n{e}")
            except Exception:
                print("Failed to open sign up form:", e)

    def handle_login(self):
        """Handle login button click with UX improvements"""

        # Clear previous error
        self.error_label.setText("")

        # Validate inputs (real-time UX)
        if not self.validate_inputs():
            self.error_label.setText("Please enter both username and password.")
            return

        username = self.email_input.text().strip()
        password = self.password_input.text().strip()

        # Loading state
        self.login_button.setEnabled(False)
        self.login_button.setText("Signing in...")
        QApplication.processEvents()

        # Call controller
        if self.controller:
            self.controller.login(username, password)

        # Restore button (in case controller doesn't)
        self.login_button.setEnabled(True)
        self.login_button.setText("Log In")

    def show_error(self, message):
        """Show error message"""
        QMessageBox.critical(self, "Error", message)

    def show_success(self, message):
        """Show success/info message"""
        QMessageBox.information(self, "Info", message)

    def clear_fields(self):
        """Clear input fields"""
        # username field was replaced by email_input
        try:
            self.email_input.clear()
        except Exception:
            pass
        self.password_input.clear()
        self.login_button.setEnabled(True)
        self.login_button.setText("Log In")

    def validate_inputs(self):
        valid = True

        for field in [self.email_input, self.password_input]:
            if not field.text().strip():
                field.setStyleSheet(
                    "border-bottom: 2px solid #d32f2f;"
                )
                valid = False
            else:
                field.setStyleSheet("")  # reset

        return valid
