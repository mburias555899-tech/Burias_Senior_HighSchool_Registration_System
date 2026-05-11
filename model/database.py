"""
Database Connection Module
Model Layer - Handles database connection only
"""

import mysql.connector
from mysql.connector import Error
import logging


class DatabaseConnection:
    """Handles database connection and disconnection"""

    def __init__(self):
        self.connection = None
        self.config = {
            'host': 'localhost',
            'database': 'shs_registration_system',
            'user': 'root',
            'password': '',
            'port': 3306
        }

    def connect(self):
        """Establish database connection"""
        try:
            # Force pure Python implementation to avoid crashing C extension on some platforms
            # (some mysql-connector builds include a native C extension that can cause
            # access violations in certain environments). Using `use_pure=True` ensures
            # the pure-Python implementation is used.
            self.connection = mysql.connector.connect(use_pure=True, **self.config)
            if self.connection.is_connected():
                return True
        except Error as e:
            logging.exception(f"Error connecting to MySQL: {e}")
            return False

    def disconnect(self):
        """Close database connection"""
        if self.connection and self.connection.is_connected():
            self.connection.close()

    def get_connection(self):
        """Get the database connection object"""
        return self.connection