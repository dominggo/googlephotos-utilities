-- Google Photos Utilities Activity Tracking Database Schema
-- This schema tracks all activities performed by the Google Photos utilities

-- Create database (optional - uncomment if needed)
-- CREATE DATABASE IF NOT EXISTS googlephotos_tracker;
-- USE googlephotos_tracker;

-- Activity log table
CREATE TABLE IF NOT EXISTS activity_log (
    id INT AUTO_INCREMENT PRIMARY KEY,
    hostname VARCHAR(255) NOT NULL,
    action VARCHAR(100) NOT NULL,
    details TEXT,
    action_datetime DATETIME NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_hostname (hostname),
    INDEX idx_action (action),
    INDEX idx_action_datetime (action_datetime)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Summary view for activity statistics
CREATE OR REPLACE VIEW activity_summary AS
SELECT
    hostname,
    action,
    COUNT(*) as action_count,
    MIN(action_datetime) as first_occurrence,
    MAX(action_datetime) as last_occurrence
FROM activity_log
GROUP BY hostname, action
ORDER BY last_occurrence DESC;

-- View for recent activities (last 24 hours)
CREATE OR REPLACE VIEW recent_activities AS
SELECT
    id,
    hostname,
    action,
    details,
    action_datetime
FROM activity_log
WHERE action_datetime >= DATE_SUB(NOW(), INTERVAL 24 HOUR)
ORDER BY action_datetime DESC;

-- View for activity counts by hostname
CREATE OR REPLACE VIEW hostname_activity_summary AS
SELECT
    hostname,
    COUNT(*) as total_actions,
    COUNT(DISTINCT action) as unique_actions,
    MIN(action_datetime) as first_action,
    MAX(action_datetime) as last_action
FROM activity_log
GROUP BY hostname
ORDER BY total_actions DESC;
