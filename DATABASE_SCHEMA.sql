-- HelpNest Database Schema
-- This SQL file contains the complete database schema for HelpNest

-- Users Table
CREATE TABLE users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    age INTEGER NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    phone VARCHAR(15) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(10) NOT NULL CHECK(role IN ('elderly', 'volunteer', 'admin')),
    location VARCHAR(255),
    latitude FLOAT,
    longitude FLOAT,
    verified BOOLEAN DEFAULT 0,
    points INTEGER DEFAULT 0,
    id_document_path VARCHAR(255),
    profile_image VARCHAR(255),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_login DATETIME,
    is_active BOOLEAN DEFAULT 1
);

-- Help Requests Table
CREATE TABLE help_requests (
    request_id INTEGER PRIMARY KEY AUTOINCREMENT,
    elderly_id INTEGER NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    category VARCHAR(50),
    location VARCHAR(255) NOT NULL,
    latitude FLOAT,
    longitude FLOAT,
    distance_limit FLOAT DEFAULT 10.0,
    status VARCHAR(20) DEFAULT 'open' CHECK(status IN ('open', 'assigned', 'in_progress', 'completed', 'cancelled')),
    assigned_to INTEGER,
    posted_on DATETIME DEFAULT CURRENT_TIMESTAMP,
    scheduled_date DATE,
    scheduled_time TIME,
    completed_on DATETIME,
    is_emergency BOOLEAN DEFAULT 0,
    points_awarded INTEGER DEFAULT 100,
    FOREIGN KEY (elderly_id) REFERENCES users(user_id),
    FOREIGN KEY (assigned_to) REFERENCES users(user_id)
);

-- Reviews Table
CREATE TABLE reviews (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id INTEGER NOT NULL,
    volunteer_id INTEGER NOT NULL,
    reviewer_id INTEGER NOT NULL,
    rating INTEGER NOT NULL CHECK(rating >= 1 AND rating <= 5),
    feedback TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (request_id) REFERENCES help_requests(request_id),
    FOREIGN KEY (volunteer_id) REFERENCES users(user_id),
    FOREIGN KEY (reviewer_id) REFERENCES users(user_id)
);

-- Rewards Table
CREATE TABLE rewards (
    reward_id INTEGER PRIMARY KEY AUTOINCREMENT,
    volunteer_id INTEGER NOT NULL,
    points INTEGER NOT NULL,
    transaction_type VARCHAR(20) NOT NULL CHECK(transaction_type IN ('earned', 'redeemed', 'bonus')),
    description VARCHAR(255),
    redeemed BOOLEAN DEFAULT 0,
    redemption_amount FLOAT,
    redemption_method VARCHAR(50),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    redeemed_on DATETIME,
    status VARCHAR(20) DEFAULT 'pending' CHECK(status IN ('pending', 'approved', 'rejected', 'completed')),
    FOREIGN KEY (volunteer_id) REFERENCES users(user_id)
);

-- Complaints Table
CREATE TABLE complaints (
    complaint_id INTEGER PRIMARY KEY AUTOINCREMENT,
    raised_by INTEGER NOT NULL,
    against_user INTEGER,
    request_id INTEGER,
    message TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'open' CHECK(status IN ('open', 'under_review', 'resolved', 'closed')),
    admin_notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    resolved_at DATETIME,
    FOREIGN KEY (raised_by) REFERENCES users(user_id),
    FOREIGN KEY (against_user) REFERENCES users(user_id),
    FOREIGN KEY (request_id) REFERENCES help_requests(request_id)
);

-- Messages Table
CREATE TABLE messages (
    message_id INTEGER PRIMARY KEY AUTOINCREMENT,
    sender_id INTEGER NOT NULL,
    receiver_id INTEGER NOT NULL,
    request_id INTEGER,
    message_text TEXT NOT NULL,
    is_read BOOLEAN DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sender_id) REFERENCES users(user_id),
    FOREIGN KEY (receiver_id) REFERENCES users(user_id),
    FOREIGN KEY (request_id) REFERENCES help_requests(request_id)
);

-- Notifications Table
CREATE TABLE notifications (
    notification_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    notification_type VARCHAR(50),
    is_read BOOLEAN DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- Badges Table
CREATE TABLE badges (
    badge_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    icon VARCHAR(255),
    criteria VARCHAR(255)
);

-- User Badges Table (Association)
CREATE TABLE user_badges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    badge_id INTEGER NOT NULL,
    earned_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (badge_id) REFERENCES badges(badge_id)
);

-- Indexes for Performance
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_help_requests_status ON help_requests(status);
CREATE INDEX idx_help_requests_elderly ON help_requests(elderly_id);
CREATE INDEX idx_help_requests_volunteer ON help_requests(assigned_to);
CREATE INDEX idx_messages_sender ON messages(sender_id);
CREATE INDEX idx_messages_receiver ON messages(receiver_id);
CREATE INDEX idx_notifications_user ON notifications(user_id);

-- Sample Data (Optional)
-- Insert default admin
INSERT INTO users (name, age, email, phone, password_hash, role, verified, is_active)
VALUES ('Admin', 30, 'admin@helpnest.com', '0000000000', 'pbkdf2:sha256:...', 'admin', 1, 1);

-- Insert sample badges
INSERT INTO badges (name, description, criteria) VALUES
('First Task', 'Complete your first task', 'complete_1_task'),
('Helper Hero', 'Complete 10 tasks', 'complete_10_tasks'),
('Super Volunteer', 'Complete 50 tasks', 'complete_50_tasks'),
('Five Star Helper', 'Maintain 5-star average rating', '5_star_rating'),
('Community Champion', 'Complete 100 tasks', 'complete_100_tasks');
