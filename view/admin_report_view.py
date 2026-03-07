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
        self.setWindowTitle("Admin - Accounts Report")
        layout = QVBoxLayout()
        try:
            layout.setContentsMargins(12, 0, 12, 0)
            layout.setSpacing(0)
        except Exception:
            pass

        date_layout = QHBoxLayout()
        date_layout.setContentsMargins(0, 0, 0, 0)
        date_layout.setSpacing(8)
        date_layout.addWidget(QLabel("From:"))
        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDate(QDate.currentDate())
        date_layout.addWidget(self.start_date)

        date_layout.addWidget(QLabel("To:"))
        self.end_date = QDateEdit()
        self.end_date.setCalendarPopup(True)
        self.end_date.setDate(QDate.currentDate())
        date_layout.addWidget(self.end_date)

        self.refresh_btn = QPushButton("Refresh")
        date_layout.addWidget(self.refresh_btn)

        self.print_btn = QPushButton("Print PDF")
        date_layout.addWidget(self.print_btn)

        date_widget = QWidget()
        date_widget.setLayout(date_layout)

        metrics = [
            "Total Student Accounts",
            "Active Accounts",
            "Inactive Accounts",
        ]
        self.summary_table = QTableWidget(len(metrics), 2)
        self.summary_table.setHorizontalHeaderLabels(["Metric", "Value"])
        self.summary_table.verticalHeader().setVisible(False)
        self.summary_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        try:
            header = self.summary_table.horizontalHeader()
            header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
            header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        except Exception:
            pass
        # Improve visuals: left-align metric, center value
        for r, m in enumerate(metrics):
            item_metric = QTableWidgetItem(m)
            item_metric.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
            self.summary_table.setItem(r, 0, item_metric)

            item_value = QTableWidgetItem("0")
            item_value.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.summary_table.setItem(r, 1, item_value)

        # Slight style tweak for readability
        try:
            self.summary_table.setStyleSheet(
                "QTableWidget { font-size: 13px; } QHeaderView::section { font-weight: bold; }")
        except Exception:
            pass

        # Restrict the table's vertical size to fit its rows and avoid large blank area
        try:
            row_height = self.summary_table.verticalHeader().defaultSectionSize()
            header_height = self.summary_table.horizontalHeader().height() or 30
            frame = self.summary_table.frameWidth() * 2
            total_height = header_height + (row_height * len(metrics)) + frame + 8
            self.summary_table.setFixedHeight(total_height)
            # allow the table to expand horizontally but cap its maximum width
            self.summary_table.setMaximumWidth(900)
            self.summary_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        except Exception:
            # fallback to a modest fixed height while allowing expansion
            try:
                self.summary_table.setFixedHeight(140)
                self.summary_table.setMaximumWidth(900)
                self.summary_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            except Exception:
                pass

        # Place the table directly below the date controls and align it left
        table_wrapper = QWidget()
        table_layout = QHBoxLayout()
        table_layout.setContentsMargins(0, 0, 0, 0)
        table_layout.setSpacing(0)
        table_layout.addWidget(self.summary_table)
        table_wrapper.setLayout(table_layout)

        # Group date widget + table into a single compact top container so they stay close
        top_container = QWidget()
        top_vbox = QVBoxLayout()
        try:
            top_vbox.setContentsMargins(0, 0, 0, 0)
            top_vbox.setSpacing(0)
        except Exception:
            pass
        top_vbox.addWidget(date_widget)
        top_vbox.addWidget(table_wrapper)
        top_container.setLayout(top_vbox)

        # Add the compact container to the main layout (left-aligned, top-aligned)
        layout.addWidget(top_container, alignment=Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)

        # Detail table: list of student accounts (Username, Role, Status, Created At)
        self.detail_table = QTableWidget(0, 4)
        self.detail_table.setHorizontalHeaderLabels(["Username", "Role", "Status", "Created At"])
        self.detail_table.verticalHeader().setVisible(False)
        self.detail_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        try:
            dh = self.detail_table.horizontalHeader()
            dh.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
            dh.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
            dh.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
            dh.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        except Exception:
            pass

        try:
            self.detail_table.setStyleSheet("QTableWidget { font-size: 13px; }")
        except Exception:
            pass

        # Allow the detail table to expand and take remaining space when embedded
        self.detail_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout.addWidget(self.detail_table)

        self.setLayout(layout)

        # Start maximized if shown as a standalone window
        try:
            self.showMaximized()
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
        try:
            self.detail_table.setRowCount(0)
            if not users:
                return
            for u in users:
                row = self.detail_table.rowCount()
                self.detail_table.insertRow(row)
                username = str(u.get("username") or "")
                role = str(u.get("role") or "")
                status = str(u.get("status") or "")
                created = u.get("created_at")
                created_str = ""
                try:
                    if created is None:
                        created_str = ""
                    elif isinstance(created, str):
                        # try parse iso and take date
                        try:
                            from datetime import datetime

                            created_str = datetime.fromisoformat(created).date().isoformat()
                        except Exception:
                            created_str = str(created)[:10]
                    else:
                        created_str = created.date().isoformat()
                except Exception:
                    created_str = str(created)[:10]

                self.detail_table.setItem(row, 0, QTableWidgetItem(username))
                self.detail_table.setItem(row, 1, QTableWidgetItem(role))
                self.detail_table.setItem(row, 2, QTableWidgetItem(status))
                self.detail_table.setItem(row, 3, QTableWidgetItem(created_str))
        except Exception:
            # keep UI responsive on failure
            return
