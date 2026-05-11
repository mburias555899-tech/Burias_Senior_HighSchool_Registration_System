# ================================================================
# FILE: controllers/registrar_validation_controller.py
# DESCRIPTION: Registrar Validation Controller
# Shows only pending registrations for registrars to review
# (readonly view + approve/reject) and prints receipt with registrar name
# ================================================================

from model.registration_model import RegistrationModel
from model.transaction_model import TransactionModel
import datetime
import secrets
import traceback


class RegistrarValidationController:
    def __init__(self, main_controller=None, user_id=None):
        self.main_controller = main_controller
        self.user_id = user_id
        self.registration_model = RegistrationModel()
        self.view = None

        # If user_id was not passed, try to derive it from the main_controller.
        # This prevents "Unknown Registrar" when the creator forgot to pass user_id.
        self._ensure_user_id()

    # ----------------------------
    # Helper: ensure we have user_id
    # ----------------------------
    def _ensure_user_id(self):
        try:
            if self.user_id:
                return

            mc = self.main_controller
            if not mc:
                return

            # common direct attributes
            for attr in ("user_id", "current_user_id", "logged_in_user_id"):
                try:
                    v = getattr(mc, attr, None)
                    if v:
                        self.user_id = v
                        return
                except Exception:
                    pass

            # user_data dict
            try:
                ud = getattr(mc, "user_data", None)
                if isinstance(ud, dict):
                    v = ud.get("user_id") or ud.get("id")
                    if v:
                        self.user_id = v
                        return
            except Exception:
                pass

            # current_user dict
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
    # Registrar name resolution
    # ----------------------------
    def _get_logged_in_registrar_name(self):
        self._ensure_user_id()
        try:
            if not self.user_id:
                return "Unknown Registrar"

            from model.user_model import UserModel
            um = UserModel()
            urec = um.get_user_by_id(self.user_id) or {}

            return (
                (urec.get("display_name") or "").strip()
                or (urec.get("staff_code") or "").strip()
                or (urec.get("username") or "").strip()
                or f"Registrar ID: {self.user_id}"
            )
        except Exception:
            return f"Registrar ID: {self.user_id}" if self.user_id else "Unknown Registrar"

    def _resolve_registrar_name(self, reg_record):
        try:
            if not reg_record or not isinstance(reg_record, dict):
                reg_record = {}

            candidate_keys = (
                "registrar_display_name", "registrar_username", "registrar_name", "registrar",
                "created_by_display_name", "created_by_username", "created_by_name", "created_by",
                "creator_display_name", "creator_username", "approved_by_name", "approved_by"
            )

            import re

            def _derive_from_username(uname: str):
                if not uname:
                    return ""
                local = uname.split("@", 1)[0] if "@" in uname else uname
                parts = re.split(r"[^A-Za-z0-9]+", local)
                parts = [p for p in parts if p]
                if not parts:
                    return uname
                return " ".join(p.title() for p in parts)

            for k in candidate_keys:
                v = reg_record.get(k)
                if not v:
                    continue

                # if looks like email/username, try resolving to a user record
                if isinstance(v, str) and "@" in v:
                    try:
                        from model.user_model import UserModel as _UM
                        um = _UM()
                        urec = um.get_user_by_username(v)
                        if urec:
                            return urec.get("display_name") or _derive_from_username(urec.get("username"))
                        return _derive_from_username(v)
                    except Exception:
                        return _derive_from_username(v)

                if isinstance(v, str):
                    return v
                return str(v)

            # resolve by id-ish fields
            registrar_id = (
                reg_record.get("registrar_id") or reg_record.get("created_by") or
                reg_record.get("created_by_id") or reg_record.get("approver_id")
            )

            # If registrar_id is a string number, try casting
            try:
                if isinstance(registrar_id, str) and registrar_id.isdigit():
                    registrar_id = int(registrar_id)
            except Exception:
                pass

            if registrar_id:
                try:
                    from model.user_model import UserModel as _UM
                    um = _UM()
                    urec = um.get_user_by_id(registrar_id)
                    if urec:
                        return (urec.get("display_name") or urec.get("staff_code") or urec.get("username") or str(registrar_id))
                except Exception:
                    pass

            # final fallback to logged-in registrar
            return self._get_logged_in_registrar_name()
        except Exception:
            return self._get_logged_in_registrar_name()

    # ----------------------------
    # View wiring
    # ----------------------------
    def open_view(self, parent=None):
        from view.registrar_validation_view import RegistrarValidationView

        self.view = RegistrarValidationView(parent)
        self.view.set_controller(self)

        self.refresh()
        return self.view

    def refresh(self):
        try:
            regs = self.registration_model.get_all_registrations(status="Pending") or []
        except Exception:
            regs = []
        if self.view:
            try:
                self.view.populate_table(regs)
            except Exception:
                pass

    def show_registration_detail(self, reg):
        try:
            regs = self.registration_model.get_all_registrations(status="Pending") or []
        except Exception:
            regs = [reg]

        try:
            parent = self.view if self.view is not None else None

            idx = 0
            try:
                rid = reg.get("registration_id") or reg.get("id")
                for i, rr in enumerate(regs):
                    if (rr.get("registration_id") or rr.get("id")) == rid:
                        idx = i
                        break
            except Exception:
                idx = 0

            from view.registrar_validation_view import ValidationDetailDialog
            dlg = ValidationDetailDialog(parent, regs, idx, controller=self)
            dlg.exec()
        except Exception:
            pass

    # ----------------------------
    # Approve / Reject
    # ----------------------------
    def approve_registration(self, registration_id):
        try:
            print(f"🔍 Approve registration called with ID: {registration_id}")
            print(f"🔍 User ID: {self.user_id}")
            
            self._ensure_user_id()
            print(f"🔍 After ensure_user_id: {self.user_id}")

            reg = self.registration_model.get_registration_by_id(registration_id)
            print(f"🔍 Registration found: {reg is not None}")
            if reg:
                print(f"🔍 Registration status: '{reg.get('status')}'")
                print(f"🔍 Registration data: {reg}")
            
            if not reg:
                print("❌ Registration not found")
                if self.view:
                    self.view.show_error("Registration not found")
                return

            current = (reg.get("status") or "").strip().lower()
            print(f"🔍 Current status (lowercase): '{current}'")
            if current != "pending":
                print(f"❌ Status is not 'pending', it's '{current}'")
                if self.view:
                    self.view.show_warning("Only Pending registrations can be approved.")
                return
            
            print("✅ Status is 'pending', proceeding with approval")

            ok = self.registration_model.update_registration_status(
                registration_id,
                "Approved",
                self.user_id,
                "Approved by registrar (Validation)"
            )
            if not ok:
                if self.view:
                    self.view.show_error("Failed to approve registration (no rows updated)")
                return

            # Record who approved on the registration row (best-effort)
            # Prefer a registrar_id setter if your model has one.
            try:
                if hasattr(self.registration_model, "set_registration_registrar_id"):
                    self.registration_model.set_registration_registrar_id(registration_id, self.user_id)
                elif hasattr(self.registration_model, "set_registration_approver"):
                    self.registration_model.set_registration_approver(registration_id, self.user_id)
                elif hasattr(self.registration_model, "set_registration_creator"):
                    # fallback to your existing method
                    self.registration_model.set_registration_creator(registration_id, self.user_id)
            except Exception:
                pass

            # Best-effort: set linked user/student statuses
            try:
                from model.user_model import UserModel
                from model.student_model import StudentModel

                um = UserModel()
                sm = StudentModel()

                reg2 = self.registration_model.get_registration_by_id(registration_id) or {}
                student_id = reg2.get("student_id")
                user_id = reg2.get("user_id") or reg2.get("u.user_id")

                if user_id:
                    try:
                        um.update_user(user_id, status="ACTIVE")
                    except Exception:
                        pass

                if student_id:
                    try:
                        sm.update_student(student_id, {"status": "ENROLLED"})
                    except Exception:
                        pass
            except Exception:
                pass

            # Create transaction log + receipt + preview
            receipt_html = None
            try:
                reg2 = self.registration_model.get_registration_by_id(registration_id) or {}

                # transaction
                try:
                    tx = TransactionModel()
                    if hasattr(tx, "create_transaction"):
                        # Get student details for more descriptive transaction
                        student_name = " ".join([p for p in [reg2.get("first_name"), reg2.get("middle_name"), reg2.get("last_name")] if p])
                        student_lrn = reg2.get("lrn", "")
                        strand = reg2.get("strand", "")
                        grade_level = reg2.get("year_level", "")
                        
                        # Create detailed description
                        description_parts = []
                        description_parts.append(f"Approved registration for {student_name}")
                        if student_lrn:
                            description_parts.append(f"LRN: {student_lrn}")
                        if grade_level:
                            description_parts.append(f"Grade: {grade_level}")
                        if strand:
                            description_parts.append(f"Strand: {strand}")
                        description_parts.append("Validation completed")
                        
                        detailed_description = " | ".join(description_parts)
                        
                        print(f"🔍 Creating transaction: {detailed_description}")
                        print(f"🔍 Performed by: {self.user_id}")
                        
                        try:
                            result = tx.create_transaction(
                                registration_id=registration_id,
                                transaction_type="Registration Approved",
                                description=detailed_description,
                                performed_by=self.user_id
                            )
                            print(f"✅ Transaction created with result: {result}")
                        except Exception as tx_error:
                            print(f"❌ Transaction creation failed: {tx_error}")
                except Exception as outer_error:
                    print(f"❌ Transaction setup failed: {outer_error}")

                # receipt
                try:
                    now = datetime.datetime.now()
                    token = secrets.token_hex(2)
                    receipt_number = f"RCPT-{now.strftime('%Y%m%d%H%M%S')}-{token}"

                    sy = f"{now.year}-{now.year + 1}" if now.month >= 7 else f"{now.year - 1}-{now.year}"
                    ts = now.isoformat(sep=" ", timespec="seconds")

                    student_lrn = reg2.get("lrn") or ""
                    student_name = " ".join([p for p in [reg2.get("first_name"), reg2.get("middle_name"), reg2.get("last_name")] if p])
                    grade_level = reg2.get("year_level") or reg2.get("grade") or ""
                    strand = reg2.get("strand") or ""
                    reg_status = "Approved"

                    # ✅ FIX: always use logged-in registrar name first
                    registrar_name = self._get_logged_in_registrar_name()
                    if not registrar_name or registrar_name == "Unknown Registrar":
                        registrar_name = self._resolve_registrar_name(reg2)

                    school_name = "SHS Registration System"
                    receipt_html = f"""
                    <html>
                    <head><meta charset='utf-8'><title>Registration Receipt</title></head>
                    <body style='font-family:Segoe UI, Arial, sans-serif; color:#000'>
                    <h2>{school_name}</h2>
                    <h3>Registration Approval Receipt</h3>
                    <p><strong>Receipt No:</strong> {receipt_number}</p>
                    <p><strong>Date / Time:</strong> {ts}</p>
                    <hr/>
                    <p><strong>LRN:</strong> {student_lrn}</p>
                    <p><strong>Student Name:</strong> {student_name}</p>
                    <p><strong>Grade Level:</strong> {grade_level}</p>
                    <p><strong>Strand:</strong> {strand}</p>
                    <p><strong>School Year:</strong> {sy}</p>
                    <p><strong>Registration Status:</strong> {reg_status}</p>
                    <p><strong>Registrar:</strong> {registrar_name}</p>
                    <hr/>
                    <p>Thank you. Registration has been approved.</p>
                    </body></html>
                    """

                    # store receipt if supported
                    try:
                        tx2 = TransactionModel()
                        if hasattr(tx2, "create_registration_receipt"):
                            meta = {
                                "receipt_number": receipt_number,
                                "school_year": sy,
                                "status": reg_status,
                                "grade_level": grade_level,
                                "strand": strand
                            }
                            tx2.create_registration_receipt(
                                registration_id=registration_id,
                                student_id=reg2.get("student_id"),
                                registrar_id=self.user_id,
                                receipt_number=receipt_number,
                                receipt_html=receipt_html,
                                metadata=meta
                            )
                        
                        # Also log receipt generation as a transaction for Registrations Report
                        if hasattr(tx2, "create_transaction"):
                            # Create detailed receipt description
                            student_name = " ".join([p for p in [reg2.get("first_name"), reg2.get("middle_name"), reg2.get("last_name")] if p])
                            student_lrn = reg2.get("lrn", "")
                            
                            receipt_description_parts = []
                            receipt_description_parts.append(f"Generated receipt for {student_name}")
                            if student_lrn:
                                receipt_description_parts.append(f"LRN: {student_lrn}")
                            receipt_description_parts.append(f"Receipt #: {receipt_number}")
                            receipt_description_parts.append("Registration approved")
                            
                            detailed_receipt_description = " | ".join(receipt_description_parts)
                            
                            tx2.create_transaction(
                                registration_id=registration_id,
                                transaction_type="Registration Receipt",
                                description=detailed_receipt_description,
                                performed_by=self.user_id
                            )
                    except Exception:
                        pass
                except Exception:
                    pass

                # preview (best-effort)
                try:
                    if receipt_html:
                        from view.receipt_preview_view import ReceiptPreviewDialog
                        parent_arg = self.view if self.view is not None else None
                        try:
                            dlg = ReceiptPreviewDialog(receipt_html, parent=parent_arg)
                            dlg.exec()
                        except RuntimeError:
                            dlg = ReceiptPreviewDialog(receipt_html, parent=None)
                            dlg.exec()
                except Exception:
                    traceback.print_exc()
            except Exception:
                pass

            if self.view:
                self.view.show_success("Registration approved")
            self.refresh()

        except Exception as e:
            if self.view:
                self.view.show_error(f"Error approving registration: {e}")

    def reject_registration(self, registration_id, notes=None):
        try:
            self._ensure_user_id()

            reg = self.registration_model.get_registration_by_id(registration_id)
            if not reg:
                if self.view:
                    self.view.show_error("Registration not found")
                return

            current = (reg.get("status") or "").strip().lower()
            if current != "pending":
                if self.view:
                    self.view.show_warning("Only Pending registrations can be rejected.")
                return

            ok = self.registration_model.update_registration_status(
                registration_id,
                "Rejected",
                self.user_id,
                notes or "Rejected by registrar (Validation)"
            )
            if not ok:
                if self.view:
                    self.view.show_error("Failed to reject registration (no rows updated)")
                return

            # Record who rejected on the registration row (best-effort)
            try:
                if hasattr(self.registration_model, "set_registration_registrar_id"):
                    self.registration_model.set_registration_registrar_id(registration_id, self.user_id)
                elif hasattr(self.registration_model, "set_registration_approver"):
                    self.registration_model.set_registration_approver(registration_id, self.user_id)
                elif hasattr(self.registration_model, "set_registration_creator"):
                    self.registration_model.set_registration_creator(registration_id, self.user_id)
            except Exception:
                pass

            # Best-effort: mark linked user as INACTIVE and student as REJECTED
            try:
                from model.user_model import UserModel
                from model.student_model import StudentModel

                um = UserModel()
                sm = StudentModel()

                reg2 = self.registration_model.get_registration_by_id(registration_id) or {}
                user_id = reg2.get("user_id")
                student_id = reg2.get("student_id")

                if user_id:
                    try:
                        um.update_user(user_id, status="INACTIVE")
                    except Exception:
                        pass

                if student_id:
                    try:
                        sm.update_student(student_id, {"status": "REJECTED"})
                    except Exception:
                        pass
            except Exception:
                pass

            if self.view:
                self.view.show_success("Registration rejected")

            # transaction + receipt + preview (best-effort)
            receipt_html = None
            try:
                reg2 = self.registration_model.get_registration_by_id(registration_id) or {}

                try:
                    tx = TransactionModel()
                    if hasattr(tx, "create_transaction"):
                        # Get student details for more descriptive transaction
                        student_name = " ".join([p for p in [reg2.get("first_name"), reg2.get("middle_name"), reg2.get("last_name")] if p])
                        student_lrn = reg2.get("lrn", "")
                        strand = reg2.get("strand", "")
                        grade_level = reg2.get("year_level", "")
                        
                        # Create detailed rejection description
                        rejection_description_parts = []
                        rejection_description_parts.append(f"Rejected registration for {student_name}")
                        if student_lrn:
                            rejection_description_parts.append(f"LRN: {student_lrn}")
                        if grade_level:
                            rejection_description_parts.append(f"Grade: {grade_level}")
                        if strand:
                            rejection_description_parts.append(f"Strand: {strand}")
                        if notes and notes.strip():
                            rejection_description_parts.append(f"Reason: {notes.strip()}")
                        rejection_description_parts.append("Validation completed")
                        
                        detailed_rejection_description = " | ".join(rejection_description_parts)
                        
                        tx.create_transaction(
                            registration_id=registration_id,
                            transaction_type="Registration Rejected",
                            description=detailed_rejection_description,
                            performed_by=self.user_id
                        )
                except Exception:
                    pass

                try:
                    now = datetime.datetime.now()
                    token = secrets.token_hex(2)
                    receipt_number = f"RCPT-{now.strftime('%Y%m%d%H%M%S')}-{token}"

                    sy = f"{now.year}-{now.year + 1}" if now.month >= 7 else f"{now.year - 1}-{now.year}"
                    ts = now.isoformat(sep=" ", timespec="seconds")

                    student_lrn = reg2.get("lrn") or ""
                    student_name = " ".join([p for p in [reg2.get("first_name"), reg2.get("middle_name"), reg2.get("last_name")] if p])
                    grade_level = reg2.get("year_level") or reg2.get("grade") or ""
                    strand = reg2.get("strand") or ""
                    reg_status = "Rejected"

                    # ✅ FIX: always use logged-in registrar name first
                    registrar_name = self._get_logged_in_registrar_name()
                    if not registrar_name or registrar_name == "Unknown Registrar":
                        registrar_name = self._resolve_registrar_name(reg2)

                    school_name = "SHS Registration System"
                    receipt_html = f"""
                    <html>
                    <head><meta charset='utf-8'><title>Registration Receipt</title></head>
                    <body style='font-family:Segoe UI, Arial, sans-serif; color:#000'>
                    <h2>{school_name}</h2>
                    <h3>Registration Validation Receipt</h3>
                    <p><strong>Receipt No:</strong> {receipt_number}</p>
                    <p><strong>Date / Time:</strong> {ts}</p>
                    <hr/>
                    <p><strong>LRN:</strong> {student_lrn}</p>
                    <p><strong>Student Name:</strong> {student_name}</p>
                    <p><strong>Grade Level:</strong> {grade_level}</p>
                    <p><strong>Strand:</strong> {strand}</p>
                    <p><strong>School Year:</strong> {sy}</p>
                    <p><strong>Registration Status:</strong> {reg_status}</p>
                    <p><strong>Registrar:</strong> {registrar_name}</p>
                    <p><strong>Notes:</strong> {notes or ''}</p>
                    <hr/>
                    <p>Thank you.</p>
                    </body></html>
                    """

                    try:
                        tx2 = TransactionModel()
                        if hasattr(tx2, "create_registration_receipt"):
                            meta = {
                                "receipt_number": receipt_number,
                                "school_year": sy,
                                "status": reg_status,
                                "grade_level": grade_level,
                                "strand": strand,
                                "notes": notes or ""
                            }
                            tx2.create_registration_receipt(
                                registration_id=registration_id,
                                student_id=reg2.get("student_id"),
                                registrar_id=self.user_id,
                                receipt_number=receipt_number,
                                receipt_html=receipt_html,
                                metadata=meta
                            )
                    except Exception:
                        pass

                    try:
                        if receipt_html:
                            from view.receipt_preview_view import ReceiptPreviewDialog
                            parent_arg = self.view if self.view is not None else None
                            try:
                                dlg = ReceiptPreviewDialog(receipt_html, parent=parent_arg)
                                dlg.exec()
                            except RuntimeError:
                                dlg = ReceiptPreviewDialog(receipt_html, parent=None)
                                dlg.exec()
                    except Exception:
                        traceback.print_exc()
                except Exception:
                    pass
            except Exception:
                pass

            self.refresh()

        except Exception as e:
            if self.view:
                self.view.show_error(f"Error rejecting registration: {e}")