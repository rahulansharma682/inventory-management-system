"""
Database Connection Module
---------------------------
Handles MySQL database connections and query execution with error handling.
"""

import mysql.connector
from mysql.connector import Error, errorcode
from contextlib import contextmanager
from typing import Optional, List, Tuple, Any
import config


def get_connection():
    """
    Create and return a MySQL database connection.

    Returns:
        mysql.connector.connection.MySQLConnection: Database connection object

    Raises:
        Error: If connection fails
    """
    try:
        connection = mysql.connector.connect(**config.DB_CONFIG)
        if connection.is_connected():
            return connection
    except Error as e:
        if e.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            raise Exception("Database access denied. Check username and password in config.py")
        elif e.errno == errorcode.ER_BAD_DB_ERROR:
            raise Exception("Database does not exist. Please run schema.sql first")
        else:
            raise Exception(f"Database connection error: {e}")


@contextmanager
def get_cursor(dictionary=True):
    """
    Context manager for database operations.
    Automatically handles connection and cursor cleanup.

    Args:
        dictionary: If True, returns results as dictionaries. Default is True.

    Yields:
        tuple: (connection, cursor) objects

    Example:
        with get_cursor() as (conn, cursor):
            cursor.execute("SELECT * FROM products")
            results = cursor.fetchall()
    """
    connection = None
    cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=dictionary)
        yield connection, cursor
        connection.commit()
    except Error as e:
        if connection:
            connection.rollback()
        raise Exception(f"Database operation failed: {e}")
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


def execute_query(query: str, params: Optional[Tuple] = None, fetch: bool = False) -> Optional[List[Any]]:
    """
    Execute a SQL query with error handling.

    Args:
        query: SQL query string
        params: Query parameters (optional)
        fetch: If True, returns query results. Default is False.

    Returns:
        List of results if fetch=True, otherwise None

    Raises:
        Exception: If query execution fails
    """
    with get_cursor() as (conn, cursor):
        cursor.execute(query, params or ())
        if fetch:
            return cursor.fetchall()
        return None


def execute_many(query: str, data: List[Tuple]) -> int:
    """
    Execute a SQL query with multiple parameter sets (bulk insert/update).

    Args:
        query: SQL query string
        data: List of parameter tuples

    Returns:
        Number of affected rows

    Raises:
        Exception: If query execution fails
    """
    with get_cursor() as (conn, cursor):
        cursor.executemany(query, data)
        return cursor.rowcount


def test_connection() -> bool:
    """
    Test the database connection.

    Returns:
        bool: True if connection successful, False otherwise
    """
    try:
        with get_cursor() as (conn, cursor):
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            return result is not None
    except Exception as e:
        print(f"Connection test failed: {e}")
        return False


if __name__ == "__main__":
    # Test the database connection
    print("Testing database connection...")
    if test_connection():
        print("[OK] Database connection successful!")
    else:
        print("[ERROR] Database connection failed. Please check config.py settings.")
