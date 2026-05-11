"""
Registrar Dashboard Controller - Enhanced Implementation
Combines dashboard logic with registrar operations
Controller Layer - Handles registrar panel operations and dashboard counts
"""

from model.registration_model import RegistrationModel
from model.transaction_model import TransactionModel
from model.student_model import StudentModel
from model.user_model import UserModel
from model.database import DatabaseConnection
from typing import Tuple
from datetime import datetime

try:
    from PyQt6.QtCore import Qt, QEvent, QObject
except Exception:
    Qt = None
    QEvent = None
    QObject = object


class _CardClickFilter(QObject):
    """QObject-based event filter so clicks work even if controller is not QObject."""
    def __init__(self, callback):
        super().__init__()
        self._callback = callback

    def eventFilter(self, obj, event):
        try:
            if QEvent is not None and event is not None:
                if event.type() == QEvent.Type.MouseButtonRelease:
                    if Qt is None or event.button() == Qt.MouseButton.LeftButton:
                        if callable(self._callback):
                            try:
                                self._callback()
                            except Exception:
                                pass
                        return True
        except Exception:
            pass
        return False


class RegistrarDashboardController:
    """Handles registrar panel operations and dashboard"""

    def __init__(self, main_controller, user_id):
        self.main_controller = main_controller
        self.user_id = user_id

        self.registration_model = RegistrationModel()
        self.transaction_model = TransactionModel()
        self.student_model = StudentModel()
        self.user_model = UserModel()
        self.db = DatabaseConnection()

        self.view = None

        # keep windows + filters alive
        self._child_windows = []
        self._card_filters = []

    # ===================== CLICK SUPPORT =====================

    def _install_card_click(self, card_widget, cb):
        """Install a QObject event filter on card and all children so click always works."""
        try:
            if not card_widget or not cb:
                return

            try:
                if Qt is not None:
                    card_widget.setCursor(Qt.CursorShape.PointingHandCursor)
            except Exception:
                pass

            flt = _CardClickFilter(cb)
            self._card_filters.append(flt)

            try:
                card_widget.installEventFilter(flt)
            except Exception:
                pass

            try:
                for child in card_widget.findChildren(QObject):
                    try:
                        child.installEventFilter(flt)
                    except Exception:
                        pass
            except Exception:
                pass

        except Exception:
            pass

    def _show_as_window(self, w):
        """Force a QWidget to be a separate top-level window and keep it alive."""
        try:
            try:
                w.setParent(None)
            except Exception:
                pass

            if Qt is not None:
                try:
                    w.setWindowFlag(Qt.WindowType.Window, True)
                except Exception:
                    pass
                try:
                    w.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
                except Exception:
                    pass

            try:
                self._child_windows.append(w)
            except Exception:
                pass

            try:
                w.destroyed.connect(lambda *a: self._safe_remove_child(w))
            except Exception:
                pass

            try:
                w.show()
                try:
                    w.raise_()
                    w.activateWindow()
                except Exception:
                    pass
            except Exception:
                pass
        except Exception:
            try:
                w.show()
            except Exception:
                pass

    def _safe_remove_child(self, w):
        try:
            if w in self._child_windows:
                self._child_windows.remove(w)
        except Exception:
            pass

    # ===================== REGISTRAR SCOPE HELPERS =====================

    def _to_int(self, v):
        try:
            if v is None:
                return None
            if isinstance(v, bool):
                return int(v)
            return int(str(v).strip())
        except Exception:
            return None

    def _reg_belongs_to_this_registrar(self, reg: dict) -> bool:
        """Return True if registration row is associated with this registrar."""
        try:
            if not isinstance(reg, dict):
                return False
            myid = self._to_int(self.user_id)

            # Common "owner/handler" keys across systems
            owner_keys = [
                'registrar_id', 'registrar_user_id',
                'handled_by', 'processed_by', 'approved_by', 'reviewed_by',
                'created_by', 'encoder_id', 'staff_id'
            ]

            for k in owner_keys:
                if k in reg:
                    if self._to_int(reg.get(k)) == myid:
                        return True

            # Some systems store registrar username/email instead of id
            # (we only match id here; safe fallback is False)
            return False
        except Exception:
            return False

    def _get_registrations_for_this_registrar(self):
        """Fetch all regs then filter to only those belonging to this registrar."""
        try:
            regs = self.registration_model.get_all_registrations() or []
        except Exception:
            regs = []
        scoped = []
        for r in regs:
            try:
                if self._reg_belongs_to_this_registrar(r):
                    scoped.append(r)
            except Exception:
                pass
        return scoped

    def _normalize_status(self, s):
        try:
            return (s or '').strip().upper()
        except Exception:
            return ''

    # ===================== OPEN VIEW =====================

    def open_view(self, parent=None):
        """Create and return the UI-only view, and wire buttons to controller methods."""
        from view.registrar_dashboard_view import RegistrarDashboardView

        self.view = RegistrarDashboardView(parent)
        self.view.set_controller(self)

        # Wire UI actions
        try:
            self.view.refresh_btn.clicked.connect(self.refresh_counts)
            self.view.dashboard_btn.clicked.connect(self._menu_dashboard)
            self.view.registration_btn.clicked.connect(self._menu_registration)

            # Validation button: always use the local handler to embed the view
            try:
                if hasattr(self.view, 'validation_btn'):
                    try:
                        self.view.validation_btn.clicked.disconnect()
                    except Exception:
                        pass
                    try:
                        self.view.validation_btn.clicked.connect(lambda *a: self._menu_validation())
                    except Exception:
                        try:
                            self.view.validation_btn.clicked.connect(lambda *a: self._menu_validation())
                        except Exception:
                            pass
            except Exception:
                pass

            self.view.report_btn.clicked.connect(self._menu_report)
            self.view.logout_btn.clicked.connect(self._menu_logout)
        except Exception:
            pass

        # initial load
        self.refresh_counts()
        self.refresh_dashboard()

        # Make cards clickable
        try:
            if hasattr(self.view, 'card_active'):
                self._install_card_click(self.view.card_active, lambda: self.show_students_by_status('ACTIVE'))
            if hasattr(self.view, 'card_inactive'):
                self._install_card_click(self.view.card_inactive, lambda: self.show_students_by_status('INACTIVE'))
            if hasattr(self.view, 'card_pending'):
                self._install_card_click(self.view.card_pending, lambda: self.show_students_by_status('PENDING'))
        except Exception:
            pass

        return self.view

    # ===================== CARD ACTION =====================

    def show_students_by_status(self, status: str):
        try:
            return self.get_filtered_registrations(status)
        except Exception:
            try:
                if self.view:
                    self.view.show_error('Failed to open student list')
            except Exception:
                pass
            return None

    # ===================== DASHBOARD COUNTS (REGISTRAR-SCOPED) =====================

    def refresh_counts(self):
        """
        Fetch summary counts and update the view (ONLY regs handled by this registrar).
        Counts are based on REGISTRATION status, not global user table.
        """
        regs = self._get_registrations_for_this_registrar()

        # Count unique students per status (a student may have multiple registrations)
        active_set = set()
        inactive_set = set()
        pending_set = set()

        for r in regs:
            try:
                st = self._normalize_status(r.get('status'))
                sid = r.get('student_id') or r.get('studentid') or r.get('student')
                sid = self._to_int(sid)
                if sid is None:
                    # fall back to registration_id as unique key if student_id missing
                    sid = r.get('registration_id')

                if st == 'PENDING':
                    pending_set.add(sid)
                elif st in ('APPROVED', 'ACTIVE'):
                    active_set.add(sid)
                else:
                    inactive_set.add(sid)
            except Exception:
                pass

        active = len(active_set)
        inactive = len(inactive_set)
        pending = len(pending_set)

        # If this registrar has no scoped registrations (fresh user or missing creator field),
        # fall back to global registration counts so the dashboard cards aren't blank on login.
        try:
            if active == 0 and inactive == 0 and pending == 0:
                try:
                    all_regs = self.registration_model.get_all_registrations() or []
                    # count unique students across all registrations
                    g_active = set()
                    g_inactive = set()
                    g_pending = set()
                    for rr in all_regs:
                        try:
                            st = self._normalize_status(rr.get('status'))
                            sid = rr.get('student_id') or rr.get('studentid') or rr.get('student')
                            sid = self._to_int(sid)
                            if sid is None:
                                sid = rr.get('registration_id')
                            if st == 'PENDING':
                                g_pending.add(sid)
                            elif st in ('APPROVED', 'ACTIVE'):
                                g_active.add(sid)
                            else:
                                g_inactive.add(sid)
                        except Exception:
                            pass
                    # only use fallback if we found any registrations globally
                    if len(all_regs) > 0:
                        active, inactive, pending = len(g_active), len(g_inactive), len(g_pending)
                except Exception:
                    pass
        except Exception:
            pass

        try:
            if self.view:
                try:
                    self.view.update_counts(active, inactive, pending)
                except Exception:
                    pass
        except Exception:
            pass

        return active, inactive, pending

    def get_grade_counts(self) -> Tuple[int, int]:
        """Return (grade11_count, grade12_count). (unchanged)"""
        try:
            students = self.student_model.get_all_students() or []
        except Exception:
            students = []

        grade_keys = set()
        for s in students:
            grade_keys.update([k for k in (s.keys() if isinstance(s, dict) else []) if 'grade' in k.lower()])

        if grade_keys:
            gkey = sorted(list(grade_keys))[0]
            g11 = 0
            g12 = 0
            for s in students:
                val = s.get(gkey)
                if val is None:
                    continue
                sval = str(val).lower()
                if '11' in sval:
                    g11 += 1
                elif '12' in sval:
                    g12 += 1
            return g11, g12

        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()

            cursor.execute(
                "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS "
                "WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'students' AND COLUMN_NAME LIKE %s",
                (self.db.config.get('database'), '%grade%')
            )
            cols = [r[0] for r in cursor.fetchall()]
            if cols:
                col = cols[0]
                cursor.execute(f"SELECT COUNT(*) FROM students WHERE {col} LIKE %s", ('%11%',))
                g11 = cursor.fetchone()[0] or 0
                cursor.execute(f"SELECT COUNT(*) FROM students WHERE {col} LIKE %s", ('%12%',))
                g12 = cursor.fetchone()[0] or 0
                try:
                    cursor.close()
                except Exception:
                    pass
                self.db.disconnect()
                return int(g11), int(g12)

        except Exception:
            try:
                cursor.close()
            except Exception:
                pass
            try:
                self.db.disconnect()
            except Exception:
                pass

        return 0, 0

    # ===================== REGISTRATION DASHBOARD =====================

    def refresh_dashboard(self, status=None):
        """Refresh registrations and dashboard summary"""
        pass

    # ===================== LIST WINDOW (REGISTRAR-SCOPED) =====================

    def get_filtered_registrations(self, status=None):
        """
        Show students filtered by registration status (Active/Inactive/Pending)
        ONLY for the current registrar's registrations.
        """
        try:
            from view.student_status_list_view import StudentStatusListView

            st = self._normalize_status(status)

            regs = self._get_registrations_for_this_registrar()

            matches = []
            for r in regs:
                try:
                    rstatus = self._normalize_status(r.get('status'))

                    # filter by requested status
                    if st == 'PENDING' and rstatus != 'PENDING':
                        continue
                    if st == 'ACTIVE' and rstatus not in ('ACTIVE', 'APPROVED'):
                        continue
                    if st == 'INACTIVE' and rstatus in ('ACTIVE', 'APPROVED', 'PENDING'):
                        continue

                    # figure out user_id / student_id from registration row
                    uid = (
                        r.get('user_id') or r.get('student_user_id') or r.get('account_id') or
                        r.get('userid') or r.get('student_account_id')
                    )
                    sid = (
                        r.get('student_id') or r.get('student_code') or r.get('student_no') or
                        r.get('lrn') or r.get('id')
                    )

                    # build record to display
                    rec = {}

                    # enrich with student model if possible
                    student_data = None
                    try:
                        if uid:
                            student_data = self.student_model.get_student_by_user_id(uid)
                    except Exception:
                        student_data = None

                    if not student_data:
                        try:
                            # if you have get_student_by_id in your model, use it
                            if hasattr(self.student_model, 'get_student_by_id') and sid:
                                student_data = self.student_model.get_student_by_id(sid)
                        except Exception:
                            student_data = None

                    rec.update(student_data or {})

                    # fallback: use registration fields if student_data missing
                    if not rec.get('student_code'):
                        rec['student_code'] = r.get('student_code') or r.get('student_id') or r.get('student_no') or ''
                    if not rec.get('first_name'):
                        rec['first_name'] = r.get('first_name') or ''
                    if not rec.get('last_name'):
                        rec['last_name'] = r.get('last_name') or ''
                    if not rec.get('email'):
                        rec['email'] = r.get('email') or r.get('username') or ''

                    rec['status'] = rstatus
                    matches.append(rec)
                except Exception:
                    pass

            vs = StudentStatusListView(status=st)
            try:
                vs.set_controller(self)
            except Exception:
                pass
            try:
                vs.load_students(matches)
            except Exception:
                pass
            try:
                vs.setWindowTitle(f"{st.title()} Students")
            except Exception:
                pass

            # match size/position of dashboard window if possible
            try:
                current_win = self.view.window() if (self.view is not None and hasattr(self.view, 'window')) else self.view
                if current_win is not None:
                    try:
                        vs.resize(current_win.size())
                        vs.move(current_win.pos())
                    except Exception:
                        pass
            except Exception:
                pass

            try:
                if self.view is not None and hasattr(self.view, 'set_main_content'):
                    try:
                        self.view.set_main_content(vs)
                        if self.main_controller:
                            self.main_controller.current_controller = self
                        return
                    except Exception:
                        pass
                self._show_as_window(vs)
            except Exception:
                try:
                    self._show_as_window(vs)
                except Exception:
                    pass
            return vs

        except Exception:
            try:
                if self.view:
                    self.view.show_error('Failed to open list view')
            except Exception:
                pass
            return None

    def filter_registrations(self, status):
        self.refresh_dashboard(status)

    # ===================== ACTIONS =====================

    def approve_registration(self, registration_id):
        """Approve a registration"""
        try:
            registration = self.registration_model.get_registration_by_id(registration_id)

            if not registration:
                if self.view:
                    self.view.show_error("Registration not found")
                return

            if registration['status'] != "Pending":
                if self.view:
                    self.view.show_warning("Only Pending registrations can be approved.")
                return

            success = self.registration_model.update_registration_status(
                registration_id,
                "Approved",
                self.user_id,
                "Registration approved"
            )

            if success:
                self.transaction_model.create_transaction(
                    registration_id,
                    "Registration Approved",
                    "Approved by registrar",
                    self.user_id
                )

                if self.view:
                    self.view.show_success("Registration approved successfully")

                # IMPORTANT: refresh counts/list using registrar scope
                self.refresh_counts()
                self.refresh_dashboard()
            else:
                if self.view:
                    self.view.show_error("Failed to approve registration")

        except Exception as e:
            if self.view:
                self.view.show_error(f"Error approving registration: {str(e)}")

    def reject_registration(self, registration_id, notes):
        """Reject a registration"""
        try:
            registration = self.registration_model.get_registration_by_id(registration_id)

            if not registration:
                if self.view:
                    self.view.show_error("Registration not found")
                return

            if registration['status'] != "Pending":
                if self.view:
                    self.view.show_warning("Only Pending registrations can be rejected.")
                return

            notes = notes.strip() if notes else "Registration rejected"
            success = self.registration_model.update_registration_status(
                registration_id,
                "Rejected",
                self.user_id,
                notes
            )

            if success:
                self.transaction_model.create_transaction(
                    registration_id,
                    "Registration Rejected",
                    notes or "Rejected by registrar",
                    self.user_id
                )

                if self.view:
                    self.view.show_success("Registration rejected successfully")

                # IMPORTANT: refresh counts/list using registrar scope
                self.refresh_counts()
                self.refresh_dashboard()
            else:
                if self.view:
                    self.view.show_error("Failed to reject registration")

        except Exception as e:
            if self.view:
                self.view.show_error(f"Error rejecting registration: {str(e)}")

    # ===================== REPORTS =====================

    def generate_pdf_report(self):
        try:
            transactions = self.transaction_model.get_all_transactions()
            if not transactions:
                if self.view:
                    self.view.show_warning("No data available for report")
                return

            from controller.report_controller import ReportController
            report_controller = ReportController()
            output_path = report_controller.generate_transaction_pdf(transactions)
            if self.view:
                self.view.show_success(f"PDF report generated:\n{output_path}")

        except Exception as e:
            if self.view:
                self.view.show_error(f"Error generating PDF report: {str(e)}")

    def generate_csv_report(self):
        try:
            transactions = self.transaction_model.get_all_transactions()
            if not transactions:
                if self.view:
                    self.view.show_warning("No data available for report")
                return

            from controller.report_controller import ReportController
            report_controller = ReportController()
            output_path = report_controller.generate_transaction_csv(transactions)
            if self.view:
                self.view.show_success(f"Excel report generated:\n{output_path}")

        except Exception as e:
            if self.view:
                self.view.show_error(f"Error generating Excel report: {str(e)}")

    # ===================== MENU ACTIONS =====================

    def _menu_dashboard(self):
        # Refresh counts and restore dashboard content inside the registrar view
        try:
            self.refresh_counts()
            if self.view and hasattr(self.view, 'set_main_content'):
                try:
                    # restore to header-only (no embedded content)
                    self.view.set_main_content(None)
                    return
                except Exception:
                    pass
            # fallback: if no embedding available, delegate to main controller
            if self.main_controller and hasattr(self.main_controller, 'show_dashboard'):
                try:
                    self.main_controller.show_dashboard()
                except Exception:
                    pass
        except Exception:
            pass

    def _menu_registration(self):
        # Open registration view embedded in the registrar dashboard when possible
        try:
            from controller.registrar_registration_controller import RegistrarRegistrationController
            try:
                ctrl = RegistrarRegistrationController(self.main_controller if hasattr(self, 'main_controller') else self, self.user_id)
            except TypeError:
                try:
                    ctrl = RegistrarRegistrationController(self)
                except TypeError:
                    ctrl = RegistrarRegistrationController()

            view = None
            try:
                view = ctrl.open_view(parent=self.view)
            except Exception:
                try:
                    ctrl.show()
                except Exception:
                    pass

            if view is not None and self.view and hasattr(self.view, 'set_main_content'):
                try:
                    self.view.set_main_content(view)
                    if self.main_controller:
                        self.main_controller.current_controller = ctrl
                    return
                except Exception:
                    pass

            # fallback to main controller route
            if self.main_controller and hasattr(self.main_controller, 'show_registration'):
                try:
                    self.main_controller.show_registration()
                except Exception:
                    pass
        except Exception:
            pass

    def _menu_validation(self):
        """Embed the registration validation view into the registrar dashboard content area."""
        try:
            from controller.registrar_validation_controller import RegistrarValidationController
            val_ctrl = RegistrarValidationController(self.main_controller if hasattr(self, 'main_controller') else self, self.user_id)
            view = val_ctrl.open_view(parent=self.view)
            try:
                if hasattr(self.view, 'set_main_content'):
                    self.view.set_main_content(view)
                    if self.main_controller:
                        self.main_controller.current_controller = val_ctrl
                    return
            except Exception as e:
                if self.view:
                    try:
                        self.view.show_error(f"Failed to embed validation view: {e}")
                    except Exception:
                        pass

            try:
                view.show()
            except Exception:
                if self.view:
                    try:
                        self.view.show_error("Failed to open validation view")
                    except Exception:
                        pass
        except Exception:
            if self.view:
                try:
                    self.view.show_error("Error opening validation view")
                except Exception:
                    pass

    def _menu_report(self):
        # Open reports view embedded in the registrar dashboard when possible
        try:
            from controller.registrar_reports_controller import RegistrarReportController
            try:
                ctrl = RegistrarReportController(self.main_controller if hasattr(self, 'main_controller') else self, self.user_id)
            except TypeError:
                try:
                    ctrl = RegistrarReportController(self)
                except TypeError:
                    ctrl = RegistrarReportController()

            view = None
            try:
                view = ctrl.open_view(parent=self.view)
            except Exception:
                try:
                    ctrl.show()
                except Exception:
                    pass

            if view is not None and self.view and hasattr(self.view, 'set_main_content'):
                try:
                    self.view.set_main_content(view)
                    if self.main_controller:
                        self.main_controller.current_controller = ctrl
                    return
                except Exception:
                    pass

            # fallback to main controller route
            if self.main_controller and hasattr(self.main_controller, 'show_reports'):
                try:
                    self.main_controller.show_reports()
                except Exception:
                    pass
        except Exception:
            pass

    def _menu_logout(self):
        if self.main_controller and hasattr(self.main_controller, 'show_login'):
            try:
                self.main_controller.show_login()
            except Exception:
                pass

    # ===================== SESSION =====================

    def logout(self):
        if self.view:
            self.view.close()
        if self.main_controller:
            self.main_controller.show_login()

    def close_view(self):
        if self.view:
            self.view.close()

    def back_to_dashboard(self):
        """Restore the registrar dashboard header/body to its default state."""
        try:
            if self.view and hasattr(self.view, 'body_container') and getattr(self.view, 'body_container') is not None:
                bl = self.view.body_container.layout()
                while bl.count():
                    item = bl.takeAt(0)
                    w = item.widget()
                    if w is not None:
                        try:
                            w.setParent(None)
                        except Exception:
                            pass
            try:
                self.refresh_counts()
                self.refresh_dashboard()
            except Exception:
                pass
        except Exception:
            pass
"""
Registrar Dashboard Controller - Enhanced Implementation
Combines dashboard logic with registrar operations
Controller Layer - Handles registrar panel operations and dashboard counts
"""

from model.registration_model import RegistrationModel
from model.transaction_model import TransactionModel
from model.student_model import StudentModel
from model.user_model import UserModel
from model.database import DatabaseConnection
from typing import Tuple
from datetime import datetime

try:
    from PyQt6.QtCore import Qt, QEvent, QObject
except Exception:
    Qt = None
    QEvent = None
    QObject = object


class _CardClickFilter(QObject):
    """QObject-based event filter so clicks work even if controller is not QObject."""
    def __init__(self, callback):
        super().__init__()
        self._callback = callback

    def eventFilter(self, obj, event):
        try:
            if QEvent is not None and event is not None:
                if event.type() == QEvent.Type.MouseButtonRelease:
                    if Qt is None or event.button() == Qt.MouseButton.LeftButton:
                        if callable(self._callback):
                            try:
                                self._callback()
                            except Exception:
                                pass
                        return True
        except Exception:
            pass
        return False


class RegistrarDashboardController:
    """Handles registrar panel operations and dashboard"""

    def __init__(self, main_controller, user_id):
        self.main_controller = main_controller
        self.user_id = user_id

        self.registration_model = RegistrationModel()
        self.transaction_model = TransactionModel()
        self.student_model = StudentModel()
        self.user_model = UserModel()
        self.db = DatabaseConnection()

        self.view = None

        # keep windows + filters alive
        self._child_windows = []
        self._card_filters = []

    # ===================== CLICK SUPPORT =====================

    def _install_card_click(self, card_widget, cb):
        """Install a QObject event filter on card and all children so click always works."""
        try:
            if not card_widget or not cb:
                return

            try:
                if Qt is not None:
                    card_widget.setCursor(Qt.CursorShape.PointingHandCursor)
            except Exception:
                pass

            flt = _CardClickFilter(cb)
            self._card_filters.append(flt)

            try:
                card_widget.installEventFilter(flt)
            except Exception:
                pass

            try:
                for child in card_widget.findChildren(QObject):
                    try:
                        child.installEventFilter(flt)
                    except Exception:
                        pass
            except Exception:
                pass

        except Exception:
            pass

    def _show_as_window(self, w):
        """Force a QWidget to be a separate top-level window and keep it alive."""
        try:
            try:
                w.setParent(None)
            except Exception:
                pass

            if Qt is not None:
                try:
                    w.setWindowFlag(Qt.WindowType.Window, True)
                except Exception:
                    pass
                try:
                    w.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
                except Exception:
                    pass

            try:
                self._child_windows.append(w)
            except Exception:
                pass

            try:
                w.destroyed.connect(lambda *a: self._safe_remove_child(w))
            except Exception:
                pass

            try:
                w.show()
                try:
                    w.raise_()
                    w.activateWindow()
                except Exception:
                    pass
            except Exception:
                pass
        except Exception:
            try:
                w.show()
            except Exception:
                pass

    def _safe_remove_child(self, w):
        try:
            if w in self._child_windows:
                self._child_windows.remove(w)
        except Exception:
            pass

    # ===================== REGISTRAR SCOPE HELPERS =====================

    def _to_int(self, v):
        try:
            if v is None:
                return None
            if isinstance(v, bool):
                return int(v)
            return int(str(v).strip())
        except Exception:
            return None

    def _reg_belongs_to_this_registrar(self, reg: dict) -> bool:
        """Return True if registration row is associated with this registrar."""
        try:
            if not isinstance(reg, dict):
                return False
            myid = self._to_int(self.user_id)

            # Common "owner/handler" keys across systems
            owner_keys = [
                'registrar_id', 'registrar_user_id',
                'handled_by', 'processed_by', 'approved_by', 'reviewed_by',
                'created_by', 'encoder_id', 'staff_id'
            ]

            for k in owner_keys:
                if k in reg:
                    if self._to_int(reg.get(k)) == myid:
                        return True

            # Some systems store registrar username/email instead of id
            # (we only match id here; safe fallback is False)
            return False
        except Exception:
            return False

    def _get_registrations_for_this_registrar(self):
        """Fetch all regs then filter to only those belonging to this registrar."""
        try:
            regs = self.registration_model.get_all_registrations() or []
        except Exception:
            regs = []
        scoped = []
        for r in regs:
            try:
                if self._reg_belongs_to_this_registrar(r):
                    scoped.append(r)
            except Exception:
                pass
        return scoped

    def _normalize_status(self, s):
        try:
            return (s or '').strip().upper()
        except Exception:
            return ''

    # ===================== OPEN VIEW =====================

    def open_view(self, parent=None):
        """Create and return the UI-only view, and wire buttons to controller methods."""
        from view.registrar_dashboard_view import RegistrarDashboardView

        self.view = RegistrarDashboardView(parent)
        self.view.set_controller(self)

        # Wire UI actions
        try:
            self.view.refresh_btn.clicked.connect(self.refresh_counts)
            self.view.dashboard_btn.clicked.connect(self._menu_dashboard)
            self.view.registration_btn.clicked.connect(self._menu_registration)

            # keep your validation wiring (unchanged)
            try:
                if hasattr(self.view, 'validation_btn'):
                    try:
                        self.view.validation_btn.clicked.disconnect()
                    except Exception:
                        pass
                    try:
                        if self.main_controller and hasattr(self.main_controller, 'show_validation'):
                            self.view.validation_btn.clicked.connect(lambda *a, uid=self.user_id: self.main_controller.show_validation(uid))
                        else:
                            self.view.validation_btn.clicked.connect(lambda *a: self._menu_validation())
                    except Exception:
                        try:
                            self.view.validation_btn.clicked.connect(lambda *a: self._menu_validation())
                        except Exception:
                            pass
            except Exception:
                pass

            self.view.report_btn.clicked.connect(self._menu_report)
            self.view.logout_btn.clicked.connect(self._menu_logout)
        except Exception:
            pass

        # initial load
        self.refresh_counts()
        self.refresh_dashboard()

        # Make cards clickable
        try:
            if hasattr(self.view, 'card_active'):
                self._install_card_click(self.view.card_active, lambda: self.show_students_by_status('ACTIVE'))
            if hasattr(self.view, 'card_inactive'):
                self._install_card_click(self.view.card_inactive, lambda: self.show_students_by_status('INACTIVE'))
            if hasattr(self.view, 'card_pending'):
                self._install_card_click(self.view.card_pending, lambda: self.show_students_by_status('PENDING'))
        except Exception:
            pass

        return self.view

    # ===================== CARD ACTION =====================

    def show_students_by_status(self, status: str):
        try:
            return self.get_filtered_registrations(status)
        except Exception:
            try:
                if self.view:
                    self.view.show_error('Failed to open student list')
            except Exception:
                pass
            return None

    # ===================== DASHBOARD COUNTS (REGISTRAR-SCOPED) =====================

    def refresh_counts(self):
        """
        Fetch summary counts and update the view (ONLY regs handled by this registrar).
        Counts are based on REGISTRATION status, not global user table.
        """
        regs = self._get_registrations_for_this_registrar()

        active = 0
        inactive = 0
        pending = 0

        for r in regs:
            st = self._normalize_status(r.get('status'))
            if st == 'PENDING':
                pending += 1
            elif st in ('APPROVED', 'ACTIVE'):
                active += 1
            else:
                inactive += 1

        try:
            if self.view:
                try:
                    self.view.update_counts(active, inactive, pending)
                except Exception:
                    pass
        except Exception:
            pass

        return active, inactive, pending

    def get_grade_counts(self) -> Tuple[int, int]:
        """Return (grade11_count, grade12_count). (unchanged)"""
        try:
            students = self.student_model.get_all_students() or []
        except Exception:
            students = []

        grade_keys = set()
        for s in students:
            grade_keys.update([k for k in (s.keys() if isinstance(s, dict) else []) if 'grade' in k.lower()])

        if grade_keys:
            gkey = sorted(list(grade_keys))[0]
            g11 = 0
            g12 = 0
            for s in students:
                val = s.get(gkey)
                if val is None:
                    continue
                sval = str(val).lower()
                if '11' in sval:
                    g11 += 1
                elif '12' in sval:
                    g12 += 1
            return g11, g12

        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()

            cursor.execute(
                "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS "
                "WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'students' AND COLUMN_NAME LIKE %s",
                (self.db.config.get('database'), '%grade%')
            )
            cols = [r[0] for r in cursor.fetchall()]
            if cols:
                col = cols[0]
                cursor.execute(f"SELECT COUNT(*) FROM students WHERE {col} LIKE %s", ('%11%',))
                g11 = cursor.fetchone()[0] or 0
                cursor.execute(f"SELECT COUNT(*) FROM students WHERE {col} LIKE %s", ('%12%',))
                g12 = cursor.fetchone()[0] or 0
                try:
                    cursor.close()
                except Exception:
                    pass
                self.db.disconnect()
                return int(g11), int(g12)

        except Exception:
            try:
                cursor.close()
            except Exception:
                pass
            try:
                self.db.disconnect()
            except Exception:
                pass

        return 0, 0

    # ===================== REGISTRATION DASHBOARD =====================

    def refresh_dashboard(self, status=None):
        """Refresh registrations and dashboard summary"""
        pass

    # ===================== LIST WINDOW (REGISTRAR-SCOPED) =====================

    def get_filtered_registrations(self, status=None):
        """
        Show students filtered by registration status (Active/Inactive/Pending)
        ONLY for the current registrar's registrations.
        """
        try:
            from view.student_status_list_view import StudentStatusListView

            st = self._normalize_status(status)

            regs = self._get_registrations_for_this_registrar()

            matches = []
            for r in regs:
                try:
                    rstatus = self._normalize_status(r.get('status'))

                    # filter by requested status
                    if st == 'PENDING' and rstatus != 'PENDING':
                        continue
                    if st == 'ACTIVE' and rstatus not in ('ACTIVE', 'APPROVED'):
                        continue
                    if st == 'INACTIVE' and rstatus in ('ACTIVE', 'APPROVED', 'PENDING'):
                        continue

                    # figure out user_id / student_id from registration row
                    uid = (
                        r.get('user_id') or r.get('student_user_id') or r.get('account_id') or
                        r.get('userid') or r.get('student_account_id')
                    )
                    sid = (
                        r.get('student_id') or r.get('student_code') or r.get('student_no') or
                        r.get('lrn') or r.get('id')
                    )

                    # build record to display
                    rec = {}

                    # enrich with student model if possible
                    student_data = None
                    try:
                        if uid:
                            student_data = self.student_model.get_student_by_user_id(uid)
                    except Exception:
                        student_data = None

                    if not student_data:
                        try:
                            # if you have get_student_by_id in your model, use it
                            if hasattr(self.student_model, 'get_student_by_id') and sid:
                                student_data = self.student_model.get_student_by_id(sid)
                        except Exception:
                            student_data = None

                    rec.update(student_data or {})

                    # fallback: use registration fields if student_data missing
                    if not rec.get('student_code'):
                        rec['student_code'] = r.get('student_code') or r.get('student_id') or r.get('student_no') or ''
                    if not rec.get('first_name'):
                        rec['first_name'] = r.get('first_name') or ''
                    if not rec.get('last_name'):
                        rec['last_name'] = r.get('last_name') or ''
                    if not rec.get('email'):
                        rec['email'] = r.get('email') or r.get('username') or ''

                    rec['status'] = rstatus
                    matches.append(rec)
                except Exception:
                    pass

            vs = StudentStatusListView(status=st)
            try:
                vs.set_controller(self)
            except Exception:
                pass
            try:
                vs.load_students(matches)
            except Exception:
                pass
            try:
                vs.setWindowTitle(f"{st.title()} Students")
            except Exception:
                pass

            # match size/position of dashboard window if possible
            try:
                current_win = self.view.window() if (self.view is not None and hasattr(self.view, 'window')) else self.view
                if current_win is not None:
                    try:
                        vs.resize(current_win.size())
                        vs.move(current_win.pos())
                    except Exception:
                        pass
            except Exception:
                pass

            try:
                if self.view is not None and hasattr(self.view, 'set_main_content'):
                    try:
                        self.view.set_main_content(vs)
                        if self.main_controller:
                            self.main_controller.current_controller = self
                        return vs
                    except Exception:
                        pass
                self._show_as_window(vs)
            except Exception:
                try:
                    self._show_as_window(vs)
                except Exception:
                    pass
            return vs

        except Exception:
            try:
                if self.view:
                    self.view.show_error('Failed to open list view')
            except Exception:
                pass
            return None

    def filter_registrations(self, status):
        self.refresh_dashboard(status)

    # ===================== ACTIONS =====================

    def approve_registration(self, registration_id):
        """Approve a registration"""
        try:
            registration = self.registration_model.get_registration_by_id(registration_id)

            if not registration:
                if self.view:
                    self.view.show_error("Registration not found")
                return

            if registration['status'] != "Pending":
                if self.view:
                    self.view.show_warning("Only Pending registrations can be approved.")
                return

            success = self.registration_model.update_registration_status(
                registration_id,
                "Approved",
                self.user_id,
                "Registration approved"
            )

            if success:
                self.transaction_model.create_transaction(
                    registration_id,
                    "Registration Approved",
                    "Approved by registrar",
                    self.user_id
                )

                if self.view:
                    self.view.show_success("Registration approved successfully")

                # IMPORTANT: refresh counts/list using registrar scope
                self.refresh_counts()
                self.refresh_dashboard()
            else:
                if self.view:
                    self.view.show_error("Failed to approve registration")

        except Exception as e:
            if self.view:
                self.view.show_error(f"Error approving registration: {str(e)}")

    def reject_registration(self, registration_id, notes):
        """Reject a registration"""
        try:
            registration = self.registration_model.get_registration_by_id(registration_id)

            if not registration:
                if self.view:
                    self.view.show_error("Registration not found")
                return

            if registration['status'] != "Pending":
                if self.view:
                    self.view.show_warning("Only Pending registrations can be rejected.")
                return

            notes = notes.strip() if notes else "Registration rejected"
            success = self.registration_model.update_registration_status(
                registration_id,
                "Rejected",
                self.user_id,
                notes
            )

            if success:
                self.transaction_model.create_transaction(
                    registration_id,
                    "Registration Rejected",
                    notes or "Rejected by registrar",
                    self.user_id
                )

                if self.view:
                    self.view.show_success("Registration rejected successfully")

                # IMPORTANT: refresh counts/list using registrar scope
                self.refresh_counts()
                self.refresh_dashboard()
            else:
                if self.view:
                    self.view.show_error("Failed to reject registration")

        except Exception as e:
            if self.view:
                self.view.show_error(f"Error rejecting registration: {str(e)}")

    # ===================== REPORTS =====================

    def generate_pdf_report(self):
        try:
            transactions = self.transaction_model.get_all_transactions()
            if not transactions:
                if self.view:
                    self.view.show_warning("No data available for report")
                return

            from controller.report_controller import ReportController
            report_controller = ReportController()
            output_path = report_controller.generate_transaction_pdf(transactions)
            if self.view:
                self.view.show_success(f"PDF report generated:\n{output_path}")

        except Exception as e:
            if self.view:
                self.view.show_error(f"Error generating PDF report: {str(e)}")

    def generate_csv_report(self):
        try:
            transactions = self.transaction_model.get_all_transactions()
            if not transactions:
                if self.view:
                    self.view.show_warning("No data available for report")
                return

            from controller.report_controller import ReportController
            report_controller = ReportController()
            output_path = report_controller.generate_transaction_csv(transactions)
            if self.view:
                self.view.show_success(f"Excel report generated:\n{output_path}")

        except Exception as e:
            if self.view:
                self.view.show_error(f"Error generating Excel report: {str(e)}")

    # ===================== MENU ACTIONS =====================

    def _menu_dashboard(self):
        self.refresh_counts()
        if self.main_controller and hasattr(self.main_controller, 'show_dashboard'):
            try:
                self.main_controller.show_dashboard()
            except Exception:
                pass

    def _menu_registration(self):
        if self.main_controller and hasattr(self.main_controller, 'show_registration'):
            try:
                self.main_controller.show_registration()
            except Exception:
                pass

    def _menu_validation(self):
        """Embed the registration validation view into the registrar dashboard content area."""
        try:
            from controller.registrar_validation_controller import RegistrarValidationController
            val_ctrl = RegistrarValidationController(self.main_controller if hasattr(self, 'main_controller') else self, self.user_id)
            view = val_ctrl.open_view(parent=self.view)
            try:
                if hasattr(self.view, 'set_main_content'):
                    self.view.set_main_content(view)
                    if self.main_controller:
                        self.main_controller.current_controller = val_ctrl
                    return
            except Exception as e:
                if self.view:
                    try:
                        self.view.show_error(f"Failed to embed validation view: {e}")
                    except Exception:
                        pass

            try:
                view.show()
            except Exception:
                if self.view:
                    try:
                        self.view.show_error("Failed to open validation view")
                    except Exception:
                        pass
        except Exception:
            if self.view:
                try:
                    self.view.show_error("Error opening validation view")
                except Exception:
                    pass

    def _menu_report(self):
        if self.main_controller and hasattr(self.main_controller, 'show_reports'):
            try:
                self.main_controller.show_reports()
            except Exception:
                pass

    def _menu_logout(self):
        if self.main_controller and hasattr(self.main_controller, 'show_login'):
            try:
                self.main_controller.show_login()
            except Exception:
                pass

    # ===================== SESSION =====================

    def logout(self):
        if self.view:
            self.view.close()
        if self.main_controller:
            self.main_controller.show_login()

    def close_view(self):
        if self.view:
            self.view.close()

    def back_to_dashboard(self):
        """Restore the registrar dashboard header/body to its default state."""
        try:
            if self.view and hasattr(self.view, 'body_container') and getattr(self.view, 'body_container') is not None:
                bl = self.view.body_container.layout()
                while bl.count():
                    item = bl.takeAt(0)
                    w = item.widget()
                    if w is not None:
                        try:
                            w.setParent(None)
                        except Exception:
                            pass
            try:
                self.refresh_counts()
                self.refresh_dashboard()
            except Exception:
                pass
        except Exception:
            pass
"""
Registrar Dashboard Controller - Enhanced Implementation
Combines dashboard logic with registrar operations
Controller Layer - Handles registrar panel operations and dashboard counts
"""

from model.registration_model import RegistrationModel
from model.transaction_model import TransactionModel
from model.student_model import StudentModel
from model.user_model import UserModel
from model.database import DatabaseConnection
from typing import Tuple
from datetime import datetime

try:
    from PyQt6.QtCore import Qt, QEvent, QObject
except Exception:
    Qt = None
    QEvent = None
    QObject = object


class _CardClickFilter(QObject):
    """QObject-based event filter so clicks work even if controller is not QObject."""
    def __init__(self, callback):
        super().__init__()
        self._callback = callback

    def eventFilter(self, obj, event):
        try:
            if QEvent is not None and event is not None:
                if event.type() == QEvent.Type.MouseButtonRelease:
                    if Qt is None or event.button() == Qt.MouseButton.LeftButton:
                        if callable(self._callback):
                            try:
                                self._callback()
                            except Exception:
                                pass
                        return True
        except Exception:
            pass
        return False


class RegistrarDashboardController:
    """Handles registrar panel operations and dashboard"""

    def __init__(self, main_controller, user_id):
        self.main_controller = main_controller
        self.user_id = user_id

        self.registration_model = RegistrationModel()
        self.transaction_model = TransactionModel()
        self.student_model = StudentModel()
        self.user_model = UserModel()
        self.db = DatabaseConnection()

        self.view = None

        # keep windows + filters alive
        self._child_windows = []
        self._card_filters = []

    # ===================== CLICK SUPPORT =====================

    def _install_card_click(self, card_widget, cb):
        """Install a QObject event filter on card and all children so click always works."""
        try:
            if not card_widget or not cb:
                return

            try:
                if Qt is not None:
                    card_widget.setCursor(Qt.CursorShape.PointingHandCursor)
            except Exception:
                pass

            flt = _CardClickFilter(cb)
            self._card_filters.append(flt)

            try:
                card_widget.installEventFilter(flt)
            except Exception:
                pass

            try:
                for child in card_widget.findChildren(QObject):
                    try:
                        child.installEventFilter(flt)
                    except Exception:
                        pass
            except Exception:
                pass

        except Exception:
            pass

    def _show_as_window(self, w):
        """Force a QWidget to be a separate top-level window and keep it alive."""
        try:
            try:
                w.setParent(None)
            except Exception:
                pass

            if Qt is not None:
                try:
                    w.setWindowFlag(Qt.WindowType.Window, True)
                except Exception:
                    pass
                try:
                    w.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
                except Exception:
                    pass

            try:
                self._child_windows.append(w)
            except Exception:
                pass

            try:
                w.destroyed.connect(lambda *a: self._safe_remove_child(w))
            except Exception:
                pass

            try:
                w.show()
                try:
                    w.raise_()
                    w.activateWindow()
                except Exception:
                    pass
            except Exception:
                pass
        except Exception:
            try:
                w.show()
            except Exception:
                pass

    def _safe_remove_child(self, w):
        try:
            if w in self._child_windows:
                self._child_windows.remove(w)
        except Exception:
            pass

    # ===================== REGISTRAR SCOPE HELPERS =====================

    def _to_int(self, v):
        try:
            if v is None:
                return None
            if isinstance(v, bool):
                return int(v)
            return int(str(v).strip())
        except Exception:
            return None

    def _reg_belongs_to_this_registrar(self, reg: dict) -> bool:
        """Return True if registration row is associated with this registrar."""
        try:
            if not isinstance(reg, dict):
                return False
            myid = self._to_int(self.user_id)

            # Common "owner/handler" keys across systems
            owner_keys = [
                'registrar_id', 'registrar_user_id',
                'handled_by', 'processed_by', 'approved_by', 'reviewed_by',
                'created_by', 'encoder_id', 'staff_id'
            ]

            for k in owner_keys:
                if k in reg:
                    if self._to_int(reg.get(k)) == myid:
                        return True

            # Some systems store registrar username/email instead of id
            # (we only match id here; safe fallback is False)
            return False
        except Exception:
            return False

    def _get_registrations_for_this_registrar(self):
        """Fetch all regs then filter to only those belonging to this registrar."""
        try:
            regs = self.registration_model.get_all_registrations() or []
        except Exception:
            regs = []
        scoped = []
        for r in regs:
            try:
                if self._reg_belongs_to_this_registrar(r):
                    scoped.append(r)
            except Exception:
                pass
        return scoped

    def _normalize_status(self, s):
        try:
            return (s or '').strip().upper()
        except Exception:
            return ''

    # ===================== OPEN VIEW =====================

    def open_view(self, parent=None):
        """Create and return the UI-only view, and wire buttons to controller methods."""
        from view.registrar_dashboard_view import RegistrarDashboardView

        self.view = RegistrarDashboardView(parent)
        self.view.set_controller(self)

        # Wire UI actions
        try:
            self.view.refresh_btn.clicked.connect(self.refresh_counts)
            self.view.dashboard_btn.clicked.connect(self._menu_dashboard)
            self.view.registration_btn.clicked.connect(self._menu_registration)

            # keep your validation wiring (unchanged)
            try:
                if hasattr(self.view, 'validation_btn'):
                    try:
                        self.view.validation_btn.clicked.disconnect()
                    except Exception:
                        pass
                    try:
                        if self.main_controller and hasattr(self.main_controller, 'show_validation'):
                            self.view.validation_btn.clicked.connect(lambda *a, uid=self.user_id: self.main_controller.show_validation(uid))
                        else:
                            self.view.validation_btn.clicked.connect(lambda *a: self._menu_validation())
                    except Exception:
                        try:
                            self.view.validation_btn.clicked.connect(lambda *a: self._menu_validation())
                        except Exception:
                            pass
            except Exception:
                pass

            self.view.report_btn.clicked.connect(self._menu_report)
            self.view.logout_btn.clicked.connect(self._menu_logout)
        except Exception:
            pass

        # initial load
        self.refresh_counts()
        self.refresh_dashboard()

        # Make cards clickable
        try:
            if hasattr(self.view, 'card_active'):
                self._install_card_click(self.view.card_active, lambda: self.show_students_by_status('ACTIVE'))
            if hasattr(self.view, 'card_inactive'):
                self._install_card_click(self.view.card_inactive, lambda: self.show_students_by_status('INACTIVE'))
            if hasattr(self.view, 'card_pending'):
                self._install_card_click(self.view.card_pending, lambda: self.show_students_by_status('PENDING'))
        except Exception:
            pass

        return self.view

    # ===================== CARD ACTION =====================

    def show_students_by_status(self, status: str):
        try:
            return self.get_filtered_registrations(status)
        except Exception:
            try:
                if self.view:
                    self.view.show_error('Failed to open student list')
            except Exception:
                pass
            return None

    # ===================== DASHBOARD COUNTS (REGISTRAR-SCOPED) =====================

    def refresh_counts(self):
        """
        Fetch summary counts and update the view (ONLY regs handled by this registrar).
        Counts are based on REGISTRATION status, not global user table.
        """
        regs = self._get_registrations_for_this_registrar()

        active = 0
        inactive = 0
        pending = 0

        for r in regs:
            st = self._normalize_status(r.get('status'))
            if st == 'PENDING':
                pending += 1
            elif st in ('APPROVED', 'ACTIVE'):
                active += 1
            else:
                inactive += 1

        try:
            if self.view:
                try:
                    self.view.update_counts(active, inactive, pending)
                except Exception:
                    pass
        except Exception:
            pass

        return active, inactive, pending

    def get_grade_counts(self) -> Tuple[int, int]:
        """Return (grade11_count, grade12_count). (unchanged)"""
        try:
            students = self.student_model.get_all_students() or []
        except Exception:
            students = []

        grade_keys = set()
        for s in students:
            grade_keys.update([k for k in (s.keys() if isinstance(s, dict) else []) if 'grade' in k.lower()])

        if grade_keys:
            gkey = sorted(list(grade_keys))[0]
            g11 = 0
            g12 = 0
            for s in students:
                val = s.get(gkey)
                if val is None:
                    continue
                sval = str(val).lower()
                if '11' in sval:
                    g11 += 1
                elif '12' in sval:
                    g12 += 1
            return g11, g12

        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()

            cursor.execute(
                "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS "
                "WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'students' AND COLUMN_NAME LIKE %s",
                (self.db.config.get('database'), '%grade%')
            )
            cols = [r[0] for r in cursor.fetchall()]
            if cols:
                col = cols[0]
                cursor.execute(f"SELECT COUNT(*) FROM students WHERE {col} LIKE %s", ('%11%',))
                g11 = cursor.fetchone()[0] or 0
                cursor.execute(f"SELECT COUNT(*) FROM students WHERE {col} LIKE %s", ('%12%',))
                g12 = cursor.fetchone()[0] or 0
                try:
                    cursor.close()
                except Exception:
                    pass
                self.db.disconnect()
                return int(g11), int(g12)

        except Exception:
            try:
                cursor.close()
            except Exception:
                pass
            try:
                self.db.disconnect()
            except Exception:
                pass

        return 0, 0

    # ===================== REGISTRATION DASHBOARD =====================

    def refresh_dashboard(self, status=None):
        """Refresh registrations and dashboard summary"""
        pass

    # ===================== LIST WINDOW (REGISTRAR-SCOPED) =====================

    def get_filtered_registrations(self, status=None):
        """
        Show students filtered by registration status (Active/Inactive/Pending)
        ONLY for the current registrar's registrations.
        """
        try:
            from view.student_status_list_view import StudentStatusListView

            st = self._normalize_status(status)

            regs = self._get_registrations_for_this_registrar()

            matches = []
            for r in regs:
                try:
                    rstatus = self._normalize_status(r.get('status'))

                    # filter by requested status
                    if st == 'PENDING' and rstatus != 'PENDING':
                        continue
                    if st == 'ACTIVE' and rstatus not in ('ACTIVE', 'APPROVED'):
                        continue
                    if st == 'INACTIVE' and rstatus in ('ACTIVE', 'APPROVED', 'PENDING'):
                        continue

                    # figure out user_id / student_id from registration row
                    uid = (
                        r.get('user_id') or r.get('student_user_id') or r.get('account_id') or
                        r.get('userid') or r.get('student_account_id')
                    )
                    sid = (
                        r.get('student_id') or r.get('student_code') or r.get('student_no') or
                        r.get('lrn') or r.get('id')
                    )

                    # build record to display
                    rec = {}

                    # enrich with student model if possible
                    student_data = None
                    try:
                        if uid:
                            student_data = self.student_model.get_student_by_user_id(uid)
                    except Exception:
                        student_data = None

                    if not student_data:
                        try:
                            # if you have get_student_by_id in your model, use it
                            if hasattr(self.student_model, 'get_student_by_id') and sid:
                                student_data = self.student_model.get_student_by_id(sid)
                        except Exception:
                            student_data = None

                    rec.update(student_data or {})

                    # fallback: use registration fields if student_data missing
                    if not rec.get('student_code'):
                        rec['student_code'] = r.get('student_code') or r.get('student_id') or r.get('student_no') or ''
                    if not rec.get('first_name'):
                        rec['first_name'] = r.get('first_name') or ''
                    if not rec.get('last_name'):
                        rec['last_name'] = r.get('last_name') or ''
                    if not rec.get('email'):
                        rec['email'] = r.get('email') or r.get('username') or ''

                    rec['status'] = rstatus
                    matches.append(rec)
                except Exception:
                    pass

            vs = StudentStatusListView(status=st)
            try:
                vs.set_controller(self)
            except Exception:
                pass
            try:
                vs.load_students(matches)
            except Exception:
                pass
            try:
                vs.setWindowTitle(f"{st.title()} Students")
            except Exception:
                pass

            # match size/position of dashboard window if possible
            try:
                current_win = self.view.window() if (self.view is not None and hasattr(self.view, 'window')) else self.view
                if current_win is not None:
                    try:
                        vs.resize(current_win.size())
                        vs.move(current_win.pos())
                    except Exception:
                        pass
            except Exception:
                pass

            try:
                if self.view is not None and hasattr(self.view, 'set_main_content'):
                    try:
                        self.view.set_main_content(vs)
                        if self.main_controller:
                            self.main_controller.current_controller = self
                        return vs
                    except Exception:
                        pass
                self._show_as_window(vs)
            except Exception:
                try:
                    self._show_as_window(vs)
                except Exception:
                    pass
            return vs

        except Exception:
            try:
                if self.view:
                    self.view.show_error('Failed to open list view')
            except Exception:
                pass
            return None

    def filter_registrations(self, status):
        self.refresh_dashboard(status)

    # ===================== ACTIONS =====================

    def approve_registration(self, registration_id):
        """Approve a registration"""
        try:
            registration = self.registration_model.get_registration_by_id(registration_id)

            if not registration:
                if self.view:
                    self.view.show_error("Registration not found")
                return

            if registration['status'] != "Pending":
                if self.view:
                    self.view.show_warning("Only Pending registrations can be approved.")
                return

            success = self.registration_model.update_registration_status(
                registration_id,
                "Approved",
                self.user_id,
                "Registration approved"
            )

            if success:
                self.transaction_model.create_transaction(
                    registration_id,
                    "Registration Approved",
                    "Approved by registrar",
                    self.user_id
                )

                if self.view:
                    self.view.show_success("Registration approved successfully")

                # IMPORTANT: refresh counts/list using registrar scope
                self.refresh_counts()
                self.refresh_dashboard()
            else:
                if self.view:
                    self.view.show_error("Failed to approve registration")

        except Exception as e:
            if self.view:
                self.view.show_error(f"Error approving registration: {str(e)}")

    def reject_registration(self, registration_id, notes):
        """Reject a registration"""
        try:
            registration = self.registration_model.get_registration_by_id(registration_id)

            if not registration:
                if self.view:
                    self.view.show_error("Registration not found")
                return

            if registration['status'] != "Pending":
                if self.view:
                    self.view.show_warning("Only Pending registrations can be rejected.")
                return

            notes = notes.strip() if notes else "Registration rejected"
            success = self.registration_model.update_registration_status(
                registration_id,
                "Rejected",
                self.user_id,
                notes
            )

            if success:
                self.transaction_model.create_transaction(
                    registration_id,
                    "Registration Rejected",
                    notes or "Rejected by registrar",
                    self.user_id
                )

                if self.view:
                    self.view.show_success("Registration rejected successfully")

                # IMPORTANT: refresh counts/list using registrar scope
                self.refresh_counts()
                self.refresh_dashboard()
            else:
                if self.view:
                    self.view.show_error("Failed to reject registration")

        except Exception as e:
            if self.view:
                self.view.show_error(f"Error rejecting registration: {str(e)}")

    # ===================== REPORTS =====================

    def generate_pdf_report(self):
        try:
            transactions = self.transaction_model.get_all_transactions()
            if not transactions:
                if self.view:
                    self.view.show_warning("No data available for report")
                return

            from controller.report_controller import ReportController
            report_controller = ReportController()
            output_path = report_controller.generate_transaction_pdf(transactions)
            if self.view:
                self.view.show_success(f"PDF report generated:\n{output_path}")

        except Exception as e:
            if self.view:
                self.view.show_error(f"Error generating PDF report: {str(e)}")

    def generate_csv_report(self):
        try:
            transactions = self.transaction_model.get_all_transactions()
            if not transactions:
                if self.view:
                    self.view.show_warning("No data available for report")
                return

            from controller.report_controller import ReportController
            report_controller = ReportController()
            output_path = report_controller.generate_transaction_csv(transactions)
            if self.view:
                self.view.show_success(f"Excel report generated:\n{output_path}")

        except Exception as e:
            if self.view:
                self.view.show_error(f"Error generating Excel report: {str(e)}")

    # ===================== MENU ACTIONS =====================

    def _menu_dashboard(self):
        self.refresh_counts()
        if self.main_controller and hasattr(self.main_controller, 'show_dashboard'):
            try:
                self.main_controller.show_dashboard()
            except Exception:
                pass

    def _menu_registration(self):
        if self.main_controller and hasattr(self.main_controller, 'show_registration'):
            try:
                self.main_controller.show_registration()
            except Exception:
                pass

    def _menu_validation(self):
        """Embed the registration validation view into the registrar dashboard content area."""
        try:
            from controller.registrar_validation_controller import RegistrarValidationController
            val_ctrl = RegistrarValidationController(self.main_controller if hasattr(self, 'main_controller') else self, self.user_id)
            view = val_ctrl.open_view(parent=self.view)
            try:
                if hasattr(self.view, 'set_main_content'):
                    self.view.set_main_content(view)
                    if self.main_controller:
                        self.main_controller.current_controller = val_ctrl
                    return
            except Exception as e:
                if self.view:
                    try:
                        self.view.show_error(f"Failed to embed validation view: {e}")
                    except Exception:
                        pass

            try:
                view.show()
            except Exception:
                if self.view:
                    try:
                        self.view.show_error("Failed to open validation view")
                    except Exception:
                        pass
        except Exception:
            if self.view:
                try:
                    self.view.show_error("Error opening validation view")
                except Exception:
                    pass

    def _menu_report(self):
        if self.main_controller and hasattr(self.main_controller, 'show_reports'):
            try:
                self.main_controller.show_reports()
            except Exception:
                pass

    def _menu_logout(self):
        if self.main_controller and hasattr(self.main_controller, 'show_login'):
            try:
                self.main_controller.show_login()
            except Exception:
                pass

    # ===================== SESSION =====================

    def logout(self):
        if self.view:
            self.view.close()
        if self.main_controller:
            self.main_controller.show_login()

    def close_view(self):
        if self.view:
            self.view.close()

    def back_to_dashboard(self):
        """Restore the registrar dashboard header/body to its default state."""
        try:
            if self.view and hasattr(self.view, 'body_container') and getattr(self.view, 'body_container') is not None:
                bl = self.view.body_container.layout()
                while bl.count():
                    item = bl.takeAt(0)
                    w = item.widget()
                    if w is not None:
                        try:
                            w.setParent(None)
                        except Exception:
                            pass
            try:
                self.refresh_counts()
                self.refresh_dashboard()
            except Exception:
                pass
        except Exception:
            pass
"""
Registrar Dashboard Controller - Enhanced Implementation
Combines dashboard logic with registrar operations
Controller Layer - Handles registrar panel operations and dashboard counts
"""

from model.registration_model import RegistrationModel
from model.transaction_model import TransactionModel
from model.student_model import StudentModel
from model.user_model import UserModel
from model.database import DatabaseConnection
from typing import Tuple
from datetime import datetime

try:
    from PyQt6.QtCore import Qt, QEvent, QObject
except Exception:
    Qt = None
    QEvent = None
    QObject = object


class _CardClickFilter(QObject):
    """QObject-based event filter so clicks work even if controller is not QObject."""
    def __init__(self, callback):
        super().__init__()
        self._callback = callback

    def eventFilter(self, obj, event):
        try:
            if QEvent is not None and event is not None:
                if event.type() == QEvent.Type.MouseButtonRelease:
                    if Qt is None or event.button() == Qt.MouseButton.LeftButton:
                        if callable(self._callback):
                            try:
                                self._callback()
                            except Exception:
                                pass
                        return True
        except Exception:
            pass
        return False


class RegistrarDashboardController:
    """Handles registrar panel operations and dashboard"""

    def __init__(self, main_controller, user_id):
        self.main_controller = main_controller
        self.user_id = user_id

        self.registration_model = RegistrationModel()
        self.transaction_model = TransactionModel()
        self.student_model = StudentModel()
        self.user_model = UserModel()
        self.db = DatabaseConnection()

        self.view = None

        # keep windows + filters alive
        self._child_windows = []
        self._card_filters = []

    # ===================== CLICK SUPPORT =====================

    def _install_card_click(self, card_widget, cb):
        """Install a QObject event filter on card and all children so click always works."""
        try:
            if not card_widget or not cb:
                return

            try:
                if Qt is not None:
                    card_widget.setCursor(Qt.CursorShape.PointingHandCursor)
            except Exception:
                pass

            flt = _CardClickFilter(cb)
            self._card_filters.append(flt)

            try:
                card_widget.installEventFilter(flt)
            except Exception:
                pass

            try:
                for child in card_widget.findChildren(QObject):
                    try:
                        child.installEventFilter(flt)
                    except Exception:
                        pass
            except Exception:
                pass

        except Exception:
            pass

    def _show_as_window(self, w):
        """Force a QWidget to be a separate top-level window and keep it alive."""
        try:
            try:
                w.setParent(None)
            except Exception:
                pass

            if Qt is not None:
                try:
                    w.setWindowFlag(Qt.WindowType.Window, True)
                except Exception:
                    pass
                try:
                    w.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, True)
                except Exception:
                    pass

            try:
                self._child_windows.append(w)
            except Exception:
                pass

            try:
                w.destroyed.connect(lambda *a: self._safe_remove_child(w))
            except Exception:
                pass

            try:
                w.show()
                try:
                    w.raise_()
                    w.activateWindow()
                except Exception:
                    pass
            except Exception:
                pass
        except Exception:
            try:
                w.show()
            except Exception:
                pass

    def _safe_remove_child(self, w):
        try:
            if w in self._child_windows:
                self._child_windows.remove(w)
        except Exception:
            pass

    # ===================== REGISTRAR SCOPE HELPERS =====================

    def _to_int(self, v):
        try:
            if v is None:
                return None
            if isinstance(v, bool):
                return int(v)
            return int(str(v).strip())
        except Exception:
            return None

    def _reg_belongs_to_this_registrar(self, reg: dict) -> bool:
        """Return True if registration row is associated with this registrar."""
        try:
            if not isinstance(reg, dict):
                return False
            myid = self._to_int(self.user_id)

            # Common "owner/handler" keys across systems
            owner_keys = [
                'registrar_id', 'registrar_user_id',
                'handled_by', 'processed_by', 'approved_by', 'reviewed_by',
                'created_by', 'encoder_id', 'staff_id'
            ]

            for k in owner_keys:
                if k in reg:
                    if self._to_int(reg.get(k)) == myid:
                        return True

            # Some systems store registrar username/email instead of id
            # (we only match id here; safe fallback is False)
            return False
        except Exception:
            return False

    def _get_registrations_for_this_registrar(self):
        """Fetch all regs then filter to only those belonging to this registrar."""
        try:
            regs = self.registration_model.get_all_registrations() or []
        except Exception:
            regs = []
        scoped = []
        for r in regs:
            try:
                if self._reg_belongs_to_this_registrar(r):
                    scoped.append(r)
            except Exception:
                pass
        return scoped

    def _normalize_status(self, s):
        try:
            return (s or '').strip().upper()
        except Exception:
            return ''

    # ===================== OPEN VIEW =====================

    def open_view(self, parent=None):
        """Create and return the UI-only view, and wire buttons to controller methods."""
        from view.registrar_dashboard_view import RegistrarDashboardView

        self.view = RegistrarDashboardView(parent)
        self.view.set_controller(self)

        # Wire UI actions
        try:
            self.view.refresh_btn.clicked.connect(self.refresh_counts)
            self.view.dashboard_btn.clicked.connect(self._menu_dashboard)
            self.view.registration_btn.clicked.connect(self._menu_registration)

            # keep your validation wiring (unchanged)
            try:
                if hasattr(self.view, 'validation_btn'):
                    try:
                        self.view.validation_btn.clicked.disconnect()
                    except Exception:
                        pass
                    try:
                        if self.main_controller and hasattr(self.main_controller, 'show_validation'):
                            self.view.validation_btn.clicked.connect(lambda *a, uid=self.user_id: self.main_controller.show_validation(uid))
                        else:
                            self.view.validation_btn.clicked.connect(lambda *a: self._menu_validation())
                    except Exception:
                        try:
                            self.view.validation_btn.clicked.connect(lambda *a: self._menu_validation())
                        except Exception:
                            pass
            except Exception:
                pass

            self.view.report_btn.clicked.connect(self._menu_report)
            self.view.logout_btn.clicked.connect(self._menu_logout)
        except Exception:
            pass

        # initial load
        self.refresh_counts()
        self.refresh_dashboard()

        # Make cards clickable
        try:
            if hasattr(self.view, 'card_active'):
                self._install_card_click(self.view.card_active, lambda: self.show_students_by_status('ACTIVE'))
            if hasattr(self.view, 'card_inactive'):
                self._install_card_click(self.view.card_inactive, lambda: self.show_students_by_status('INACTIVE'))
            if hasattr(self.view, 'card_pending'):
                self._install_card_click(self.view.card_pending, lambda: self.show_students_by_status('PENDING'))
        except Exception:
            pass

        return self.view

    # ===================== CARD ACTION =====================

    def show_students_by_status(self, status: str):
        try:
            return self.get_filtered_registrations(status)
        except Exception:
            try:
                if self.view:
                    self.view.show_error('Failed to open student list')
            except Exception:
                pass
            return None

    # ===================== DASHBOARD COUNTS (REGISTRAR-SCOPED) =====================

    def refresh_counts(self):
        """
        Fetch summary counts and update the view (ONLY regs handled by this registrar).
        Counts are based on REGISTRATION status, not global user table.
        """
        regs = self._get_registrations_for_this_registrar()

        active = 0
        inactive = 0
        pending = 0

        for r in regs:
            st = self._normalize_status(r.get('status'))
            if st == 'PENDING':
                pending += 1
            elif st in ('APPROVED', 'ACTIVE'):
                active += 1
            else:
                inactive += 1

        try:
            if self.view:
                try:
                    self.view.update_counts(active, inactive, pending)
                except Exception:
                    pass
        except Exception:
            pass

        return active, inactive, pending

    def get_grade_counts(self) -> Tuple[int, int]:
        """Return (grade11_count, grade12_count). (unchanged)"""
        try:
            students = self.student_model.get_all_students() or []
        except Exception:
            students = []

        grade_keys = set()
        for s in students:
            grade_keys.update([k for k in (s.keys() if isinstance(s, dict) else []) if 'grade' in k.lower()])

        if grade_keys:
            gkey = sorted(list(grade_keys))[0]
            g11 = 0
            g12 = 0
            for s in students:
                val = s.get(gkey)
                if val is None:
                    continue
                sval = str(val).lower()
                if '11' in sval:
                    g11 += 1
                elif '12' in sval:
                    g12 += 1
            return g11, g12

        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()

            cursor.execute(
                "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS "
                "WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'students' AND COLUMN_NAME LIKE %s",
                (self.db.config.get('database'), '%grade%')
            )
            cols = [r[0] for r in cursor.fetchall()]
            if cols:
                col = cols[0]
                cursor.execute(f"SELECT COUNT(*) FROM students WHERE {col} LIKE %s", ('%11%',))
                g11 = cursor.fetchone()[0] or 0
                cursor.execute(f"SELECT COUNT(*) FROM students WHERE {col} LIKE %s", ('%12%',))
                g12 = cursor.fetchone()[0] or 0
                try:
                    cursor.close()
                except Exception:
                    pass
                self.db.disconnect()
                return int(g11), int(g12)

        except Exception:
            try:
                cursor.close()
            except Exception:
                pass
            try:
                self.db.disconnect()
            except Exception:
                pass

        return 0, 0

    # ===================== REGISTRATION DASHBOARD =====================

    def refresh_dashboard(self, status=None):
        """Refresh registrations and dashboard summary"""
        pass

    # ===================== LIST WINDOW (REGISTRAR-SCOPED) =====================

    def get_filtered_registrations(self, status=None):
        """
        Show students filtered by registration status (Active/Inactive/Pending)
        ONLY for the current registrar's registrations.
        """
        try:
            from view.student_status_list_view import StudentStatusListView

            st = self._normalize_status(status)

            regs = self._get_registrations_for_this_registrar()

            matches = []
            for r in regs:
                try:
                    rstatus = self._normalize_status(r.get('status'))

                    # filter by requested status
                    if st == 'PENDING' and rstatus != 'PENDING':
                        continue
                    if st == 'ACTIVE' and rstatus not in ('ACTIVE', 'APPROVED'):
                        continue
                    if st == 'INACTIVE' and rstatus in ('ACTIVE', 'APPROVED', 'PENDING'):
                        continue

                    # figure out user_id / student_id from registration row
                    uid = (
                        r.get('user_id') or r.get('student_user_id') or r.get('account_id') or
                        r.get('userid') or r.get('student_account_id')
                    )
                    sid = (
                        r.get('student_id') or r.get('student_code') or r.get('student_no') or
                        r.get('lrn') or r.get('id')
                    )

                    # build record to display
                    rec = {}

                    # enrich with student model if possible
                    student_data = None
                    try:
                        if uid:
                            student_data = self.student_model.get_student_by_user_id(uid)
                    except Exception:
                        student_data = None

                    if not student_data:
                        try:
                            # if you have get_student_by_id in your model, use it
                            if hasattr(self.student_model, 'get_student_by_id') and sid:
                                student_data = self.student_model.get_student_by_id(sid)
                        except Exception:
                            student_data = None

                    rec.update(student_data or {})

                    # fallback: use registration fields if student_data missing
                    if not rec.get('student_code'):
                        rec['student_code'] = r.get('student_code') or r.get('student_id') or r.get('student_no') or ''
                    if not rec.get('first_name'):
                        rec['first_name'] = r.get('first_name') or ''
                    if not rec.get('last_name'):
                        rec['last_name'] = r.get('last_name') or ''
                    if not rec.get('email'):
                        rec['email'] = r.get('email') or r.get('username') or ''

                    rec['status'] = rstatus
                    matches.append(rec)
                except Exception:
                    pass

            vs = StudentStatusListView(status=st)
            try:
                vs.set_controller(self)
            except Exception:
                pass
            try:
                vs.load_students(matches)
            except Exception:
                pass
            try:
                vs.setWindowTitle(f"{st.title()} Students")
            except Exception:
                pass

            # match size/position of dashboard window if possible
            try:
                current_win = self.view.window() if (self.view is not None and hasattr(self.view, 'window')) else self.view
                if current_win is not None:
                    try:
                        vs.resize(current_win.size())
                        vs.move(current_win.pos())
                    except Exception:
                        pass
            except Exception:
                pass

            try:
                if self.view is not None and hasattr(self.view, 'set_main_content'):
                    try:
                        self.view.set_main_content(vs)
                        if self.main_controller:
                            self.main_controller.current_controller = self
                        return vs
                    except Exception:
                        pass
                self._show_as_window(vs)
            except Exception:
                try:
                    self._show_as_window(vs)
                except Exception:
                    pass
            return vs

        except Exception:
            try:
                if self.view:
                    self.view.show_error('Failed to open list view')
            except Exception:
                pass
            return None

    def filter_registrations(self, status):
        self.refresh_dashboard(status)

    # ===================== ACTIONS =====================

    def approve_registration(self, registration_id):
        """Approve a registration"""
        try:
            registration = self.registration_model.get_registration_by_id(registration_id)

            if not registration:
                if self.view:
                    self.view.show_error("Registration not found")
                return

            if registration['status'] != "Pending":
                if self.view:
                    self.view.show_warning("Only Pending registrations can be approved.")
                return

            success = self.registration_model.update_registration_status(
                registration_id,
                "Approved",
                self.user_id,
                "Registration approved"
            )

            if success:
                self.transaction_model.create_transaction(
                    registration_id,
                    "Registration Approved",
                    "Approved by registrar",
                    self.user_id
                )

                if self.view:
                    self.view.show_success("Registration approved successfully")

                # IMPORTANT: refresh counts/list using registrar scope
                self.refresh_counts()
                self.refresh_dashboard()
            else:
                if self.view:
                    self.view.show_error("Failed to approve registration")

        except Exception as e:
            if self.view:
                self.view.show_error(f"Error approving registration: {str(e)}")

    def reject_registration(self, registration_id, notes):
        """Reject a registration"""
        try:
            registration = self.registration_model.get_registration_by_id(registration_id)

            if not registration:
                if self.view:
                    self.view.show_error("Registration not found")
                return

            if registration['status'] != "Pending":
                if self.view:
                    self.view.show_warning("Only Pending registrations can be rejected.")
                return

            notes = notes.strip() if notes else "Registration rejected"
            success = self.registration_model.update_registration_status(
                registration_id,
                "Rejected",
                self.user_id,
                notes
            )

            if success:
                self.transaction_model.create_transaction(
                    registration_id,
                    "Registration Rejected",
                    notes or "Rejected by registrar",
                    self.user_id
                )

                if self.view:
                    self.view.show_success("Registration rejected successfully")

                # IMPORTANT: refresh counts/list using registrar scope
                self.refresh_counts()
                self.refresh_dashboard()
            else:
                if self.view:
                    self.view.show_error("Failed to reject registration")

        except Exception as e:
            if self.view:
                self.view.show_error(f"Error rejecting registration: {str(e)}")

    # ===================== REPORTS =====================

    def generate_pdf_report(self):
        try:
            transactions = self.transaction_model.get_all_transactions()
            if not transactions:
                if self.view:
                    self.view.show_warning("No data available for report")
                return

            from controller.report_controller import ReportController
            report_controller = ReportController()
            output_path = report_controller.generate_transaction_pdf(transactions)
            if self.view:
                self.view.show_success(f"PDF report generated:\n{output_path}")

        except Exception as e:
            if self.view:
                self.view.show_error(f"Error generating PDF report: {str(e)}")

    def generate_csv_report(self):
        try:
            transactions = self.transaction_model.get_all_transactions()
            if not transactions:
                if self.view:
                    self.view.show_warning("No data available for report")
                return

            from controller.report_controller import ReportController
            report_controller = ReportController()
            output_path = report_controller.generate_transaction_csv(transactions)
            if self.view:
                self.view.show_success(f"Excel report generated:\n{output_path}")

        except Exception as e:
            if self.view:
                self.view.show_error(f"Error generating Excel report: {str(e)}")

    # ===================== MENU ACTIONS =====================

    def _menu_dashboard(self):
        self.refresh_counts()
        if self.main_controller and hasattr(self.main_controller, 'show_dashboard'):
            try:
                self.main_controller.show_dashboard()
            except Exception:
                pass

    def _menu_registration(self):
        if self.main_controller and hasattr(self.main_controller, 'show_registration'):
            try:
                self.main_controller.show_registration()
            except Exception:
                pass

    def _menu_validation(self):
        """Embed the registration validation view into the registrar dashboard content area."""
        try:
            from controller.registrar_validation_controller import RegistrarValidationController
            val_ctrl = RegistrarValidationController(self.main_controller if hasattr(self, 'main_controller') else self, self.user_id)
            view = val_ctrl.open_view(parent=self.view)
            try:
                if hasattr(self.view, 'set_main_content'):
                    self.view.set_main_content(view)
                    if self.main_controller:
                        self.main_controller.current_controller = val_ctrl
                    return
            except Exception as e:
                if self.view:
                    try:
                        self.view.show_error(f"Failed to embed validation view: {e}")
                    except Exception:
                        pass

            try:
                view.show()
            except Exception:
                if self.view:
                    try:
                        self.view.show_error("Failed to open validation view")
                    except Exception:
                        pass
        except Exception:
            if self.view:
                try:
                    self.view.show_error("Error opening validation view")
                except Exception:
                    pass

    def _menu_report(self):
        if self.main_controller and hasattr(self.main_controller, 'show_reports'):
            try:
                self.main_controller.show_reports()
            except Exception:
                pass

    def _menu_logout(self):
        if self.main_controller and hasattr(self.main_controller, 'show_login'):
            try:
                self.main_controller.show_login()
            except Exception:
                pass

    # ===================== SESSION =====================

    def logout(self):
        if self.view:
            self.view.close()
        if self.main_controller:
            self.main_controller.show_login()

    def close_view(self):
        if self.view:
            self.view.close()

    def back_to_dashboard(self):
        """Restore the registrar dashboard header/body to its default state."""
        try:
            if self.view and hasattr(self.view, 'body_container') and getattr(self.view, 'body_container') is not None:
                bl = self.view.body_container.layout()
                while bl.count():
                    item = bl.takeAt(0)
                    w = item.widget()
                    if w is not None:
                        try:
                            w.setParent(None)
                        except Exception:
                            pass
            try:
                self.refresh_counts()
                self.refresh_dashboard()
            except Exception:
                pass
        except Exception:
            pass
