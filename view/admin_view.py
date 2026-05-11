"""
Admin View - Clean Implementation (UPDATED, FUNCTIONAL CARDS)
✅ Does NOT remove/ruin your sidebar/menu
✅ Active/Inactive cards are CLICKABLE and will show the student names in a popup table
   - a small dialog popup (QDialog + QTableWidget)
   - safe card click handlers
   - stores active/inactive student lists from load_students()
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QMessageBox, QFrame, QScrollArea, QSizePolicy,
    QDialog, QTableWidget, QTableWidgetItem
)
from PyQt6.QtCore import Qt, QTimer

from PyQt6.QtGui import QPixmap

import os


class AdminView(QMainWindow):
    """Admin main window UI - Clean implementation"""

    CARD_BAR_GAP = 16
    TOP_GAP_AFTER_WELCOME = 22
    CARD_ROW_SPACING = 18
    CARDS_ROW_WIDTH = 720
    GRAPH_CARD_WIDTH = 760
    GRAPH_CARD_HEIGHT = 420
    CARD_WIDTH = (CARDS_ROW_WIDTH - CARD_ROW_SPACING) // 2
    CARD_HEIGHT = 140

    def __init__(self):
        super().__init__()
        self.controller = None
        self._main_layout = None
        self.default_content_area = None
        self.content_area = None
        self.sidebar = None

        # chart refs
        self.bar_fig = None
        self.bar_canvas = None
        self.bar_ax = None
        self.total_label = None
        self.counts_widget = None

        self.welcome_label = None

        # cards refs
        self.card_active = None
        self.card_inactive = None
        self.active_label = None
        self.inactive_label = None

        # needed for functional cards
        self._active_students = []
        self._inactive_students = []
        self._students_popup = None  # reuse popup

        self.init_ui()
        self.apply_styles()

    def set_controller(self, controller):
        self.controller = controller

        # periodic refresh (optional)
        try:
            if getattr(self, "_refresh_timer", None) is None:
                self._refresh_timer = QTimer(self)
                self._refresh_timer.setInterval(5000)
                self._refresh_timer.timeout.connect(lambda: self._periodic_refresh())
                self._refresh_timer.start()
        except Exception:
            pass

        # initial refresh
        try:
            if self.controller and hasattr(self.controller, "load_all_data"):
                self.controller.load_all_data()
        except Exception:
            pass

    def _periodic_refresh(self):
        try:
            if self.controller and hasattr(self.controller, "load_all_data"):
                self.controller.load_all_data()
        except Exception:
            pass

    def init_ui(self):
        self.setWindowTitle("SHS Registration System - Admin Panel")
        self.setMinimumSize(1200, 700)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.sidebar = self.create_sidebar()
        main_layout.addWidget(self.sidebar)

        self.default_content_area = self.create_content_area()
        self.content_area = self.default_content_area
        main_layout.addWidget(self.content_area)

        self._main_layout = main_layout
        central_widget.setLayout(main_layout)

        try:
            self.showMaximized()
        except Exception:
            pass

    # =========================================================
    # SIDEBAR (unchanged / full menu kept)
    # =========================================================
    def create_sidebar(self):
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)

        sidebar_layout = QVBoxLayout()
        sidebar_layout.setContentsMargins(20, 30, 20, 30)
        sidebar_layout.setSpacing(20)

        header_layout = QHBoxLayout()
        logo_path = "EduReg logo.png"
        if os.path.exists(logo_path):
            logo_label = QLabel()
            pixmap = QPixmap(logo_path)
            scaled_pixmap = pixmap.scaled(
                50, 50,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            logo_label.setPixmap(scaled_pixmap)
            header_layout.addWidget(logo_label)
        header_layout.addStretch()
        sidebar_layout.addLayout(header_layout)

        dashboard_btn = QPushButton("Dashboard")
        dashboard_btn.setObjectName("navButton")
        dashboard_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        dashboard_btn.clicked.connect(lambda: self.controller.show_dashboard() if self.controller else None)
        sidebar_layout.addWidget(dashboard_btn)

        student_records_btn = QPushButton("Student Records")
        student_records_btn.setObjectName("navButton")
        student_records_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        # connect to a robust handler that prefers the controller but can fall back
        student_records_btn.clicked.connect(lambda: self._open_student_records())
        sidebar_layout.addWidget(student_records_btn)

        staff_accounts_btn = QPushButton("Staff Accounts")
        staff_accounts_btn.setObjectName("navButton")
        staff_accounts_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        staff_accounts_btn.clicked.connect(lambda: self.controller.show_staff_accounts() if self.controller else None)
        sidebar_layout.addWidget(staff_accounts_btn)

        reports_btn = QPushButton("Reports")
        reports_btn.setObjectName("navButton")
        reports_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        reports_btn.clicked.connect(lambda: self.controller.show_reports() if self.controller else None)
        sidebar_layout.addWidget(reports_btn)

        logout_btn = QPushButton("Logout")
        logout_btn.setObjectName("logoutButton")
        logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_btn.clicked.connect(self.handle_logout)
        sidebar_layout.addWidget(logout_btn)

        sidebar_layout.addStretch()
        sidebar.setLayout(sidebar_layout)
        return sidebar

    # =========================================================
    # CONTENT (cards + bar graph)
    # =========================================================
    def create_content_area(self):
        inner = QWidget()
        inner.setObjectName("contentArea")

        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(40, 30, 40, 30)
        content_layout.setSpacing(0)
        content_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        title_label = QLabel("Admin Dashboard")
        title_label.setObjectName("dashboardTitle")
        content_layout.addWidget(title_label)

        self.welcome_label = QLabel("Welcome, Admin")
        self.welcome_label.setObjectName("welcomeText")
        content_layout.addWidget(self.welcome_label)

        content_layout.addSpacing(self.TOP_GAP_AFTER_WELCOME)

        # cards row
        cards_row = QHBoxLayout()
        cards_row.setContentsMargins(0, 0, 0, 0)
        cards_row.setSpacing(self.CARD_ROW_SPACING)
        cards_row.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.card_active, self.active_label = self._make_stat_card("Active Students", "0")
        self.card_inactive, self.inactive_label = self._make_stat_card("Inactive Students", "0")

        # make cards functional (popup list)
        self.card_active.mousePressEvent = lambda ev: self._on_status_card_clicked("ACTIVE")
        self.card_inactive.mousePressEvent = lambda ev: self._on_status_card_clicked("INACTIVE")

        cards_row.addWidget(self.card_active)
        cards_row.addWidget(self.card_inactive)

        cards_wrap = QWidget()
        cards_wrap.setFixedWidth(self.CARDS_ROW_WIDTH)
        cards_wrap.setLayout(cards_row)
        content_layout.addWidget(cards_wrap, alignment=Qt.AlignmentFlag.AlignHCenter)

        content_layout.addSpacing(self.CARD_BAR_GAP)

        # Bar card
        bar_card = QFrame()
        bar_card.setObjectName("barCard")
        bar_card.setFixedSize(self.GRAPH_CARD_WIDTH, self.GRAPH_CARD_HEIGHT)

        try:
            bar_card.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        except Exception:
            pass

        bar_layout = QVBoxLayout()
        bar_layout.setContentsMargins(24, 18, 24, 16)
        bar_layout.setSpacing(10)
        bar_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        self.bar_fig = None
        self.bar_canvas = None
        self.bar_ax = None

        self._bar_container = QWidget()
        self._bar_container.setObjectName("barContainer")
        try:
            self._bar_container.setFixedSize(520, 260)
        except Exception:
            pass

        self._bar_container_layout = QVBoxLayout()
        self._bar_container_layout.setContentsMargins(0, 0, 0, 0)
        self._bar_container_layout.setSpacing(0)
        self._bar_container_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._bar_container.setLayout(self._bar_container_layout)

        self.total_label = QLabel("Total: 0 students")
        self.total_label.setObjectName("totalLabel")
        self.total_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.counts_widget = QWidget()
        self.counts_widget.setObjectName("countsPanel")
        try:
            self.counts_widget.setFixedSize(170, 260)
        except Exception:
            pass

        counts_layout = QVBoxLayout()
        counts_layout.setContentsMargins(10, 10, 10, 10)
        counts_layout.setSpacing(6)
        counts_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.counts_title = QLabel("Strand Counts")
        self.counts_title.setObjectName("countsTitle")
        self.counts_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        counts_layout.addWidget(self.counts_title)

        self.counts_widget.setLayout(counts_layout)

        chart_row = QHBoxLayout()
        chart_row.setContentsMargins(0, 0, 0, 0)
        chart_row.setSpacing(14)
        chart_row.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        chart_row.addWidget(self.counts_widget, alignment=Qt.AlignmentFlag.AlignTop)

        chart_row.addWidget(self._bar_container, alignment=Qt.AlignmentFlag.AlignTop)

        bar_layout.addLayout(chart_row)
        bar_layout.addWidget(self.total_label, alignment=Qt.AlignmentFlag.AlignHCenter)

        bar_card.setLayout(bar_layout)

        dashboard_row = QHBoxLayout()
        dashboard_row.setContentsMargins(0, 0, 0, 0)
        dashboard_row.setSpacing(16)
        dashboard_row.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        dashboard_row.addWidget(bar_card, alignment=Qt.AlignmentFlag.AlignTop)
        content_layout.addLayout(dashboard_row)

        content_layout.addStretch(1)
        inner.setLayout(content_layout)

        scroll = QScrollArea()
        scroll.setObjectName("contentScroll")
        scroll.setWidgetResizable(True)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setWidget(inner)
        return scroll

    def set_welcome_name(self, name: str | None):
        try:
            if self.welcome_label is None:
                return
            nm = (name or '').strip()
            if not nm:
                nm = 'Admin'
            self.welcome_label.setText(f"Welcome, {nm}")
        except Exception:
            pass

    def _make_stat_card(self, title: str, value: str):
        card = QFrame()
        card.setObjectName("statCard")
        card.setFixedSize(self.CARD_WIDTH, self.CARD_HEIGHT)

        lay = QVBoxLayout()
        lay.setContentsMargins(20, 18, 20, 18)
        lay.setSpacing(8)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        t = QLabel(title)
        t.setObjectName("statTitle")
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)

        v = QLabel(value)
        v.setObjectName("statValue")
        v.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lay.addWidget(t)
        lay.addWidget(v)
        card.setLayout(lay)

        card.setCursor(Qt.CursorShape.PointingHandCursor)
        return card, v

    # =========================================================
    # ✅ FUNCTIONAL CARDS: Popup list of students
    # =========================================================
    def _on_status_card_clicked(self, status: str):
        """Show popup list of ACTIVE/INACTIVE students (uses cached lists from load_students)."""
        try:
            s = (status or "").upper().strip()
            if s == "ACTIVE":
                students = self._active_students or []
                title = f"Active Students ({len(students)})"
            else:
                students = self._inactive_students or []
                title = f"Inactive Students ({len(students)})"

            self._show_students_popup(title, students)
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to open list: {e}")

    def _show_students_popup(self, title: str, students: list):
        """Reusable dialog popup with table."""
        # create once, reuse
        if self._students_popup is None:
            dlg = QDialog(self)
            dlg.setWindowTitle("Students")
            dlg.setMinimumSize(720, 420)

            lay = QVBoxLayout()
            lay.setContentsMargins(16, 16, 16, 16)
            lay.setSpacing(10)

            dlg.title_label = QLabel("Students")
            dlg.title_label.setStyleSheet("font-size:16px; font-weight:800;")
            lay.addWidget(dlg.title_label)

            dlg.table = QTableWidget()
            dlg.table.setColumnCount(4)
            dlg.table.setHorizontalHeaderLabels(["Student ID", "Name", "Email", "Status"])
            dlg.table.horizontalHeader().setStretchLastSection(True)
            dlg.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
            dlg.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
            lay.addWidget(dlg.table)

            close_btn = QPushButton("Close")
            close_btn.setObjectName("SecondaryBtn")
            close_btn.clicked.connect(dlg.close)
            lay.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignRight)

            dlg.setLayout(lay)
            self._students_popup = dlg

        dlg = self._students_popup
        dlg.setWindowTitle(title)
        dlg.title_label.setText(title)

        tbl = dlg.table
        tbl.setRowCount(0)

        for st in (students or []):
            r = tbl.rowCount()
            tbl.insertRow(r)

            sid = st.get("student_id") or st.get("student_code") or ""
            name = (f"{st.get('first_name', '')} {st.get('last_name', '')}").strip()
            if not name:
                name = st.get("email") or st.get("username") or ""
            email = st.get("email") or st.get("username") or ""
            status_text = (st.get("status") or st.get("user_status") or "").strip()

            tbl.setItem(r, 0, QTableWidgetItem(str(sid)))
            tbl.setItem(r, 1, QTableWidgetItem(str(name)))
            tbl.setItem(r, 2, QTableWidgetItem(str(email)))
            tbl.setItem(r, 3, QTableWidgetItem(str(status_text)))

        dlg.exec()

    # =========================================================
    # STYLES
    # =========================================================
    def apply_styles(self):
        self.setStyleSheet("""
            QMainWindow { background-color: #ffffff; font-family: 'Segoe UI', Arial, sans-serif; }

            #sidebar { background-color: #f5f5f5; border-right: 1px solid #e0e0e0; }

            #navButton {
                background-color: #c4c4c4;
                border: none;
                border-radius: 12px;
                padding: 12px 16px;
                font-size: 16px;
                font-weight: 500;
                color: #000000;
                text-align: left;
                min-height: 48px;
                margin-bottom: 12px;
            }
            #navButton:hover { background-color: #bdbdbd; }

            #logoutButton {
                background-color: #b71c1c;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 12px 16px;
                font-size: 16px;
                text-align: left;
                min-height: 56px;
                margin-bottom: 0px;
            }
            #logoutButton:hover { background-color: #8e0000; }

            #archiveButton, #restoreButton {
                background-color: #b71c1c;
                color: white;
            }
            #archiveButton:hover, #restoreButton:hover { background-color: #8e0000; }

            #dashboardTitle { font-size: 36px; font-weight: bold; color: #000000; }
            #welcomeText { font-size: 16px; color: #666666; }

            #statCard { background-color: #d9d9d9; border-radius: 18px; }
            #statTitle { font-size: 14px; font-weight: 700; color: #000000; }
            #statValue { font-size: 40px; font-weight: 800; color: #000000; }

            #barCard { background-color: #d9d9d9; border-radius: 24px; }

            #countsPanel {
                background-color: #eef4fb;
                border: 1px solid #d7e3f3;
                border-radius: 12px;
            }

            #countsTitle {
                color: #0d3b66;
                font-weight: 800;
                font-size: 12px;
                margin-bottom: 2px;
            }

            #calendarPanel {
                background-color: #eef4fb;
                border: 1px solid #d7e3f3;
                border-radius: 12px;
            }

            #calendarTitle {
                color: #0d3b66;
                font-weight: 800;
                font-size: 12px;
                margin-bottom: 2px;
            }

            QCalendarWidget#calendarWidget QWidget {
                alternate-background-color: #f7fbff;
            }

            QCalendarWidget#calendarWidget QToolButton {
                color: #0d3b66;
                font-weight: 700;
            }

            QCalendarWidget#calendarWidget QAbstractItemView:enabled {
                color: #1f3a56;
                selection-background-color: #0d3b66;
                selection-color: #ffffff;
                background-color: #ffffff;
            }

            #totalLabel { color: #b71c1c; font-weight: 800; font-size: 12px; }
        """)

    def set_main_content(self, widget):
        """Replace the main content area with a new widget"""
        try:
            if widget is None:
                widget = self.default_content_area

            if self.content_area is not None:
                try:
                    self._main_layout.removeWidget(self.content_area)
                    self.content_area.setParent(None)
                except Exception:
                    pass

            self.content_area = widget
            self._main_layout.addWidget(self.content_area)
        except Exception:
            pass

    def _open_student_records(self):
        """Open/Embed the Student Records view. Try controller, fallback to creating controller locally."""
        try:
            if self.controller and hasattr(self.controller, 'show_student_management'):
                try:
                    self.controller.show_student_management()
                    return
                except Exception:
                    pass
        except Exception:
            pass

        try:
            from controller.admin_student_records_controller import AdminStudentRecordsController
            ctrl = AdminStudentRecordsController(None)
            view = ctrl.open_view(parent=self)
            try:
                self.set_main_content(view)
            except Exception:
                try:
                    view.show()
                except Exception:
                    pass
        except Exception:
            try:
                QMessageBox.warning(self, 'Error', 'Unable to open Student Records')
            except Exception:
                pass

    def restore_default_content(self):
        try:
            self.set_main_content(self.default_content_area)
        except Exception:
            pass

    def handle_logout(self):
        reply = QMessageBox.question(
            self, "Logout", "Are you sure you want to logout?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            if self.controller:
                self.controller.logout()

    # =========================================================
    # DATA HOOKS
    # =========================================================
    def load_users(self, users_data):
        return

    def load_registrations(self, registrations_data):
        return

    def load_students(self, students_data):
        try:
            students = students_data or []

            active = []
            inactive = []
            for s in students:
                try:
                    status = (s.get("status") or s.get("user_status") or "").strip().upper()
                except Exception:
                    status = ""

                if status == "ACTIVE":
                    active.append(s)
                else:
                    inactive.append(s)

            self._active_students = active
            self._inactive_students = inactive

            try:
                if self.active_label is not None:
                    self.active_label.setText(str(len(active)))
                if self.inactive_label is not None:
                    self.inactive_label.setText(str(len(inactive)))
            except Exception:
                pass

            try:
                if self.controller and hasattr(self.controller, "get_strand_counts"):
                    counts = self.controller.get_strand_counts() or {}
                    counts = {str(k).strip().upper(): int(v) for k, v in counts.items()}
                    self.update_pie_chart(counts, {})
            except Exception as e:
                print("load_students chart error:", e)

        except Exception as e:
            print("load_students error:", e)

    # =========================================================
    # CHART PIPELINE
    # =========================================================
    def update_pie_chart(self, counts: dict, reg_counts: dict = None):
        try:
            counts = counts or {}
            total_students_count = 0
            try:
                total_students_count = sum(int(v) for v in counts.values())
            except Exception:
                total_students_count = 0

            try:
                if self.total_label is not None:
                    self.total_label.setText(f"Total: {total_students_count} students")
            except Exception:
                pass

            try:
                if self.counts_widget is not None:
                    layout = self.counts_widget.layout()
                    while layout.count() > 1:
                        item = layout.takeAt(1)
                        w = item.widget()
                        if w:
                            try:
                                w.deleteLater()
                            except Exception:
                                pass

                    strand_order = ["STEM", "ABM", "HUMSS", "IA", "AFA", "HE", "ICT"]
                    for s in strand_order:
                        if s in counts and int(counts.get(s, 0)) > 0:
                            lbl = QLabel(f"• {s}: {counts.get(s, 0)}")
                            lbl.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                            lbl.setStyleSheet(
                                "color: #0d3b66; font-weight: 700; font-size: 11px; "
                                "background: #ffffff; border-radius: 8px; padding: 4px 8px;"
                            )
                            layout.addWidget(lbl)
            except Exception as e:
                print("counts_widget error:", e)

            self.update_bar_chart(counts, reg_counts or {})
        except Exception as e:
            print("update_pie_chart error:", e)

    def update_bar_chart(self, counts: dict, reg_counts: dict = None):
        try:
            if self.bar_canvas is None:
                try:
                    from matplotlib.figure import Figure
                    try:
                        from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
                    except Exception:
                        from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
                except Exception as e:
                    print("matplotlib import failed:", e)
                    return

                self.bar_fig = Figure(figsize=(5.2, 2.6), dpi=100)
                self.bar_canvas = FigureCanvas(self.bar_fig)
                try:
                    self.bar_canvas.setFixedSize(520, 260)
                except Exception:
                    pass
                self.bar_ax = self.bar_fig.add_subplot(111)

                while self._bar_container_layout.count():
                    item = self._bar_container_layout.takeAt(0)
                    w = item.widget()
                    if w:
                        try:
                            w.deleteLater()
                        except Exception:
                            pass
                self._bar_container_layout.addWidget(self.bar_canvas)

            strand_order = ["STEM", "ABM", "HUMSS", "IA", "AFA", "HE", "ICT"]

            normalized = {}
            for k, v in (counts or {}).items():
                if k is None:
                    continue
                kk = str(k).strip().upper()
                if not kk:
                    continue
                try:
                    vv = int(v)
                except Exception:
                    try:
                        vv = int(float(str(v).replace(",", "")))
                    except Exception:
                        vv = 0
                normalized[kk] = normalized.get(kk, 0) + vv

            values = [normalized.get(s, 0) for s in strand_order]

            ax = self.bar_ax
            fig = self.bar_fig
            ax.clear()

            fig.patch.set_facecolor("#ffffff")
            ax.set_facecolor("#ffffff")

            for side in ["top", "right", "left", "bottom"]:
                ax.spines[side].set_visible(False)

            ax.yaxis.grid(True, color="#edf2f7", linewidth=1, linestyle="--", dashes=(2, 2))
            ax.xaxis.grid(False)
            ax.tick_params(axis="y", colors="#8a8a8a", labelsize=9, length=0)
            ax.tick_params(axis="x", colors="#3b3b3b", labelsize=10, length=0)

            ax.set_title("Students per Strand", fontsize=14, fontweight="800", color="#222", pad=10)

            max_val = max(values) if values else 0
            y_max = max(5, int(max_val * 1.3) if max_val > 0 else 5)

            ax.set_ylim(0, y_max)
            ax.set_xlim(-0.6, len(strand_order) - 0.4)

            from matplotlib.patches import FancyBboxPatch

            bar_width = 0.42
            system_primary = "#0d3b66"
            system_secondary = "#1f5a90"
            bar_colors = [system_primary, system_secondary]
            xs = list(range(len(strand_order)))
            bar_rounding = bar_width * 0.5

            for i, val in enumerate(values):
                left = xs[i] - bar_width / 2
                bar = FancyBboxPatch(
                    (left, 0),
                    bar_width,
                    val,
                    boxstyle=f"round,pad=0.0,rounding_size={bar_rounding}",
                    linewidth=0,
                    facecolor=bar_colors[i % len(bar_colors)],
                    alpha=0.95,
                    antialiased=True,
                )
                ax.add_patch(bar)

                if val > 0:
                    ax.text(
                        xs[i],
                        val + y_max * 0.02,
                        str(val),
                        ha="center",
                        va="bottom",
                        fontsize=10,
                        fontweight="800",
                        color="#2a2a2a",
                    )

            ax.set_xticks(xs)
            ax.set_xticklabels(strand_order, fontweight="800")

            fig.subplots_adjust(left=0.06, right=0.99, top=0.86, bottom=0.20)
            self.bar_canvas.draw()
        except Exception as e:
            print("update_bar_chart error:", e)