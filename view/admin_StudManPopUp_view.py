"""
Admin Student Management PopUp View (UI only)
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit, QPushButton,
    QHBoxLayout, QComboBox, QLabel, QProgressBar, QWidget
)
from PyQt6.QtCore import Qt
import os
from PyQt6.QtGui import QIcon


class AdminStudManPopUpView(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Add Student Account")
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.setMinimumSize(480, 160)
        form_layout = QFormLayout()

        # Simplified Add Student: email + password + status (role is implicit STUDENT)
        self.email_input = QLineEdit()

        # password input with eye toggle
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(self.password_input.EchoMode.Password)

        pw_widget = QWidget()
        pw_layout = QHBoxLayout()
        pw_layout.setContentsMargins(0, 0, 0, 0)
        pw_layout.addWidget(self.password_input)

        self.show_pw_btn = QPushButton()
        self.show_pw_btn.setCheckable(True)
        try:
            assets_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'assets'))
            eye_path = os.path.join(assets_dir, 'eye.svg')
            eye_slash_path = os.path.join(assets_dir, 'eye-slash.svg')
            icon_show = QIcon(eye_path) if os.path.exists(eye_path) else None
            icon_hide = QIcon(eye_slash_path) if os.path.exists(eye_slash_path) else None
            if icon_show and not icon_show.isNull():
                self.show_pw_btn.setIcon(icon_show)
            else:
                self.show_pw_btn.setText('Show')
        except Exception:
            try:
                self.show_pw_btn.setText('Show')
            except Exception:
                pass

        def _toggle_pw(checked):
            try:
                if checked:
                    self.password_input.setEchoMode(self.password_input.EchoMode.Normal)
                    try:
                        if icon_hide and not icon_hide.isNull():
                            self.show_pw_btn.setIcon(icon_hide)
                        else:
                            self.show_pw_btn.setText('Hide')
                    except Exception:
                        self.show_pw_btn.setText('Hide')
                else:
                    self.password_input.setEchoMode(self.password_input.EchoMode.Password)
                    try:
                        if icon_show and not icon_show.isNull():
                            self.show_pw_btn.setIcon(icon_show)
                        else:
                            self.show_pw_btn.setText('Show')
                    except Exception:
                        self.show_pw_btn.setText('Show')
            except Exception:
                pass

        self.show_pw_btn.clicked.connect(_toggle_pw)
        pw_layout.addWidget(self.show_pw_btn)
        pw_widget.setLayout(pw_layout)

        # Status dropdown only
        self.status_input = QComboBox()
        self.status_input.addItems(["ACTIVE", "INACTIVE"]) 

        form_layout.addRow("Email", self.email_input)
        form_layout.addRow("Password", pw_widget)
        form_layout.addRow("Status", self.status_input)

        layout.addLayout(form_layout)

        btn_layout = QHBoxLayout()
        self.submit_btn = QPushButton("Save")
        self.cancel_btn = QPushButton("Cancel")
        # Progress indicator (indeterminate) shown while background work runs
        self._progress = QProgressBar()
        self._progress.setRange(0, 0)
        self._progress.setFixedHeight(12)
        self._progress.setVisible(False)

        btn_layout.addStretch()
        btn_layout.addWidget(self.submit_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)

        # place progress under buttons for visibility
        layout.addWidget(self._progress)

        self.setLayout(layout)

        # Basic connections kept at view-level (UI-only): controller will wire actions.
        self.cancel_btn.clicked.connect(self.reject)

    def get_form_data(self):
        return {
            'email': self.email_input.text().strip() or None,
            'password': self.password_input.text() or None,
            'status': self.status_input.currentText()
        }

    def show_progress(self, show: bool):
        try:
            self._progress.setVisible(bool(show))
        except Exception:
            pass
