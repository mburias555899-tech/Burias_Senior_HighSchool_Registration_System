"""Admin Management Edit View (UI only)
"""
import os
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QLineEdit, QPushButton, QHBoxLayout, QComboBox, QLabel, QWidget
from PyQt6.QtGui import QIcon


class AdminManagementEditView(QDialog):
    def __init__(self, user):
        super().__init__()
        self.user = user or {}
        self.setWindowTitle("Edit Account")
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        form_layout = QFormLayout()

        self.email_input = QLineEdit(self.user.get("username") or "")
        form_layout.addRow("Email", self.email_input)

        self.role_label = QLabel(str(self.user.get("role") or "STUDENT"))
        form_layout.addRow("Role", self.role_label)

        self.status_input = QComboBox()
        self.status_input.addItems(["ACTIVE", "INACTIVE"])
        current_status = (self.user.get("status") or "ACTIVE").upper()
        try:
            idx = 0 if current_status == "ACTIVE" else 1
            self.status_input.setCurrentIndex(idx)
        except Exception:
            pass
        form_layout.addRow("Status", self.status_input)

        layout.addLayout(form_layout)

        btn_layout = QHBoxLayout()
        self.submit_btn = QPushButton("Save")
        self.cancel_btn = QPushButton("Cancel")
        btn_layout.addWidget(self.submit_btn)
        btn_layout.addWidget(self.cancel_btn)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

        # UI-level wiring
        self.cancel_btn.clicked.connect(self.reject)

    def get_form_data(self):
        return {
            "email": self.email_input.text().strip() or None,
            "status": self.status_input.currentText()
        }
