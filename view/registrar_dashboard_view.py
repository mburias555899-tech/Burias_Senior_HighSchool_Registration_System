"""Registrar Dashboard View (UI-only)
Provides a simple dashboard UI with menu buttons and statistics for Grade 11/12.
This file is UI-only; the controller wires button actions and provides data.
"""
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QFrame
)
from PyQt6.QtGui import QPixmap
import os
from PyQt6.QtCore import Qt, QTimer


class RegistrarDashboardView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.controller = None
        self.init_ui()

    def set_controller(self, controller):
        self.controller = controller

    def init_ui(self):
        # Top-level layout: sidebar + main content
        root = QHBoxLayout()

        # --- Sidebar ---
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sb_layout = QVBoxLayout()
        sb_layout.setContentsMargins(12, 12, 12, 12)
        sb_layout.setSpacing(16)

        # small logo / avatar area (above menu, centered)
        # Logo header (match admin sidebar style)
        header_layout = QHBoxLayout()
        logo_path = "EduReg logo.png"
        if os.path.exists(logo_path):
            logo_label = QLabel()
            pix = QPixmap(logo_path)
            pix = pix.scaled(50, 50, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(pix)
            header_layout.addWidget(logo_label)

        header_layout.addStretch()
        sb_layout.addLayout(header_layout)

        # menu buttons (ordered)
        self.dashboard_btn = QPushButton("Dashboard")
        self.registration_btn = QPushButton("Student Registration")
        self.validation_btn = QPushButton("Registration Validation")
        self.report_btn = QPushButton("Reports")
        self.logout_btn = QPushButton("Logout")

        # add in the exact order desired: Dashboard, Student Registration, Registration Validation, Reports, Logout
        for b in (self.dashboard_btn, self.registration_btn, self.validation_btn, self.report_btn):
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            try:
                b.setFixedHeight(56)
            except Exception:
                pass
            try:
                b.setObjectName("navButton")
            except Exception:
                pass
            sb_layout.addWidget(b)

        # Debug: log button clicks at the view level to ensure UI emits signals
        try:
            def _make_click_logger(name):
                def _log(*_a):
                    print(f"DEBUG: RegistrarDashboardView button clicked: {name}")
                return _log

            try:
                self.dashboard_btn.clicked.connect(_make_click_logger('dashboard'))
            except Exception:
                pass
            try:
                self.registration_btn.clicked.connect(_make_click_logger('registration'))
            except Exception:
                pass
            try:
                self.validation_btn.clicked.connect(_make_click_logger('validation'))
            except Exception:
                pass
            try:
                self.report_btn.clicked.connect(_make_click_logger('reports'))
            except Exception:
                pass
        except Exception:
            pass

        # Logout button placed last and styled separately
        try:
            self.logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            self.logout_btn.setFixedHeight(56)
            self.logout_btn.setObjectName("logoutButton")
        except Exception:
            pass
        sb_layout.addWidget(self.logout_btn)

        # make logout button red
        try:
            self.logout_btn.setObjectName("logoutButton")
            # keep only minimal inline overrides; main CSS controls sizing/spacing
            self.logout_btn.setStyleSheet("border-radius:14px; background:#b71c1c; color:white; text-align:left; padding-left:18px; font-size:15px;")
        except Exception:
            pass

        sb_layout.addStretch()
        sidebar.setLayout(sb_layout)
        sidebar.setFixedWidth(220)

        # --- Main content ---
        # create a content container with a persistent header (logo + title)
        self.content = QFrame()
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(12, 6, 12, 12)
        content_layout.setSpacing(4)
        content_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Persistent header: title/subtitle (logo removed per user request)
        try:
            header_bar = QWidget()
            header_bar_layout = QHBoxLayout()
            header_bar_layout.setContentsMargins(0, 0, 0, 0)
            header_bar_layout.setSpacing(12)

            title_block = QWidget()
            title_layout = QVBoxLayout()
            title_layout.setContentsMargins(0, 0, 0, 0)
            title_layout.setSpacing(2)
            header = QLabel("Registrar Dashboard")
            header.setStyleSheet("font-size:28px; font-weight:700;")
            subtitle = QLabel("Welcome, Registrar")
            subtitle.setStyleSheet("color: #666; margin-top:2px; margin-bottom:2px;")
            title_layout.addWidget(header)
            title_layout.addWidget(subtitle)
            title_block.setLayout(title_layout)

            header_bar_layout.addWidget(title_block)
            header_bar_layout.addStretch()
            header_bar.setLayout(header_bar_layout)
            content_layout.addWidget(header_bar)
        except Exception:
            # fallback to simple header
            header = QLabel("Registrar Dashboard")
            header.setStyleSheet("font-size:28px; font-weight:700;")
            subtitle = QLabel("Welcome, Registrar")
            subtitle.setStyleSheet("color: #666; margin-top:2px; margin-bottom:2px;")
            content_layout.addWidget(header)
            content_layout.addWidget(subtitle)

        # stats row: Active, Inactive, Pending (connected to registrations/users)
        stats_row = QHBoxLayout()
        stats_row.setSpacing(20)

        card_active = self._create_stat_card("Active Students", "0")
        card_inactive = self._create_stat_card("Inactive Students", "0")
        card_pending = self._create_stat_card("Pending Students", "0")

        # keep references to card widgets so controller can wire clicks
        self.card_active = card_active[0]
        self.card_inactive = card_inactive[0]
        self.card_pending = card_pending[0]

        self.active_label = card_active[1]
        self.inactive_label = card_inactive[1]
        self.pending_label = card_pending[1]

        stats_row.addWidget(self.card_active)
        stats_row.addWidget(self.card_inactive)
        stats_row.addWidget(self.card_pending)
        stats_row.addStretch()

        content_layout.addLayout(stats_row)

        # hidden/utility refresh button (controller expects this attribute)
        self.refresh_btn = QPushButton("Refresh")
        self.refresh_btn.setVisible(False)
        content_layout.addWidget(self.refresh_btn)

        # Create a body container to hold the dynamic content that changes when tapping buttons
        self.body_container = QWidget()
        body_layout = QVBoxLayout()
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)
        body_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.body_container.setLayout(body_layout)

        # add the body container after the persistent header
        content_layout.addWidget(self.body_container)

        self.content.setLayout(content_layout)

        # overall layout assembly
        root.addWidget(sidebar)
        root.addWidget(self.content)
        self.setLayout(root)
        # Start maximized only when shown as a standalone window (parent is None).
        # Use a single-shot timer to avoid maximizing before the window is properly shown.
        try:
            if self.parent() is None:
                try:
                    QTimer.singleShot(0, lambda: (self.showMaximized() if hasattr(self, 'showMaximized') else None))
                except Exception:
                    try:
                        self.showMaximized()
                    except Exception:
                        pass
        except Exception:
            pass

        # apply same button styles as admin for consistent UI
        # apply same button styles as admin for consistent UI (capsule look, larger font & spacing)
        try:
            self.setStyleSheet('''
                #sidebar { background-color: #f5f5f5; }
                #navButton {
                    background-color: #c4c4c4;
                    border: none;
                    border-radius: 14px;
                    padding: 14px 18px;
                    font-size: 15px;
                    font-weight: 500;
                    color: #000000;
                    text-align: left;
                    min-height: 56px;
                    margin-bottom: 16px;
                }
                #navButton:hover { background-color: #bdbdbd; }
                #logoutButton {
                    background-color: #b71c1c;
                    color: white;
                    border: none;
                    border-radius: 14px;
                    padding: 14px 18px;
                    text-align: left;
                    font-size: 15px;
                    min-height: 56px;
                    margin-top: 20px;
                    margin-bottom: 0px;
                }
                #logoutButton:hover { background-color: #8e0000; }
            ''')
        except Exception:
            pass

    def set_main_content(self, widget):
        """Replace the main content area with the provided widget."""
        try:
            # If we have a body_container, replace its contents only so the header/logo stays visible
            if hasattr(self, 'body_container') and getattr(self, 'body_container') is not None:
                try:
                    bl = self.body_container.layout()
                    # clear existing items
                    while bl.count():
                        item = bl.takeAt(0)
                        w = item.widget()
                        if w is not None:
                            try:
                                w.setParent(None)
                            except Exception:
                                pass
                    # If widget is None, treat as a request to restore header-only body (no embedded content)
                    if widget is None:
                        return

                    # If caller passed a full view (which may include its own sidebar), prefer embedding
                    # the view's inner content area to avoid nested sidebars. Try common attribute names.
                    def _unwrap(w):
                        if w is None:
                            return None
                        for attr in ('content_frame', 'content', 'body_container', 'content_widget', 'content_layout'):
                            try:
                                child = getattr(w, attr, None)
                                if child is not None:
                                    return child
                            except Exception:
                                pass
                        return w

                    widget_to_add = _unwrap(widget)
                    bl.addWidget(widget_to_add)
                    return
                except Exception:
                    pass
            # fallback: replace the whole content widget (legacy behavior)
            parent_layout = self.layout()
            try:
                parent_layout.removeWidget(self.content)
                self.content.setParent(None)
            except Exception:
                pass
            self.content = widget
            parent_layout.addWidget(self.content)
        except Exception:
            try:
                widget.show()
            except Exception:
                pass

    def _create_stat_card(self, title, value):
        from PyQt6.QtWidgets import QFrame, QVBoxLayout, QLabel
        card = QFrame()
        card.setFixedSize(280, 120)
        card.setStyleSheet("background:#d9d9d9; border-radius:12px;")
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title_label = QLabel(title)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("color:#222; font-weight:600;")

        value_label = QLabel(value)
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        value_label.setStyleSheet("font-size:44px; font-weight:700;")

        layout.addWidget(title_label)
        layout.addWidget(value_label)
        card.setLayout(layout)

        return card, value_label

    def update_counts(self, active_count: int, inactive_count: int, pending_count: int):
        try:
            self.active_label.setText(str(active_count))
        except Exception:
            pass
        try:
            self.inactive_label.setText(str(inactive_count))
        except Exception:
            pass
        try:
            self.pending_label.setText(str(pending_count))
        except Exception:
            pass
