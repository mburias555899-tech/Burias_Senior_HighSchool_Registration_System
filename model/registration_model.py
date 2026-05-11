"""
Registration Model
Model Layer - Handles SQL operations for registrations
"""

from datetime import date
from mysql.connector import Error
from database.database import DatabaseConnection


class RegistrationModel:
    """Handles all SQL operations related to registrations"""

    def __init__(self):
        self.db = DatabaseConnection()
        self._ensure_table()

    def _ensure_table(self):
        cursor = None
        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()
            create_sql = """
            CREATE TABLE IF NOT EXISTS registrations (
                registration_id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT NOT NULL,
                lrn VARCHAR(50) NULL,
                first_name VARCHAR(100) NOT NULL,
                middle_name VARCHAR(100) NULL,
                last_name VARCHAR(100) NOT NULL,
                gender VARCHAR(10) NULL,
                birth_date DATE NULL,
                phone VARCHAR(50) NULL,
                address TEXT NULL,
                email VARCHAR(255) NULL,
                track VARCHAR(100) NULL,
                strand VARCHAR(100) NULL,
                year_level VARCHAR(20) NULL,
                school_year VARCHAR(20) NULL,
                status VARCHAR(20) NOT NULL DEFAULT 'Pending',
                registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
            cursor.execute(create_sql)
            conn.commit()
        except Exception as e:
            print(f"Failed to ensure registrations table: {e}")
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

    # ==============================
    # ✅ ADD: helpers (safe schema checks)
    # ==============================

    def _column_exists(self, table_name: str, column_name: str) -> bool:
        """Return True if column exists in current DB schema (safe for different schemas)."""
        cursor = None
        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                """
                SELECT COUNT(*) AS c
                FROM INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE()
                  AND TABLE_NAME = %s
                  AND COLUMN_NAME = %s
                """,
                (table_name, column_name),
            )
            row = cursor.fetchone() or {}
            return int(row.get("c") or 0) > 0
        except Exception:
            return False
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

    def get_registration_columns(self):
        """(Optional debug) Returns list of column names in registrations table."""
        cursor = None
        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SHOW COLUMNS FROM registrations")
            rows = cursor.fetchall() or []
            # rows format: (Field, Type, Null, Key, Default, Extra)
            return [r[0] for r in rows if r and len(r) > 0]
        except Exception:
            return []
        finally:
            try:
                if cursor:
                    cursor.close()
            except Exception:
                pass
            self.db.disconnect()

    # ---------------- CREATE ---------------- #

    def create_registration(self, student_id, registration_date):
        """
        Create a new registration (default status = Pending)

        ✅ Updated (SAFE for your DB):
        - Prevent duplicate pending registration for the same student
        - DO NOT query students.strand (your students table has NO strand column)
        - Insert a registration row as-is (strand/track should be provided/updated elsewhere)
        """
        cursor = None
        insert_cursor = None
        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor(dictionary=True)

            # ✅ Prevent duplicate pending registrations (recommended)
            check_query = """
                SELECT registration_id
                FROM registrations
                WHERE student_id = %s AND status = 'Pending'
                LIMIT 1
            """
            cursor.execute(check_query, (student_id,))
            existing = cursor.fetchone()
            if existing:
                try:
                    return existing.get('registration_id') if isinstance(existing, dict) else existing[0]
                except Exception:
                    return None

            # ✅ Insert new registration (NO strand lookup from students!)
            insert_cursor = conn.cursor()
            insert_query = """
                INSERT INTO registrations (student_id, registration_date, status)
                VALUES (%s, %s, 'Pending')
            """
            insert_cursor.execute(insert_query, (student_id, registration_date))
            conn.commit()
            registration_id = insert_cursor.lastrowid

            return registration_id

        except Error as e:
            try:
                self.db.get_connection().rollback()
            except Exception:
                pass
            print(f"Error creating registration: {e}")
            return None

        finally:
            try:
                if insert_cursor:
                    insert_cursor.close()
            except Exception:
                pass
            try:
                if cursor:
                    cursor.close()
            except Exception:
                pass
            self.db.disconnect()

    # ==============================
    # ✅ ADD: Update program fields AFTER creating registration
    # ==============================

    def update_registration_program(self, registration_id, strand=None, track=None, year_level=None) -> bool:
        """
        ✅ Safe updater for strand/track/year_level stored in registrations table.

        Why needed:
        - create_registration() inserts only student_id, date, status
        - but your UI collects strand/track/year_level
        - dashboard chart counts use registrations.strand → must be saved here

        Safe:
        - checks if each column exists before updating
        - updates only provided non-empty values
        """
        cursor = None
        try:
            # Build dynamic SET clause based on existing columns & provided values
            updates = []
            params = []

            # normalize strings
            def _clean(v):
                try:
                    s = str(v).strip()
                    return s if s else None
                except Exception:
                    return None

            strand = _clean(strand)
            track = _clean(track)
            year_level = _clean(year_level)

            # only update if column exists and value is present
            if strand and self._column_exists("registrations", "strand"):
                updates.append("strand = %s")
                params.append(strand)

            if track and self._column_exists("registrations", "track"):
                updates.append("track = %s")
                params.append(track)

            # Some schemas use year_level, some grade_level; we support both safely
            if year_level:
                if self._column_exists("registrations", "year_level"):
                    updates.append("year_level = %s")
                    params.append(year_level)
                elif self._column_exists("registrations", "grade_level"):
                    updates.append("grade_level = %s")
                    params.append(year_level)

            if not updates:
                # nothing to update OR columns don't exist
                return False

            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()

            query = f"""
                UPDATE registrations
                SET {", ".join(updates)}
                WHERE registration_id = %s
            """
            params.append(registration_id)

            cursor.execute(query, tuple(params))
            conn.commit()
            return cursor.rowcount > 0

        except Error as e:
            try:
                self.db.get_connection().rollback()
            except Exception:
                pass
            print(f"Error update_registration_program: {e}")
            return False

        finally:
            try:
                if cursor:
                    cursor.close()
            except Exception:
                pass
            self.db.disconnect()

    # ---------------- READ ---------------- #

    def get_registration_by_id(self, registration_id):
        """Get full registration info by registration_id (includes registrar info)."""
        cursor = None
        try:
            self.db.connect()
            cursor = self.db.get_connection().cursor(dictionary=True)

            query = """
                SELECT r.*,
                       r.status AS registration_status,
                       s.*,
                       su.username AS student_email,
                       u.username AS registrar_username,
                       IFNULL(u.display_name, '') AS registrar_display_name,
                       IFNULL(u.staff_code, '') AS registrar_staff_code
                FROM registrations r
                JOIN students s ON r.student_id = s.student_id
                LEFT JOIN users su ON s.user_id = su.user_id
                LEFT JOIN users u ON r.registrar_id = u.user_id
                WHERE r.registration_id = %s
                LIMIT 1
            """
            try:
                cursor.execute(query, (registration_id,))
                return cursor.fetchone()
            except Error as e:
                # fallback if display_name/staff_code columns don't exist
                if getattr(e, 'errno', None) == 1054 or 'Unknown column' in str(e):
                    cursor.execute("""
                        SELECT r.*,
                               r.status AS registration_status,
                               s.*,
                               su.username AS student_email,
                               u.username AS registrar_username
                        FROM registrations r
                        JOIN students s ON r.student_id = s.student_id
                        LEFT JOIN users su ON s.user_id = su.user_id
                        LEFT JOIN users u ON r.registrar_id = u.user_id
                        WHERE r.registration_id = %s
                        LIMIT 1
                    """, (registration_id,))
                    row = cursor.fetchone()
                    if row is not None:
                        row['registrar_display_name'] = ''
                        row['registrar_staff_code'] = ''
                    return row
                raise

        except Error as e:
            print(f"Error getting registration: {e}")
            return None

        finally:
            try:
                if cursor:
                    cursor.close()
            except Exception:
                pass
            self.db.disconnect()

    def get_registrations_by_student_id(self, student_id):
        """Get all registrations for a specific student"""
        cursor = None
        try:
            self.db.connect()
            cursor = self.db.get_connection().cursor(dictionary=True)

            query = """
                SELECT r.*, r.status AS registration_status, su.username AS student_email, u.username AS registrar_username
                FROM registrations r
                JOIN students s ON r.student_id = s.student_id
                LEFT JOIN users su ON s.user_id = su.user_id
                LEFT JOIN users u ON r.registrar_id = u.user_id
                WHERE r.student_id = %s
                ORDER BY r.created_at DESC
            """
            cursor.execute(query, (student_id,))
            rows = cursor.fetchall()
            out = []
            for row in rows or []:
                try:
                    if isinstance(row, dict):
                        if not row.get('registration_status') and row.get('status'):
                            row['registration_status'] = row.get('status')
                    out.append(row)
                except Exception:
                    out.append(row)

            return out

        except Error as e:
            print(f"Error getting registrations: {e}")
            return []

        finally:
            try:
                if cursor:
                    cursor.close()
            except Exception:
                pass
            self.db.disconnect()

    def get_all_registrations(self, status=None):
        """Get all registrations, optionally filtered by status"""
        cursor = None
        try:
            self.db.connect()
            cursor = self.db.get_connection().cursor(dictionary=True)

            if status:
                query = """
                    SELECT r.*, r.status AS registration_status, s.*, su.username AS student_email, u.username AS registrar_username
                    FROM registrations r
                    JOIN students s ON r.student_id = s.student_id
                    LEFT JOIN users su ON s.user_id = su.user_id
                    LEFT JOIN users u ON r.registrar_id = u.user_id
                    WHERE UPPER(r.status) = UPPER(%s)
                    ORDER BY r.created_at DESC
                """
                cursor.execute(query, (status,))
            else:
                query = """
                    SELECT r.*, r.status AS registration_status, s.*, su.username AS student_email, u.username AS registrar_username
                    FROM registrations r
                    JOIN students s ON r.student_id = s.student_id
                    LEFT JOIN users su ON s.user_id = su.user_id
                    LEFT JOIN users u ON r.registrar_id = u.user_id
                    ORDER BY r.created_at DESC
                """
                cursor.execute(query)

            rows = cursor.fetchall()
            out = []
            for row in rows or []:
                try:
                    if isinstance(row, dict):
                        if not row.get('registration_status') and row.get('status'):
                            row['registration_status'] = row.get('status')
                    out.append(row)
                except Exception:
                    out.append(row)

            return out

        except Error as e:
            print(f"Error getting registrations: {e}")
            return []

        finally:
            try:
                if cursor:
                    cursor.close()
            except Exception:
                pass
            self.db.disconnect()

    # ---------------- UPDATE ---------------- #

    def update_registration_status(self, registration_id, status, registrar_id, notes=None):
        """
        Update registration status (Approved / Rejected / Pending)
        - Approved/Rejected → sets approval_date to today
        - Pending → clears approval_date and registrar_id
        """
        cursor = None
        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()

            if status in ["Approved", "Rejected"]:
                approval_date = date.today()
                query = """
                    UPDATE registrations
                    SET status=%s, registrar_id=%s, approval_date=%s, notes=%s
                    WHERE registration_id=%s
                """
                cursor.execute(query, (status, registrar_id, approval_date, notes, registration_id))
            else:
                query = """
                    UPDATE registrations
                    SET status=%s, registrar_id=NULL, approval_date=NULL, notes=%s
                    WHERE registration_id=%s
                """
                cursor.execute(query, (status, notes, registration_id))

            conn.commit()
            return cursor.rowcount > 0

        except Error as e:
            try:
                self.db.get_connection().rollback()
            except Exception:
                pass
            print(f"Error updating registration: {e}")
            return False

        finally:
            try:
                if cursor:
                    cursor.close()
            except Exception:
                pass
            self.db.disconnect()

    # ---------------- DELETE ---------------- #

    def delete_registration(self, registration_id) -> bool:
        """Delete a registration row by id. Returns True on success."""
        cursor = None
        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()

            query = "DELETE FROM registrations WHERE registration_id = %s"
            cursor.execute(query, (registration_id,))
            conn.commit()
            return cursor.rowcount > 0

        except Error as e:
            try:
                self.db.get_connection().rollback()
            except Exception:
                pass
            print(f"Error deleting registration: {e}")
            return False

        finally:
            try:
                if cursor:
                    cursor.close()
            except Exception:
                pass
            self.db.disconnect()

    def set_registration_creator(self, registration_id, registrar_id):
        """Set the registrar/creator id on a registration row."""
        cursor = None
        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()
            try:
                cursor.execute(
                    "UPDATE registrations SET registrar_id = %s WHERE registration_id = %s",
                    (registrar_id, registration_id)
                )
                conn.commit()
                return True
            except Exception:
                try:
                    conn.rollback()
                except Exception:
                    pass

            # fallback: try created_by column
            try:
                cursor.execute(
                    "UPDATE registrations SET created_by = %s WHERE registration_id = %s",
                    (registrar_id, registration_id)
                )
                conn.commit()
                return True
            except Exception:
                try:
                    conn.rollback()
                except Exception:
                    pass
            return False
        except Exception:
            return False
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

    # ✅ FIXED: Accurate counts per strand (NO students table strand)
    def get_strand_counts(self, only_approved: bool = False):
        """
        Returns dict like {"STEM": 10, "ABM": 5, ...}

        ✅ Uses ONLY registrations.strand (because students table has no strand column)
        ✅ Optional filter: only approved
        """
        cursor = None
        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor(dictionary=True)

            where = ""
            if only_approved:
                where = "WHERE UPPER(status) = 'APPROVED'"

            query = f"""
                SELECT
                    UPPER(TRIM(IFNULL(strand, 'UNSPECIFIED'))) AS strand,
                    COUNT(*) AS cnt
                FROM registrations
                {where}
                GROUP BY UPPER(TRIM(IFNULL(strand, 'UNSPECIFIED')))
            """

            cursor.execute(query)
            rows = cursor.fetchall() or []

            out = {}
            for row in rows:
                sname = (row.get("strand") or "").strip().upper()
                if not sname:
                    sname = "UNSPECIFIED"
                out[sname] = int(row.get("cnt") or 0)

            return out

        except Error as e:
            print(f"Error get_strand_counts: {e}")
            return {}

        finally:
            try:
                if cursor:
                    cursor.close()
            except Exception:
                pass
            self.db.disconnect()