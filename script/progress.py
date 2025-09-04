"""
MyDailyCoach - Progress Tracking Module

This module contains all functions for managing progress logs in the system.
Includes CRUD operations and additional utility functions.
"""

import psycopg2
from psycopg2 import sql
from datetime import datetime, date, timedelta
from typing import Optional, List, Dict, Any
from .database import get_db_cursor

# ============================================================================
# CRUD OPERATIONS - BASIC FUNCTIONS
# ============================================================================

def add_progress(user_id: int, actual_value: float, habit_id: Optional[int] = None,
                log_date: Optional[date] = None, note: Optional[str] = None) -> int:
    """
    Create a new progress log entry
    
    Args:
        user_id: ID of the user who owns the progress entry
        actual_value: The actual value achieved
        habit_id: ID of related habit (optional)
        log_date: Date of the progress log (default: today)
        note: Additional notes about the progress
    
    Returns:
        The ID of the newly created progress log
        
    Raises:
        Exception: If progress log creation fails
    """
    try:
        if log_date is None:
            log_date = date.today()
        
        with get_db_cursor() as cursor:
            cursor.execute("""
                INSERT INTO progress_log (user_id, habit_id, actual_value, log_date, note)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING progress_id
            """, (user_id, habit_id, actual_value, log_date, note))
            
            log_id = cursor.fetchone()['progress_id']
            print(f"Progress log added successfully with ID: {log_id}")
            return log_id
            
    except Exception as e:
        raise Exception(f"Error creating progress log: {e}")

def get_progress(log_id: int) -> Optional[Dict[str, Any]]:
    """
    Retrieve a progress log by its ID
    
    Args:
        log_id: The ID of the progress log to retrieve
    
    Returns:
        Dictionary containing progress log information or None if not found
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT pl.progress_id, pl.user_id, pl.habit_id, pl.actual_value, pl.log_date, 
                       pl.note, pl.created_at, h.habit_name, h.target_value, h.unit
                FROM progress_log pl
                LEFT JOIN habits h ON pl.habit_id = h.habit_id
                WHERE pl.progress_id = %s
            """, (log_id,))
            
            progress = cursor.fetchone()
            return dict(progress) if progress else None
            
    except Exception as e:
        print(f"Error retrieving progress log {log_id}: {e}")
        return None

def update_progress(log_id: int, actual_value: Optional[float] = None,
                   log_date: Optional[date] = None, note: Optional[str] = None) -> bool:
    """
    Update progress log information
    
    Args:
        log_id: The ID of the progress log to update
        actual_value: New actual value (optional)
        log_date: New log date (optional)
        note: New note (optional)
    
    Returns:
        True if update successful, False otherwise
    """
    try:
        with get_db_cursor() as cursor:
            # Build dynamic update query
            update_fields = []
            values = []
            
            if actual_value is not None:
                update_fields.append("actual_value = %s")
                values.append(actual_value)
            
            if log_date is not None:
                update_fields.append("log_date = %s")
                values.append(log_date)
            
            if note is not None:
                update_fields.append("note = %s")
                values.append(note)
            
            if not update_fields:
                print("No fields specified for update")
                return False
            
            # Add log_id to values
            values.append(log_id)
            
            query = f"""
                UPDATE progress_log 
                SET {', '.join(update_fields)}
                WHERE progress_id = %s
            """
            
            cursor.execute(query, values)
            
            if cursor.rowcount == 0:
                print(f"Progress log with ID {log_id} not found")
                return False
            
            print(f"Progress log {log_id} updated successfully")
            return True
            
    except Exception as e:
        print(f"Error updating progress log {log_id}: {e}")
        return False

def delete_progress(log_id: int) -> bool:
    """
    Delete a progress log from the system
    
    Args:
        log_id: The ID of the progress log to delete
    
    Returns:
        True if deletion successful, False otherwise
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("DELETE FROM progress_log WHERE progress_id = %s", (log_id,))
            
            if cursor.rowcount == 0:
                print(f"Progress log with ID {log_id} not found")
                return False
            
            print(f"Progress log {log_id} deleted successfully")
            return True
            
    except Exception as e:
        print(f"Error deleting progress log {log_id}: {e}")
        return False

# ============================================================================
# ADDITIONAL UTILITY FUNCTIONS
# ============================================================================

def get_user_progress(user_id: int, habit_id: Optional[int] = None,
                     start_date: Optional[date] = None, end_date: Optional[date] = None) -> List[Dict[str, Any]]:
    """
    Retrieve all progress logs for a specific user
    
    Args:
        user_id: ID of the user
        habit_id: If specified, filter by related habit
        start_date: If specified, filter by start date
        end_date: If specified, filter by end date
    
    Returns:
        List of dictionaries containing progress log information
    """
    try:
        with get_db_cursor() as cursor:
            # Build dynamic query
            where_conditions = ["pl.user_id = %s"]
            values = [user_id]
            
            if habit_id is not None:
                where_conditions.append("pl.habit_id = %s")
                values.append(habit_id)
            
            if start_date is not None:
                where_conditions.append("pl.log_date >= %s")
                values.append(start_date)
            
            if end_date is not None:
                where_conditions.append("pl.log_date <= %s")
                values.append(end_date)
            
            query = f"""
                SELECT pl.progress_id, pl.habit_id, pl.actual_value, pl.log_date, pl.note, pl.created_at,
                       h.habit_name, h.target_value, h.unit
                FROM progress_log pl
                LEFT JOIN habits h ON pl.habit_id = h.habit_id
                WHERE {' AND '.join(where_conditions)}
                ORDER BY pl.log_date DESC, pl.created_at DESC
            """
            
            cursor.execute(query, values)
            progress_logs = [dict(row) for row in cursor.fetchall()]
            return progress_logs
            
    except Exception as e:
        print(f"Error retrieving progress for user {user_id}: {e}")
        return []

def get_habit_progress(user_id: int, habit_id: int, days: int = 7) -> List[Dict[str, Any]]:
    """
    Get daily progress for a specific habit
    
    Args:
        user_id: ID of the user
        habit_id: ID of the habit
        days: Number of days to look back
    
    Returns:
        List of dictionaries containing daily progress
    """
    try:
        with get_db_cursor() as cursor:
            end_date = date.today()
            start_date = end_date - timedelta(days=days-1)
            
            cursor.execute("""
                SELECT pl.log_date, pl.actual_value, pl.note,
                       h.target_value, h.unit
                FROM progress_log pl
                JOIN habits h ON pl.habit_id = h.habit_id
                WHERE pl.user_id = %s AND pl.habit_id = %s 
                      AND pl.log_date BETWEEN %s AND %s
                ORDER BY pl.log_date ASC
            """, (user_id, habit_id, start_date, end_date))
            
            daily_progress = [dict(row) for row in cursor.fetchall()]
            return daily_progress
            
    except Exception as e:
        print(f"Error retrieving habit progress for user {user_id}, habit {habit_id}: {e}")
        return []

def get_weekly_progress_summary(user_id: int, habit_id: int, weeks: int = 4) -> List[Dict[str, Any]]:
    """
    Get weekly progress summary for a specific habit
    
    Args:
        user_id: ID of the user
        habit_id: ID of the habit
        weeks: Number of weeks to look back
    
    Returns:
        List of dictionaries containing weekly summaries
    """
    try:
        with get_db_cursor() as cursor:
            end_date = date.today()
            start_date = end_date - timedelta(weeks=weeks)
            
            cursor.execute("""
                SELECT 
                    DATE_TRUNC('week', pl.log_date) as week_start,
                    COUNT(*) as days_logged,
                    SUM(pl.actual_value) as total_value,
                    AVG(pl.actual_value) as avg_value,
                    MAX(pl.actual_value) as max_value,
                    MIN(pl.actual_value) as min_value
                FROM progress_log pl
                WHERE pl.user_id = %s AND pl.habit_id = %s 
                      AND pl.log_date BETWEEN %s AND %s
                GROUP BY DATE_TRUNC('week', pl.log_date)
                ORDER BY week_start DESC
            """, (user_id, habit_id, start_date, end_date))
            
            weekly_summary = []
            for row in cursor.fetchall():
                summary = dict(row)
                if summary['week_start']:
                    summary['week_start'] = summary['week_start'].date()
                weekly_summary.append(summary)
            
            return weekly_summary
            
    except Exception as e:
        print(f"Error retrieving weekly progress summary for user {user_id}, habit {habit_id}: {e}")
        return []

def calculate_goal_achievement(user_id: int, habit_id: int, period_days: int = 30) -> Dict[str, Any]:
    """
    Calculate goal achievement percentage for a habit
    
    Args:
        user_id: ID of the user
        habit_id: ID of the habit
        period_days: Number of days for the period
    
    Returns:
        Dictionary containing achievement statistics
    """
    try:
        with get_db_cursor() as cursor:
            end_date = date.today()
            start_date = end_date - timedelta(days=period_days-1)
            
            # Get habit target
            cursor.execute("""
                SELECT target_value, unit
                FROM habits
                WHERE habit_id = %s AND user_id = %s
            """, (habit_id, user_id))
            
            habit_row = cursor.fetchone()
            if not habit_row:
                return {}
            
            target_value = habit_row['target_value']
            unit = habit_row['unit']
            
            # Calculate actual progress
            cursor.execute("""
                SELECT 
                    COUNT(*) as days_logged,
                    SUM(actual_value) as total_actual,
                    AVG(actual_value) as avg_actual
                FROM progress_log
                WHERE user_id = %s AND habit_id = %s 
                      AND log_date BETWEEN %s AND %s
            """, (user_id, habit_id, start_date, end_date))
            
            progress_row = cursor.fetchone()
            if not progress_row:
                return {}
            
            days_logged = progress_row['days_logged']
            total_actual = progress_row['total_actual'] or 0
            avg_actual = progress_row['avg_actual'] or 0
            
            # Calculate achievement percentages
            total_target = target_value * period_days
            achievement_percentage = (total_actual / total_target * 100) if total_target > 0 else 0
            daily_achievement = (avg_actual / target_value * 100) if target_value > 0 else 0
            
            return {
                'period_days': period_days,
                'target_value': target_value,
                'unit': unit,
                'days_logged': days_logged,
                'total_actual': total_actual,
                'avg_actual': avg_actual,
                'total_target': total_target,
                'achievement_percentage': round(achievement_percentage, 2),
                'daily_achievement': round(daily_achievement, 2),
                'consistency_rate': round((days_logged / period_days * 100), 2)
            }
            
    except Exception as e:
        print(f"Error calculating goal achievement for user {user_id}, habit {habit_id}: {e}")
        return {}

def get_habits_without_progress(user_id: int, days_threshold: int = 3) -> List[Dict[str, Any]]:
    """
    Get habits that haven't had progress logged for a specified number of days
    
    Args:
        user_id: ID of the user
        days_threshold: Minimum number of days without progress
    
    Returns:
        List of dictionaries containing habits without recent progress
    """
    try:
        with get_db_cursor() as cursor:
            threshold_date = date.today() - timedelta(days=days_threshold)
            
            cursor.execute("""
                SELECT h.habit_id, h.habit_name, h.target_value, h.unit,
                       h.start_date, h.created_at,
                       MAX(pl.log_date) as last_progress_date
                FROM habits h
                LEFT JOIN progress_log pl ON h.habit_id = pl.habit_id
                WHERE h.user_id = %s AND h.is_active = TRUE
                GROUP BY h.habit_id, h.habit_name, h.target_value, h.unit, h.start_date, h.created_at
                HAVING MAX(pl.log_date) IS NULL OR MAX(pl.log_date) < %s
                ORDER BY h.habit_id
            """, (user_id, threshold_date))
            
            habits_without_progress = []
            for row in cursor.fetchall():
                habit = dict(row)
                
                # Calculate days without progress manually
                if habit['last_progress_date']:
                    days_without = (date.today() - habit['last_progress_date']).days
                else:
                    days_without = (date.today() - habit['start_date']).days
                
                habit['days_without_progress'] = days_without
                habits_without_progress.append(habit)
            
            # Sort by days without progress
            habits_without_progress.sort(key=lambda x: x['days_without_progress'], reverse=True)
            return habits_without_progress
            
    except Exception as e:
        print(f"Error retrieving habits without progress for user {user_id}: {e}")
        return []

def get_progress_stats(user_id: int) -> Dict[str, Any]:
    """
    Get statistics about progress for a specific user
    
    Args:
        user_id: ID of the user
    
    Returns:
        Dictionary containing progress statistics
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_logs,
                    COUNT(DISTINCT habit_id) as habits_tracked,
                    COUNT(DISTINCT DATE(log_date)) as days_logged,
                    MIN(log_date) as first_log_date,
                    MAX(log_date) as last_log_date,
                    AVG(actual_value) as avg_value
                FROM progress_log 
                WHERE user_id = %s
            """, (user_id,))
            
            stats = cursor.fetchone()
            return dict(stats) if stats else {}
            
    except Exception as e:
        print(f"Error getting progress statistics for user {user_id}: {e}")
        return {}

def get_progress_by_date_range(user_id: int, start_date: date, end_date: date) -> List[Dict[str, Any]]:
    """
    Get progress logs within a specific date range for a user
    
    Args:
        user_id: ID of the user
        start_date: Start date for the range
        end_date: End date for the range
    
    Returns:
        List of dictionaries containing progress logs in the date range
    """
    return get_user_progress(user_id, start_date=start_date, end_date=end_date)

def get_progress_count(user_id: int, habit_id: Optional[int] = None) -> int:
    """
    Get the total count of progress logs for a user
    
    Args:
        user_id: ID of the user
        habit_id: If specified, filter by habit
    
    Returns:
        Total number of progress logs
    """
    try:
        with get_db_cursor() as cursor:
            if habit_id:
                cursor.execute("SELECT COUNT(*) FROM progress_log WHERE user_id = %s AND habit_id = %s", 
                             (user_id, habit_id))
            else:
                cursor.execute("SELECT COUNT(*) FROM progress_log WHERE user_id = %s", (user_id,))
            
            count = cursor.fetchone()['count']
            return count
            
    except Exception as e:
        print(f"Error counting progress logs for user {user_id}: {e}")
        return 0

if __name__ == "__main__":
    # Test the module when run directly
    print("=== Testing Progress Module ===")
    
    # Test progress creation
    try:
        log_id = add_progress(
            user_id=1,
            habit_id=1,
            actual_value=5.5,
            note="Great morning run!"
        )
        print(f"✅ Progress log created with ID: {log_id}")
        
        # Test progress retrieval
        progress = get_progress(log_id)
        if progress:
            print(f"✅ Progress log retrieved: {progress['actual_value']} units")
        
        # Test progress update
        if update_progress(log_id, actual_value=6.0):
            print("✅ Progress log updated successfully")
        
        # Test progress deletion
        if delete_progress(log_id):
            print("✅ Progress log deleted successfully")
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
    
    # Test statistics
    stats = get_progress_stats(1)
    print(f"📊 Progress statistics: {stats}")
