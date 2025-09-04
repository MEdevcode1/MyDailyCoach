"""
MyDailyCoach - Database Connection Manager

This module manages database connections including connection pooling and error handling.
"""

import psycopg2
from psycopg2 import pool
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
from typing import Optional, Generator, Any
import logging

# Configure logger
logger = logging.getLogger(__name__)

class DatabaseManager:
    """Manages database connections with connection pooling"""
    
    def __init__(self):
        """Initialize the database manager with connection pool"""
        self._connection_pool = None
        self._initialize_pool()
    
    def _initialize_pool(self):
        """Initialize the connection pool"""
        try:
            self._connection_pool = pool.SimpleConnectionPool(
                minconn=1,
                maxconn=20,
                host="localhost",
                port=5432,
                dbname="MyDailyCoach",
                user="postgres",
                password="123123"
            )
            logger.info("Connection pool created successfully")
        except Exception as e:
            logger.error(f"Error creating connection pool: {e}")
            self._connection_pool = None
    
    def get_connection(self) -> Optional[psycopg2.extensions.connection]:
        """
        Get a database connection from the pool
        
        Returns:
            Database connection object or None if failed
        """
        if self._connection_pool:
            try:
                return self._connection_pool.getconn()
            except Exception as e:
                logger.error(f"Error getting connection: {e}")
                return None
        return None
    
    def return_connection(self, conn: psycopg2.extensions.connection):
        """
        Return a connection back to the pool
        
        Args:
            conn: Database connection to return
        """
        if self._connection_pool and conn:
            try:
                self._connection_pool.putconn(conn)
            except Exception as e:
                logger.error(f"Error returning connection: {e}")
    
    @contextmanager
    def get_cursor(self, cursor_factory=None) -> Generator[psycopg2.extensions.cursor, None, None]:
        """
        Context manager for getting database cursor
        
        Args:
            cursor_factory: Type of cursor (default: RealDictCursor)
        
        Yields:
            Database cursor
            
        Example:
            with db_manager.get_cursor() as cursor:
                cursor.execute("SELECT * FROM users")
                result = cursor.fetchall()
        """
        conn = None
        cursor = None
        
        try:
            conn = self.get_connection()
            if not conn:
                raise Exception("Could not get database connection")
            
            if cursor_factory:
                cursor = conn.cursor(cursor_factory=cursor_factory)
            else:
                cursor = conn.cursor(cursor_factory=RealDictCursor)
            
            yield cursor
            
            # Commit if not in auto-commit mode
            if not conn.autocommit:
                conn.commit()
                
        except Exception as e:
            if conn and not conn.autocommit:
                conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            if cursor:
                cursor.close()
            if conn:
                self.return_connection(conn)
    
    def test_connection(self) -> bool:
        """
        Test if database connection is working
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            with self.get_cursor() as cursor:
                cursor.execute("SELECT 1")
                result = cursor.fetchone()
                return result is not None
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
    
    def get_database_info(self) -> dict:
        """
        Get information about the database
        
        Returns:
            Dictionary with database information
        """
        try:
            with self.get_cursor() as cursor:
                cursor.execute("""
                    SELECT 
                        current_database() as database_name,
                        current_user as current_user,
                        version() as postgres_version,
                        current_timestamp as current_time
                """)
                return dict(cursor.fetchone())
        except Exception as e:
            logger.error(f"Error getting database info: {e}")
            return {}
    
    def close_pool(self):
        """Close the connection pool"""
        if self._connection_pool:
            self._connection_pool.closeall()
            logger.info("Connection pool closed")

# Create global instance
db_manager = DatabaseManager()

# Helper functions for use in other files
def get_db_cursor(cursor_factory=None):
    """
    Helper function to get database cursor
    
    Args:
        cursor_factory: Type of cursor
        
    Returns:
        Database cursor context manager
    """
    return db_manager.get_cursor(cursor_factory)

def test_db_connection():
    """
    Helper function to test database connection
    
    Returns:
        True if connection successful, False otherwise
    """
    return db_manager.test_connection()

def get_db_info():
    """
    Helper function to get database information
    
    Returns:
        Dictionary with database information
    """
    return db_manager.get_database_info()

# Legacy function for backward compatibility
def connect_db():
    """
    Legacy function for database connection
    Maintains compatibility with existing code
    
    Returns:
        Database connection object
    """
    return db_manager.get_connection()

if __name__ == "__main__":
    # Test connection when run directly
    print("=== Testing Database Connection ===")
    
    if test_db_connection():
        print("✅ Database connection successful")
        
        info = get_db_info()
        print(f"📊 Database: {info.get('database_name', 'N/A')}")
        print(f"👤 User: {info.get('current_user', 'N/A')}")
        print(f"🕒 Time: {info.get('current_time', 'N/A')}")
    else:
        print("❌ Database connection failed")
    
    # Close the pool
    db_manager.close_pool()
