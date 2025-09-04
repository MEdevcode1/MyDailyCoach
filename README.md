# MyDailyCoach - Digital Personal Assistant

A comprehensive digital personal assistant built with Python and PostgreSQL to help users plan their day, track tasks and habits, maintain consistency, and analyze progress over time.

## 🎯 Project Goals

- **Day Planning**: Help users organize and plan their daily activities
- **Habit Tracking**: Monitor and maintain consistent habits
- **Task Management**: Organize and prioritize personal tasks
- **Progress Analysis**: Track and analyze progress over time
- **AI Integration**: Future goal to replace human mentors with AI pattern detection

## 🏗️ Project Structure

```
MyDailyCoach/
├── script/                     # Python utility modules
│   ├── __init__.py            # Main module with all functions
│   ├── database.py            # Database connection management
│   ├── users.py               # User management functions
│   ├── habits.py              # Habit management functions
│   ├── tasks.py               # Task management functions
│   └── progress.py            # Progress tracking functions
├── SQL/                       # Database schema and scripts
│   └── create_tables.sql      # Complete database setup
├── requirements.txt            # Python dependencies
└── README.md                  # This file
```

## 🗃️ Database Schema

### Tables Overview

1. **users** - User account information
2. **habits** - User habits and goals
3. **tasks** - Personal tasks and to-dos
4. **progress_log** - Daily progress tracking

### Key Features

- **Foreign Key Relationships**: Proper referential integrity
- **Indexes**: Optimized for common queries
- **Triggers**: Automatic timestamp updates
- **Views**: Pre-built queries for common operations
- **Constraints**: Data validation and integrity

## 🚀 Installation & Setup

### Prerequisites

- Python 3.8+
- PostgreSQL 12+
- pip (Python package manager)

### Database Setup

1. **Create PostgreSQL Database**:

   ```sql
   CREATE DATABASE MyDailyCoach;
   ```

2. **Run Schema Script**:
   ```bash
   psql -d MyDailyCoach -f SQL/create_tables.sql
   ```

### Python Setup

1. **Install Dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Database Connection**:
   - Update connection details in `script/database.py`
   - Default: localhost:5432, database: MyDailyCoach, user: postgres

## 📚 Usage Examples

### Basic Usage

```python
from script import add_user, add_habit, add_task, add_progress

# Create a new user
user_id = add_user("John Doe", "john@example.com", "hashed_password")

# Add a habit
habit_id = add_habit(
    user_id=user_id,
    habit_name="Daily Running",
    target_value=5.0,
    unit="km",
    note="Morning run before work"
)

# Add a task
task_id = add_task(
    user_id=user_id,
    task_name="Buy Running Shoes",
    description="Comfortable shoes for daily exercise",
    due_date="2024-01-15",
    priority="high"
)

# Log progress
progress_id = add_progress(
    user_id=user_id,
    habit_id=habit_id,
    actual_value=4.5,
    note="Great morning run!"
)
```

### Advanced Usage

```python
from script import (
    get_user_summary,
    calculate_goal_achievement,
    get_habits_without_progress
)

# Get comprehensive user summary
summary = get_user_summary(user_id)
print(f"User has {summary['summary']['total_habits']} habits")

# Calculate goal achievement
achievement = calculate_goal_achievement(user_id, habit_id, period_days=30)
print(f"Achievement: {achievement['achievement_percentage']}%")

# Find habits needing attention
neglected_habits = get_habits_without_progress(user_id, days_threshold=3)
for habit in neglected_habits:
    print(f"Consider logging progress for: {habit['habit_name']}")
```

## 🔧 Available Functions

### Users Module (`users.py`)

- **CRUD**: `add_user`, `get_user`, `update_user`, `delete_user`
- **Utilities**: `search_users`, `get_users_stats`, `update_user_status`

### Habits Module (`habits.py`)

- **CRUD**: `add_habit`, `get_habit`, `update_habit`, `delete_habit`
- **Utilities**: `get_user_habits`, `toggle_habit_status`, `get_habits_stats`

### Tasks Module (`tasks.py`)

- **CRUD**: `add_task`, `get_task`, `update_task`, `delete_task`
- **Utilities**: `get_user_tasks`, `mark_task_completed`, `get_overdue_tasks`

### Progress Module (`progress.py`)

- **CRUD**: `add_progress`, `get_progress`, `update_progress`, `delete_progress`
- **Analytics**: `calculate_goal_achievement`, `get_weekly_progress_summary`

### Database Module (`database.py`)

- **Connection**: `get_db_cursor`, `test_db_connection`, `get_db_info`

## 🧪 Testing

### Run Individual Module Tests

```bash
# Test database connection
python script/database.py

# Test users module
python script/users.py

# Test habits module
python script/habits.py

# Test tasks module
python script/tasks.py

# Test progress module
python script/progress.py
```

### Run All Tests

```bash
# Install pytest if not already installed
pip install pytest

# Run tests
pytest script/ -v
```

## 🔒 Security Features

- **Password Hashing**: Never store plain text passwords
- **SQL Injection Protection**: Parameterized queries throughout
- **Connection Pooling**: Efficient database connection management
- **Error Handling**: Comprehensive exception handling

## 📊 Performance Features

- **Connection Pooling**: Efficient database connections
- **Indexes**: Optimized for common query patterns
- **Views**: Pre-built complex queries
- **Batch Operations**: Support for bulk operations

## 🚧 Future Features

### Phase 2: AI Pattern Detection

- **Habit Analysis**: Identify patterns in user behavior
- **Smart Suggestions**: AI-powered recommendations
- **Predictive Analytics**: Forecast future performance
- **Personalized Coaching**: Adaptive guidance system

### Phase 3: User Interface

- **CLI Interface**: Command-line tool for power users
- **Web Dashboard**: Browser-based management interface
- **Mobile App**: iOS/Android applications
- **Telegram Bot**: Chat-based interaction

## 🤝 Contributing

1. **Fork** the repository
2. **Create** a feature branch
3. **Make** your changes
4. **Test** thoroughly
5. **Submit** a pull request

### Development Guidelines

- Follow PEP 8 style guidelines
- Add comprehensive docstrings
- Include error handling
- Write unit tests for new functions
- Update documentation

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

- **Issues**: Report bugs via GitHub Issues
- **Documentation**: Check this README and inline code comments
- **Community**: Join discussions in GitHub Discussions

## 🔄 Version History

- **v1.0.0**: Initial release with complete CRUD operations
- **Future**: AI integration and user interface development

---

**Built with ❤️ for personal development and habit tracking**
