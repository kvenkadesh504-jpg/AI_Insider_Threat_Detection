-- AI-Based Insider Threat Detection and Smart Recovery System
-- MySQL Schema (optional — only needed if DB_ENGINE=mysql in .env)

CREATE DATABASE IF NOT EXISTS insider_threat_db;
USE insider_threat_db;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    username VARCHAR(80) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('employee', 'admin') DEFAULT 'employee',
    department VARCHAR(80),
    is_blocked BOOLEAN DEFAULT FALSE,
    blocked_reason VARCHAR(255),
    blocked_at DATETIME NULL,
    unblocked_by VARCHAR(120),
    unblocked_at DATETIME NULL,
    unblock_note VARCHAR(255),
    failed_login_count INT DEFAULT 0,
    last_login_at DATETIME NULL,
    last_login_ip VARCHAR(45),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS login_activity (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    ip_address VARCHAR(45),
    browser VARCHAR(80),
    os VARCHAR(80),
    device VARCHAR(80),
    location VARCHAR(120),
    latitude FLOAT,
    longitude FLOAT,
    is_proxy BOOLEAN DEFAULT FALSE,
    login_hour INT,
    day_of_week INT,
    session_duration INT DEFAULT 0,
    request_frequency INT DEFAULT 0,
    failed_attempts_before INT DEFAULT 0,
    risk_score FLOAT DEFAULT 0,
    risk_level VARCHAR(10) DEFAULT 'low',
    risk_reasons TEXT,
    action_taken VARCHAR(30),
    success BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS attack_evidence (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    login_activity_id INT,
    ip_address VARCHAR(45),
    risk_score FLOAT,
    risk_level VARCHAR(10),
    raw_features TEXT,
    risk_reasons TEXT,
    notes TEXT,
    report_path VARCHAR(255),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (login_activity_id) REFERENCES login_activity(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS audit_log (
    id INT AUTO_INCREMENT PRIMARY KEY,
    actor VARCHAR(120),
    action VARCHAR(120),
    target_user_id INT,
    details TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (target_user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS otp_codes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    code_hash VARCHAR(255) NOT NULL,
    expires_at DATETIME NOT NULL,
    is_used BOOLEAN DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX idx_login_activity_user ON login_activity(user_id);
CREATE INDEX idx_login_activity_created ON login_activity(created_at);
CREATE INDEX idx_audit_log_created ON audit_log(created_at);
