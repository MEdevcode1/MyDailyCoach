"""
MyDailyCoach - LLM Tools Module (Simple Version)

This module contains 3 basic tools for the LLM agent.
"""

from langchain.tools import Tool
import json

# Import functions from the utility modules
from users import add_user, get_user, get_users_stats
from habits import add_habit, get_user_habits
from tasks import add_task, get_user_tasks, mark_task_completed

# ============================================================================
# WRAPPER FUNCTIONS FOR TOOL COMPATIBILITY
# ============================================================================

def safe_json_serialize(obj):
    """Safely serialize objects to JSON string"""
    try:
        if isinstance(obj, (dict, list)):
            return json.dumps(obj, default=str, ensure_ascii=False)
        else:
            return str(obj)
    except:
        return str(obj)

# ============================================================================
# TOOL FUNCTIONS
# ============================================================================

def tool_add_user(input_str: str) -> str:
    """Add a new user. Input format: 'full_name=John Doe, email=john@example.com, password_hash=abc123'"""
    try:
        # Remove surrounding quotes if they exist
        input_str = input_str.strip("'\"")
        
        parts = [x.strip() for x in input_str.split(",")]
        data = {k.strip(): v.strip() for k, v in (x.split("=") for x in parts)}
        
        user_id = add_user(
            full_name=data["full_name"],
            email=data["email"],
            password_hash=data["password_hash"],
            account_status=data.get("account_status", "active")
        )
        return f"✅ User created successfully with ID: {user_id}"
    except Exception as e:
        return f"❌ Error creating user: {str(e)}"

def tool_add_habit(input_str: str) -> str:
    """Add a new habit. Input format: 'user_id=1, habit_name=Running, target_value=5, unit=km'"""
    try:

        input_str = input_str.strip("'\"")
        parts = [x.strip() for x in input_str.split(",")]
        data = {k.strip(): v.strip() for k, v in (x.split("=") for x in parts)}
        
        habit_id = add_habit(
            user_id=int(data["user_id"]),
            habit_name=data["habit_name"],
            target_value=float(data["target_value"]),
            unit=data["unit"],
            note=data.get("note", "")
        )
        return f"✅ Habit created successfully with ID: {habit_id}"
    except Exception as e:
        return f"❌ Error creating habit: {str(e)}"

def tool_add_task(input_str: str) -> str:
    """Add a new task. Input format: 'user_id=1, task_name=Buy shoes, description=Running shoes, priority=high'"""
    try:
        input_str = input_str.strip("'\"")
        parts = [x.strip() for x in input_str.split(",")]
        data = {k.strip(): v.strip() for k, v in (x.split("=") for x in parts)}
        
        task_id = add_task(
            user_id=int(data["user_id"]),
            task_name=data["task_name"],
            description=data.get("description", ""),
            priority=data.get("priority", "medium")
        )
        return f"✅ Task created successfully with ID: {task_id}"
    except Exception as e:
        return f"❌ Error creating task: {str(e)}"

# ============================================================================
# TOOL DEFINITIONS
# ============================================================================

tools = [
    Tool(
        name="add_user",
        func=tool_add_user,
        description="Add a new user to the system. Input format: 'full_name=John Doe, email=john@example.com, password_hash=abc123'"
    ),
    Tool(
        name="add_habit",
        func=tool_add_habit,
        description="Add a new habit for a user. Input format: 'user_id=1, habit_name=Running, target_value=5, unit=km'"
    ),
    Tool(
        name="add_task",
        func=tool_add_task,
        description="Add a new task for a user. Input format: 'user_id=1, task_name=Buy shoes, description=Running shoes, priority=high'"
    )
]

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_all_tools():
    """Get all available tools"""
    return tools

def get_tool_names():
    """Get list of all tool names"""
    return [tool.name for tool in tools]

if __name__ == "__main__":
    print("=== MyDailyCoach Tools ===")
    print(f"Available tools: {get_tool_names()}")
    print(f"Total tools: {len(tools)}")