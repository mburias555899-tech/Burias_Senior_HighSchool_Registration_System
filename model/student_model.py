from mysql.connector import Error
from database.database import DatabaseConnection


class StudentModel:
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
            CREATE TABLE IF NOT EXISTS students (
                student_id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NULL,
                first_name VARCHAR(100) NOT NULL,
                middle_name VARCHAR(100) NULL,
                last_name VARCHAR(100) NOT NULL,
                gender VARCHAR(10) NULL,
                birth_date DATE NULL,
                phone VARCHAR(50) NULL,
                address TEXT NULL,
                status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
            cursor.execute(create_sql)
            conn.commit()
        except Exception as e:
            print(f"Failed to ensure students table: {e}")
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

    def _get_student_columns(self, conn):
        """Return available columns in students table as a set."""
        cursor = None
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT COLUMN_NAME
                FROM INFORMATION_SCHEMA.COLUMNS
                WHERE TABLE_SCHEMA = %s
                  AND TABLE_NAME = 'students'
                """,
                (self.db.config.get('database'),)
            )
            return {str(r[0]).strip() for r in (cursor.fetchall() or []) if r and r[0]}
        except Exception:
            return set()
        finally:
            if cursor:
                cursor.close()

    # ==========================================
    # GET ALL STUDENTS (UPDATED - WITH TRACK/STRAND)
    # ==========================================
    def get_all_students(self):
        """
        Returns all students including their latest registration
        (track and strand pulled from registrations table).
        """
        cursor = None
        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor(dictionary=True)

            query = """
                SELECT 
                    s.student_id,
                    s.user_id,
                    s.first_name,
                    s.middle_name,
                    s.last_name,
                    s.gender,
                    s.birth_date AS date_of_birth,
                    s.phone AS contact_number,
                    s.address,
                    s.created_at,
                    u.username AS email,
                    u.status AS user_status,
                    r.track,
                    r.strand,
                    r.year_level AS grade_level,
                    r.school_year
                FROM students s
                LEFT JOIN users u 
                    ON s.user_id = u.user_id
                LEFT JOIN registrations r
                    ON r.student_id = s.student_id
                    AND r.registration_id = (
                        SELECT MAX(registration_id)
                        FROM registrations
                        WHERE student_id = s.student_id
                    )
                ORDER BY s.created_at DESC
            """

            cursor.execute(query)
            students = cursor.fetchall()
            return students

        except Error as e:
            print(f"Error fetching students: {e}")
            return []

        finally:
            if cursor:
                cursor.close()
            self.db.disconnect()

    # ==========================================
    # GET STUDENT BY ID
    # ==========================================
    def get_student_by_id(self, student_id):
        cursor = None
        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor(dictionary=True)

            query = """
                SELECT 
                    s.*,
                    u.username AS email,
                    u.status AS user_status,
                    r.track,
                    r.strand,
                    r.year_level AS grade_level,
                    r.school_year
                FROM students s
                LEFT JOIN users u 
                    ON s.user_id = u.user_id
                LEFT JOIN registrations r
                    ON r.student_id = s.student_id
                    AND r.registration_id = (
                        SELECT MAX(registration_id)
                        FROM registrations
                        WHERE student_id = %s
                    )
                WHERE s.student_id = %s
            """

            cursor.execute(query, (student_id, student_id))
            return cursor.fetchone()

        except Error as e:
            print(f"Error fetching student by ID: {e}")
            return None

        finally:
            if cursor:
                cursor.close()
            self.db.disconnect()

    def get_student_by_user_id(self, user_id):
        cursor = None
        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor(dictionary=True)
            query = """
                SELECT s.*, u.username AS email
                FROM students s
                LEFT JOIN users u ON s.user_id = u.user_id
                WHERE s.user_id = %s
                LIMIT 1
            """
            cursor.execute(query, (user_id,))
            return cursor.fetchone()
        except Error:
            return None
        finally:
            if cursor:
                cursor.close()
            self.db.disconnect()

    def get_student_by_email(self, email):
        cursor = None
        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor(dictionary=True)
            query = """
                SELECT s.*, u.username AS email
                FROM students s
                INNER JOIN users u ON s.user_id = u.user_id
                WHERE u.username = %s
                LIMIT 1
            """
            cursor.execute(query, (email,))
            return cursor.fetchone()
        except Error:
            return None
        finally:
            if cursor:
                cursor.close()
            self.db.disconnect()

    def create_student(self, user_id, first_name, last_name, email=None, **kwargs):
        """Create a student row and return new student_id (or None on failure)."""
        conn = None
        cursor = None
        try:
            self.db.connect()
            conn = self.db.get_connection()

            available = self._get_student_columns(conn)

            # Map incoming keys to student table columns when present.
            field_map = {
                'user_id': user_id,
                'first_name': first_name,
                'middle_name': kwargs.get('middle_name'),
                'last_name': last_name,
                'gender': kwargs.get('gender'),
                'birth_date': kwargs.get('birth_date') or kwargs.get('date_of_birth'),
                'phone': kwargs.get('phone') or kwargs.get('contact_number'),
                'address': kwargs.get('address'),
                'lrn': kwargs.get('lrn'),
                'age': kwargs.get('age'),
                'guardian_name': kwargs.get('guardian_name'),
                'guardian_phone': kwargs.get('guardian_phone'),
            }

            cols = []
            vals = []
            for col, val in field_map.items():
                if col in available and val is not None and str(val).strip() != '':
                    cols.append(col)
                    vals.append(val)

            # user_id/first_name/last_name are the practical minimum for this flow
            if not cols:
                return None

            placeholders = ', '.join(['%s'] * len(vals))
            query = f"INSERT INTO students ({', '.join(cols)}) VALUES ({placeholders})"
            cursor = conn.cursor()
            cursor.execute(query, tuple(vals))
            conn.commit()

            new_id = getattr(cursor, 'lastrowid', None)
            if new_id:
                return new_id

            # Fallback lookup when driver doesn't expose lastrowid reliably.
            try:
                by_user = self.get_student_by_user_id(user_id)
                if by_user:
                    return by_user.get('student_id')
            except Exception:
                pass
            return None

        except Error:
            try:
                if conn is not None:
                    conn.rollback()
            except Exception:
                pass
            return None

        finally:
            if cursor:
                cursor.close()
            self.db.disconnect()

    def update_student(self, student_id, data):
        """Update student record columns that exist in schema. Returns True/False."""
        conn = None
        cursor = None
        try:
            if not student_id or not isinstance(data, dict):
                return False

            self.db.connect()
            conn = self.db.get_connection()
            available = self._get_student_columns(conn)

            # normalize common aliases
            normalized = dict(data)
            if 'date_of_birth' in normalized and 'birth_date' not in normalized:
                normalized['birth_date'] = normalized.get('date_of_birth')
            if 'contact_number' in normalized and 'phone' not in normalized:
                normalized['phone'] = normalized.get('contact_number')

            sets = []
            vals = []
            for k, v in normalized.items():
                if k in available:
                    sets.append(f"{k} = %s")
                    vals.append(v)

            if not sets:
                return False

            vals.append(student_id)
            query = f"UPDATE students SET {', '.join(sets)} WHERE student_id = %s"
            cursor = conn.cursor()
            cursor.execute(query, tuple(vals))
            conn.commit()
            return True

        except Error:
            try:
                if conn is not None:
                    conn.rollback()
            except Exception:
                pass
            return False

        finally:
            if cursor:
                cursor.close()
            self.db.disconnect()

    # ==========================================
    # DELETE STUDENT
    # ==========================================
    def delete_student(self, student_id):
        conn = None
        cursor = None
        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()

            # Delete registrations first (if foreign key exists)
            cursor.execute(
                "DELETE FROM registrations WHERE student_id = %s",
                (student_id,)
            )

            # Delete student
            cursor.execute(
                "DELETE FROM students WHERE student_id = %s",
                (student_id,)
            )

            conn.commit()
            return True

        except Error as e:
            print(f"Error deleting student: {e}")
            return False

        finally:
            if cursor:
                cursor.close()
            self.db.disconnect()