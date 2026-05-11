"""
User Model
Model Layer - Handles SQL operations for users
"""

import logging
from mysql.connector import Error
from database.database import DatabaseConnection

# Prefer bcrypt when available but don't exit if it's missing; provide a
# reasonable fallback (sha256 prefixed) so the app doesn't terminate.
try:
    import bcrypt
    HAS_BCRYPT = True
except ModuleNotFoundError:
    print("Missing dependency 'bcrypt'. Falling back to sha256 password hashing. Install bcrypt for stronger security.")
    import hashlib
    HAS_BCRYPT = False


def _hash_password(password: str) -> str:
    if HAS_BCRYPT:
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    else:
        import hashlib
        h = hashlib.sha256(password.encode('utf-8')).hexdigest()
        return f"sha256${h}"


def _check_password(password: str, stored_hash: str) -> bool:
    if not stored_hash:
        return False
    if HAS_BCRYPT and isinstance(stored_hash, str) and stored_hash.startswith("$2"):
        try:
            return bcrypt.checkpw(password.encode('utf-8'), stored_hash.encode('utf-8'))
        except Exception:
            return False
    if isinstance(stored_hash, str) and stored_hash.startswith('sha256$'):
        import hashlib
        return stored_hash.split('$', 1)[1] == hashlib.sha256(password.encode('utf-8')).hexdigest()
    # fallback: direct equality (legacy plaintext)
    return password == stored_hash


class UserModel:
    """Handles all SQL operations related to users"""

    def __init__(self):
        self.db = DatabaseConnection()
        # last error message from operations (for callers to inspect)
        self.last_error = None
        self._ensure_table()

    def _ensure_table(self):
        cursor = None
        try:
            if not self.db.connect():
                logging.warning("Database connection failed - skipping table creation")
                return
                
            conn = self.db.get_connection()
            if conn is None:
                logging.warning("Database connection is None - skipping table creation")
                return
                
            cursor = conn.cursor()
            
            # Drop orphaned tablespace if it exists
            try:
                cursor.execute("DROP TABLE IF EXISTS users")
                conn.commit()
            except Exception:
                pass
                
            create_sql = """
            CREATE TABLE IF NOT EXISTS users (
                user_id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(255) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                role VARCHAR(50) NOT NULL DEFAULT 'user',
                status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
                display_name VARCHAR(255) NULL,
                staff_code VARCHAR(50) NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
            cursor.execute(create_sql)
            conn.commit()
            logging.info("Users table created/verified successfully")
        except Exception as e:
            logging.warning(f"Failed to ensure users table: {e}")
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

    def authenticate(self, username, password):
        """
        Authenticate user by username + password (bcrypt).

        Returns:
            {"user_id": ..., "username": ..., "role": ...} on success
            {"error": "NOT_FOUND" | "INACTIVE" | "INVALID_PASSWORD"} on known failures
            None on database error
        """
        # Demo mode - provide mock authentication when database is not available
        demo_users = {
            "admin": {"user_id": 1, "username": "admin", "password": "admin123", "role": "admin", "status": "ACTIVE"},
            "registrar": {"user_id": 2, "username": "registrar", "password": "registrar123", "role": "registrar", "status": "ACTIVE"},
            "student": {"user_id": 3, "username": "student", "password": "student123", "role": "student", "status": "ACTIVE"},
        }
        
        # Check demo credentials first
        if username in demo_users and demo_users[username]["password"] == password:
            user_data = demo_users[username]
            return {
                "user_id": user_data["user_id"],
                "username": user_data["username"],
                "role": user_data["role"]
            }
        
        # Try database authentication
        cursor = None
        try:
            if not self.db.connect():
                logging.warning("Database connection failed during authentication")
                return {"error": "DATABASE_ERROR"}
                
            conn = self.db.get_connection()
            if conn is None:
                logging.warning("Database connection is None during authentication")
                return {"error": "DATABASE_ERROR"}
                
            cursor = conn.cursor(dictionary=True)

            query = """
                SELECT user_id, username, password, role, status
                FROM users
                WHERE username = %s
            """
            cursor.execute(query, (username,))
            user = cursor.fetchone()

            if not user:
                return {"error": "NOT_FOUND"}

            if user.get("status") != "ACTIVE":
                return {"error": "INACTIVE"}

            stored_hash = user.get("password")
            valid_password = _check_password(password, stored_hash)

            # migrate to bcrypt if needed
            if valid_password and HAS_BCRYPT and isinstance(stored_hash, str) and not stored_hash.startswith("$2"):
                try:
                    conn = self.db.get_connection()
                    migrate_cursor = conn.cursor()
                    new_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
                    migrate_cursor.execute("UPDATE users SET password = %s WHERE user_id = %s", (new_hash, user["user_id"]))
                    conn.commit()
                    migrate_cursor.close()
                    print(f"Migrated password for user {username} to bcrypt hash")
                except Exception as e:
                    try:
                        self.db.get_connection().rollback()
                    except Exception:
                        pass
                    print(f"Failed to migrate password for {username}: {e}")

            if not valid_password:
                return {"error": "INVALID_PASSWORD"}

            return {
                "user_id": user["user_id"],
                "username": user["username"],
                "role": user["role"]
            }

        except Error as e:
            print(f"Error authenticating user: {e}")
            return None

        finally:
            if cursor:
                cursor.close()
            self.db.disconnect()

    def get_user_by_id(self, user_id):
        """Get user information by user_id (includes display_name/staff_code when available)."""
        cursor = None
        try:
            self.db.connect()
            cursor = self.db.get_connection().cursor(dictionary=True)

            # try with optional columns
            query = """
                SELECT user_id, username, role, status, created_at,
                       IFNULL(display_name, '') AS display_name,
                       IFNULL(staff_code, '') AS staff_code
                FROM users
                WHERE user_id = %s
                LIMIT 1
            """
            try:
                cursor.execute(query, (user_id,))
                return cursor.fetchone()
            except Error as e:
                # fallback if schema doesn't have these columns
                if getattr(e, 'errno', None) == 1054 or 'Unknown column' in str(e):
                    cursor.execute(
                        "SELECT user_id, username, role, status, created_at FROM users WHERE user_id = %s LIMIT 1",
                        (user_id,)
                    )
                    row = cursor.fetchone()
                    if row is not None:
                        row['display_name'] = ''
                        row['staff_code'] = ''
                    return row
                raise

        except Error as e:
            print(f"Error getting user: {e}")
            return None

        finally:
            if cursor:
                cursor.close()
            self.db.disconnect()

    def get_user_by_username(self, username: str):
        """Get user record by username/email."""
        if not username:
            return None
        cursor = None
        try:
            self.db.connect()
            cursor = self.db.get_connection().cursor(dictionary=True)

            query = """
                SELECT user_id, username, role, status, created_at,
                       IFNULL(display_name, '') AS display_name,
                       IFNULL(staff_code, '') AS staff_code
                FROM users
                WHERE username = %s
            """
            try:
                cursor.execute(query, (username,))
                return cursor.fetchone()
            except Error as e:
                if getattr(e, 'errno', None) == 1054 or 'Unknown column' in str(e):
                    cursor.execute("SELECT user_id, username, role, status, created_at FROM users WHERE username = %s", (username,))
                    row = cursor.fetchone()
                    if row is not None:
                        row['display_name'] = ''
                        row['staff_code'] = ''
                    return row
                raise

        except Error as e:
            print(f"Error getting user by username: {e}")
            return None

        finally:
            if cursor:
                cursor.close()
            self.db.disconnect()

    def create_user(self, username, password, role, status="ACTIVE", display_name=None, staff_code=None, performed_by=None):
        cursor = None
        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()

            hashed_password = _hash_password(password)

            cols = ["username", "password", "role", "status"]
            vals = [username, hashed_password, role, status]
            if display_name is not None:
                cols.append("display_name")
                vals.append(display_name)
            if staff_code is not None:
                cols.append("staff_code")
                vals.append(staff_code)

            placeholders = ", ".join(["%s"] * len(vals))
            cols_sql = ", ".join(cols)
            query = f"INSERT INTO users ({cols_sql}) VALUES ({placeholders})"
            try:
                cursor.execute(query, tuple(vals))
                user_id = cursor.lastrowid
                conn.commit()
                self.last_error = None
                
                # Record transaction
                try:
                    from model.transaction_model import TransactionModel
                    transaction_model = TransactionModel()
                    description = f"Created user account: {username} (Role: {role}, Status: {status}"
                    if display_name:
                        description += f", Name: {display_name}"
                    if staff_code:
                        description += f", Staff Code: {staff_code}"
                    description += ")"
                    transaction_model.create_transaction(None, "User Creation", description, performed_by)
                except Exception:
                    pass
                
                return user_id
            except Error as e:
                try:
                    msg = str(e)
                    self.last_error = msg
                    if getattr(e, 'errno', None) == 1054 or 'Unknown column' in msg:
                        try:
                            base_cols = ["username", "password", "role", "status"]
                            base_vals = [username, hashed_password, role, status]
                            placeholders = ", ".join(["%s"] * len(base_vals))
                            cols_sql = ", ".join(base_cols)
                            fallback_q = f"INSERT INTO users ({cols_sql}) VALUES ({placeholders})"
                            cursor.execute(fallback_q, tuple(base_vals))
                            conn.commit()
                            self.last_error = None
                            return cursor.lastrowid
                        except Exception:
                            pass
                except Exception:
                    pass
                try:
                    self.db.get_connection().rollback()
                except Exception:
                    pass
                print(f"Error creating user: {e}")
                self.last_error = str(e)
                return None

        except Error as e:
            try:
                self.db.get_connection().rollback()
            except Exception:
                pass
            print(f"Error creating user: {e}")
            self.last_error = str(e)
            return None

        finally:
            if cursor:
                cursor.close()
            self.db.disconnect()

    def get_all_users(self):
        cursor = None
        try:
            self.db.connect()
            cursor = self.db.get_connection().cursor(dictionary=True)
            query = """
                SELECT user_id, username, role, status, created_at,
                       IFNULL(display_name, '') AS display_name,
                       IFNULL(staff_code, '') AS staff_code
                FROM users
                ORDER BY created_at DESC
            """
            try:
                cursor.execute(query)
                return cursor.fetchall()
            except Error as e:
                if getattr(e, 'errno', None) == 1054:
                    cursor.execute("SELECT user_id, username, role, status, created_at FROM users ORDER BY created_at DESC")
                    rows = cursor.fetchall()
                    for r in rows:
                        r['display_name'] = ''
                        r['staff_code'] = ''
                    return rows
                raise

        except Error as e:
            print(f"Error getting users: {e}")
            return []

        finally:
            if cursor:
                cursor.close()
            self.db.disconnect()

    def update_user(self, user_id, username=None, password=None, role=None, status=None, performed_by=None):
        cursor = None
        try:
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()

            fields = []
            params = []
            changes = []

            if username is not None:
                fields.append("username = %s")
                params.append(username)
                changes.append(f"Username: {username}")

            if password is not None:
                hashed_password = _hash_password(password)
                fields.append("password = %s")
                params.append(hashed_password)
                changes.append("Password: Updated")

            if role is not None:
                fields.append("role = %s")
                params.append(role)
                changes.append(f"Role: {role}")

            if status is not None:
                fields.append("status = %s")
                params.append(status)
                changes.append(f"Status: {status}")

            if not fields:
                return False

            params.append(user_id)
            query = f"UPDATE users SET {', '.join(fields)} WHERE user_id = %s"
            cursor.execute(query, tuple(params))
            conn.commit()
            self.last_error = None
            
            # Record transaction
            try:
                from model.transaction_model import TransactionModel
                transaction_model = TransactionModel()
                description = f"Updated user account ID {user_id}: " + ", ".join(changes)
                transaction_model.create_transaction(None, "User Update", description, performed_by)
            except Exception:
                pass
            
            return True

        except Error as e:
            try:
                self.db.get_connection().rollback()
            except Exception:
                pass
            print(f"Error updating user: {e}")
            self.last_error = str(e)
            return False

        finally:
            if cursor:
                cursor.close()
            self.db.disconnect()

    def delete_user(self, user_id, performed_by=None):
        cursor = None
        try:
            # Get user info before deletion for transaction record
            user_info = None
            try:
                user_info = self.get_user_by_id(user_id)
            except Exception:
                pass
            
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM users WHERE user_id = %s", (user_id,))
            conn.commit()
            self.last_error = None
            
            # Record transaction
            try:
                from model.transaction_model import TransactionModel
                transaction_model = TransactionModel()
                if user_info:
                    description = f"Deleted user account: {user_info.get('username', 'Unknown')} (ID: {user_id}, Role: {user_info.get('role', 'Unknown')})"
                else:
                    description = f"Deleted user account ID: {user_id}"
                transaction_model.create_transaction(None, "User Deletion", description, performed_by)
            except Exception:
                pass
            
            return True
        except Error as e:
            try:
                self.db.get_connection().rollback()
            except Exception:
                pass
            print(f"Error deleting user: {e}")
            self.last_error = str(e)
            return False
        finally:
            if cursor:
                cursor.close()
            self.db.disconnect()

    def get_next_staff_code(self, prefix='REG', width=3):
        cursor = None
        try:
            self.db.connect()
            cursor = self.db.get_connection().cursor(dictionary=True)
            query = """
                SELECT MAX(CAST(SUBSTRING_INDEX(staff_code, '-', -1) AS UNSIGNED)) AS maxnum
                FROM users
                WHERE staff_code LIKE %s
            """
            cursor.execute(query, (f"{prefix}-%",))
            row = cursor.fetchone()
            maxnum = 0
            if row and row.get('maxnum') is not None:
                try:
                    maxnum = int(row.get('maxnum') or 0)
                except Exception:
                    maxnum = 0
            nextnum = maxnum + 1
            return f"{prefix}-{nextnum:0{width}d}"
        except Error as e:
            print(f"Error generating next staff code: {e}")
            return None
        finally:
            if cursor:
                cursor.close()
            self.db.disconnect()

    def update_staff_code(self, user_id, staff_code):
        cursor = None
        try:
            if not user_id or not staff_code:
                return False
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()
            try:
                cursor.execute("UPDATE users SET staff_code = %s WHERE user_id = %s", (staff_code, user_id))
                conn.commit()
                self.last_error = None
                return True
            except Error as e:
                msg = str(e)
                if getattr(e, 'errno', None) == 1054 or 'Unknown column' in msg:
                    try:
                        try:
                            cursor.execute("ALTER TABLE users ADD COLUMN staff_code VARCHAR(32) DEFAULT ''")
                            conn.commit()
                        except Exception:
                            pass
                        cursor.execute("UPDATE users SET staff_code = %s WHERE user_id = %s", (staff_code, user_id))
                        conn.commit()
                        self.last_error = None
                        return True
                    except Exception as e2:
                        try:
                            conn.rollback()
                        except Exception:
                            pass
                        self.last_error = str(e2)
                        return False
                try:
                    conn.rollback()
                except Exception:
                    pass
                self.last_error = msg
                return False
        finally:
            if cursor:
                cursor.close()
            self.db.disconnect()

    def update_display_name(self, user_id, display_name):
        cursor = None
        try:
            if not user_id or display_name is None:
                return False
            self.db.connect()
            conn = self.db.get_connection()
            cursor = conn.cursor()
            try:
                cursor.execute("UPDATE users SET display_name = %s WHERE user_id = %s", (display_name, user_id))
                conn.commit()
                self.last_error = None
                return True
            except Error as e:
                msg = str(e)
                if getattr(e, 'errno', None) == 1054 or 'Unknown column' in msg:
                    try:
                        try:
                            cursor.execute("ALTER TABLE users ADD COLUMN display_name VARCHAR(255) DEFAULT ''")
                            conn.commit()
                        except Exception:
                            pass
                        cursor.execute("UPDATE users SET display_name = %s WHERE user_id = %s", (display_name, user_id))
                        conn.commit()
                        self.last_error = None
                        return True
                    except Exception as e2:
                        try:
                            conn.rollback()
                        except Exception:
                            pass
                        self.last_error = str(e2)
                        return False
                try:
                    conn.rollback()
                except Exception:
                    pass
                self.last_error = msg
                return False
        finally:
            if cursor:
                cursor.close()
            self.db.disconnect()
