"""
MyDailyCoach - Habits Management Module

This module contains all functions for managing habits in the system.
Includes CRUD operations and additional utility functions.
"""

import psycopg2
from psycopg2 import sql
from datetime import datetime, date
from typing import Optional, List, Dict, Any
from .database import get_db_cursor

# ============================================================================
# CRUD OPERATIONS - BASIC FUNCTIONS
# ============================================================================

def add_habit(user_id: int, habit_name: str, target_value: float, unit: str, 
              start_date: Optional[date] = None, note: Optional[str] = None) -> int:
    """
    Create a new habit for a user
    
    Args:
        user_id: ID of the user who owns the habit
        habit_name: Name of the habit
        target_value: Target value to achieve
        unit: Unit of measurement (times, km, minutes, hours, pages, calories)
        start_date: Start date for the habit (default: today)
        note: Additional notes about the habit
    
    Returns:
        The ID of the newly created habit
        
    Raises:
        Exception: If habit creation fails
    """
    try:
        if start_date is None:
            start_date = date.today()
        
        with get_db_cursor() as cursor:
            cursor.execute("""
                INSERT INTO habits (user_id, habit_name, target_value, unit, start_date, note)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING habit_id
            """, (user_id, habit_name, target_value, unit, start_date, note))
            
            habit_id = cursor.fetchone()['habit_id']
            print(f"Habit '{habit_name}' added successfully with ID: {habit_id}")
            return habit_id
            
    except Exception as e:
        raise Exception(f"Error creating habit: {e}")

def get_habit(habit_id: int) -> Optional[Dict[str, Any]]:
    """
    Retrieve a habit by its ID
    
    Args:
        habit_id: The ID of the habit to retrieve
    
    Returns:
        Dictionary containing habit information or None if not found
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT habit_id, user_id, habit_name, target_value, unit, start_date, 
                       note, is_active, created_at, updated_at
                FROM habits 
                WHERE habit_id = %s
            """, (habit_id,))
            
            habit = cursor.fetchone()
            return dict(habit) if habit else None
            
    except Exception as e:
        print(f"Error retrieving habit {habit_id}: {e}")
        return None

def update_habit(habit_id: int, habit_name: Optional[str] = None, 
                target_value: Optional[float] = None, unit: Optional[str] = None,
                start_date: Optional[date] = None, note: Optional[str] = None,
                is_active: Optional[bool] = None) -> bool:
    """
    Update habit information
    
    Args:
        habit_id: The ID of the habit to update
        habit_name: New habit name (optional)
        target_value: New target value (optional)
        unit: New unit of measurement (optional)
        start_date: New start date (optional)
        note: New note (optional)
        is_active: New active status (optional)
    
    Returns:
        True if update successful, False otherwise
    """
    try:
        with get_db_cursor() as cursor:
            # Build dynamic update query
            update_fields = []
            values = []
            
            if habit_name is not None:
                update_fields.append("habit_name = %s")
                values.append(habit_name)
            
            if target_value is not None:
                update_fields.append("target_value = %s")
                values.append(target_value)
            
            if unit is not None:
                update_fields.append("unit = %s")
                values.append(unit)
            
            if start_date is not None:
                update_fields.append("start_date = %s")
                values.append(start_date)
            
            if note is not None:
                update_fields.append("note = %s")
                values.append(note)
            
            if is_active is not None:
                update_fields.append("is_active = %s")
                values.append(is_active)
            
            if not update_fields:
                print("No fields specified for update")
                return False
            
            # Add habit_id to values
            values.append(habit_id)
            
            query = f"""
                UPDATE habits 
                SET {', '.join(update_fields)}
                WHERE habit_id = %s
            """
            
            cursor.execute(query, values)
            
            if cursor.rowcount == 0:
                print(f"Habit with ID {habit_id} not found")
                return False
            
            print(f"Habit {habit_id} updated successfully")
            return True
            
    except Exception as e:
        print(f"Error updating habit {habit_id}: {e}")
        return False

def delete_habit(habit_id: int) -> bool:
    """
    Delete a habit from the system
    
    Args:
        habit_id: The ID of the habit to delete
    
    Returns:
        True if deletion successful, False otherwise
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("DELETE FROM habits WHERE habit_id = %s", (habit_id,))
            
            if cursor.rowcount == 0:
                print(f"Habit with ID {habit_id} not found")
                return False
            
            print(f"Habit {habit_id} deleted successfully")
            return True
            
    except Exception as e:
        print(f"Error deleting habit {habit_id}: {e}")
        return False

# ============================================================================
# ADDITIONAL UTILITY FUNCTIONS
# ============================================================================

def get_user_habits(user_id: int, active_only: bool = True) -> List[Dict[str, Any]]:
    """
    Retrieve all habits for a specific user
    
    Args:
        user_id: ID of the user
        active_only: If True, return only active habits
    
    Returns:
        List of dictionaries containing habit information
    """
    try:
        with get_db_cursor() as cursor:
            if active_only:
                cursor.execute("""
                    SELECT habit_id, habit_name, target_value, unit, start_date, note, 
                           is_active, created_at, updated_at
                    FROM habits 
                    WHERE user_id = %s AND is_active = TRUE
                    ORDER BY created_at DESC
                """, (user_id,))
            else:
                cursor.execute("""
                    SELECT habit_id, habit_name, target_value, unit, start_date, note, 
                           is_active, created_at, updated_at
                    FROM habits 
                    WHERE user_id = %s
                    ORDER BY created_at DESC
                """, (user_id,))
            
            habits = [dict(row) for row in cursor.fetchall()]
            return habits
            
    except Exception as e:
        print(f"Error retrieving habits for user {user_id}: {e}")
        return []

def toggle_habit_status(habit_id: int) -> bool:
    """
    Toggle the active status of a habit
    
    Args:
        habit_id: The ID of the habit
    
    Returns:
        True if status changed successfully, False otherwise
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("""
                UPDATE habits 
                SET is_active = NOT is_active
                WHERE habit_id = %s
                RETURNING is_active
            """, (habit_id,))
            
            result = cursor.fetchone()
            if result is None:
                print(f"Habit with ID {habit_id} not found")
                return False
            
            new_status = result['is_active']
            status_text = "active" if new_status else "inactive"
            print(f"Habit {habit_id} status changed to: {status_text}")
            return True
            
    except Exception as e:
        print(f"Error toggling habit status {habit_id}: {e}")
        return False

def search_habits_by_name(user_id: int, search_term: str) -> List[Dict[str, Any]]:
    """
    Search habits by name for a specific user
    
    Args:
        user_id: ID of the user
        search_term: Search term to look for in habit names
    
    Returns:
        List of dictionaries containing matching habits
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT habit_id, habit_name, target_value, unit, start_date, note, 
                       is_active, created_at, updated_at
                FROM habits 
                WHERE user_id = %s AND habit_name ILIKE %s
                ORDER BY habit_name
            """, (user_id, f"%{search_term}%"))
            
            habits = [dict(row) for row in cursor.fetchall()]
            return habits
            
    except Exception as e:
        print(f"Error searching habits for user {user_id}: {e}")
        return []

def get_habits_by_unit(user_id: int, unit: str) -> List[Dict[str, Any]]:
    """
    Get habits by unit of measurement for a specific user
    
    Args:
        user_id: ID of the user
        unit: Unit of measurement to filter by
    
    Returns:
        List of dictionaries containing habits with the specified unit
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT habit_id, habit_name, target_value, unit, start_date, note, 
                       is_active, created_at, updated_at
                FROM habits 
                WHERE user_id = %s AND unit = %s
                ORDER BY habit_name
            """, (user_id, unit))
            
            habits = [dict(row) for row in cursor.fetchall()]
            return habits
            
    except Exception as e:
        print(f"Error retrieving habits by unit for user {user_id}: {e}")
        return []

def get_habits_stats(user_id: int) -> Dict[str, Any]:
    """
    Get statistics about habits for a specific user
    
    Args:
        user_id: ID of the user
    
    Returns:
        Dictionary containing habit statistics
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_habits,
                    COUNT(CASE WHEN is_active = TRUE THEN 1 END) as active_habits,
                    COUNT(CASE WHEN is_active = FALSE THEN 1 END) as inactive_habits,
                    MIN(created_at) as first_habit_date,
                    MAX(created_at) as last_habit_date
                FROM habits 
                WHERE user_id = %s
            """, (user_id,))
            
            stats = cursor.fetchone()
            return dict(stats) if stats else {}
            
    except Exception as e:
        print(f"Error getting habit statistics for user {user_id}: {e}")
        return {}

def get_habits_by_date_range(user_id: int, start_date: date, end_date: date) -> List[Dict[str, Any]]:
    """
    Get habits created within a specific date range for a user
    
    Args:
        user_id: ID of the user
        start_date: Start date for the range
        end_date: End date for the range
    
    Returns:
        List of dictionaries containing habits created in the date range
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT habit_id, habit_name, target_value, unit, start_date, note, 
                       is_active, created_at, updated_at
                FROM habits 
                WHERE user_id = %s AND created_at BETWEEN %s AND %s
                ORDER BY created_at DESC
            """, (user_id, start_date, end_date))
            
            habits = [dict(row) for row in cursor.fetchall()]
            return habits
            
    except Exception as e:
        print(f"Error retrieving habits by date range for user {user_id}: {e}")
        return []

def get_habits_count(user_id: int, active_only: bool = True) -> int:
    """
    Get the total count of habits for a user
    
    Args:
        user_id: ID of the user
        active_only: If True, count only active habits
    
    Returns:
        Total number of habits
    """
    try:
        with get_db_cursor() as cursor:
            if active_only:
                cursor.execute("SELECT COUNT(*) FROM habits WHERE user_id = %s AND is_active = TRUE", (user_id,))
            else:
                cursor.execute("SELECT COUNT(*) FROM habits WHERE user_id = %s", (user_id,))
            
            count = cursor.fetchone()['count']
            return count
            
    except Exception as e:
        print(f"Error counting habits for user {user_id}: {e}")
        return 0

def duplicate_habit(habit_id: int, new_user_id: int) -> Optional[int]:
    """
    Duplicate a habit for a different user
    
    Args:
        habit_id: ID of the habit to duplicate
        new_user_id: ID of the user who will own the new habit
    
    Returns:
        ID of the new duplicated habit or None if failed
    """
    try:
        # Get the original habit
        original_habit = get_habit(habit_id)
        if not original_habit:
            print(f"Habit with ID {habit_id} not found")
            return None
        
        # Create new habit with same details
        new_habit_id = add_habit(
            user_id=new_user_id,
            habit_name=f"{original_habit['habit_name']} (Copy)",
            target_value=original_habit['target_value'],
            unit=original_habit['unit'],
            start_date=date.today(),
            note=f"Duplicated from habit ID {habit_id}: {original_habit.get('note', '')}"
        )
        
        print(f"Habit {habit_id} duplicated successfully with new ID: {new_habit_id}")
        return new_habit_id
        
    except Exception as e:
        print(f"Error duplicating habit {habit_id}: {e}")
        return None

if __name__ == "__main__":
    # Test the module when run directly
    print("=== Testing Habits Module ===")
    
    # Test habit creation
    try:
        habit_id = add_habit(
            user_id=1,
            habit_name="Daily Running",
            target_value=5.0,
            unit="km",
            note="Morning run before work"
        )
        print(f"✅ Habit created with ID: {habit_id}")
        
        # Test habit retrieval
        habit = get_habit(habit_id)
        if habit:
            print(f"✅ Habit retrieved: {habit['habit_name']}")
        
        # Test habit update
        if update_habit(habit_id, target_value=6.0):
            print("✅ Habit updated successfully")
        
        # Test habit deletion
        if delete_habit(habit_id):
            print("✅ Habit deleted successfully")
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
    
    # Test statistics
    stats = get_habits_stats(1)
    print(f"📊 Habit statistics: {stats}")
