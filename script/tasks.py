"""
MyDailyCoach - Tasks Management Module

This module contains all functions for managing tasks in the system.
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

def add_task(user_id: int, task_name: str, description: Optional[str] = None,
             due_date: Optional[date] = None, habit_id: Optional[int] = None,
             priority: str = "medium") -> int:
    """
    Create a new task for a user
    
    Args:
        user_id: ID of the user who owns the task
        task_name: Name of the task
        description: Description of the task (optional)
        due_date: Due date for the task (optional)
        habit_id: ID of related habit (optional)
        priority: Task priority ('low', 'medium', 'high', 'urgent')
    
    Returns:
        The ID of the newly created task
        
    Raises:
        Exception: If task creation fails
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("""
                INSERT INTO tasks (user_id, task_name, description, due_date, habit_id, priority)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING task_id
            """, (user_id, task_name, description, due_date, habit_id, priority))
            
            task_id = cursor.fetchone()['task_id']
            print(f"Task '{task_name}' added successfully with ID: {task_id}")
            return task_id
            
    except Exception as e:
        raise Exception(f"Error creating task: {e}")

def get_task(task_id: int) -> Optional[Dict[str, Any]]:
    """
    Retrieve a task by its ID
    
    Args:
        task_id: The ID of the task to retrieve
    
    Returns:
        Dictionary containing task information or None if not found
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT t.task_id, t.user_id, t.task_name, t.description, t.due_date,
                       t.is_completed, t.priority, t.habit_id, t.created_at, t.updated_at,
                       h.habit_name
                FROM tasks t
                LEFT JOIN habits h ON t.habit_id = h.habit_id
                WHERE t.task_id = %s
            """, (task_id,))
            
            task = cursor.fetchone()
            return dict(task) if task else None
            
    except Exception as e:
        print(f"Error retrieving task {task_id}: {e}")
        return None

def update_task(task_id: int, task_name: Optional[str] = None,
               description: Optional[str] = None, due_date: Optional[date] = None,
               habit_id: Optional[int] = None, priority: Optional[str] = None,
               is_completed: Optional[bool] = None) -> bool:
    """
    Update task information
    
    Args:
        task_id: The ID of the task to update
        task_name: New task name (optional)
        description: New description (optional)
        due_date: New due date (optional)
        habit_id: New related habit ID (optional)
        priority: New priority (optional)
        is_completed: New completion status (optional)
    
    Returns:
        True if update successful, False otherwise
    """
    try:
        with get_db_cursor() as cursor:
            # Build dynamic update query
            update_fields = []
            values = []
            
            if task_name is not None:
                update_fields.append("task_name = %s")
                values.append(task_name)
            
            if description is not None:
                update_fields.append("description = %s")
                values.append(description)
            
            if due_date is not None:
                update_fields.append("due_date = %s")
                values.append(due_date)
            
            if habit_id is not None:
                update_fields.append("habit_id = %s")
                values.append(habit_id)
            
            if priority is not None:
                update_fields.append("priority = %s")
                values.append(priority)
            
            if is_completed is not None:
                update_fields.append("is_completed = %s")
                values.append(is_completed)
            
            if not update_fields:
                print("No fields specified for update")
                return False
            
            # Add task_id to values
            values.append(task_id)
            
            query = f"""
                UPDATE tasks 
                SET {', '.join(update_fields)}
                WHERE task_id = %s
            """
            
            cursor.execute(query, values)
            
            if cursor.rowcount == 0:
                print(f"Task with ID {task_id} not found")
                return False
            
            print(f"Task {task_id} updated successfully")
            return True
            
    except Exception as e:
        print(f"Error updating task {task_id}: {e}")
        return False

def delete_task(task_id: int) -> bool:
    """
    Delete a task from the system
    
    Args:
        task_id: The ID of the task to delete
    
    Returns:
        True if deletion successful, False otherwise
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("DELETE FROM tasks WHERE task_id = %s", (task_id,))
            
            if cursor.rowcount == 0:
                print(f"Task with ID {task_id} not found")
                return False
            
            print(f"Task {task_id} deleted successfully")
            return True
            
    except Exception as e:
        print(f"Error deleting task {task_id}: {e}")
        return False

# ============================================================================
# ADDITIONAL UTILITY FUNCTIONS
# ============================================================================

def get_user_tasks(user_id: int, completed_only: Optional[bool] = None,
                  habit_id: Optional[int] = None) -> List[Dict[str, Any]]:
    """
    Retrieve all tasks for a specific user
    
    Args:
        user_id: ID of the user
        completed_only: If specified, filter by completion status
        habit_id: If specified, filter by related habit
    
    Returns:
        List of dictionaries containing task information
    """
    try:
        with get_db_cursor() as cursor:
            # Build dynamic query
            where_conditions = ["t.user_id = %s"]
            values = [user_id]
            
            if completed_only is not None:
                where_conditions.append("t.is_completed = %s")
                values.append(completed_only)
            
            if habit_id is not None:
                where_conditions.append("t.habit_id = %s")
                values.append(habit_id)
            
            query = f"""
                SELECT t.task_id, t.task_name, t.description, t.due_date, t.is_completed,
                       t.priority, t.habit_id, t.created_at, t.updated_at,
                       h.habit_name
                FROM tasks t
                LEFT JOIN habits h ON t.habit_id = h.habit_id
                WHERE {' AND '.join(where_conditions)}
                ORDER BY 
                    CASE 
                        WHEN t.due_date IS NULL THEN 1
                        WHEN t.due_date < CURRENT_DATE THEN 0
                        ELSE 2
                    END,
                    t.due_date ASC,
                    CASE t.priority
                        WHEN 'urgent' THEN 0
                        WHEN 'high' THEN 1
                        WHEN 'medium' THEN 2
                        WHEN 'low' THEN 3
                    END,
                    t.created_at DESC
            """
            
            cursor.execute(query, values)
            tasks = [dict(row) for row in cursor.fetchall()]
            return tasks
            
    except Exception as e:
        print(f"Error retrieving tasks for user {user_id}: {e}")
        return []

def mark_task_completed(task_id: int) -> bool:
    """
    Mark a task as completed
    
    Args:
        task_id: The ID of the task
    
    Returns:
        True if update successful, False otherwise
    """
    return update_task(task_id, is_completed=True)

def mark_task_incomplete(task_id: int) -> bool:
    """
    Mark a task as incomplete
    
    Args:
        task_id: The ID of the task
    
    Returns:
        True if update successful, False otherwise
    """
    return update_task(task_id, is_completed=False)

def search_tasks_by_name(user_id: int, search_term: str) -> List[Dict[str, Any]]:
    """
    Search tasks by name for a specific user
    
    Args:
        user_id: ID of the user
        search_term: Search term to look for in task names
    
    Returns:
        List of dictionaries containing matching tasks
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT t.task_id, t.task_name, t.description, t.due_date, t.is_completed,
                       t.priority, t.habit_id, t.created_at, t.updated_at,
                       h.habit_name
                FROM tasks t
                LEFT JOIN habits h ON t.habit_id = h.habit_id
                WHERE t.user_id = %s AND t.task_name ILIKE %s
                ORDER BY t.created_at DESC
            """, (user_id, f"%{search_term}%"))
            
            tasks = [dict(row) for row in cursor.fetchall()]
            return tasks
            
    except Exception as e:
        print(f"Error searching tasks for user {user_id}: {e}")
        return []

def get_overdue_tasks(user_id: int) -> List[Dict[str, Any]]:
    """
    Get tasks that are overdue for a specific user
    
    Args:
        user_id: ID of the user
    
    Returns:
        List of dictionaries containing overdue tasks
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT t.task_id, t.task_name, t.description, t.due_date, t.is_completed,
                       t.priority, t.habit_id, t.created_at, t.updated_at,
                       h.habit_name
                FROM tasks t
                LEFT JOIN habits h ON t.habit_id = h.habit_id
                WHERE t.user_id = %s AND t.due_date < CURRENT_DATE AND t.is_completed = FALSE
                ORDER BY t.due_date ASC, t.priority ASC
            """, (user_id,))
            
            tasks = [dict(row) for row in cursor.fetchall()]
            return tasks
            
    except Exception as e:
        print(f"Error retrieving overdue tasks for user {user_id}: {e}")
        return []

def get_tasks_by_date(user_id: int, target_date: date) -> List[Dict[str, Any]]:
    """
    Get tasks due on a specific date for a user
    
    Args:
        user_id: ID of the user
        target_date: The date to filter by
    
    Returns:
        List of dictionaries containing tasks due on the specified date
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT t.task_id, t.task_name, t.description, t.due_date, t.is_completed,
                       t.priority, t.habit_id, t.created_at, t.updated_at,
                       h.habit_name
                FROM tasks t
                LEFT JOIN habits h ON t.habit_id = h.habit_id
                WHERE t.user_id = %s AND t.due_date = %s
                ORDER BY t.priority ASC, t.created_at ASC
            """, (user_id, target_date))
            
            tasks = [dict(row) for row in cursor.fetchall()]
            return tasks
            
    except Exception as e:
        print(f"Error retrieving tasks by date for user {user_id}: {e}")
        return []

def get_tasks_by_priority(user_id: int, priority: str) -> List[Dict[str, Any]]:
    """
    Get tasks by priority for a specific user
    
    Args:
        user_id: ID of the user
        priority: Priority level to filter by
    
    Returns:
        List of dictionaries containing tasks with the specified priority
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT t.task_id, t.task_name, t.description, t.due_date, t.is_completed,
                       t.priority, t.habit_id, t.created_at, t.updated_at,
                       h.habit_name
                FROM tasks t
                LEFT JOIN habits h ON t.habit_id = h.habit_id
                WHERE t.user_id = %s AND t.priority = %s
                ORDER BY t.due_date ASC, t.created_at DESC
            """, (user_id, priority))
            
            tasks = [dict(row) for row in cursor.fetchall()]
            return tasks
            
    except Exception as e:
        print(f"Error retrieving tasks by priority for user {user_id}: {e}")
        return []

def get_tasks_stats(user_id: int) -> Dict[str, Any]:
    """
    Get statistics about tasks for a specific user
    
    Args:
        user_id: ID of the user
    
    Returns:
        Dictionary containing task statistics
    """
    try:
        with get_db_cursor() as cursor:
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_tasks,
                    COUNT(CASE WHEN is_completed = TRUE THEN 1 END) as completed_tasks,
                    COUNT(CASE WHEN is_completed = FALSE THEN 1 END) as pending_tasks,
                    COUNT(CASE WHEN due_date < CURRENT_DATE AND is_completed = FALSE THEN 1 END) as overdue_tasks,
                    COUNT(CASE WHEN due_date = CURRENT_DATE AND is_completed = FALSE THEN 1 END) as due_today,
                    COUNT(CASE WHEN priority = 'urgent' THEN 1 END) as urgent_tasks,
                    COUNT(CASE WHEN priority = 'high' THEN 1 END) as high_priority_tasks,
                    COUNT(CASE WHEN habit_id IS NOT NULL THEN 1 END) as tasks_linked_to_habits
                FROM tasks 
                WHERE user_id = %s
            """, (user_id,))
            
            stats = cursor.fetchone()
            return dict(stats) if stats else {}
            
    except Exception as e:
        print(f"Error getting task statistics for user {user_id}: {e}")
        return {}

def get_tasks_count(user_id: int, completed_only: Optional[bool] = None) -> int:
    """
    Get the total count of tasks for a user
    
    Args:
        user_id: ID of the user
        completed_only: If specified, filter by completion status
    
    Returns:
        Total number of tasks
    """
    try:
        with get_db_cursor() as cursor:
            if completed_only is not None:
                cursor.execute("SELECT COUNT(*) FROM tasks WHERE user_id = %s AND is_completed = %s", 
                             (user_id, completed_only))
            else:
                cursor.execute("SELECT COUNT(*) FROM tasks WHERE user_id = %s", (user_id,))
            
            count = cursor.fetchone()['count']
            return count
            
    except Exception as e:
        print(f"Error counting tasks for user {user_id}: {e}")
        return 0

def duplicate_task(task_id: int, new_user_id: int) -> Optional[int]:
    """
    Duplicate a task for a different user
    
    Args:
        task_id: ID of the task to duplicate
        new_user_id: ID of the user who will own the new task
    
    Returns:
        ID of the new duplicated task or None if failed
    """
    try:
        # Get the original task
        original_task = get_task(task_id)
        if not original_task:
            print(f"Task with ID {task_id} not found")
            return None
        
        # Create new task with same details
        new_task_id = add_task(
            user_id=new_user_id,
            task_name=f"{original_task['task_name']} (Copy)",
            description=original_task.get('description'),
            due_date=original_task.get('due_date'),
            habit_id=original_task.get('habit_id'),
            priority=original_task.get('priority', 'medium')
        )
        
        print(f"Task {task_id} duplicated successfully with new ID: {new_task_id}")
        return new_task_id
        
    except Exception as e:
        print(f"Error duplicating task {task_id}: {e}")
        return None

def get_tasks_by_habit(user_id: int, habit_id: int) -> List[Dict[str, Any]]:
    """
    Get all tasks related to a specific habit for a user
    
    Args:
        user_id: ID of the user
        habit_id: ID of the habit
    
    Returns:
        List of dictionaries containing tasks related to the habit
    """
    return get_user_tasks(user_id, habit_id=habit_id)

if __name__ == "__main__":
    # Test the module when run directly
    print("=== Testing Tasks Module ===")
    
    # Test task creation
    try:
        task_id = add_task(
            user_id=1,
            task_name="Buy Running Shoes",
            description="Comfortable shoes for daily running",
            due_date=date.today() + timedelta(days=3),
            priority="high"
        )
        print(f"✅ Task created with ID: {task_id}")
        
        # Test task retrieval
        task = get_task(task_id)
        if task:
            print(f"✅ Task retrieved: {task['task_name']}")
        
        # Test task update
        if update_task(task_id, priority="urgent"):
            print("✅ Task updated successfully")
        
        # Test task completion
        if mark_task_completed(task_id):
            print("✅ Task marked as completed")
        
        # Test task deletion
        if delete_task(task_id):
            print("✅ Task deleted successfully")
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
    
    # Test statistics
    stats = get_tasks_stats(1)
    print(f"📊 Task statistics: {stats}")
