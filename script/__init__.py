"""
MyDailyCoach - Database Utilities Module

This module contains all functions for managing the MyDailyCoach database.
Includes user management, habits, tasks, and progress tracking.
"""

# Import all functions from the utility modules
from .users import (
    add_user,
    get_user,
    update_user,
    delete_user,
    get_all_users,
    search_users,
    update_user_status,
    get_user_by_email,
    get_users_count,
    get_users_stats,
    add_column_to_users,
    drop_column_from_users
)

from .habits import (
    add_habit,
    get_habit,
    update_habit,
    delete_habit,
    get_user_habits,
    toggle_habit_status,
    search_habits_by_name,
    get_habits_by_unit,
    get_habits_stats,
    get_habits_by_date_range,
    get_habits_count,
    duplicate_habit
)

from .tasks import (
    add_task,
    get_task,
    update_task,
    delete_task,
    get_user_tasks,
    mark_task_completed,
    mark_task_incomplete,
    search_tasks_by_name,
    get_overdue_tasks,
    get_tasks_by_date,
    get_tasks_by_priority,
    get_tasks_stats,
    get_tasks_count,
    duplicate_task,
    get_tasks_by_habit
)

from .progress import (
    add_progress,
    get_progress,
    update_progress,
    delete_progress,
    get_user_progress,
    get_habit_progress,
    get_weekly_progress_summary,
    calculate_goal_achievement,
    get_habits_without_progress,
    get_progress_stats,
    get_progress_by_date_range,
    get_progress_count
)

from .database import (
    get_db_cursor,
    test_db_connection,
    get_db_info,
    connect_db
)

# Module version and metadata
__version__ = "1.0.0"
__author__ = "MyDailyCoach Team"
__description__ = "Database utilities for MyDailyCoach personal assistant"

# List of all available functions
__all__ = [
    # Users
    'add_user',
    'get_user',
    'update_user',
    'delete_user',
    'get_all_users',
    'search_users',
    'update_user_status',
    'get_user_by_email',
    'get_users_count',
    'get_users_stats',
    'add_column_to_users',
    'drop_column_from_users',
    
    # Habits
    'add_habit',
    'get_habit',
    'update_habit',
    'delete_habit',
    'get_user_habits',
    'toggle_habit_status',
    'search_habits_by_name',
    'get_habits_by_unit',
    'get_habits_stats',
    'get_habits_by_date_range',
    'get_habits_count',
    'duplicate_habit',
    
    # Tasks
    'add_task',
    'get_task',
    'update_task',
    'delete_task',
    'get_user_tasks',
    'mark_task_completed',
    'mark_task_incomplete',
    'search_tasks_by_name',
    'get_overdue_tasks',
    'get_tasks_by_date',
    'get_tasks_by_priority',
    'get_tasks_stats',
    'get_tasks_count',
    'duplicate_task',
    'get_tasks_by_habit',
    
    # Progress
    'add_progress',
    'get_progress',
    'update_progress',
    'delete_progress',
    'get_user_progress',
    'get_habit_progress',
    'get_weekly_progress_summary',
    'calculate_goal_achievement',
    'get_habits_without_progress',
    'get_progress_stats',
    'get_progress_by_date_range',
    'get_progress_count',
    
    # Database
    'get_db_cursor',
    'test_db_connection',
    'get_db_info',
    'connect_db'
]

# Quick access functions for common operations
def quick_user_setup(full_name: str, email: str, password_hash: str):
    """
    Quick setup function to create a user with basic habits
    
    Args:
        full_name: User's full name
        email: User's email address
        password_hash: Hashed password
    
    Returns:
        Dictionary with user_id and created habit_ids
    """
    try:
        # Create user
        user_id = add_user(full_name, email, password_hash)
        
        # Create some basic habits
        habit_ids = []
        
        # Daily reading habit
        reading_habit = add_habit(
            user_id=user_id,
            habit_name="Daily Reading",
            target_value=30,
            unit="minutes",
            note="Read for 30 minutes every day"
        )
        habit_ids.append(reading_habit)
        
        # Daily exercise habit
        exercise_habit = add_habit(
            user_id=user_id,
            habit_name="Daily Exercise",
            target_value=20,
            unit="minutes",
            note="Exercise for 20 minutes every day"
        )
        habit_ids.append(exercise_habit)
        
        return {
            'user_id': user_id,
            'habit_ids': habit_ids,
            'message': f"User {full_name} created successfully with {len(habit_ids)} basic habits"
        }
        
    except Exception as e:
        return {
            'error': str(e),
            'message': "Failed to create user and habits"
        }

def get_user_summary(user_id: int):
    """
    Get a comprehensive summary of a user's data
    
    Args:
        user_id: ID of the user
    
    Returns:
        Dictionary with user summary information
    """
    try:
        # Get user info
        user = get_user(user_id)
        if not user:
            return {'error': 'User not found'}
        
        # Get user statistics
        user_stats = get_users_stats()
        habit_stats = get_habits_stats(user_id)
        task_stats = get_tasks_stats(user_id)
        progress_stats = get_progress_stats(user_id)
        
        return {
            'user': user,
            'statistics': {
                'user_stats': user_stats,
                'habit_stats': habit_stats,
                'task_stats': task_stats,
                'progress_stats': progress_stats
            },
            'summary': {
                'total_habits': habit_stats.get('total_habits', 0),
                'active_habits': habit_stats.get('active_habits', 0),
                'total_tasks': task_stats.get('total_tasks', 0),
                'completed_tasks': task_stats.get('completed_tasks', 0),
                'overdue_tasks': task_stats.get('overdue_tasks', 0),
                'total_progress_logs': progress_stats.get('total_logs', 0)
            }
        }
        
    except Exception as e:
        return {
            'error': str(e),
            'message': "Failed to get user summary"
        }
