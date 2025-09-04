-- MyDailyCoach Database Schema
-- This file contains all the table definitions, indexes, and triggers

-- ============================================================================
-- USERS TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS users (
    user_id SERIAL PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    account_status VARCHAR(20) DEFAULT 'active' CHECK (account_status IN ('active', 'suspended', 'inactive')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- HABITS TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS habits (
    habit_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    habit_name VARCHAR(100) NOT NULL,
    target_value DECIMAL(10,2) NOT NULL,
    unit VARCHAR(20) NOT NULL CHECK (unit IN ('times', 'km', 'minutes', 'hours', 'pages', 'calories', 'steps')),
    start_date DATE DEFAULT CURRENT_DATE,
    note TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- TASKS TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS tasks (
    task_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    task_name VARCHAR(200) NOT NULL,
    description TEXT,
    due_date DATE,
    is_completed BOOLEAN DEFAULT FALSE,
    priority VARCHAR(20) DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high', 'urgent')),
    habit_id INTEGER REFERENCES habits(habit_id) ON DELETE SET NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- PROGRESS_LOG TABLE
-- ============================================================================

CREATE TABLE IF NOT EXISTS progress_log (
    log_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    habit_id INTEGER REFERENCES habits(habit_id) ON DELETE CASCADE,
    actual_value DECIMAL(10,2) NOT NULL,
    log_date DATE DEFAULT CURRENT_DATE,
    note TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- INDEXES FOR PERFORMANCE
-- ============================================================================

-- Users table indexes
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_status ON users(account_status);
CREATE INDEX IF NOT EXISTS idx_users_created ON users(created_at);

-- Habits table indexes
CREATE INDEX IF NOT EXISTS idx_habits_user_id ON habits(user_id);
CREATE INDEX IF NOT EXISTS idx_habits_active ON habits(is_active);
CREATE INDEX IF NOT EXISTS idx_habits_start_date ON habits(start_date);
CREATE INDEX IF NOT EXISTS idx_habits_name ON habits(habit_name);

-- Tasks table indexes
CREATE INDEX IF NOT EXISTS idx_tasks_user_id ON tasks(user_id);
CREATE INDEX IF NOT EXISTS idx_tasks_habit_id ON tasks(habit_id);
CREATE INDEX IF NOT EXISTS idx_tasks_due_date ON tasks(due_date);
CREATE INDEX IF NOT EXISTS idx_tasks_completed ON tasks(is_completed);
CREATE INDEX IF NOT EXISTS idx_tasks_priority ON tasks(priority);
CREATE INDEX IF NOT EXISTS idx_tasks_created ON tasks(created_at);

-- Progress log indexes
CREATE INDEX IF NOT EXISTS idx_progress_user_id ON progress_log(user_id);
CREATE INDEX IF NOT EXISTS idx_progress_habit_id ON progress_log(habit_id);
CREATE INDEX IF NOT EXISTS idx_progress_log_date ON progress_log(log_date);
CREATE INDEX IF NOT EXISTS idx_progress_created ON progress_log(created_at);

-- Composite indexes for common queries
CREATE INDEX IF NOT EXISTS idx_habits_user_active ON habits(user_id, is_active);
CREATE INDEX IF NOT EXISTS idx_tasks_user_completed ON tasks(user_id, is_completed);
CREATE INDEX IF NOT EXISTS idx_progress_user_habit_date ON progress_log(user_id, habit_id, log_date);

-- ============================================================================
-- TRIGGERS FOR UPDATED_AT TIMESTAMPS
-- ============================================================================

-- Function to update the updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for tables with updated_at columns
CREATE TRIGGER update_users_updated_at 
    BEFORE UPDATE ON users 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_habits_updated_at 
    BEFORE UPDATE ON habits 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_tasks_updated_at 
    BEFORE UPDATE ON tasks 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- SAMPLE DATA (OPTIONAL - FOR TESTING)
-- ============================================================================

-- Insert sample user (password hash should be properly hashed in production)
-- INSERT INTO users (full_name, email, password_hash) VALUES 
-- ('Test User', 'test@example.com', 'hashed_password_123');

-- Insert sample habits
-- INSERT INTO habits (user_id, habit_name, target_value, unit, note) VALUES 
-- (1, 'Daily Reading', 30, 'minutes', 'Read for 30 minutes every day'),
-- (1, 'Morning Exercise', 20, 'minutes', 'Exercise for 20 minutes every morning');

-- Insert sample tasks
-- INSERT INTO tasks (user_id, task_name, description, due_date, priority) VALUES 
-- (1, 'Buy Running Shoes', 'Comfortable shoes for daily exercise', CURRENT_DATE + INTERVAL '3 days', 'high'),
-- (1, 'Read Chapter 1', 'Start reading the new book', CURRENT_DATE + INTERVAL '1 day', 'medium');

-- Insert sample progress
-- INSERT INTO progress_log (user_id, habit_id, actual_value, note) VALUES 
-- (1, 1, 25, 'Good reading session'),
-- (1, 2, 15, 'Quick morning workout');

-- ============================================================================
-- VIEWS FOR COMMON QUERIES
-- ============================================================================

-- View for user dashboard summary
CREATE OR REPLACE VIEW user_dashboard AS
SELECT 
    u.user_id,
    u.full_name,
    u.email,
    COUNT(DISTINCT h.habit_id) as total_habits,
    COUNT(DISTINCT CASE WHEN h.is_active THEN h.habit_id END) as active_habits,
    COUNT(DISTINCT t.task_id) as total_tasks,
    COUNT(DISTINCT CASE WHEN t.is_completed THEN t.task_id END) as completed_tasks,
    COUNT(DISTINCT CASE WHEN t.due_date < CURRENT_DATE AND NOT t.is_completed THEN t.task_id END) as overdue_tasks,
    COUNT(DISTINCT pl.log_id) as total_progress_logs
FROM users u
LEFT JOIN habits h ON u.user_id = h.user_id
LEFT JOIN tasks t ON u.user_id = t.user_id
LEFT JOIN progress_log pl ON u.user_id = pl.user_id
GROUP BY u.user_id, u.full_name, u.email;

-- View for habit progress summary
CREATE OR REPLACE VIEW habit_progress_summary AS
SELECT 
    h.habit_id,
    h.user_id,
    h.habit_name,
    h.target_value,
    h.unit,
    h.is_active,
    COUNT(pl.log_id) as total_logs,
    MAX(pl.log_date) as last_progress_date,
    AVG(pl.actual_value) as avg_progress,
    SUM(pl.actual_value) as total_progress
FROM habits h
LEFT JOIN progress_log pl ON h.habit_id = pl.habit_id
GROUP BY h.habit_id, h.user_id, h.habit_name, h.target_value, h.unit, h.is_active;

-- ============================================================================
-- COMMENTS
-- ============================================================================

COMMENT ON TABLE users IS 'Stores user account information';
COMMENT ON TABLE habits IS 'Stores user habits and goals';
COMMENT ON TABLE tasks IS 'Stores user tasks and to-dos';
COMMENT ON TABLE progress_log IS 'Stores daily progress tracking for habits';

COMMENT ON COLUMN users.password_hash IS 'Hashed password (never store plain text)';
COMMENT ON COLUMN habits.target_value IS 'Target value to achieve for the habit';
COMMENT ON COLUMN habits.unit IS 'Unit of measurement for the habit';
COMMENT ON COLUMN tasks.priority IS 'Task priority level';
COMMENT ON COLUMN progress_log.actual_value IS 'Actual value achieved on the log date';
