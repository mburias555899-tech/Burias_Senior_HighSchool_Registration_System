"""Controller for Archived Student Records
Provides a view listing archived/inactive student accounts and actions
to view details, reprint receipts, and restore accounts.
"""

from model.student_model import StudentModel
from model.user_model import UserModel


class AdminArchivedStudentRecordsController:
    def __init__(self, main_controller=None):
        self.main_controller = main_controller
        self.student_model = StudentModel()
        self.user_model = UserModel()
        self.view = None

        # cache full archived list for searching
        self._archived_students = []

    def open_view(self, parent=None):
        from view.admin_archived_student_records_view import AdminArchivedStudentRecordsView

        self.view = AdminArchivedStudentRecordsView(parent)
        self.view.set_controller(self)

        try:
            self.view.search_input.textChanged.connect(self.handle_search)
        except Exception:
            pass

        # wire Back button to go back to the Student Records view
        try:
            if getattr(self.view, 'back_btn', None) is not None:
                self.view.back_btn.clicked.connect(self.back_to_records)
        except Exception:
            pass

        # ✅ VERY IMPORTANT
        self.refresh()

        return self.view

    # -------------------------------------------------
    # ✅ THIS IS WHAT YOU WERE MISSING
    # -------------------------------------------------
    def refresh(self):
        """Load archived/inactive students"""

        try:
            students = self.student_model.get_all_students() or []
        except Exception:
            students = []

        try:
            users = self.user_model.get_all_users() or []
            users_by_id = {u.get('user_id'): u for u in users}
        except Exception:
            users_by_id = {}

        archived = []

        for s in students:
            uid = s.get('user_id')

            user_status = (users_by_id.get(uid) or {}).get('status') or ''
            student_status = s.get('status') or ''

            user_status = user_status.strip().upper()
            student_status = student_status.strip().upper()

            # Display status priority:
            if student_status == 'ARCHIVED':
                display_status = 'ARCHIVED'
            else:
                display_status = user_status or student_status

            s['status'] = display_status

            # Normalize track/strand/archived metadata for display
            try:
                # prefer fields on student row
                track = (
                    s.get('track')
                    or s.get('student_track')
                    or s.get('track_name')
                    or s.get('course')
                    or s.get('program')
                    or ''
                )
                strand = (
                    s.get('strand')
                    or s.get('student_strand')
                    or s.get('strand_name')
                    or ''
                )

                # fallback: try latest registration for missing values
                if (not track or not strand):
                    try:
                        from model.registration_model import RegistrationModel
                        rm = RegistrationModel()
                        sid = s.get('student_id') or s.get('id') or None
                        if sid:
                            regs = rm.get_registrations_by_student_id(sid) or []
                            if regs:
                                r = regs[0]
                                if not track:
                                    track = r.get('track') or r.get('program') or r.get('course') or track or ''
                                if not strand:
                                    strand = r.get('strand') or strand or ''
                    except Exception:
                        pass

                # normalize track casing and map VOCATIONAL -> TVL
                try:
                    tval = (str(track) if track is not None else '').strip().upper()
                    if tval == 'VOCATIONAL':
                        tval = 'TVL'
                except Exception:
                    tval = track or ''
                s['track'] = tval or ''
                s['strand'] = (strand or '')

                # archived reason / date normalization
                reason = s.get('archived_reason') or s.get('removed_reason') or s.get('removed_note') or ''
                archived_at = s.get('archived_at') or s.get('removed_at') or s.get('updated_at') or ''
                # convert to string for display
                try:
                    archived_at = str(archived_at) if archived_at is not None else ''
                except Exception:
                    archived_at = ''

                s['archived_reason'] = reason or ''
                s['archived_at'] = archived_at or ''
            except Exception:
                pass

            # Ensure archived_reason and archived_at are included in each student record
            if 'archived_reason' not in s or 'archived_at' not in s:
                print(f"DEBUG: Missing fields in student record: {s}")

            # Archived condition:
            if (
                user_status != 'ACTIVE'
                or student_status in ('ARCHIVED', 'INACTIVE')
            ):
                archived.append(s)

        self._archived_students = archived

        # Debugging: Log archived students data
        print("DEBUG: Archived students data:", archived)

        try:
            self.view.load_students(archived)
        except Exception:
            pass

    # -------------------------------------------------
    # SEARCH
    # -------------------------------------------------
    def handle_search(self, *_args):
        try:
            q = (self.view.search_input.text() or '').strip().lower()
        except Exception:
            q = ''

        students = self._archived_students or []

        if not q:
            filtered = students
        else:
            def match(s):
                name = ((s.get('first_name') or '') + ' ' + (s.get('last_name') or '')).strip().lower()
                email = (s.get('email') or s.get('username') or '').lower()
                track = (s.get('track') or '').lower()
                strand = (s.get('strand') or '').lower()
                code = (s.get('student_code') or '').lower()
                return (
                    q in name
                    or q in email
                    or q in track
                    or q in strand
                    or q in code
                )

            filtered = [s for s in students if match(s)]

        try:
            self.view.load_students(filtered)
        except Exception:
            pass

    # -------------------------------------------------
    # RESTORE
    # -------------------------------------------------
    def restore_student(self, student):
        try:
            from PyQt6.QtWidgets import QMessageBox

            parent = self.view
            sid = student.get('student_id')
            uname = student.get('email') or student.get('username')
            uid = student.get('user_id')

            ok = QMessageBox.question(
                parent,
                "Confirm Restore",
                f"Restore student {sid} ({uname})?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if ok != QMessageBox.StandardButton.Yes:
                return

            restored = False

            if uid:
                restored = self.user_model.update_user(uid, status='ACTIVE')

            if sid:
                try:
                    self.student_model.update_student(
                        sid,
                        {'status': 'ACTIVE', 'archived_reason': None, 'archived_at': None}
                    )
                except Exception:
                    pass

            if restored:
                QMessageBox.information(parent, "Success", "Student restored successfully.")
                self.refresh()
                return

            QMessageBox.warning(parent, "Error", "Failed to restore student.")

        except Exception:
            pass

    def delete_student(self, student):
        """Permanently delete a student and associated user record after confirmation."""
        try:
            from PyQt6.QtWidgets import QMessageBox

            parent = self.view
            sid = student.get('student_id') or student.get('student_code') or student.get('id')
            uid = student.get('user_id')
            uname = student.get('email') or student.get('username') or ''

            ok = QMessageBox.question(
                parent,
                "Confirm Delete",
                f"Permanently delete student {sid} ({uname})? This cannot be undone.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if ok != QMessageBox.StandardButton.Yes:
                return

            deleted = False

            # attempt to remove student row
            try:
                if sid:
                    self.student_model.delete_student(sid)
                    deleted = True
            except Exception:
                deleted = False

            # attempt to remove user row if provided
            try:
                if uid:
                    self.user_model.delete_user(uid)
            except Exception:
                # continue even if user deletion fails
                pass

            if deleted:
                try:
                    QMessageBox.information(parent, "Deleted", "Student record deleted.")
                except Exception:
                    pass
                self.refresh()
                return

            try:
                QMessageBox.warning(parent, "Error", "Failed to delete student record.")
            except Exception:
                pass

        except Exception:
            pass

    def reprint_latest_receipt(self, student):
        """Find the latest registration receipt for the student's registrations and preview it."""
        try:
            from PyQt6.QtWidgets import QMessageBox
            from model.registration_model import RegistrationModel
            from model.transaction_model import TransactionModel
            import json

            parent = self.view

            sid = student.get('student_id') or student.get('id') or None
            if not sid:
                try:
                    QMessageBox.warning(parent, 'Not found', 'Student id not available for receipts.')
                except Exception:
                    pass
                return

            # get registrations for this student
            try:
                rm = RegistrationModel()
                regs = rm.get_registrations_by_student_id(sid) or []
            except Exception:
                regs = []

            txm = TransactionModel()
            found_html = None

            for r in (regs or []):
                rid = r.get('registration_id')
                if not rid:
                    continue
                try:
                    txs = txm.get_transactions_by_registration_id(rid) or []
                except Exception:
                    txs = []

                for t in (txs or []):
                    # try parse description as JSON payload created by create_registration_receipt
                    desc = t.get('description') or ''
                    if not desc:
                        continue
                    try:
                        payload = json.loads(desc)
                        if isinstance(payload, dict) and (payload.get('type') == 'registration_receipt' or payload.get('html')):
                            found_html = payload.get('html') or ''
                            break
                    except Exception:
                        # not JSON, maybe it's raw HTML
                        if '<html' in desc.lower():
                            found_html = desc
                            break
                if found_html:
                    break

            if not found_html:
                try:
                    QMessageBox.information(parent, 'No Receipt', 'No registration receipt found for this student.')
                except Exception:
                    pass
                return

            try:
                from view.receipt_preview_view import ReceiptPreviewDialog
                dlg = ReceiptPreviewDialog(found_html, parent=self.view)
                dlg.exec()
            except Exception:
                try:
                    dlg = ReceiptPreviewDialog(found_html, parent=None)
                    dlg.exec()
                except Exception:
                    pass
        except Exception:
            pass

    def back_to_records(self):
        """Return to the main Student Records view (embedded in Admin view)."""
        try:
            # Prefer the AdminController helper if available
            if self.main_controller is not None and hasattr(self.main_controller, 'show_student_management'):
                try:
                    self.main_controller.show_student_management()
                    return
                except Exception:
                    pass

            # Fallback: try to embed a fresh StudentRecords view via its controller
            try:
                from controller.admin_student_records_controller import AdminStudentRecordsController
                ctrl = AdminStudentRecordsController(self.main_controller)
                view = ctrl.open_view(parent=(self.main_controller.view if hasattr(self.main_controller, 'view') else None))
                try:
                    if self.main_controller is not None and hasattr(self.main_controller, 'view') and hasattr(self.main_controller.view, 'set_main_content'):
                        self.main_controller.view.set_main_content(view)
                        return
                except Exception:
                    pass
                try:
                    view.show()
                except Exception:
                    pass
            except Exception:
                pass
        except Exception:
            pass

    def show_student_detail(self, student):
        """Show a simple details dialog for the archived student."""
        try:
            from PyQt6.QtWidgets import QMessageBox

            parent = self.view
            try:
                name = " ".join([student.get('first_name') or '', student.get('last_name') or '']).strip()
            except Exception:
                name = ''
            sid = student.get('student_code') or student.get('student_id') or ''
            email = student.get('email') or student.get('username') or ''
            track = student.get('track') or ''
            strand = student.get('strand') or ''
            status = (student.get('status') or '').upper()

            parts = [f"Name: {name}", f"ID: {sid}", f"Email: {email}", f"Track: {track}", f"Strand: {strand}", f"Status: {status}"]
            text = "\n".join([p for p in parts if p])
            QMessageBox.information(parent, "Student Detail", text or "No details available")
        except Exception:
            pass