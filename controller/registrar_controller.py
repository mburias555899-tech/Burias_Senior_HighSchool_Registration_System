"""
Simple Registrar Controller
Wires RegistrarDashboardView buttons and embeds child views using set_main_content(widget).
This implementation loads views directly (RegistrarRegistrationView, RegistrarValidationView,
RegistrarReportsView) and calls `set_main_content` on the dashboard view so content appears
in the same window.
"""
from typing import Optional
import logging

try:
    from view.registrar_dashboard_view import RegistrarDashboardView
    from view.registrar_registration_view import RegistrarRegistrationView
    from view.registrar_validation_view import RegistrarValidationView
    from view.registrar_reports_view import RegistrarReportsView
except Exception:
    # Import failures should not crash module import; controller methods will raise if views missing
    RegistrarDashboardView = None
    RegistrarRegistrationView = None
    RegistrarValidationView = None
    RegistrarReportsView = None
 
from model.student_model import StudentModel
from model.database import DatabaseConnection
        try:
            print("DEBUG: RegistrarController.show_reports called (enter)")
            if RegistrarReportsView is None:
                raise ImportError("RegistrarReportsView not available")

            view = RegistrarReportsView()
            try:
                if hasattr(view, 'set_controller'):
                    try:
                        view.set_controller(self)
                    except Exception:
                        pass
            except Exception:
                pass

            # Populate view using ReportController
            try:
                from controller.registrar_reports_controller import ReportController
                try:
                    self.db.connect()
                except Exception:
                    pass

                conn = None
                try:
                    conn = self.db.get_connection()
                except Exception:
                    conn = None

                try:
                    rc = ReportController(conn)
                    summary = rc.get_summary() or {}
                    tx_rows = rc.get_transaction_log() or []

                    try:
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

                    formatted = []
                    for r in tx_rows:
                        formatted.append({
                            'transaction_date': r.get('registration_date') or r.get('registration_date'),
                            'transaction_type': r.get('status') or r.get('transaction_type') or '',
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

                    try:
                        if hasattr(view, 'print_btn'):
                            try:
                                view.print_btn.clicked.connect(lambda *a: self._export_registrar_pdf())
                            except Exception:
                                pass
                    except Exception:
                        pass
                except Exception:
                    pass
            except Exception:
                pass

            if self.view and hasattr(self.view, 'set_main_content'):
                try:
                    self.view.set_main_content(view)
                    return
                except Exception:
                    pass

            try:
                view.show()
            except Exception:
                pass
        except Exception as e:
            logging.exception("Error showing reports view: %s", e)
        finally:
            try:
                print("DEBUG: RegistrarController.show_reports exiting")
            except Exception:
                pass

    def _export_registrar_pdf(self, filename=None):
        try:
            from datetime import datetime
            try:
                self.db.connect()
            except Exception:
                pass
            conn = None
            try:
                conn = self.db.get_connection()
            except Exception:
                conn = None

            try:
                rc_mod = __import__('controller.registrar_reports_controller', fromlist=['ReportController'])
                ReportController = getattr(rc_mod, 'ReportController', None)
            except Exception:
                ReportController = None

            if ReportController is None:
                print('DEBUG: ReportController not available for PDF export')
                try:
                    self.db.disconnect()
                except Exception:
                    pass
                return False

            reporter = ReportController(conn)
            if not filename:
                filename = f"registrar_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"

            try:
                reporter.export_pdf(filename)
                print(f"DEBUG: Exported registrar PDF to {filename}")
            except Exception as e:
                print("DEBUG: Failed to export registrar PDF:", e)
            try:
                self.db.disconnect()
            except Exception:
                pass
            return True
            view = RegistrarRegistrationView()
            try:
                # allow the child view to receive this controller if it supports it
                if hasattr(view, 'set_controller'):
                    try:
                        view.set_controller(self)
                    except Exception:
                        pass
            except Exception:
                pass

            # Prefer embedding into dashboard body
            if self.view and hasattr(self.view, 'set_main_content'):
                try:
                    self.view.set_main_content(view)
                    return
                except Exception:
                    pass

            # fallback: show as a standalone window
            try:
                view.show()
            except Exception:
                pass
        except Exception as e:
            logging.exception("Error showing registration view: %s", e)

    # -------------------- Student CRUD (DB-backed) --------------------
    def list_students(self):
        """Return list of students (uses StudentModel)."""
        try:
            return self.student_model.get_all_students() or []
        except Exception as e:
            logging.exception("Error listing students: %s", e)
            return []

    def get_student(self, student_id):
        """Return a single student record by id."""
        try:
            return self.student_model.get_student_by_id(student_id)
        except Exception as e:
            logging.exception("Error fetching student %s: %s", student_id, e)
            return None

    def add_student(self, data: dict):
        """Insert a new student record. `data` is a dict of column->value.

        Returns the new student record on success or None on failure.
        """
        cursor = None
        try:
            # permissive allowed fields; adjust to your schema as needed
            allowed = ['user_id', 'first_name', 'middle_name', 'last_name', 'gender', 'birth_date', 'phone', 'address']
            cols = []
            vals = []
            for k in allowed:
                if k in data and data[k] is not None:
                    cols.append(k)
                    vals.append(data[k])

            if not cols:
                raise ValueError('No student fields provided')

            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()
            placeholders = ','.join(['%s'] * len(cols))
            q = f"INSERT INTO students ({', '.join(cols)}) VALUES ({placeholders})"
            cursor.execute(q, tuple(vals))
            conn.commit()
            new_id = getattr(cursor, 'lastrowid', None)
            try:
                cursor.close()
            except Exception:
                pass
            self.db.disconnect()
            if new_id:
                return self.get_student(new_id)
            return None
        except Exception as e:
            logging.exception('Error adding student: %s', e)
            try:
                if cursor:
                    cursor.close()
            except Exception:
                pass
            try:
                self.db.disconnect()
            except Exception:
                pass
            return None

    def update_student(self, student_id, data: dict):
        """Update student record with provided data dict. Returns True on success."""
        cursor = None
        try:
            allowed = ['user_id', 'first_name', 'middle_name', 'last_name', 'gender', 'birth_date', 'phone', 'address']
            sets = []
            vals = []
            for k in allowed:
                if k in data:
                    sets.append(f"{k} = %s")
                    vals.append(data[k])

            if not sets:
                return False

            vals.append(student_id)
            q = f"UPDATE students SET {', '.join(sets)} WHERE student_id = %s"

            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute(q, tuple(vals))
            conn.commit()
            try:
                cursor.close()
            except Exception:
                pass
            self.db.disconnect()
            return True
        except Exception as e:
            logging.exception('Error updating student %s: %s', student_id, e)
            try:
                if cursor:
                    cursor.close()
            except Exception:
                pass
            try:
                self.db.disconnect()
            except Exception:
                pass
            return False

    def delete_student(self, student_id):
        """Delete student by id. Returns True on success."""
        try:
            return self.student_model.delete_student(student_id)
        except Exception as e:
            logging.exception('Error deleting student %s: %s', student_id, e)
            return False

    def show_validation(self):
        """Embed the validation view into the dashboard body."""
        try:
            if RegistrarValidationView is None:
                raise ImportError("RegistrarValidationView not available")

            view = RegistrarValidationView()
            try:
                if hasattr(view, 'set_controller'):
                    try:
                        view.set_controller(self)
                    except Exception:
                        pass
            except Exception:
                pass

            if self.view and hasattr(self.view, 'set_main_content'):
                try:
                    self.view.set_main_content(view)
                    return
                except Exception:
                    pass

            try:
                view.show()
            except Exception:
                pass
        except Exception as e:
            logging.exception("Error showing validation view: %s", e)

    def show_reports(self):
        """Embed the reports view into the dashboard body."""
        try:
            print("DEBUG: RegistrarController.show_reports called (enter)")
            if RegistrarReportsView is None:
                raise ImportError("RegistrarReportsView not available")

            view = RegistrarReportsView()
            try:
                if hasattr(view, 'set_controller'):
                    try:
                        view.set_controller(self)
                    except Exception:
                        pass
            except Exception:
                pass

            if self.view and hasattr(self.view, 'set_main_content'):
                try:
                    self.view.set_main_content(view)
                    return
                except Exception:
                    pass

            try:
                view.show()
            except Exception:
                pass
        except Exception as e:
            logging.exception("Error showing reports view: %s", e)
        finally:
            try:
                print("DEBUG: RegistrarController.show_reports exiting")
            except Exception:
                pass

    # -------------------- lifecycle --------------------
    def close_view(self):
        try:
            if self.view:
                try:
                    self.view.close()
                except Exception:
                    pass
                self.view = None
        except Exception:
            pass
