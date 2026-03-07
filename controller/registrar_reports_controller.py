"""
Registrar Report Controller (logic-only)
Now supports:
- School Year dropdown (computed from registrations.registration_date)
- Summary counts
- Full transaction log table
- Print PDF includes summary + transaction log
"""

from datetime import datetime
from typing import Optional

from model.registration_model import RegistrationModel
from model.database import DatabaseConnection


class RegistrarReportController:
    def __init__(self, main_controller=None, user_id: Optional[int] = None):
        self.main_controller = main_controller
        self.user_id = user_id
        self.registration_model = RegistrationModel()
        self.db = DatabaseConnection()
        self.view = None

    def open_view(self, parent=None):
        from view.registrar_reports_view import RegistrarReportsView

        self.view = RegistrarReportsView(parent)
        self.view.set_controller(self)

        try:
            self.view.refresh_btn.clicked.connect(self.refresh_report)
            self.view.print_btn.clicked.connect(self.print_report)

            # auto-refresh when school year changes (guard if view doesn't provide school_year_cb)
            try:
                if hasattr(self.view, 'school_year_cb') and getattr(self.view, 'school_year_cb') is not None:
                    try:
                        self.view.school_year_cb.currentIndexChanged.connect(self.refresh_report)
                    except Exception:
                        pass
            except Exception:
                pass
        except Exception:
            pass

        # sidebar navigation (same flow)
        try:
            self.view.dashboard_btn.clicked.connect(self._menu_dashboard)
            self.view.registration_btn.clicked.connect(self._menu_registration)

            if hasattr(self.view, "validation_btn"):
                try:
                    self.view.validation_btn.clicked.disconnect()
                except Exception:
                    pass

                try:
                    if self.main_controller and hasattr(self.main_controller, "show_validation"):
                        self.view.validation_btn.clicked.connect(lambda *a: self.main_controller.show_validation(self.user_id))
                    else:
                        self.view.validation_btn.clicked.connect(self.open_validation_embedded)
                except Exception:
                    pass

            self.view.report_btn.clicked.connect(self._menu_report)
            self.view.logout_btn.clicked.connect(self._menu_logout)
        except Exception:
            pass

        # load dropdown + initial report
        self._load_school_years()
        self.refresh_report()
        return self.view

    # ----------------------------
    # Navigation helpers
    # ----------------------------
    def _menu_dashboard(self):
        if self.main_controller and hasattr(self.main_controller, "show_registrar_dashboard"):
            try:
                self.main_controller.show_registrar_dashboard(self.user_id)
            except Exception:
                pass

    def _menu_registration(self):
        if self.main_controller and hasattr(self.main_controller, "show_registration"):
            try:
                self.main_controller.show_registration(self.user_id)
            except Exception:
                pass

    def _menu_report(self):
        if self.main_controller and hasattr(self.main_controller, "show_reports"):
            try:
                self.main_controller.show_reports(self.user_id)
            except Exception:
                pass

    def _menu_logout(self):
        if self.main_controller and hasattr(self.main_controller, "show_login"):
            try:
                try:
                    from PyQt6.QtWidgets import QMessageBox
                    resp = QMessageBox.question(
                        self.view,
                        "Confirm Logout",
                        "Are you sure you want to logout?",
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                    )
                    if resp != QMessageBox.StandardButton.Yes:
                        return
                except Exception:
                    pass

                self.main_controller.show_login()
            except Exception:
                pass

    def open_validation_embedded(self):
        try:
            from controller.registrar_validation_controller import RegistrarValidationController
            val_ctrl = RegistrarValidationController(main_controller=self.main_controller, user_id=self.user_id)

            view = val_ctrl.open_view(parent=self.view)
            try:
                if self.view and hasattr(self.view, "set_main_content"):
                    self.view.set_main_content(view)
                    if self.main_controller:
                        self.main_controller.current_controller = val_ctrl
                    return
            except Exception:
                pass

            try:
                view.show()
            except Exception:
                pass
        except Exception:
            pass

    # ----------------------------
    # School Year Dropdown
    # ----------------------------
    def _load_school_years(self):
        years = []
        cursor = None
        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("""
                SELECT DISTINCT
                  CASE
                    WHEN MONTH(r.registration_date) >= 7
                      THEN CONCAT(YEAR(r.registration_date), '-', YEAR(r.registration_date) + 1)
                    ELSE CONCAT(YEAR(r.registration_date) - 1, '-', YEAR(r.registration_date))
                  END AS school_year
                FROM registrations r
                ORDER BY school_year DESC
            """)
            rows = cursor.fetchall() or []
            years = [r.get("school_year") for r in rows if r.get("school_year")]
        except Exception:
            years = []
        finally:
            try:
                if cursor:
                    cursor.close()
            except Exception:
                pass
            try:
                self.db.disconnect()
            except Exception:
                pass

        if self.view:
            try:
                self.view.set_school_years(years)
            except Exception:
                pass

    # ----------------------------
    # Main Refresh
    # ----------------------------
    def refresh_report(self):
        if not self.view:
            return

        selected_sy = self.view.get_selected_school_year()

        # 1) Summary counts (from registrations)
        summary = self._get_registration_summary(selected_sy)
        try:
            self.view.update_counts(
                summary["total"],
                summary["approved"],
                summary["disapproved"],
                summary["pending"]
            )
        except Exception:
            pass

        # 2) Full Transaction Log
        tx_rows = self._get_transaction_log(selected_sy)
        try:
            self.view.populate_transaction_log(tx_rows)
        except Exception:
            pass

        return {"summary": summary, "transactions": tx_rows}

    def _get_registration_summary(self, school_year: str):
        cursor = None
        total = approved = disapproved = pending = 0

        where = ""
        params = []
        if school_year and school_year != "All":
            where = """
            WHERE
              CASE
                WHEN MONTH(r.registration_date) >= 7
                  THEN CONCAT(YEAR(r.registration_date), '-', YEAR(r.registration_date) + 1)
                ELSE CONCAT(YEAR(r.registration_date) - 1, '-', YEAR(r.registration_date))
              END = %s
            """
            params.append(school_year)

        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor(dictionary=True)

            cursor.execute(f"""
                SELECT
                  COUNT(*) AS total,
                  SUM(CASE WHEN r.status='Approved' THEN 1 ELSE 0 END) AS approved,
                  SUM(CASE WHEN r.status IN ('Rejected','Disapproved','Denied') THEN 1 ELSE 0 END) AS disapproved,
                  SUM(CASE WHEN r.status='Pending' THEN 1 ELSE 0 END) AS pending
                FROM registrations r
                {where}
            """, tuple(params))

            row = cursor.fetchone() or {}
            total = int(row.get("total") or 0)
            approved = int(row.get("approved") or 0)
            disapproved = int(row.get("disapproved") or 0)
            pending = int(row.get("pending") or 0)
        except Exception:
            pass
        finally:
            try:
                if cursor:
                    cursor.close()
            except Exception:
                pass
            try:
                self.db.disconnect()
            except Exception:
                pass

        return {"total": total, "approved": approved, "disapproved": disapproved, "pending": pending}

    def _get_transaction_log(self, school_year: str):
        cursor = None
        rows = []

        where = ""
        params = []
        if school_year and school_year != "All":
            where = """
            WHERE
              CASE
                WHEN MONTH(r.registration_date) >= 7
                  THEN CONCAT(YEAR(r.registration_date), '-', YEAR(r.registration_date) + 1)
                ELSE CONCAT(YEAR(r.registration_date) - 1, '-', YEAR(r.registration_date))
              END = %s
            """
            params.append(school_year)

        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor(dictionary=True)

            cursor.execute(f"""
                SELECT
                  t.transaction_date,
                  t.transaction_type,
                  t.description,
                  COALESCE(NULLIF(u.display_name,''), u.username, 'Unknown Registrar') AS performed_by_name,
                  CONCAT(s.first_name,' ',COALESCE(s.middle_name,''),' ',s.last_name) AS student_name,
                  r.year_level,
                  r.track,
                  r.strand
                FROM transactions t
                JOIN registrations r ON r.registration_id = t.registration_id
                JOIN students s ON s.student_id = r.student_id
                LEFT JOIN users u ON u.user_id = t.performed_by
                {where}
                ORDER BY t.transaction_date DESC
            """, tuple(params))

            fetched = cursor.fetchall() or []
            # format datetime nicely
            for x in fetched:
                try:
                    td = x.get("transaction_date")
                    if td is not None:
                        x["transaction_date"] = str(td)
                except Exception:
                    pass
                rows.append(x)
        except Exception:
            rows = []
        finally:
            try:
                if cursor:
                    cursor.close()
            except Exception:
                pass
            try:
                self.db.disconnect()
            except Exception:
                pass

        return rows

    # ----------------------------
    # Print PDF
    # ----------------------------
    def print_report(self):
        if not self.view:
            return False

        try:
            from PyQt6.QtWidgets import QFileDialog
        except Exception:
            QFileDialog = None

        data = self.refresh_report()
        if not data:
            return False

        save_path = None
        try:
            if QFileDialog:
                fname, _ = QFileDialog.getSaveFileName(
                    self.view,
                    "Save PDF",
                    "registrations_report.pdf",
                    "PDF Files (*.pdf)"
                )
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
        except Exception:
            return False

        summary = data["summary"]
        tx_rows = data["transactions"]
        selected_sy = self.view.get_selected_school_year()

        styles = getSampleStyleSheet()
        doc = SimpleDocTemplate(save_path, pagesize=letter)
        elems = []

        elems.append(Paragraph("Registrations Report", styles["Title"]))
        elems.append(Paragraph(f"School Year: {selected_sy}", styles["Normal"]))
        elems.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles["Normal"]))
        elems.append(Spacer(1, 12))

        # Summary table
        sum_data = [
            ["Metric", "Value"],
            ["Total Registrations", str(summary["total"])],
            ["Approved", str(summary["approved"])],
            ["Disapproved", str(summary["disapproved"])],
            ["Pending", str(summary["pending"])],
        ]
        t1 = Table(sum_data, hAlign="LEFT")
        t1.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("PADDING", (0, 0), (-1, -1), 6),
        ]))
        elems.append(t1)
        elems.append(Spacer(1, 14))

        # Transaction log table
        elems.append(Paragraph("Full Transaction Log", styles["Heading2"]))
        log_data = [["Date & Time", "Action", "Description", "Performed By", "Student", "Year", "Track", "Strand"]]
        for r in tx_rows:
            log_data.append([
                str(r.get("transaction_date", "")),
                str(r.get("transaction_type", "")),
                str(r.get("description", "")),
                str(r.get("performed_by_name", "")),
                str(r.get("student_name", "")),
                str(r.get("year_level", "")),
                str(r.get("track", "")),
                str(r.get("strand", "")),
            ])

        t2 = Table(log_data, repeatRows=1)
        t2.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("PADDING", (0, 0), (-1, -1), 4),
        ]))
        elems.append(t2)

        doc.build(elems)
        return True