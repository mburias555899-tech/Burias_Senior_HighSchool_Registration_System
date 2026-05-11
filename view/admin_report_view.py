"""Admin Report View (UI-only)
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QDateEdit, QTableWidget, QTableWidgetItem, QSizePolicy, QHeaderView
)

from PyQt6.QtCore import Qt, QDate


class AdminReportView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.controller = None
        self.init_ui()

    def set_controller(self, controller):
        self.controller = controller

    def init_ui(self):
        # Make the Admin Reports view match the Registrar Reports layout
        self.setWindowTitle("Admin - Accounts Report")

        root = QHBoxLayout()

        # Sidebar
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sb_layout = QVBoxLayout()
        sb_layout.setContentsMargins(12, 12, 12, 12)
        sb_layout.setSpacing(16)

        header_layout = QHBoxLayout()
        header_layout.addStretch()
        sb_layout.addLayout(header_layout)

        # Admin nav buttons (kept simple)
        self.dashboard_btn = QPushButton("Dashboard")
        self.student_records_btn = QPushButton("Student Records")
        self.staff_accounts_btn = QPushButton("Staff Accounts")
        self.report_btn = QPushButton("Reports")
        self.logout_btn = QPushButton("Logout")

        for b in (self.dashboard_btn, self.student_records_btn, self.staff_accounts_btn, self.report_btn):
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

        # Main content area
        content = QFrame()
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(26, 22, 26, 22)
        content_layout.setSpacing(14)

        title = QLabel("Reports")
        title.setStyleSheet("font-size:30px; font-weight:800;")
        content_layout.addWidget(title)

        # Date filters row (keep existing controls)
        filter_row = QHBoxLayout()
        filter_row.setSpacing(8)
        filter_row.addWidget(QLabel("From:"))
        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDate(QDate.currentDate())
        filter_row.addWidget(self.start_date)
        filter_row.addWidget(QLabel("To:"))
        self.end_date = QDateEdit()
        self.end_date.setCalendarPopup(True)
        self.end_date.setDate(QDate.currentDate())
        filter_row.addWidget(self.end_date)

        self.refresh_btn = QPushButton("Refresh")
        self.print_btn = QPushButton("Print PDF")
        self.refresh_btn.setFixedWidth(90)
        self.print_btn.setFixedWidth(90)
        filter_row.addWidget(self.refresh_btn)
        filter_row.addWidget(self.print_btn)
        filter_row.addStretch()

        content_layout.addLayout(filter_row)

        # Summary table (same as before)
        metrics = ["Total Student Accounts", "Active Accounts", "Inactive Accounts"]
        self.summary_table = QTableWidget(len(metrics), 2)
        self.summary_table.setHorizontalHeaderLabels(["Metric", "Value"])
        self.summary_table.verticalHeader().setVisible(False)
        self.summary_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        for r, m in enumerate(metrics):
            self.summary_table.setItem(r, 0, QTableWidgetItem(m))
            self.summary_table.setItem(r, 1, QTableWidgetItem("0"))
        try:
            self.summary_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
            self.summary_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        except Exception:
            pass

        content_layout.addWidget(self.summary_table)

        # keep embedding compatibility
        self.content_frame = content
        self.content_layout = content_layout
        content.setLayout(content_layout)

        root.addWidget(sidebar)
        root.addWidget(content)
        self.setLayout(root)

        # Styles similar to Registrar view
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

    def get_date_range(self):
        start_qdate = self.start_date.date()
        end_qdate = self.end_date.date()
        start = start_qdate.toPyDate()
        end = end_qdate.toPyDate()
        return start, end

    def update_counts(self, total, active, inactive):
        self.summary_table.setItem(0, 1, QTableWidgetItem(str(total)))
        self.summary_table.setItem(1, 1, QTableWidgetItem(str(active)))
        self.summary_table.setItem(2, 1, QTableWidgetItem(str(inactive)))

    # detail rows removed from UI; keep a no-op method for backward compatibility if called
    def update_detail_rows(self, users):
        return
