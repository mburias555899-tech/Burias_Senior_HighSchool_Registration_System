"""
Transaction Model
Model Layer - Handles SQL operations for transactions (audit trail)
"""

from mysql.connector import Error
from database.database import DatabaseConnection


class TransactionModel:
    """Handles all SQL operations related to transactions (audit trail)"""

    def __init__(self):
        self.db = DatabaseConnection()

    # ---------------- CREATE ---------------- #

    def create_transaction(self, registration_id, transaction_type, description, performed_by):
        """Create a new transaction record"""
        cursor = None
        try:
            # ensure transactions table exists (best-effort)
            try:
                self._ensure_transactions_table()
            except Exception:
                pass

            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()

            query = """
                INSERT INTO transactions (registration_id, transaction_type, description, performed_by)
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(query, (registration_id, transaction_type, description, performed_by))
            conn.commit()

            return cursor.lastrowid

        except Error as e:
            try:
                self.db.get_connection().rollback()
            except Exception:
                pass
            print(f"Error creating transaction: {e}")
            return None

        finally:
            if cursor:
                cursor.close()
            self.db.disconnect()

    def create_registration_receipt(self, registration_id, student_id, registrar_id, receipt_number, receipt_html, metadata=None):
        """Stores printable receipt in transactions.description JSON.

        Best-effort: resolves registrar name (display_name if available else username)
        and attempts to fill or append a Registrar line in the receipt HTML.
        """
        import json
        import re

        cursor = None
        try:
            try:
                self._ensure_transactions_table()
            except Exception:
                pass

            # resolve registrar display name/username
            registrar_name = ""
            try:
                registrar_name = self._get_user_display_name_or_username(registrar_id) or ""
            except Exception:
                registrar_name = ""

            # normalize html
            receipt_html = receipt_html or ""

            # If receipt already has Registrar line, fill it even if blank
            try:
                if registrar_name:
                    pattern = r"(<b>\s*Registrar:\s*</b>\s*)(.*?)(</div>)"
                    if re.search(pattern, receipt_html, flags=re.IGNORECASE | re.DOTALL):
                        receipt_html = re.sub(
                            pattern,
                            r"\1" + registrar_name + r"\3",
                            receipt_html,
                            flags=re.IGNORECASE | re.DOTALL,
                        )
                    else:
                        # If no Registrar section exists at all, append it
                        receipt_html += (
                            "\n<div style=\"margin-top:10px; font-size:12px;\">"
                            + f"<b>Registrar:</b> {registrar_name}"
                            + "</div>\n"
                        )
            except Exception:
                pass

            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()

            payload = {
                "type": "registration_receipt",
                "receipt_number": receipt_number,
                "student_id": student_id,
                "registrar_id": registrar_id,
                "registrar_name": registrar_name,
                "html": receipt_html,
                "metadata": metadata or {},
            }

            # mirror into metadata too
            try:
                if isinstance(payload["metadata"], dict):
                    payload["metadata"]["registrar_id"] = registrar_id
                    payload["metadata"]["registrar_name"] = registrar_name
            except Exception:
                pass

            desc = json.dumps(payload, default=str)

            query = """
                INSERT INTO transactions (registration_id, transaction_type, description, performed_by)
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(query, (registration_id, "Registration Receipt", desc, registrar_id))
            conn.commit()
            return cursor.lastrowid

        except Error as e:
            try:
                self.db.get_connection().rollback()
            except Exception:
                pass
            print(f"Error creating registration receipt transaction: {e}")
            return None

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


    # ---------------- READ ---------------- #

    def get_transactions_by_registration_id(self, registration_id):
        """Get all transactions for a specific registration"""
        cursor = None
        try:
            self.db.connect()
            cursor = self.db.get_connection().cursor(dictionary=True)

            query = """
                SELECT t.*,
                       u.username,
                       IFNULL(u.display_name, '') AS display_name
                FROM transactions t
                LEFT JOIN users u ON t.performed_by = u.user_id
                WHERE t.registration_id = %s
                ORDER BY t.transaction_date DESC
            """
            cursor.execute(query, (registration_id,))
            return cursor.fetchall()

        except Error as e:
            print(f"Error getting transactions: {e}")
            return []

        finally:
            if cursor:
                cursor.close()
            self.db.disconnect()

    def get_all_transactions(self, start_date=None, end_date=None):
        """
        Get all transactions, optionally filtered by date range.

        - If both start_date and end_date are provided: BETWEEN start and end
        - If only start_date is provided: >= start_date
        - If only end_date is provided: <= end_date
        """
        cursor = None
        try:
            self.db.connect()
            cursor = self.db.get_connection().cursor(dictionary=True)

            base_query = """
                SELECT t.*,
                       u.username,
                       IFNULL(u.display_name, '') AS display_name,
                       r.registration_id,
                       s.first_name, s.last_name
                FROM transactions t
                LEFT JOIN users u ON t.performed_by = u.user_id
                LEFT JOIN registrations r ON t.registration_id = r.registration_id
                LEFT JOIN students s ON r.student_id = s.student_id
            """

            params = []
            where = ""

            if start_date and end_date:
                where = " WHERE DATE(t.transaction_date) BETWEEN %s AND %s "
                params = [start_date, end_date]
            elif start_date:
                where = " WHERE DATE(t.transaction_date) >= %s "
                params = [start_date]
            elif end_date:
                where = " WHERE DATE(t.transaction_date) <= %s "
                params = [end_date]

            order = " ORDER BY t.transaction_date DESC "

            query = base_query + where + order
            cursor.execute(query, tuple(params))
            return cursor.fetchall()

        except Error as e:
            print(f"Error getting transactions: {e}")
            return []

        finally:
            if cursor:
                cursor.close()
            self.db.disconnect()

    # ---------------- HELPERS ---------------- #

    def _get_user_display_name_or_username(self, user_id: int) -> str:
        """Return display_name if available else username. Returns '' if not found."""
        cursor = None
        try:
            if not user_id:
                return ""
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor(dictionary=True)

            # display_name may not exist on older schemas, so try and fallback
            try:
                cursor.execute(
                    "SELECT username, IFNULL(display_name,'') AS display_name, IFNULL(staff_code,'') AS staff_code FROM users WHERE user_id = %s LIMIT 1",
                    (user_id,)
                )
                row = cursor.fetchone()
                if not row:
                    return ""
                # prefer display_name, then staff_code (registrar number), then username
                dn = (row.get("display_name") or "").strip()
                if dn:
                    return dn
                sc = (row.get("staff_code") or "").strip()
                if sc:
                    return sc
                return (row.get("username") or "").strip()
            except Error as e:
                # fallback if display_name/staff_code columns don't exist
                if getattr(e, "errno", None) == 1054 or "Unknown column" in str(e):
                    cursor.execute(
                        "SELECT username, IFNULL(staff_code,'') AS staff_code FROM users WHERE user_id = %s LIMIT 1",
                        (user_id,)
                    )
                    row = cursor.fetchone()
                    if not row:
                        return ""
                    sc = (row.get("staff_code") or "").strip()
                    if sc:
                        return sc
                    return (row.get("username") or "").strip()
                raise

        except Exception:
            return ""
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

    def _ensure_transactions_table(self):
        """Create a minimal `transactions` table if it does not exist.

        This is a best-effort helper to avoid runtime errors on fresh databases.
        It uses a conservative schema matching the columns used by the app.
        """
        cursor = None
        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()
            create_sql = """
            CREATE TABLE IF NOT EXISTS transactions (
                transaction_id INT AUTO_INCREMENT PRIMARY KEY,
                registration_id INT NULL,
                transaction_type VARCHAR(255) NULL,
                description LONGTEXT NULL,
                performed_by INT NULL,
                transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
            cursor.execute(create_sql)
            conn.commit()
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
