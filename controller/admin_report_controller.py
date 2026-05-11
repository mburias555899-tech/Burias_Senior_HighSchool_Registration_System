"""
Admin Report Controller
Handles the Admin "Accounts Report" view: computes account counts for a date range
and exports a PDF. Mirrors the Registrar reports behavior but for user accounts.
"""
from datetime import datetime, date
from typing import Optional

from model.user_model import UserModel


class AdminReportController:
    def __init__(self, main_controller=None):
        self.main_controller = main_controller
        self.user_model = UserModel()
        self.view = None

    def open_view(self, parent=None):
        from view.admin_report_view import AdminReportView

        self.view = AdminReportView(parent)
        try:
            self.view.set_controller(self)
        except Exception:
            pass

        # wire basic buttons if present
        try:
            if hasattr(self.view, 'refresh_btn'):
                try:
                    self.view.refresh_btn.clicked.connect(self.refresh_report)
                except Exception:
                    pass
            if hasattr(self.view, 'print_btn'):
                try:
                    self.view.print_btn.clicked.connect(self.print_report)
                except Exception:
                    pass
        except Exception:
            pass

        # initial load
        self.refresh_report()
        return self.view

    def refresh_report(self):
        """Recompute counts for the selected date range and update the view."""
        try:
            start, end = self.view.get_date_range()
        except Exception:
            start, end = None, None

        users = self._fetch_users()
        # Only consider student accounts for this report
        users = [u for u in users if (u.get("role") or "").upper() == "STUDENT"]
        filtered = self._filter_users_by_date(users, start, end)

        total = len(filtered)
        active = sum(1 for u in filtered if (u.get("status") or "").upper() == "ACTIVE")
        inactive = sum(1 for u in filtered if (u.get("status") or "").upper() != "ACTIVE")

        # update view
        try:
            self.view.update_counts(total, active, inactive)
        except Exception:
            pass

        try:
            if hasattr(self.view, 'update_detail_rows'):
                self.view.update_detail_rows(filtered)
        except Exception:
            pass

        return {"total": total, "active": active, "inactive": inactive, "users": filtered}

    def _fetch_users(self):
        try:
            return self.user_model.get_all_users() or []
        except Exception:
            return []

    def _filter_users_by_date(self, users, start: date | None, end: date | None):
        if start is None and end is None:
            return users

        out = []
        for u in users:
            created = u.get("created_at")
            if created is None:
                continue

            try:
                if isinstance(created, str):
                    created_dt = datetime.fromisoformat(created)
                else:
                    created_dt = created
            except Exception:
                try:
                    created_dt = datetime.strptime(str(created), "%Y-%m-%d %H:%M:%S")
                except Exception:
                    continue

            created_date = created_dt.date()
            if start and created_date < start:
                continue
            if end and created_date > end:
                continue
            out.append(u)

        return out

    def print_report(self):
        """Generate and save a PDF of the current report range."""
        try:
            from PyQt6.QtWidgets import QFileDialog, QMessageBox
        except Exception:
            QFileDialog = None
            QMessageBox = None

        data = self.refresh_report()
        try:
            start, end = self.view.get_date_range()
        except Exception:
            start, end = None, None

        save_path = None
        try:
            if QFileDialog and self.view:
                fname, _ = QFileDialog.getSaveFileName(self.view, "Save PDF", "accounts_report.pdf", "PDF Files (*.pdf)")
                if fname:
                    save_path = fname
        except Exception:
            save_path = None

        if not save_path:
            return False

        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib import colors
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.lib.enums import TA_CENTER

            doc = SimpleDocTemplate(save_path, pagesize=letter)
            styles = getSampleStyleSheet()
            elems = []

            elems.append(Paragraph("Student Accounts Report", styles["Title"]))
            range_text = f"Date range: {start.isoformat()} to {end.isoformat()}" if start and end else "Date range: All"
            center_style = styles["Normal"].clone('center')
            center_style.alignment = TA_CENTER
            elems.append(Paragraph(range_text, center_style))
            elems.append(Spacer(1, 6))

            summary_data = [
                ["Metric", "Value"],
                ["Total Student Accounts", str(data.get("total", 0))],
                ["Active Accounts", str(data.get("active", 0))],
                ["Inactive Accounts", str(data.get("inactive", 0))],
            ]

            t = Table(summary_data, colWidths=[300, 100])
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ]))
            elems.append(t)
            elems.append(Spacer(1, 12))

            detail = [["Email", "Role", "Status", "Created At"]]
            for u in data.get("users", []):
                created = u.get("created_at")
                created_date_str = ""
                try:
                    if created is None:
                        created_date_str = ""
                    elif isinstance(created, str):
                        try:
                            created_date_str = datetime.fromisoformat(created).date().isoformat()
                        except Exception:
                            created_date_str = str(created)[:10]
                    else:
                        created_date_str = created.date().isoformat()
                except Exception:
                    created_date_str = str(created)[:10]

                detail.append([
                    str(u.get("username") or ""),
                    str(u.get("role") or ""),
                    str(u.get("status") or ""),
                    created_date_str,
                ])

            if len(detail) > 1:
                dt = Table(detail, repeatRows=1, colWidths=[300, 80, 80, 120])
                dt.setStyle(TableStyle([
                    ("GRID", (0, 0), (-1, -1), 0.25, colors.black),
                    ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ]))
                elems.append(dt)

            doc.build(elems)

            if QMessageBox and self.view:
                QMessageBox.information(self.view, "Saved", f"Report saved to {save_path}")
            return True
        except Exception as e:
            try:
                if QMessageBox and self.view:
                    QMessageBox.warning(self.view, "Error", f"Failed to generate PDF: {e}")
            except Exception:
                pass
            return False
