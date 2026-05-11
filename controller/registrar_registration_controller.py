"""
Registrar Registration Controller (logic-only)
Handles listing, adding and editing registrations.
This file contains only controller logic and calls to model methods; no GUI code.
"""

from model.registration_model import RegistrationModel
from model.student_model import StudentModel
from model.transaction_model import TransactionModel
from typing import Optional


class RegistrarRegistrationController:
    """Controller for registrar registration listing and popups."""

    def __init__(self, main_controller, user_id: Optional[int] = None):
        self.main_controller = main_controller
        self.user_id = user_id
        self.registration_model = RegistrationModel()
        self.student_model = StudentModel()
        self.view = None
        self.host = None

        # ✅ IMPORTANT: auto-fix missing user_id so receipts won't show Unknown Registrar
        self._ensure_user_id()

    # ----------------------------
    # Helper: ensure we have user_id
    # ----------------------------
    def _ensure_user_id(self):
        """Best-effort: ensure self.user_id is set."""
        try:
            if self.user_id:
                return

            mc = self.main_controller
            if not mc:
                return

            for attr in ("user_id", "current_user_id", "logged_in_user_id"):
                try:
                    v = getattr(mc, attr, None)
                    if v:
                        self.user_id = v
                        return
                except Exception:
                    pass

            try:
                ud = getattr(mc, "user_data", None)
                if isinstance(ud, dict):
                    v = ud.get("user_id") or ud.get("id")
                    if v:
                        self.user_id = v
                        return
            except Exception:
                pass

            try:
                cu = getattr(mc, "current_user", None)
                if isinstance(cu, dict):
                    v = cu.get("user_id") or cu.get("id")
                    if v:
                        self.user_id = v
                        return
            except Exception:
                pass
        except Exception:
            pass

    # ----------------------------
    # ✅ NEW: Create registration AND SAVE strand/track into registrations table
    # ----------------------------
    def create_registration_with_details(
        self,
        student_id: int,
        registration_date,
        track: Optional[str] = None,
        strand: Optional[str] = None,
        year_level: Optional[str] = None,
        school_year: Optional[str] = None
    ):
        """
        ✅ This is the FIX for your bar graph accuracy.

        Your Admin chart counts strands from `registrations.strand`.
        So when you create a registration, you MUST save the chosen strand/track into the registrations row.

        How it works:
        1) create_registration() -> inserts row (Pending)
        2) UPDATE that row with track/strand/year_level/school_year
        """
        reg_id = None
        try:
            # Step 1: create the registration row using existing model method
            reg_id = self.registration_model.create_registration(student_id, registration_date)
            if not reg_id:
                return None

            # Step 2: update details directly on the row (SAFE even if some fields are None)
            # We do it here to avoid breaking your existing model.
            try:
                self._update_registration_details(
                    registration_id=reg_id,
                    track=track,
                    strand=strand,
                    year_level=year_level,
                    school_year=school_year
                )
            except Exception:
                # even if update fails, still return reg_id
                pass

            # Optional: refresh dashboard/chart after inserting
            try:
                if self.main_controller and hasattr(self.main_controller, "load_all_data"):
                    self.main_controller.load_all_data()
            except Exception:
                pass

            return reg_id

        except Exception as e:
            try:
                print("create_registration_with_details error:", e)
            except Exception:
                pass
            return None

    def _update_registration_details(
        self,
        registration_id: int,
        track: Optional[str],
        strand: Optional[str],
        year_level: Optional[str],
        school_year: Optional[str],
    ) -> bool:
        """
        Internal helper that updates the registrations row.

        ✅ IMPORTANT: Uses your existing RegistrationModel.db connection
        so you don't need to import DatabaseConnection here.
        """
        cursor = None
        try:
            # normalize values (avoid weird casing/spaces)
            def norm(x):
                try:
                    x = (x or "").strip()
                    return x if x else None
                except Exception:
                    return None

            track = norm(track)
            strand = norm(strand)
            year_level = norm(year_level)
            school_year = norm(school_year)

            # nothing to update
            if not any([track, strand, year_level, school_year]):
                return True

            self.registration_model.db.connect()
            conn = self.registration_model.db.get_connection()
            cursor = conn.cursor()

            fields = []
            params = []

            if track is not None:
                fields.append("track = %s")
                params.append(track)

            if strand is not None:
                fields.append("strand = %s")
                params.append(strand)

            if year_level is not None:
                fields.append("year_level = %s")
                params.append(year_level)

            if school_year is not None:
                fields.append("school_year = %s")
                params.append(school_year)

            params.append(registration_id)

            query = f"""
                UPDATE registrations
                SET {", ".join(fields)}
                WHERE registration_id = %s
            """
            cursor.execute(query, tuple(params))
            conn.commit()
            return cursor.rowcount > 0

        except Exception as e:
            try:
                print("_update_registration_details error:", e)
            except Exception:
                pass
            try:
                self.registration_model.db.get_connection().rollback()
            except Exception:
                pass
            return False

        finally:
            try:
                if cursor:
                    cursor.close()
            except Exception:
                pass
            try:
                self.registration_model.db.disconnect()
            except Exception:
                pass

    # ----------------------------
    # UI wiring
    # ----------------------------
    def open_view(self, parent=None):
        from view.registrar_registration_view import RegistrarRegistrationView

        self._ensure_user_id()
        self.view = RegistrarRegistrationView(parent)

        try:
            self.host = self._resolve_host(parent)
        except Exception:
            self.host = parent

        self.view.set_controller(self)

        # wire view actions (menu buttons)
        try:
            self.view.dashboard_btn.clicked.connect(self._menu_dashboard)

            # Student Registration (this page)
            try:
                # If your view uses registration_btn name, keep it working:
                if hasattr(self.view, "registration_btn"):
                    try:
                        self.view.registration_btn.clicked.connect(lambda *a: self._menu_student_registration())
                    except Exception:
                        try:
                            self.view.registration_btn.clicked.connect(lambda *a: None)
                        except Exception:
                            pass
                if hasattr(self.view, "student_mgmt_btn"):
                    try:
                        self.view.student_mgmt_btn.clicked.connect(lambda *a: self._menu_student_registration())
                    except Exception:
                        pass
            except Exception:
                pass

            # Validation
            try:
                if hasattr(self.view, 'validation_btn'):
                    try:
                        self.view.validation_btn.clicked.disconnect()
                    except Exception:
                        pass

                    if self.main_controller and hasattr(self.main_controller, 'show_validation'):
                        self.view.validation_btn.clicked.connect(lambda *a, uid=self.user_id: self.main_controller.show_validation(uid))
                    else:
                        self.view.validation_btn.clicked.connect(lambda *a: self.open_validation_embedded())
            except Exception:
                pass

            # Reports and logout
            try:
                if hasattr(self.view, "reports_btn"):
                    self.view.reports_btn.clicked.connect(self._menu_report)
                if hasattr(self.view, "logout_btn"):
                    self.view.logout_btn.clicked.connect(self._menu_logout)
            except Exception:
                pass
        except Exception:
            pass

        self.refresh()
        return self.view

    def _resolve_host(self, parent=None):
        """Return a suitable host for embedding child views."""
        try:
            if parent is not None and hasattr(parent, 'set_main_content'):
                return parent
        except Exception:
            pass

        mc = getattr(self, 'main_controller', None)
        if mc is not None:
            for attr in ('view', 'current_view', 'main_view', 'host', 'window'):
                try:
                    v = getattr(mc, attr, None)
                    if v is not None and hasattr(v, 'set_main_content'):
                        return v
                except Exception:
                    continue
        return None

    def _menu_student_registration(self):
        """Handler for the Student Registration sidebar button.

        Embeds or shows the registration list within the current host/dashboard.
        """
        self._ensure_user_id()
        host = getattr(self, 'host', None) or getattr(self, 'view', None)
        if self.main_controller and hasattr(self.main_controller, 'show_registration'):
            try:
                try:
                    self.main_controller.show_registration(self.user_id, parent=host)
                except TypeError:
                    self.main_controller.show_registration(self.user_id)
            except Exception:
                pass

    # Menu helpers
    def _menu_dashboard(self):
        self._ensure_user_id()
        if self.main_controller and hasattr(self.main_controller, 'show_registrar_dashboard'):
            try:
                self.main_controller.show_registrar_dashboard(self.user_id, parent=self.view)
            except Exception:
                pass

    def _menu_report(self):
        self._ensure_user_id()
        if self.main_controller and hasattr(self.main_controller, 'show_reports'):
            try:
                self.main_controller.show_reports(self.user_id, parent=self.view)
            except Exception:
                pass

    def _menu_logout(self):
        if self.main_controller and hasattr(self.main_controller, 'show_login'):
            try:
                try:
                    from PyQt6.QtWidgets import QMessageBox
                    parent = self.view if getattr(self, 'view', None) is not None else None
                    resp = QMessageBox.question(
                        parent,
                        'Confirm Logout',
                        'Are you sure you want to logout?',
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                    )
                    if resp != QMessageBox.StandardButton.Yes:
                        return
                except Exception:
                    pass

                self.main_controller.show_login()
            except Exception:
                pass

    # ----------------------------
    # Data
    # ----------------------------
    def refresh(self):
        """Fetch registrations and update view table."""
        try:
            regs = self.registration_model.get_all_registrations() or []
        except Exception:
            regs = []

        # Enrich registration rows with student details if missing
        enriched = []
        for r in regs:
            try:
                missing = not (r.get('first_name') or r.get('last_name') or r.get('lrn') or r.get('birth_date') or r.get('gender'))
                if missing and r.get('student_id'):
                    try:
                        s = self.student_model.get_student_by_id(r.get('student_id'))
                        if s:
                            for k in ('lrn', 'first_name', 'middle_name', 'last_name', 'age', 'birth_date', 'gender', 'email'):
                                if not r.get(k) and s.get(k) is not None:
                                    r[k] = s.get(k)
                    except Exception:
                        pass
            except Exception:
                pass
            enriched.append(r)

        if self.view:
            try:
                self.view.populate_table(enriched)
            except Exception:
                pass

    def open_validation_embedded(self):
        """Open the validation view and embed it into the host (if available)."""
        try:
            self._ensure_user_id()
            from controller.registrar_validation_controller import RegistrarValidationController

            val_ctrl = RegistrarValidationController(main_controller=self.main_controller, user_id=self.user_id)

            try:
                if not getattr(self, 'host', None):
                    self.host = self._resolve_host(getattr(self, 'view', None))
            except Exception:
                pass

            view = val_ctrl.open_view(parent=self.host if getattr(self, 'host', None) is not None else None)

            host = getattr(self, 'host', None)
            if host is not None and hasattr(host, 'set_main_content'):
                host.set_main_content(view)
                try:
                    if hasattr(self, 'main_controller'):
                        self.main_controller.current_controller = val_ctrl
                except Exception:
                    pass
                return

            # fallback
            if self.main_controller and hasattr(self.main_controller, 'show_validation'):
                self.main_controller.show_validation(self.user_id)
                return

            try:
                view.show()
            except Exception:
                pass
        except Exception:
            pass

    # ----------------------------
    # Approve / Reject / Delete
    # ----------------------------
    def approve_registration(self, registration_id):
        """Approve a pending registration."""
        try:
            self._ensure_user_id()

            ok = self.registration_model.update_registration_status(
                registration_id, "Approved", self.user_id, "Approved by registrar"
            )
            if ok:
                try:
                    tx = TransactionModel()
                    if hasattr(tx, 'create_transaction'):
                        tx.create_transaction(
                            registration_id=registration_id,
                            transaction_type='Registration Approved',
                            description='Approved by registrar',
                            performed_by=self.user_id
                        )
                except Exception:
                    pass

                # ✅ refresh admin dashboard chart counts if available
                try:
                    if self.main_controller and hasattr(self.main_controller, "load_all_data"):
                        self.main_controller.load_all_data()
                except Exception:
                    pass

                if self.view:
                    self.view.show_success('Registration approved')
                self.refresh()
            else:
                if self.view:
                    self.view.show_error('Failed to approve registration')
        except Exception as e:
            if self.view:
                self.view.show_error(f'Error approving registration: {e}')

    def reject_registration(self, registration_id, notes: str = None):
        """Reject a pending registration."""
        try:
            self._ensure_user_id()

            ok = self.registration_model.update_registration_status(
                registration_id, "Rejected", self.user_id, notes or "Rejected by registrar"
            )
            if ok:
                try:
                    tx = TransactionModel()
                    if hasattr(tx, 'create_transaction'):
                        tx.create_transaction(
                            registration_id=registration_id,
                            transaction_type='Registration Rejected',
                            description=notes or 'Rejected by registrar',
                            performed_by=self.user_id
                        )
                except Exception:
                    pass

                # ✅ refresh admin dashboard chart counts if available
                try:
                    if self.main_controller and hasattr(self.main_controller, "load_all_data"):
                        self.main_controller.load_all_data()
                except Exception:
                    pass

                if self.view:
                    self.view.show_success('Registration rejected')
                self.refresh()
            else:
                if self.view:
                    self.view.show_error('Failed to reject registration')
        except Exception as e:
            if self.view:
                self.view.show_error(f'Error rejecting registration: {e}')

    def show_add_popup(self):
        from controller.registrar_RegAddPopUP_controller import RegistrarRegAddPopupController

        try:
            self._ensure_user_id()
            popup = RegistrarRegAddPopupController(self, user_id=self.user_id)
            view = popup.open_view(parent=self.view)
            view.exec()
            self.refresh()
        except Exception:
            if self.view:
                self.view.show_error("Failed to open Add popup")

    def show_edit_popup(self, registration_id):
        from controller.registrar_RegEdit_controller import RegistrarRegEditController

        try:
            self._ensure_user_id()
            popup = RegistrarRegEditController(self, registration_id)
            view = popup.open_view(parent=self.view)
            view.exec()
            self.refresh()
        except Exception:
            if self.view:
                self.view.show_error("Failed to open Edit popup")

    def delete_registration(self, registration_id):
        try:
            if hasattr(self.registration_model, 'delete_registration'):
                ok = self.registration_model.delete_registration(registration_id)
            elif hasattr(self.registration_model, 'remove_registration'):
                ok = self.registration_model.remove_registration(registration_id)
            else:
                raise AttributeError("No delete API on RegistrationModel")

            if ok:
                # ✅ refresh dashboard chart
                try:
                    if self.main_controller and hasattr(self.main_controller, "load_all_data"):
                        self.main_controller.load_all_data()
                except Exception:
                    pass

                if self.view:
                    self.view.show_success("Registration deleted")
                self.refresh()
            else:
                if self.view:
                    self.view.show_error("Failed to delete registration")
        except Exception as e:
            if self.view:
                self.view.show_error(f"Error deleting registration: {e}")

    def close_view(self):
        if self.view:
            try:
                self.view.close()
            except Exception:
                pass