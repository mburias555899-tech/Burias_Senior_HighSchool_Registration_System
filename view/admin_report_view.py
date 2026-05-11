"""Admin Report View (UI-only)
"""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QSizePolicy, QLineEdit,
    QFrame
)

from PyQt6.QtCore import Qt, QDate, QTimer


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

        # Sidebar (only when opened as a standalone window)
        if self.parent() is None:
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
            
            # Connect button click handlers
            self.dashboard_btn.clicked.connect(self._on_dashboard_clicked)
            self.student_records_btn.clicked.connect(self._on_student_records_clicked)
            self.staff_accounts_btn.clicked.connect(self._on_staff_accounts_clicked)
            self.report_btn.clicked.connect(self._on_reports_clicked)
            self.logout_btn.clicked.connect(self._on_logout_clicked)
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

        title = QLabel("Accounts Report")
        title.setStyleSheet("font-size:30px; font-weight:800;")
        content_layout.addWidget(title)

        sub = QLabel("Welcome, Admin")
        sub.setStyleSheet("color:#666;")
        content_layout.addWidget(sub)

        # School year filter row
        filter_row = QHBoxLayout()
        filter_row.setSpacing(8)
        filter_row.addWidget(QLabel("School Year:"))
        self.school_year_combo = QComboBox()
        self.school_year_combo.setFixedWidth(180)
        for opt in self._build_school_year_options():
            self.school_year_combo.addItem(opt)
        try:
            idx = self.school_year_combo.findText("2025-2026")
            if idx >= 0:
                self.school_year_combo.setCurrentIndex(idx)
        except Exception:
            pass
        filter_row.addWidget(self.school_year_combo)

        self.refresh_btn = QPushButton("Refresh")
        self.print_btn = QPushButton("Print PDF")
        self.refresh_btn.setFixedWidth(90)
        self.print_btn.setFixedWidth(90)
        filter_row.addWidget(self.refresh_btn)
        filter_row.addWidget(self.print_btn)
        filter_row.addStretch()

        content_layout.addLayout(filter_row)

        content_layout.addSpacing(6)

        # ---- Summary Table
        summary_card = QFrame()
        summary_card.setStyleSheet("background:#ffffff; border:1px solid #e6e6e6; border-radius:12px;")
        summary_card_layout = QVBoxLayout()
        summary_card_layout.setContentsMargins(10, 10, 10, 10)
        summary_card_layout.setSpacing(6)

        metrics = ["Total User Accounts", "Active Accounts", "Inactive Accounts"]
        self.summary_table = QTableWidget(len(metrics), 2)
        self.summary_table.setHorizontalHeaderLabels(["Metric", "Value"])
        self.summary_table.verticalHeader().setVisible(False)
        self.summary_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.summary_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.summary_table.setFixedHeight(140)
        self.summary_table.setAlternatingRowColors(True)
        self.summary_table.setShowGrid(False)
        self.summary_table.horizontalHeader().setStretchLastSection(False)
        self.summary_table.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        for r, m in enumerate(metrics):
            self.summary_table.setItem(r, 0, QTableWidgetItem(m))
            self.summary_table.setItem(r, 1, QTableWidgetItem("0"))
        try:
            self.summary_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
            self.summary_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
            self.summary_table.verticalHeader().setDefaultSectionSize(34)
        except Exception:
            pass

        summary_card_layout.addWidget(self.summary_table)
        summary_card.setLayout(summary_card_layout)
        content_layout.addWidget(summary_card)

        # ---- Full Transaction Log Table
        log_title = QLabel("Full Transaction Log")
        log_title.setStyleSheet("font-size:16px; font-weight:700; margin-top:6px;")
        content_layout.addWidget(log_title)

        tx_card = QFrame()
        tx_card.setStyleSheet("background:#ffffff; border:1px solid #e6e6e6; border-radius:12px;")
        tx_card_layout = QVBoxLayout()
        tx_card_layout.setContentsMargins(10, 10, 10, 10)
        tx_card_layout.setSpacing(8)

        tx_filter_row = QHBoxLayout()
        tx_filter_row.setSpacing(8)
        self.tx_search_edit = QLineEdit()
        self.tx_search_edit.setPlaceholderText("Search transaction log...")
        self.tx_status_filter = QComboBox()
        self.tx_status_filter.addItems(["All Statuses", "Success", "Failed", "Pending"])
        self.tx_status_filter.setFixedWidth(140)
        tx_filter_row.addWidget(self.tx_search_edit)
        tx_filter_row.addWidget(self.tx_status_filter)
        tx_card_layout.addLayout(tx_filter_row)

        self.tx_table = QTableWidget(0, 6)
        self.tx_table.setObjectName("adminTxTable")
        self.tx_table.setHorizontalHeaderLabels([
            "Date & Time", "Action Performed", "Validation", "Performed by", "Affected Account", "Status"
        ])
        self.tx_table.verticalHeader().setVisible(False)
        self.tx_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tx_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tx_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tx_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.tx_table.setAlternatingRowColors(True)
        self.tx_table.setShowGrid(False)
        self.tx_table.horizontalHeader().setHighlightSections(False)
        self.tx_table.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
        self.tx_table.verticalHeader().setDefaultSectionSize(54)
        self.tx_table.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.tx_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.tx_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.tx_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.tx_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.tx_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.tx_table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)

        tx_card_layout.addWidget(self.tx_table)
        tx_card.setLayout(tx_card_layout)
        content_layout.addWidget(tx_card)

        
        self._all_tx_rows = []
        self.tx_search_edit.textChanged.connect(self.apply_tx_filters)
        self.tx_status_filter.currentTextChanged.connect(self.apply_tx_filters)

        # keep embedding compatibility
        self.content_frame = content
        self.content_layout = content_layout
        content.setLayout(content_layout)

        if self.parent() is None:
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

                QTableWidget {
                    background: #ffffff;
                    border: none;
                    border-radius: 8px;
                    alternate-background-color: #fafafa;
                    gridline-color: #ececec;
                    selection-background-color: #eaf3ff;
                    selection-color: #111111;
                    font-size: 13px;
                }
                QHeaderView::section {
                    background: #f6f7f9;
                    border: none;
                    border-bottom: 1px solid #e6e6e6;
                    padding: 8px 8px;
                    font-weight: 700;
                    color: #222;
                }

                #adminTxTable QHeaderView::section {
                    background: #c4c4c4;
                    color: #000000;
                    border: none;
                    padding: 10px 8px;
                    font-weight: 800;
                }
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
        sy = self.get_selected_school_year()
        if not sy or sy.upper() == 'ALL SCHOOL YEARS':
            return None, None
        try:
            start_year, end_year = sy.split('-', 1)
            sy_start = QDate(int(start_year), 6, 1)
            sy_end = QDate(int(end_year), 5, 31)
            return sy_start.toPyDate(), sy_end.toPyDate()
        except Exception:
            return None, None

    def get_selected_school_year(self):
        try:
            return (self.school_year_combo.currentText() or '').strip()
        except Exception:
            return ''

    def _build_school_year_options(self):
        today = QDate.currentDate()
        year = today.year()
        if today.month() < 6:
            year -= 1

        options = ["All School Years"]
        for y in range(year - 3, year + 3):
            options.append(f"{y}-{y + 1}")
        return options

    def update_counts(self, total, active, inactive):
        self.summary_table.setItem(0, 1, QTableWidgetItem(str(total)))
        self.summary_table.setItem(1, 1, QTableWidgetItem(str(active)))
        self.summary_table.setItem(2, 1, QTableWidgetItem(str(inactive)))

    def update_distribution_charts(self, strand_counts: dict, grade_counts: dict):
        return

    def populate_transaction_log(self, rows: list[dict]):
        self._all_tx_rows = rows or []
        self.apply_tx_filters()

    def apply_tx_filters(self):
        try:
            rows = list(self._all_tx_rows or [])
            q = (self.tx_search_edit.text() or "").strip().lower()
            selected_status = (self.tx_status_filter.currentText() or "All Statuses").strip().lower()

            filtered = []
            for row in rows:
                status_text = str(row.get("status", "")).strip().lower()
                if selected_status != "all statuses" and status_text != selected_status:
                    continue

                if q:
                    hay = " ".join([
                        str(row.get("transaction_date", "")),
                        str(row.get("transaction_type", "")),
                        str(row.get("description", "")),
                        str(row.get("performed_by_name", "")),
                        str(row.get("user_account", "")),
                        str(row.get("status", "")),
                    ]).lower()
                    if q not in hay:
                        continue

                filtered.append(row)

            self.tx_table.setRowCount(0)

            if not filtered:
                self.tx_table.insertRow(0)
                item = QTableWidgetItem("No user transactions found.")
                item.setTextAlignment(int(Qt.AlignmentFlag.AlignCenter))
                self.tx_table.setItem(0, 0, item)
                self.tx_table.setSpan(0, 0, 1, self.tx_table.columnCount())
                return

            for row in filtered:
                r = self.tx_table.rowCount()
                self.tx_table.insertRow(r)

                vals = [
                    row.get("transaction_date", ""),
                    row.get("transaction_type", ""),
                    row.get("description", ""),
                    row.get("performed_by_name", ""),
                    row.get("user_account", ""),
                    row.get("status", ""),
                ]

                for c, v in enumerate(vals):
                    text_value = "" if v is None else str(v)
                    display_value = text_value
                    if c == 2 and len(text_value) > 68:
                        display_value = text_value[:65] + "..."

                    item = QTableWidgetItem(display_value)
                    item.setTextAlignment(int(Qt.AlignmentFlag.AlignCenter))
                    if display_value != text_value:
                        item.setToolTip(text_value)
                    self.tx_table.setItem(r, c, item)
        except Exception:
            pass

    
    # Button click handlers
    def _on_dashboard_clicked(self):
        """Handle dashboard button click"""
        try:
            if self.controller and hasattr(self.controller, 'main_controller'):
                # Navigate back to admin dashboard
                main_ctrl = self.controller.main_controller
                if hasattr(main_ctrl, 'show_admin_dashboard'):
                    main_ctrl.show_admin_dashboard()
                elif hasattr(main_ctrl, 'show_admin'):
                    main_ctrl.show_admin()
            elif self.parent():
                # If embedded, close this view to return to parent
                self.parent().set_main_content(self.parent().default_content_area)
        except Exception:
            pass

    def _on_student_records_clicked(self):
        """Handle student records button click"""
        try:
            if self.controller and hasattr(self.controller, 'main_controller'):
                main_ctrl = self.controller.main_controller
                if hasattr(main_ctrl, 'show_student_management'):
                    main_ctrl.show_student_management()
            elif self.parent():
                # Try to open student records through parent controller
                parent = self.parent()
                if hasattr(parent, 'controller') and parent.controller:
                    if hasattr(parent.controller, 'show_student_management'):
                        parent.controller.show_student_management()
        except Exception:
            pass

    def _on_staff_accounts_clicked(self):
        """Handle staff accounts button click"""
        try:
            if self.controller and hasattr(self.controller, 'main_controller'):
                main_ctrl = self.controller.main_controller
                if hasattr(main_ctrl, 'show_staff_accounts'):
                    main_ctrl.show_staff_accounts()
            elif self.parent():
                # Try to open staff accounts through parent controller
                parent = self.parent()
                if hasattr(parent, 'controller') and parent.controller:
                    if hasattr(parent.controller, 'show_staff_accounts'):
                        parent.controller.show_staff_accounts()
        except Exception:
            pass

    def _on_reports_clicked(self):
        """Handle reports button click - already on reports view, so just refresh"""
        try:
            if self.controller and hasattr(self.controller, 'refresh_report'):
                self.controller.refresh_report()
        except Exception:
            pass

    def _on_logout_clicked(self):
        """Handle logout button click"""
        try:
            if self.controller and hasattr(self.controller, 'main_controller'):
                main_ctrl = self.controller.main_controller
                if hasattr(main_ctrl, 'logout'):
                    main_ctrl.logout()
                elif hasattr(main_ctrl, 'show_login'):
                    main_ctrl.show_login()
            elif self.parent():
                # Try logout through parent
                parent = self.parent()
                if hasattr(parent, 'controller') and parent.controller:
                    if hasattr(parent.controller, 'logout'):
                        parent.controller.logout()
                    elif hasattr(parent.controller, 'main_controller'):
                        main_ctrl = parent.controller.main_controller
                        if hasattr(main_ctrl, 'logout'):
                            main_ctrl.logout()
                        elif hasattr(main_ctrl, 'show_login'):
                            main_ctrl.show_login()
            # Close current window as fallback
            self.close()
        except Exception:
            try:
                self.close()
            except Exception:
                pass
