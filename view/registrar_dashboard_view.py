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
from datetime import datetime


class RegistrarDashboardView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.controller = None
        self.welcome_label = None
        self.init_ui()

    def set_controller(self, controller):
        self.controller = controller
        try:
            if controller is None:
                return

            rec = None
            try:
                if hasattr(controller, 'user_model') and hasattr(controller, 'user_id'):
                    rec = controller.user_model.get_user_by_id(controller.user_id)
            except Exception:
                rec = None

            name = ''
            try:
                name = (rec.get('display_name') or '').strip() if rec else ''
            except Exception:
                name = ''

            if not name:
                try:
                    username = (rec.get('username') or '').strip() if rec else ''
                    name = username.split('@', 1)[0] if username and '@' in username else username
                except Exception:
                    name = ''

            self.set_welcome_name(name)
            self.refresh_dashboard_graphs()
        except Exception:
            pass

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

        # keep section title in sync with tapped sidebar button
        try:
            self.dashboard_btn.clicked.connect(lambda *_a: self.set_section_title("Registrar Dashboard"))
        except Exception:
            pass
        try:
            self.registration_btn.clicked.connect(lambda *_a: self.set_section_title("Student Registration"))
        except Exception:
            pass
        try:
            self.validation_btn.clicked.connect(lambda *_a: self.set_section_title("Registration Validation"))
        except Exception:
            pass
        try:
            self.report_btn.clicked.connect(lambda *_a: self.set_section_title("Reports"))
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
            now = datetime.now()
            school_year = f"{now.year}-{now.year + 1}" if now.month >= 7 else f"{now.year - 1}-{now.year}"

            header_bar = QWidget()
            header_bar_layout = QHBoxLayout()
            header_bar_layout.setContentsMargins(0, 0, 0, 0)
            header_bar_layout.setSpacing(12)

            title_block = QWidget()
            title_layout = QVBoxLayout()
            title_layout.setContentsMargins(0, 0, 0, 0)
            title_layout.setSpacing(2)
            self.section_title_label = QLabel("Registrar Dashboard")
            self.section_title_label.setStyleSheet("font-size:28px; font-weight:700;")
            self.welcome_label = QLabel("Welcome, Registrar")
            self.welcome_label.setStyleSheet("color: #666; margin-top:2px; margin-bottom:2px;")
            self.school_year_label = QLabel(f"School Year: {school_year}")
            self.school_year_label.setStyleSheet("color: #666; margin-top:2px; margin-bottom:2px;")
            title_layout.addWidget(self.section_title_label)
            title_layout.addWidget(self.welcome_label)
            title_layout.addWidget(self.school_year_label)
            title_block.setLayout(title_layout)

            header_bar_layout.addWidget(title_block)
            header_bar_layout.addStretch()
            header_bar.setLayout(header_bar_layout)
            content_layout.addWidget(header_bar)
        except Exception:
            # fallback to simple header
            now = datetime.now()
            school_year = f"{now.year}-{now.year + 1}" if now.month >= 7 else f"{now.year - 1}-{now.year}"
            self.section_title_label = QLabel("Registrar Dashboard")
            self.section_title_label.setStyleSheet("font-size:28px; font-weight:700;")
            self.welcome_label = QLabel("Welcome, Registrar")
            self.welcome_label.setStyleSheet("color: #666; margin-top:2px; margin-bottom:2px;")
            self.school_year_label = QLabel(f"School Year: {school_year}")
            self.school_year_label.setStyleSheet("color: #666; margin-top:2px; margin-bottom:2px;")
            content_layout.addWidget(self.section_title_label)
            content_layout.addWidget(self.welcome_label)
            content_layout.addWidget(self.school_year_label)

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

        # demographic charts row (dashboard-only)
        charts_row = QHBoxLayout()
        charts_row.setContentsMargins(0, 14, 0, 0)
        charts_row.setSpacing(30)
        self.gender_chart_card, self.gender_chart_layout = self._create_graph_card("Active Students by Gender", 380, 370)
        self.grade_chart_card, self.grade_chart_layout = self._create_graph_card("Active Students by Grade Level", 530, 370)
        charts_row.addWidget(self.gender_chart_card)
        charts_row.addWidget(self.grade_chart_card)
        charts_row.addStretch()
        content_layout.addLayout(charts_row)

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
                    # Hide dashboard cards for non-dashboard pages; show on dashboard
                    try:
                        show_cards = (widget is None)
                        if hasattr(self, 'section_title_label') and self.section_title_label is not None:
                            self.section_title_label.setVisible(show_cards)
                        if hasattr(self, 'welcome_label') and self.welcome_label is not None:
                            self.welcome_label.setVisible(show_cards)
                        if hasattr(self, 'school_year_label') and self.school_year_label is not None:
                            self.school_year_label.setVisible(show_cards)
                        if hasattr(self, 'card_active') and self.card_active is not None:
                            self.card_active.setVisible(show_cards)
                        if hasattr(self, 'card_inactive') and self.card_inactive is not None:
                            self.card_inactive.setVisible(show_cards)
                        if hasattr(self, 'card_pending') and self.card_pending is not None:
                            self.card_pending.setVisible(show_cards)
                        if hasattr(self, 'gender_chart_card') and self.gender_chart_card is not None:
                            self.gender_chart_card.setVisible(show_cards)
                        if hasattr(self, 'grade_chart_card') and self.grade_chart_card is not None:
                            self.grade_chart_card.setVisible(show_cards)
                    except Exception:
                        pass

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
                        try:
                            self.set_section_title('Registrar Dashboard')
                        except Exception:
                            pass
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

    def set_welcome_name(self, name: str | None):
        try:
            if self.welcome_label is None:
                return
            nm = (name or '').strip()
            if not nm:
                nm = 'Registrar'
            self.welcome_label.setText(f"Welcome, {nm}")
        except Exception:
            pass

    def set_section_title(self, title: str | None):
        try:
            if self.section_title_label is None:
                return
            txt = (title or '').strip()
            if not txt:
                txt = 'Registrar Dashboard'
            self.section_title_label.setText(txt)
        except Exception:
            pass

    def _create_stat_card(self, title, value):
        from PyQt6.QtWidgets import QFrame, QVBoxLayout, QLabel
        card = QFrame()
        card.setFixedSize(300, 130)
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

        # keep charts in sync when controller refreshes dashboard counts
        try:
            self.refresh_dashboard_graphs()
        except Exception:
            pass

    def _create_graph_card(self, title: str, width: int = 415, height: int = 315):
        card = QFrame()
        card.setFixedSize(width, height)
        card.setStyleSheet("background:#ffffff; border-radius:12px; border:1px solid #ececec;")

        layout = QVBoxLayout()
        layout.setContentsMargins(12, 10, 12, 12)
        layout.setSpacing(8)

        title_row = QHBoxLayout()
        title_row.setContentsMargins(0, 0, 0, 0)
        title_row.setSpacing(8)

        title_label = QLabel(title)
        title_label.setStyleSheet(
            "font-size:16px; font-weight:700; color:#222; "
            "background: transparent; border: none; border-radius: 0; padding: 0;"
        )

        title_row.addWidget(title_label)
        title_row.addStretch()
        layout.addLayout(title_row)

        chart_holder = QWidget()
        chart_layout = QVBoxLayout()
        chart_layout.setContentsMargins(0, 0, 0, 0)
        chart_layout.setSpacing(0)
        chart_holder.setLayout(chart_layout)

        layout.addWidget(chart_holder)
        card.setLayout(layout)
        return card, chart_layout

    def _set_chart_canvas(self, target_layout, fig, canvas):
        try:
            while target_layout.count():
                item = target_layout.takeAt(0)
                w = item.widget()
                if w:
                    try:
                        w.deleteLater()
                    except Exception:
                        pass
            target_layout.addWidget(canvas)
        except Exception:
            pass

    def _render_donut(self, target_layout, labels, values, colors, center_text, icon_type=None, figure_size=(3.4, 2.4)):
        try:
            from matplotlib.figure import Figure
            try:
                from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
            except Exception:
                from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas

            fig = Figure(figsize=figure_size, dpi=100)
            canvas = FigureCanvas(fig)
            ax = fig.add_subplot(111)
            ax.set_aspect('equal')

            safe_values = [max(0, int(v)) for v in values]
            if sum(safe_values) == 0:
                safe_values = [1 for _ in labels]

            wedges, _ = ax.pie(
                safe_values,
                colors=colors,
                startangle=90,
                wedgeprops=dict(width=0.42, edgecolor='#f2f3f7', linewidth=4)
            )

            if icon_type == 'gender':
                from matplotlib.patches import Circle, Rectangle, Polygon

                # male icon (left)
                male_x = -0.11
                male_color = '#9fd9f4'
                ax.add_patch(Circle((male_x, 0.12), 0.047, color=male_color, ec='none'))
                ax.add_patch(Rectangle((male_x - 0.03, -0.02), 0.06, 0.13, color=male_color, ec='none'))
                ax.add_patch(Rectangle((male_x - 0.08, 0.02), 0.05, 0.025, color=male_color, ec='none'))
                ax.add_patch(Rectangle((male_x + 0.03, 0.02), 0.05, 0.025, color=male_color, ec='none'))
                ax.add_patch(Rectangle((male_x - 0.048, -0.14), 0.032, 0.12, color=male_color, ec='none'))
                ax.add_patch(Rectangle((male_x + 0.016, -0.14), 0.032, 0.12, color=male_color, ec='none'))

                # female icon (right)
                female_x = 0.11
                female_color = '#f0d968'
                ax.add_patch(Circle((female_x, 0.12), 0.047, color=female_color, ec='none'))
                ax.add_patch(Polygon([
                    (female_x, 0.07),
                    (female_x - 0.085, -0.11),
                    (female_x + 0.085, -0.11),
                ], closed=True, color=female_color, ec='none'))
                ax.add_patch(Rectangle((female_x - 0.105, 0.01), 0.05, 0.025, color=female_color, ec='none'))
                ax.add_patch(Rectangle((female_x + 0.055, 0.01), 0.05, 0.025, color=female_color, ec='none'))
                ax.add_patch(Rectangle((female_x - 0.042, -0.19), 0.03, 0.08, color=female_color, ec='none'))
                ax.add_patch(Rectangle((female_x + 0.012, -0.19), 0.03, 0.08, color=female_color, ec='none'))
            elif icon_type == 'grade':
                pass
            else:
                ax.text(0, 0, center_text, ha='center', va='center', fontsize=13, weight='bold', color='#333')

            from matplotlib.lines import Line2D
            legend_labels = [f"{lbl}: {val}" for lbl, val in zip(labels, values)]
            legend_handles = [
                Line2D([0], [0], marker='o', linestyle='None', markersize=8, markerfacecolor=c, markeredgecolor='none')
                for c in colors
            ]
            ax.legend(legend_handles, legend_labels, loc='lower center', bbox_to_anchor=(0.5, -0.15), ncol=2, frameon=False, fontsize=9)
            fig.patch.set_facecolor('#ffffff')
            ax.set_facecolor('#ffffff')
            fig.tight_layout()

            self._set_chart_canvas(target_layout, fig, canvas)
        except Exception:
            fallback = QLabel("Chart unavailable")
            fallback.setAlignment(Qt.AlignmentFlag.AlignCenter)
            fallback.setStyleSheet("color:#666;")
            try:
                while target_layout.count():
                    item = target_layout.takeAt(0)
                    w = item.widget()
                    if w:
                        w.deleteLater()
                target_layout.addWidget(fallback)
            except Exception:
                pass

    def refresh_dashboard_graphs(self):
        regs = []
        try:
            if self.controller and hasattr(self.controller, '_get_registrations_for_this_registrar'):
                regs = self.controller._get_registrations_for_this_registrar() or []
            elif self.controller and hasattr(self.controller, 'registration_model'):
                regs = self.controller.registration_model.get_all_registrations() or []
        except Exception:
            regs = []

        gender_counts = {'Male': 0, 'Female': 0}
        grade_counts = {'Grade 11': 0, 'Grade 12': 0}

        for r in regs:
            try:
                st = str(r.get('registration_status') or r.get('status') or '').strip().upper()
                if st not in ('APPROVED', 'ACTIVE'):
                    continue

                g = str(r.get('gender') or '').strip().lower()
                if g.startswith('m'):
                    gender_counts['Male'] += 1
                elif g.startswith('f'):
                    gender_counts['Female'] += 1

                yr = str(r.get('year_level') or r.get('grade_level') or r.get('grade') or '').strip().lower()
                if '11' in yr:
                    grade_counts['Grade 11'] += 1
                elif '12' in yr:
                    grade_counts['Grade 12'] += 1
            except Exception:
                pass

        self._render_donut(
            self.gender_chart_layout,
            ['Male', 'Female'],
            [gender_counts['Male'], gender_counts['Female']],
            ['#b8e2f5', '#efd86d'],
            str(gender_counts['Male'] + gender_counts['Female']),
            icon_type='gender',
            figure_size=(3.4, 3.2)
        )
        self._render_donut(
            self.grade_chart_layout,
            ['Grade 11', 'Grade 12'],
            [grade_counts['Grade 11'], grade_counts['Grade 12']],
            ['#91c788', '#f5a97f'],
            str(grade_counts['Grade 11'] + grade_counts['Grade 12']),
            icon_type='grade',
            figure_size=(4.5, 3.2)
        )
