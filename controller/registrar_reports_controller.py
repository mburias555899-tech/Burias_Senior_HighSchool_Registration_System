import mysql.connector
from report.report_generator import generate_registrar_pdf

class ReportController:

    def __init__(self, db_connection):
        self.db = db_connection


    # SUMMARY COUNTS
    def get_summary(self):

        cursor = self.db.cursor(dictionary=True)

        query = """
        SELECT 
            COUNT(*) AS total,
            SUM(status='Approved') AS approved,
            SUM(status='Disapproved') AS disapproved,
            SUM(status='Pending') AS pending,
            SUM(year_level='Grade 11') AS grade11,
            SUM(year_level='Grade 12') AS grade12
        FROM registrations
        """

        cursor.execute(query)
        result = cursor.fetchone()

        cursor.close()

        return result


    # TRANSACTION LOG
    def get_transaction_log(self):

        cursor = self.db.cursor(dictionary=True)

        query = """
        SELECT
            r.registration_date,
            r.status,
            CONCAT(s.first_name,' ',s.last_name) AS student_name,
            r.year_level,
            r.track,
            r.strand
        FROM registrations r
        JOIN students s 
        ON r.student_id = s.student_id
        ORDER BY r.registration_date DESC
        """

        cursor.execute(query)
        rows = cursor.fetchall()

        cursor.close()

        return rows


    # STRAND DISTRIBUTION
    def get_strand_distribution(self):

        cursor = self.db.cursor()

        query = """
        SELECT strand, COUNT(*)
        FROM registrations
        GROUP BY strand
        """

        cursor.execute(query)
        data = cursor.fetchall()

        cursor.close()

        return data


    # EXPORT PDF
    def export_pdf(self, filename="registrar_report.pdf"):

        summary = self.get_summary()
        transactions = self.get_transaction_log()
        strands = self.get_strand_distribution()

        generate_registrar_pdf(
            filename,
            summary,
            transactions,
            strands
        )


class RegistrarReportController:
    """GUI controller that wraps ReportController data helpers and provides an `open_view` API.

    This class is used by dashboard code which expects a controller with `open_view(parent)`
    that returns a `RegistrarReportsView` ready to be embedded.
    """

    def __init__(self, main_controller=None, user_id=None):
        self.main_controller = main_controller
        self.user_id = user_id
        self._temp_db = None
        self.view = None

    def _get_connection(self):
        # Try to obtain a DB connection from main_controller.db if available
        try:
            mc = self.main_controller
            if mc is not None:
                db = getattr(mc, 'db', None)
                if db is not None:
                    try:
                        db.connect()
                    except Exception:
                        pass
                    return db.get_connection()
        except Exception:
            pass

        # Fallback: create a temporary DatabaseConnection
        try:
            from model.database import DatabaseConnection
            db = DatabaseConnection()
            db.connect()
            self._temp_db = db
            return db.get_connection()
        except Exception:
            return None

    def open_view(self, parent=None):
        try:
            from view.registrar_reports_view import RegistrarReportsView
        except Exception:
            return None

        try:
            conn = self._get_connection()
            rc = ReportController(conn) if conn is not None else ReportController(conn)

            # create and populate view
            view = RegistrarReportsView(parent)
            try:
                view.set_controller(self)
            except Exception:
                pass

            # summary
            try:
                summary = rc.get_summary() or {}
                total = summary.get('total', 0)
                approved = summary.get('approved', 0)
                disapproved = summary.get('disapproved', 0)
                pending = summary.get('pending', 0)
                try:
                    view.update_counts(total, approved, disapproved, pending)
                except Exception:
                    pass
            except Exception:
                pass

            # transactions
            try:
                tx_rows = rc.get_transaction_log() or []
                formatted = []
                for r in tx_rows:
                    formatted.append({
                        'transaction_date': r.get('registration_date') or r.get('registration_date'),
                        'transaction_type': r.get('status') or '',
                        'description': r.get('description') or '',
                        'performed_by_name': r.get('performed_by') or '',
                        'student_name': r.get('student_name') or '',
                        'year_level': r.get('year_level') or '',
                        'track': r.get('track') or '',
                        'strand': r.get('strand') or '',
                    })
                try:
                    view.populate_transaction_log(formatted)
                except Exception:
                    pass
            except Exception:
                pass

            # wire print button
            try:
                if hasattr(view, 'print_btn'):
                    try:
                        view.print_btn.clicked.connect(lambda *a, rc=rc: rc.export_pdf())
                    except Exception:
                        pass
            except Exception:
                pass

            self.view = view
            return view
        except Exception:
            return None

    def show(self):
        v = None
        try:
            v = self.open_view(parent=None)
        except Exception:
            pass
        try:
            if v is not None:
                v.show()
        except Exception:
            pass

    def close_view(self):
        try:
            if self.view is not None:
                try:
                    self.view.close()
                except Exception:
                    pass
                self.view = None
        except Exception:
            pass