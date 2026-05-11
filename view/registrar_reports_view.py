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
    QComboBox, QHeaderView, QLineEdit, QDialog, QScrollArea, QLayout,
    QTextEdit, QMessageBox, QFileDialog
)
from PyQt6.QtGui import QPixmap, QColor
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

    def _create_status_table(self, title: str):
        card = QFrame()
        card.setStyleSheet("background:#ffffff; border:1px solid #e6e6e6; border-radius:12px;")
        lay = QVBoxLayout()
        lay.setContentsMargins(10, 10, 10, 10)
        lay.setSpacing(6)
        ttl = QLabel(title)
        ttl.setStyleSheet("font-weight:700;")
        lay.addWidget(ttl)

        tbl = QTableWidget(0, 4)
        tbl.setHorizontalHeaderLabels(["Student", "Year", "Track", "Strand"])
        tbl.verticalHeader().setVisible(False)
        tbl.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        tbl.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        tbl.setAlternatingRowColors(True)
        tbl.setShowGrid(False)
        tbl.setMinimumHeight(220)
        tbl.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        tbl.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        tbl.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        tbl.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        tbl.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        tbl.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        lay.addWidget(tbl)

        card.setLayout(lay)
        return card, tbl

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
        content.setMaximumWidth(1300)
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(26, 22, 26, 22)
        content_layout.setSpacing(14)
        content_layout.setSizeConstraint(QLayout.SizeConstraint.SetMinAndMaxSize)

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
        self.school_year_cb.setFixedWidth(220)
        # Add common school years (no "All" option)
        current_year = 2026
        for i in range(5):  # Add current year and 4 previous years
            year = current_year - i
            school_year = f"{year-1}-{year}"
            self.school_year_cb.addItem(school_year)

        self.refresh_btn = QPushButton("Refresh")
        self.print_btn = QPushButton("Print PDF")

        self.refresh_btn.setFixedWidth(110)
        self.print_btn.setFixedWidth(120)
        self.refresh_btn.setMinimumHeight(34)
        self.print_btn.setMinimumHeight(34)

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
        summary_card = QFrame()
        summary_card.setStyleSheet("background:#ffffff; border:1px solid #e6e6e6; border-radius:12px;")
        summary_card_layout = QVBoxLayout()
        summary_card_layout.setContentsMargins(10, 10, 10, 10)
        summary_card_layout.setSpacing(6)

        self.summary_table = QTableWidget(4, 2)
        self.summary_table.setHorizontalHeaderLabels(["Metric", "Value"])
        self.summary_table.verticalHeader().setVisible(False)
        self.summary_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.summary_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.summary_table.setFixedHeight(190)

        self.summary_table.setAlternatingRowColors(True)
        self.summary_table.setShowGrid(False)
        self.summary_table.horizontalHeader().setStretchLastSection(False)
        self.summary_table.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        metrics = ["Total Registrations", "Approved", "Disapproved", "Pending"]
        for r, m in enumerate(metrics):
            self.summary_table.setItem(r, 0, QTableWidgetItem(m))
            self.summary_table.setItem(r, 1, QTableWidgetItem("0"))

        self.summary_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.summary_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.summary_table.verticalHeader().setDefaultSectionSize(34)

        summary_card_layout.addWidget(self.summary_table)
        summary_card.setLayout(summary_card_layout)
        content_layout.addWidget(summary_card)

        self.pending_table = QTableWidget(0, 4)
        self.approved_table = QTableWidget(0, 4)
        self.rejected_table = QTableWidget(0, 4)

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
        self.tx_search_edit.setPlaceholderText("Search student/action/description...")
        self.tx_status_filter = QComboBox()
        self.tx_status_filter.addItems(["All Statuses", "Pending", "Approved", "Disapproved", "Rejected"])
        self.tx_status_filter.setFixedWidth(170)
        self.tx_action_filter = QComboBox()
        self.tx_action_filter.addItems(["All Actions", "Approve", "Disapprove", "Validate", "Receipt"])
        self.tx_action_filter.setFixedWidth(160)
        self.detail_btn = QPushButton("Student Details")
        self.receipt_view_btn = QPushButton("View Receipt")
        self.receipt_print_btn = QPushButton("Print Receipt")
        self.detail_btn.setMinimumHeight(34)
        self.receipt_view_btn.setMinimumHeight(34)
        self.receipt_print_btn.setMinimumHeight(34)
        self.detail_btn.setFlat(True)
        self.receipt_view_btn.setFlat(True)
        self.receipt_print_btn.setFlat(True)
        self.detail_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.receipt_view_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.receipt_print_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.detail_btn.setStyleSheet("QPushButton { border: none; background: transparent; padding: 0 4px; }")
        self.receipt_view_btn.setStyleSheet("QPushButton { border: none; background: transparent; padding: 0 4px; }")
        self.receipt_print_btn.setStyleSheet("QPushButton { border: none; background: transparent; padding: 0 4px; }")

        tx_filter_row.addWidget(self.tx_search_edit)
        tx_filter_row.addWidget(self.tx_status_filter)
        tx_filter_row.addWidget(self.tx_action_filter)
        tx_filter_row.addWidget(self.detail_btn)
        tx_filter_row.addWidget(self.receipt_view_btn)
        tx_filter_row.addWidget(self.receipt_print_btn)
        tx_card_layout.addLayout(tx_filter_row)

        self.tx_table = QTableWidget(0, 9)
        self.tx_table.setHorizontalHeaderLabels([
            "Date & Time", "Action Performed", "Description",
            "Performed By", "Student", "Year Level", "Track", "Strand", "Status"
        ])

        self.tx_table.verticalHeader().setVisible(False)
        self.tx_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tx_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tx_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tx_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.tx_table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.tx_table.setMinimumHeight(320)
        self.tx_table.setAlternatingRowColors(True)
        self.tx_table.setShowGrid(False)
        self.tx_table.horizontalHeader().setHighlightSections(False)
        self.tx_table.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
        self.tx_table.verticalHeader().setDefaultSectionSize(36)

        self.tx_table.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.tx_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.tx_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.tx_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.tx_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.tx_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.tx_table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        self.tx_table.horizontalHeader().setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)
        self.tx_table.horizontalHeader().setSectionResizeMode(7, QHeaderView.ResizeMode.ResizeToContents)
        self.tx_table.horizontalHeader().setSectionResizeMode(8, QHeaderView.ResizeMode.ResizeToContents)

        tx_card_layout.addWidget(self.tx_table)
        tx_card.setLayout(tx_card_layout)
        content_layout.addWidget(tx_card)

        self._all_tx_rows = []
        self._filtered_tx_rows = []
        self.tx_search_edit.textChanged.connect(self.apply_tx_filters)
        self.tx_status_filter.currentTextChanged.connect(self.apply_tx_filters)
        self.tx_action_filter.currentTextChanged.connect(self.apply_tx_filters)
        self.detail_btn.clicked.connect(self.show_selected_student_detail)
        self.receipt_view_btn.clicked.connect(self.view_selected_receipt)
        self.receipt_print_btn.clicked.connect(self.print_selected_receipt)

        self.content_frame = content
        self.content_layout = content_layout
        content.setLayout(content_layout)
        content.adjustSize()
        content.setMinimumHeight(content.sizeHint().height())

        content_host = QWidget()
        content_host_layout = QHBoxLayout()
        content_host_layout.setContentsMargins(0, 0, 0, 0)
        content_host_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        content_host_layout.addStretch()
        content_host_layout.addWidget(content)
        content_host_layout.addStretch()
        content_host.setLayout(content_host_layout)

        content_scroll = QScrollArea()
        content_scroll.setWidgetResizable(True)
        content_scroll.setFrameShape(QFrame.Shape.NoFrame)
        content_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        content_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        content_scroll.setAlignment(Qt.AlignmentFlag.AlignTop)
        content_scroll.setWidget(content_host)

        root.addWidget(sidebar)
        root.addWidget(content_scroll)
        self.setLayout(root)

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
                font-size: 14px;
            }
            QHeaderView::section {
                background: #f6f7f9;
                border: none;
                border-bottom: 1px solid #e6e6e6;
                padding: 8px 8px;
                font-weight: 700;
                color: #222;
            }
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
            return "2025-2026"  # Default to current school year

    def set_school_years(self, years: list[str]):
        try:
            current = self.get_selected_school_year()
            self.school_year_cb.blockSignals(True)
            self.school_year_cb.clear()
            
            # Add predefined range of school years (no "All" option)
            current_year = 2026
            for i in range(5):  # Add current year and 4 previous years
                year = current_year - i
                school_year = f"{year-1}-{year}"
                self.school_year_cb.addItem(school_year)
            
            # Add any additional years from database that aren't already included
            unique_years = []
            for y in years or []:
                ys = str(y).strip()
                if not ys or ys.lower() == "all":
                    continue
                if ys and ys not in unique_years and ys not in [f"{current_year-i-1}-{current_year-i}" for i in range(5)]:
                    unique_years.append(ys)

            def _year_key(v: str):
                try:
                    return int(v.split("-", 1)[0])
                except Exception:
                    return -1

            unique_years.sort(key=_year_key, reverse=True)
            for y in unique_years:
                self.school_year_cb.addItem(y)

            idx = self.school_year_cb.findText(current)
            if idx < 0:
                idx = self.school_year_cb.findText("2025-2026")
            if idx < 0 and self.school_year_cb.count() > 0:
                idx = 0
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
        self._all_tx_rows = rows or []
        self.apply_tx_filters()

    def apply_tx_filters(self):
        try:
            rows = list(self._all_tx_rows or [])
            q = (self.tx_search_edit.text() or "").strip().lower()
            status_selected = (self.tx_status_filter.currentText() or "All Statuses").strip().lower()
            action_selected = (self.tx_action_filter.currentText() or "All Actions").strip().lower()

            filtered = []
            for row in rows:
                row_status = str(row.get("registration_status") or row.get("status") or "").strip().lower()
                row_action = str(row.get("transaction_type") or "").strip().lower()
                row_desc = str(row.get("description") or "").strip().lower()

                if status_selected != "all statuses":
                    if status_selected == "rejected":
                        if row_status not in ("rejected", "disapproved"):
                            continue
                    elif row_status != status_selected:
                        continue

                if action_selected != "all actions":
                    if action_selected == "approve" and "approve" not in row_action:
                        continue
                    if action_selected == "disapprove" and all(k not in row_action for k in ("disapprove", "reject")):
                        continue
                    if action_selected == "validate" and "validate" not in row_action:
                        continue
                    if action_selected == "receipt" and "receipt" not in row_desc and "receipt" not in row_action:
                        continue

                if q:
                    hay = " ".join([
                        str(row.get("transaction_date", "")),
                        str(row.get("transaction_type", "")),
                        str(row.get("description", "")),
                        str(row.get("performed_by_name", "")),
                        str(row.get("student_name", "")),
                        str(row.get("year_level", "")),
                        str(row.get("track", "")),
                        str(row.get("strand", "")),
                        str(row.get("registration_status", "")),
                    ]).lower()
                    if q not in hay:
                        continue

                filtered.append(row)

            self._filtered_tx_rows = filtered
            self.tx_table.setRowCount(0)

            for row in filtered:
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
                    row.get("registration_status", row.get("status", "")),
                ]

                for c, v in enumerate(vals):
                    text_value = "" if v is None else str(v)
                    display_value = text_value

                    if c == 2 and len(text_value) > 62:
                        display_value = text_value[:59] + "..."

                    item = QTableWidgetItem(display_value)
                    item.setTextAlignment(int(Qt.AlignmentFlag.AlignCenter))
                    if c == 8:
                        s = text_value.strip().lower()
                        if s == "approved":
                            item.setForeground(QColor("#1e7e34"))
                        elif s in ("disapproved", "rejected"):
                            item.setForeground(QColor("#b71c1c"))
                        elif s == "pending":
                            item.setForeground(QColor("#cc7a00"))
                    if display_value != text_value:
                        item.setToolTip(text_value)
                    self.tx_table.setItem(r, c, item)
        except Exception as e:
            print(f"Error in apply_tx_filters: {e}")

    def populate_status_sections(self, sections: dict):
        try:
            pass
        except Exception as e:
            print(f"Error in populate_status_sections: {e}")

    def populate_activity_summary(self, summary: dict):
        try:
            pass
        except Exception as e:
            print(f"Error in populate_activity_summary: {e}")

    def _get_selected_tx_row(self):
        try:
            row_idx = self.tx_table.currentRow()
            if row_idx < 0:
                return None
            if row_idx >= len(self._filtered_tx_rows):
                return None
            return self._filtered_tx_rows[row_idx]
        except Exception:
            return None

    def show_selected_student_detail(self):
        row = self._get_selected_tx_row()
        if not row:
            QMessageBox.information(self, "Details", "Select a transaction row first.")
            return

        dlg = QDialog(self)
        dlg.setWindowTitle("Student Information")
        dlg.setMinimumSize(520, 360)
        lay = QVBoxLayout()
        txt = QTextEdit()
        txt.setReadOnly(True)
        txt.setPlainText(
            f"Student: {row.get('student_name', '')}\n"
            f"Year Level: {row.get('year_level', '')}\n"
            f"Track: {row.get('track', '')}\n"
            f"Strand: {row.get('strand', '')}\n"
            f"Status: {row.get('registration_status', row.get('status', ''))}\n\n"
            f"Action: {row.get('transaction_type', '')}\n"
            f"Description: {row.get('description', '')}\n"
            f"Performed By: {row.get('performed_by_name', '')}\n"
            f"Date: {row.get('transaction_date', '')}"
        )
        lay.addWidget(txt)
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(dlg.close)
        lay.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignRight)
        dlg.setLayout(lay)
        dlg.exec()

    def view_selected_receipt(self):
        row = self._get_selected_tx_row()
        if not row:
            QMessageBox.information(self, "Receipt", "Select a transaction row first.")
            return
        receipt_text = (row.get("receipt_text") or "").strip()
        if not receipt_text:
            QMessageBox.information(self, "Receipt", "No receipt available for this transaction.")
            return

        dlg = QDialog(self)
        dlg.setWindowTitle("Receipt")
        dlg.setMinimumSize(560, 400)
        lay = QVBoxLayout()
        txt = QTextEdit()
        txt.setReadOnly(True)
        txt.setPlainText(receipt_text)
        lay.addWidget(txt)
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(dlg.close)
        lay.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignRight)
        dlg.setLayout(lay)
        dlg.exec()

    def print_selected_receipt(self):
        row = self._get_selected_tx_row()
        if not row:
            QMessageBox.information(self, "Print Receipt", "Select a transaction row first.")
            return
        receipt_text = (row.get("receipt_text") or "").strip()
        if not receipt_text:
            QMessageBox.information(self, "Print Receipt", "No receipt available for this transaction.")
            return

        save_path = None
        try:
            fname, _ = QFileDialog.getSaveFileName(self, "Save Receipt", "receipt.txt", "Text Files (*.txt)")
            if fname:
                save_path = fname
        except Exception:
            save_path = None

        if not save_path:
            return
        if not save_path.lower().endswith(".txt"):
            save_path = f"{save_path}.txt"
        try:
            with open(save_path, "w", encoding="utf-8") as f:
                f.write(receipt_text)
            QMessageBox.information(self, "Print Receipt", f"Receipt saved to {save_path}")
        except Exception as e:
            QMessageBox.warning(self, "Print Receipt", f"Failed to save receipt: {e}")

    def set_main_content(self, widget):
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