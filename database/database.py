"""
Database Connection Module
Dedicated database package location.
"""

import logging

import mysql.connector
from mysql.connector import Error


class DatabaseConnection:
    """Handles database connection and disconnection"""

    def __init__(self):
        self.connection = None
        self.config = {
            'host': 'localhost',
            'database': 'shs_registration_system',
            'user': 'root',
            'password': '',
            'port': 3306,
        }

    def connect(self):
        """Establish database connection"""
        try:
            self.connection = mysql.connector.connect(use_pure=True, **self.config)
            if self.connection.is_connected():
                logging.info("Successfully connected to MySQL database")
                return True
        except Error as e:
            logging.warning(f"Warning: Could not connect to MySQL database: {e}")
            logging.warning("Application will continue without database functionality")
            # Don't return False immediately - allow app to continue
            return False

    def disconnect(self):
        """Close database connection"""
        if self.connection and self.connection.is_connected():
            self.connection.close()

    def get_connection(self):
        """Get the database connection object"""
        return self.connection
