"""
MyDailyCoach - Users Management Module

This module contains all functions for managing users in the system.
Includes CRUD operations and additional utility functions.
"""

import psycopg2
from psycopg2 import sql
from datetime import datetime
from typing import Optional, List, Dict, Any
from .database import get_db_cursor

# ============================================================================
# CRUD OPERATIONS - BASIC FUNCTIONS
# ============================================================================

def add_user(full_name: str, email: str, password_hash: str, account_status: str = "active") -> int:
    """
    Create a new user in the system
    
    Args:
        full_name: User's full name
        email: User's email address (must be unique)
        password_hash: Hashed password string
        account_status: Account status (default: "active")
    
    Returns:
        The ID of the newly created user
        
    Raises:
        Exception: If user creation fails or email already exists
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("""
                INSERT INTO users (full_name, email, password_hash, account_status)
                VALUES (%s, %s, %s, %s)
                RETURNING user_id
            """, (full_name, email, password_hash, account_status))
            
            user_id = cursor.fetchone()['user_id']
            print(f"User '{full_name}' added successfully with ID: {user_id}")
            return user_id
            
    except psycopg2.IntegrityError as e:
        if "users_email_key" in str(e):
            raise Exception(f"Email '{email}' already exists")
        else:
            raise Exception(f"User creation failed: {e}")
    except Exception as e:
        raise Exception(f"Error creating user: {e}")

def get_user(user_id: int) -> Optional[Dict[str, Any]]:
    """
    Retrieve a user by their ID
    
    Args:
        user_id: The ID of the user to retrieve
    
    Returns:
        Dictionary containing user information or None if not found
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT user_id, full_name, email, account_status, created_at, updated_at
                FROM users 
                WHERE user_id = %s
            """, (user_id,))
            
            user = cursor.fetchone()
            return dict(user) if user else None
            
    except Exception as e:
        print(f"Error retrieving user {user_id}: {e}")
        return None

def update_user(user_id: int, full_name: Optional[str] = None, 
                email: Optional[str] = None, account_status: Optional[str] = None) -> bool:
    """
    Update user information
    
    Args:
        user_id: The ID of the user to update
        full_name: New full name (optional)
        email: New email address (optional)
        account_status: New account status (optional)
    
    Returns:
        True if update successful, False otherwise
    """
    try:
        with get_db_cursor() as cursor:
            # Build dynamic update query
            update_fields = []
            values = []
            
            if full_name is not None:
                update_fields.append("full_name = %s")
                values.append(full_name)
            
            if email is not None:
                update_fields.append("email = %s")
                values.append(email)
            
            if account_status is not None:
                update_fields.append("account_status = %s")
                values.append(account_status)
            
            if not update_fields:
                print("No fields specified for update")
                return False
            
            # Add user_id to values
            values.append(user_id)
            
            query = f"""
                UPDATE users 
                SET {', '.join(update_fields)}, updated_at = NOW()
                WHERE user_id = %s
            """
            
            cursor.execute(query, values)
            
            if cursor.rowcount == 0:
                print(f"User with ID {user_id} not found")
                return False
            
            print(f"User {user_id} updated successfully")
            return True
            
    except psycopg2.IntegrityError as e:
        if "users_email_key" in str(e):
            print(f"Email already exists")
        else:
            print(f"Update failed due to constraint violation: {e}")
        return False
    except Exception as e:
        print(f"Error updating user {user_id}: {e}")
        return False

def delete_user(user_id: int) -> bool:
    """
    Delete a user from the system
    
    Args:
        user_id: The ID of the user to delete
    
    Returns:
        True if deletion successful, False otherwise
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("DELETE FROM users WHERE user_id = %s", (user_id,))
            
            if cursor.rowcount == 0:
                print(f"User with ID {user_id} not found")
                return False
            
            print(f"User {user_id} deleted successfully")
            return True
            
    except Exception as e:
        print(f"Error deleting user {user_id}: {e}")
        return False

# ============================================================================
# ADDITIONAL UTILITY FUNCTIONS
# ============================================================================

def get_all_users(active_only: bool = True) -> List[Dict[str, Any]]:
    """
    Retrieve all users from the system
    
    Args:
        active_only: If True, return only active users
    
    Returns:
        List of dictionaries containing user information
    """
    try:
        with get_db_cursor() as cursor:
            if active_only:
                cursor.execute("""
                    SELECT user_id, full_name, email, account_status, created_at, updated_at
                    FROM users 
                    WHERE account_status = 'active'
                    ORDER BY created_at DESC
                """)
            else:
                cursor.execute("""
                    SELECT user_id, full_name, email, account_status, created_at, updated_at
                    FROM users 
                    ORDER BY created_at DESC
                """)
            
            users = [dict(row) for row in cursor.fetchall()]
            return users
            
    except Exception as e:
        print(f"Error retrieving users: {e}")
        return []

def search_users(search_term: str) -> List[Dict[str, Any]]:
    """
    Search users by name or email
    
    Args:
        search_term: Search term to look for in names or emails
    
    Returns:
        List of dictionaries containing matching users
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT user_id, full_name, email, account_status, created_at, updated_at
                FROM users 
                WHERE full_name ILIKE %s OR email ILIKE %s
                ORDER BY full_name
            """, (f"%{search_term}%", f"%{search_term}%"))
            
            users = [dict(row) for row in cursor.fetchall()]
            return users
            
    except Exception as e:
        print(f"Error searching users: {e}")
        return []

def update_user_status(user_id: int, new_status: str) -> bool:
    """
    Update user account status
    
    Args:
        user_id: The ID of the user
        new_status: New status ('active', 'suspended', 'inactive')
    
    Returns:
        True if update successful, False otherwise
    """
    return update_user(user_id, account_status=new_status)

def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    """
    Retrieve a user by their email address
    
    Args:
        email: The email address to search for
    
    Returns:
        Dictionary containing user information or None if not found
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT user_id, full_name, email, account_status, created_at, updated_at
                FROM users 
                WHERE email = %s
            """, (email,))
            
            user = cursor.fetchone()
            return dict(user) if user else None
            
    except Exception as e:
        print(f"Error retrieving user by email {email}: {e}")
        return None

def get_users_count(account_status: Optional[str] = None) -> int:
    """
    Get the total count of users
    
    Args:
        account_status: Filter by account status (optional)
    
    Returns:
        Total number of users
    """
    try:
        with get_db_cursor() as cursor:
            if account_status:
                cursor.execute("SELECT COUNT(*) FROM users WHERE account_status = %s", (account_status,))
            else:
                cursor.execute("SELECT COUNT(*) FROM users")
            
            count = cursor.fetchone()['count']
            return count
            
    except Exception as e:
        print(f"Error counting users: {e}")
        return 0

def get_users_stats() -> Dict[str, Any]:
    """
    Get statistics about users in the system
    
    Returns:
        Dictionary containing user statistics
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_users,
                    COUNT(CASE WHEN account_status = 'active' THEN 1 END) as active_users,
                    COUNT(CASE WHEN account_status = 'suspended' THEN 1 END) as suspended_users,
                    COUNT(CASE WHEN account_status = 'inactive' THEN 1 END) as inactive_users,
                    MIN(created_at) as first_user_date,
                    MAX(created_at) as last_user_date
                FROM users
            """)
            
            stats = cursor.fetchone()
            return dict(stats) if stats else {}
            
    except Exception as e:
        print(f"Error getting user statistics: {e}")
        return {}

# ============================================================================
# LEGACY FUNCTIONS (for backward compatibility)
# ============================================================================

def add_column_to_users(column_name: str, column_type: str) -> bool:
    """
    Add a new column to the users table (legacy function)
    
    Args:
        column_name: Name of the new column
        column_type: SQL data type of the new column
    
    Returns:
        True if column added successfully, False otherwise
    """
    try:
        with get_db_cursor() as cursor:
            query = sql.SQL("ALTER TABLE users ADD COLUMN IF NOT EXISTS {} {};").format(
                sql.Identifier(column_name),
                sql.SQL(column_type)
            )
            cursor.execute(query)
            print(f"Column '{column_name}' added successfully")
            return True
            
    except Exception as e:
        print(f"Error adding column '{column_name}': {e}")
        return False

def drop_column_from_users(column_name: str) -> bool:
    """
    Drop a column from the users table (legacy function)
    
    Args:
        column_name: Name of the column to drop
    
    Returns:
        True if column dropped successfully, False otherwise
    """
    try:
        with get_db_cursor() as cursor:
            query = sql.SQL("ALTER TABLE users DROP COLUMN IF EXISTS {};").format(
                sql.Identifier(column_name)
            )
            cursor.execute(query)
            print(f"Column '{column_name}' dropped successfully")
            return True
            
    except Exception as e:
        print(f"Error dropping column '{column_name}': {e}")
        return False

if __name__ == "__main__":
    # Test the module when run directly
    print("=== Testing Users Module ===")
    
    # Test user creation
    try:
        user_id = add_user("Test User", "test@example.com", "hashed_password")
        print(f"✅ User created with ID: {user_id}")
        
        # Test user retrieval
        user = get_user(user_id)
        if user:
            print(f"✅ User retrieved: {user['full_name']}")
        
        # Test user update
        if update_user(user_id, full_name="Updated Test User"):
            print("✅ User updated successfully")
        
        # Test user deletion
        if delete_user(user_id):
            print("✅ User deleted successfully")
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
    
    # Test statistics
    stats = get_users_stats()
    print(f"📊 User statistics: {stats}")
