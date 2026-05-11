from mysql.connector import Error
from model.database import DatabaseConnection


class StudentModel:
    def __init__(self):
        self.db = DatabaseConnection()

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

    # ==========================================
    # DELETE STUDENT
    # ==========================================
    def delete_student(self, student_id):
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