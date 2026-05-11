from typing import Optional
import logging

try:
    from view.registrar_dashboard_view import RegistrarDashboardView
    from view.registrar_registration_view import RegistrarRegistrationView
    from view.registrar_validation_view import RegistrarValidationView
    from view.registrar_reports_view import RegistrarReportsView
except Exception:
    RegistrarDashboardView = None
    RegistrarRegistrationView = None
    RegistrarValidationView = None
    RegistrarReportsView = None
 
from model.student_model import StudentModel
from database.database import DatabaseConnection
        try:
            logging.debug("RegistrarController.show_reports called (enter)")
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
                logging.debug("RegistrarController.show_reports exiting")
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
                logging.debug('ReportController not available for PDF export')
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
                logging.debug("Exported registrar PDF to %s", filename)
            except Exception as e:
                logging.debug("Failed to export registrar PDF: %s", e)
            try:
                self.db.disconnect()
            except Exception:
                pass
            return True
            view = RegistrarRegistrationView()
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
            logging.exception("Error showing registration view: %s", e)

    def list_students(self):
        try:
            return self.student_model.get_all_students() or []
        except Exception as e:
            logging.exception("Error listing students: %s", e)
            return []

    def get_student(self, student_id):
        try:
            return self.student_model.get_student_by_id(student_id)
        except Exception as e:
            logging.exception("Error fetching student %s: %s", student_id, e)
            return None

    def add_student(self, data: dict):
        cursor = None
        try:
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
        try:
            return self.student_model.delete_student(student_id)
        except Exception as e:
            logging.exception('Error deleting student %s: %s', student_id, e)
            return False

    def show_validation(self):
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
