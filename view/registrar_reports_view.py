"""
Registrar Reports View (UI-only)
Shows:
- School Year dropdown
- Summary KPIs + Summary table
- Full Transaction Log table
- Print PDF button
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QSizePolicy, QFrame,
    QGridLayout, QComboBox, QHeaderView
)
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt, QTimer
import os


class RegistrarReportsView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.controller = None
        self.init_ui()

    def set_controller(self, controller):
        self.controller = controller

    # -----------------------------
    # Cards (dashboard-like)
    # -----------------------------
    def _create_stat_card(self, title, value):
        card = QFrame()
        card.setFixedSize(280, 120)
        card.setStyleSheet("background:#d9d9d9; border-radius:12px;")

        lay = QVBoxLayout()
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        t = QLabel(title)
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        t.setStyleSheet("color:#222; font-weight:600;")

        v = QLabel(str(value))
        v.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v.setStyleSheet("font-size:44px; font-weight:700;")

        lay.addWidget(t)
        lay.addWidget(v)
        card.setLayout(lay)
        return card, v

    def init_ui(self):
        self.setWindowTitle("Registrar - Registrations Report")

        root = QHBoxLayout()

        # =========================================================
        # Sidebar (same style/flow)
        # =========================================================
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")

        sb_layout = QVBoxLayout()
        sb_layout.setContentsMargins(12, 12, 12, 12)
        sb_layout.setSpacing(16)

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

        self.dashboard_btn = QPushButton("Dashboard")
        self.registration_btn = QPushButton("Student Registration")
        self.validation_btn = QPushButton("Registration Validation")
        self.report_btn = QPushButton("Reports")
        self.logout_btn = QPushButton("Logout")

        for b in (self.dashboard_btn, self.registration_btn, self.validation_btn, self.report_btn):
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFixedHeight(56)
            b.setObjectName("navButton")
            sb_layout.addWidget(b)

        self.logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.logout_btn.setFixedHeight(56)
        self.logout_btn.setObjectName("logoutButton")
        sb_layout.addWidget(self.logout_btn)
        sb_layout.addStretch()

        sidebar.setLayout(sb_layout)
        try:
            sidebar.setFixedWidth(220)
        except Exception:
            pass

        # =========================================================
        # Main Content
        # =========================================================
        content = QFrame()
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(26, 22, 26, 22)
        content_layout.setSpacing(14)

        title = QLabel("Registrations Report")
        title.setStyleSheet("font-size:30px; font-weight:800;")
        content_layout.addWidget(title)

        sub = QLabel("Welcome, Registrar")
        sub.setStyleSheet("color:#666;")
        content_layout.addWidget(sub)

        # ---- Top Filters Row
        filter_row = QHBoxLayout()
        filter_row.setSpacing(10)

        sy_lbl = QLabel("School Year")
        sy_lbl.setStyleSheet("font-weight:600;")

        self.school_year_cb = QComboBox()
        self.school_year_cb.setFixedWidth(180)
        self.school_year_cb.addItem("All")  # controller will add real years

        self.refresh_btn = QPushButton("Refresh")
        self.print_btn = QPushButton("Print PDF")

        self.refresh_btn.setFixedWidth(90)
        self.print_btn.setFixedWidth(90)

        filter_row.addWidget(sy_lbl)
        filter_row.addWidget(self.school_year_cb)
        filter_row.addSpacing(10)
        filter_row.addWidget(self.refresh_btn)
        filter_row.addWidget(self.print_btn)
        filter_row.addStretch()

        content_layout.addLayout(filter_row)

        # KPI cards removed per request (summary table is used instead)
        # spacer to keep layout breathing
        content_layout.addSpacing(6)

        # ---- Summary Table (ALWAYS visible)
        self.summary_table = QTableWidget(4, 2)
        self.summary_table.setHorizontalHeaderLabels(["Metric", "Value"])
        self.summary_table.verticalHeader().setVisible(False)
        self.summary_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.summary_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.summary_table.setFixedHeight(160)

        metrics = ["Total Registrations", "Approved", "Disapproved", "Pending"]
        for r, m in enumerate(metrics):
            self.summary_table.setItem(r, 0, QTableWidgetItem(m))
            self.summary_table.setItem(r, 1, QTableWidgetItem("0"))

        self.summary_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.summary_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)

        content_layout.addWidget(self.summary_table)

        # ---- Full Transaction Log Table
        log_title = QLabel("Full Transaction Log")
        log_title.setStyleSheet("font-size:16px; font-weight:700; margin-top:6px;")
        content_layout.addWidget(log_title)

        self.tx_table = QTableWidget(0, 8)
        self.tx_table.setHorizontalHeaderLabels([
            "Date & Time", "Action Performed", "Description",
            "Performed By", "Student", "Year Level", "Track", "Strand"
        ])
        self.tx_table.verticalHeader().setVisible(False)
        self.tx_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tx_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tx_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.tx_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        content_layout.addWidget(self.tx_table)

        # allow embedding (kept)
        self.content_frame = content
        self.content_layout = content_layout
        content.setLayout(content_layout)

        root.addWidget(sidebar)
        root.addWidget(content)
        self.setLayout(root)

        # =========================================================
        # Styles
        # =========================================================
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

        try:
            if self.parent() is None:
                QTimer.singleShot(0, lambda: (self.showMaximized() if hasattr(self, 'showMaximized') else None))
        except Exception:
            pass

    # -----------------------------
    # Public API (called by controller)
    # -----------------------------
    def get_selected_school_year(self) -> str:
        try:
            return self.school_year_cb.currentText().strip()
        except Exception:
            return "All"

    def set_school_years(self, years: list[str]):
        try:
            current = self.get_selected_school_year()
            self.school_year_cb.blockSignals(True)
            self.school_year_cb.clear()
            self.school_year_cb.addItem("All")
            for y in years:
                self.school_year_cb.addItem(y)
            # restore selection if possible
            idx = self.school_year_cb.findText(current)
            if idx >= 0:
                self.school_year_cb.setCurrentIndex(idx)
            self.school_year_cb.blockSignals(False)
        except Exception:
            try:
                self.school_year_cb.blockSignals(False)
            except Exception:
                pass

    def update_counts(self, total, approved, disapproved, pending):
        # Update only the summary table (KPI cards removed)
        try:
            self.summary_table.setItem(0, 1, QTableWidgetItem(str(total)))
            self.summary_table.setItem(1, 1, QTableWidgetItem(str(approved)))
            self.summary_table.setItem(2, 1, QTableWidgetItem(str(disapproved)))
            self.summary_table.setItem(3, 1, QTableWidgetItem(str(pending)))
        except Exception:
            pass

    def populate_transaction_log(self, rows: list[dict]):
        try:
            self.tx_table.setRowCount(0)
            for row in rows:
                r = self.tx_table.rowCount()
                self.tx_table.insertRow(r)

                vals = [
                    row.get("transaction_date", ""),
                    row.get("transaction_type", ""),
                    row.get("description", ""),
                    row.get("performed_by_name", ""),
                    row.get("student_name", ""),
                    row.get("year_level", ""),
                    row.get("track", ""),
                    row.get("strand", ""),
                ]

                for c, v in enumerate(vals):
                    self.tx_table.setItem(r, c, QTableWidgetItem("" if v is None else str(v)))
        except Exception:
            pass

    def set_main_content(self, widget):
        # kept for embedding compatibility
        try:
            if getattr(self, 'content_layout', None) is not None:
                while self.content_layout.count():
                    item = self.content_layout.takeAt(0)
                    w = item.widget()
                    if w is not None:
                        try:
                            w.setParent(None)
                        except Exception:
                            pass

            if widget is None:
                return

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
            try:
                self.content_layout.addWidget(widget_to_add)
            except Exception:
                try:
                    self.content_frame.layout().addWidget(widget_to_add)
                except Exception:
                    pass
        except Exception:
            pass