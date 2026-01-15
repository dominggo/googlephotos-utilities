"""
Database Activity Tracker Module
Tracks all Google Photos utility activities in MySQL database
"""

import socket
from datetime import datetime
from typing import Optional
import mysql.connector
from mysql.connector import Error


class ActivityTracker:
    def __init__(self, host: str, database: str, user: str, password: str, port: int = 3306):
        """
        Initialize Activity Tracker with MySQL connection

        Args:
            host: MySQL host address
            database: Database name
            user: Database user
            password: Database password
            port: Database port (default: 3306)
        """
        self.host = host
        self.database = database
        self.user = user
        self.password = password
        self.port = port
        self.connection = None
        self.hostname = socket.gethostname()

    def connect(self):
        """Establish connection to MySQL database"""
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                database=self.database,
                user=self.user,
                password=self.password,
                port=self.port
            )
            if self.connection.is_connected():
                print(f"Successfully connected to MySQL database: {self.database}")
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            raise

    def disconnect(self):
        """Close database connection"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("MySQL connection closed")

    def log_activity(self, action: str, details: Optional[str] = None):
        """
        Log an activity to the database

        Args:
            action: Type of action performed
            details: Additional details about the action
        """
        if not self.connection or not self.connection.is_connected():
            self.connect()

        try:
            cursor = self.connection.cursor()
            query = """
                INSERT INTO activity_log (hostname, action, details, action_datetime)
                VALUES (%s, %s, %s, %s)
            """
            values = (self.hostname, action, details, datetime.now())
            cursor.execute(query, values)
            self.connection.commit()
            cursor.close()

        except Error as e:
            print(f"Error logging activity: {e}")
            raise

    def get_recent_activities(self, limit: int = 100) -> list:
        """
        Retrieve recent activities from the database

        Args:
            limit: Maximum number of records to retrieve

        Returns:
            List of activity records
        """
        if not self.connection or not self.connection.is_connected():
            self.connect()

        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT id, hostname, action, details, action_datetime
                FROM activity_log
                ORDER BY action_datetime DESC
                LIMIT %s
            """
            cursor.execute(query, (limit,))
            activities = cursor.fetchall()
            cursor.close()
            return activities

        except Error as e:
            print(f"Error retrieving activities: {e}")
            raise

    def get_activities_by_hostname(self, hostname: str, limit: int = 100) -> list:
        """
        Retrieve activities for a specific hostname

        Args:
            hostname: Machine hostname to filter by
            limit: Maximum number of records to retrieve

        Returns:
            List of activity records
        """
        if not self.connection or not self.connection.is_connected():
            self.connect()

        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT id, hostname, action, details, action_datetime
                FROM activity_log
                WHERE hostname = %s
                ORDER BY action_datetime DESC
                LIMIT %s
            """
            cursor.execute(query, (hostname, limit))
            activities = cursor.fetchall()
            cursor.close()
            return activities

        except Error as e:
            print(f"Error retrieving activities: {e}")
            raise

    def get_activities_by_action(self, action: str, limit: int = 100) -> list:
        """
        Retrieve activities for a specific action type

        Args:
            action: Action type to filter by
            limit: Maximum number of records to retrieve

        Returns:
            List of activity records
        """
        if not self.connection or not self.connection.is_connected():
            self.connect()

        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT id, hostname, action, details, action_datetime
                FROM activity_log
                WHERE action = %s
                ORDER BY action_datetime DESC
                LIMIT %s
            """
            cursor.execute(query, (action, limit))
            activities = cursor.fetchall()
            cursor.close()
            return activities

        except Error as e:
            print(f"Error retrieving activities: {e}")
            raise

    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()
