"""
宿舍管理系统数据库设计
"""
-- 创建数据库
CREATE DATABASE IF NOT EXISTS dormitory_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE dormitory_management;

-- 管理员表
CREATE TABLE admin (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    real_name VARCHAR(50),
    email VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 宿舍楼表
CREATE TABLE building (
    id INT PRIMARY KEY AUTO_INCREMENT,
    building_name VARCHAR(100) NOT NULL,
    building_number INT UNIQUE NOT NULL,
    floors INT NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 宿舍房间表
CREATE TABLE room (
    id INT PRIMARY KEY AUTO_INCREMENT,
    building_id INT NOT NULL,
    room_number VARCHAR(20) NOT NULL,
    floor_number INT NOT NULL,
    capacity INT NOT NULL DEFAULT 4,
    current_occupancy INT NOT NULL DEFAULT 0,
    room_type ENUM('standard', 'deluxe', 'single') DEFAULT 'standard',
    status ENUM('available', 'full', 'maintenance') DEFAULT 'available',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (building_id) REFERENCES building(id),
    UNIQUE KEY unique_room (building_id, room_number)
);

-- 学生表
CREATE TABLE student (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(50) NOT NULL,
    gender ENUM('male', 'female') NOT NULL,
    college VARCHAR(100),
    major VARCHAR(100),
    grade VARCHAR(20),
    phone VARCHAR(20),
    email VARCHAR(100),
    emergency_contact VARCHAR(50),
    emergency_phone VARCHAR(20),
    status ENUM('active', 'graduated', 'transferred', 'suspended') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 住宿记录表
CREATE TABLE accommodation (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL,
    room_id INT NOT NULL,
    check_in_date DATE NOT NULL,
    check_out_date DATE NULL,
    status ENUM('current', 'history') DEFAULT 'current',
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES student(id),
    FOREIGN KEY (room_id) REFERENCES room(id),
    UNIQUE KEY unique_current_accommodation (student_id, status),
    INDEX idx_room_status (room_id, status)
);

-- 访客登记表
CREATE TABLE visitor (
    id INT PRIMARY KEY AUTO_INCREMENT,
    visitor_name VARCHAR(50) NOT NULL,
    visitor_phone VARCHAR(20),
    visit_purpose VARCHAR(100),
    visit_date DATE NOT NULL,
    visit_time TIME NOT NULL,
    leave_time TIME,
    student_visited_id INT NOT NULL,
    room_id INT NOT NULL,
    id_card VARCHAR(50),
    remarks TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_visited_id) REFERENCES student(id),
    FOREIGN KEY (room_id) REFERENCES room(id)
);

-- 维修报告表
CREATE TABLE maintenance (
    id INT PRIMARY KEY AUTO_INCREMENT,
    room_id INT NOT NULL,
    problem_description TEXT NOT NULL,
    priority ENUM('low', 'medium', 'high', 'urgent') DEFAULT 'medium',
    status ENUM('reported', 'assigned', 'in_progress', 'completed', 'cancelled') DEFAULT 'reported',
    reported_by VARCHAR(100) NOT NULL,
    assigned_to VARCHAR(100),
    completion_date DATE,
    cost DECIMAL(10, 2),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (room_id) REFERENCES room(id)
);

-- 费用管理表
CREATE TABLE fee (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL,
    fee_type ENUM('accommodation', 'utility', 'security', 'other') NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    due_date DATE NOT NULL,
    paid_date DATE NULL,
    status ENUM('pending', 'paid', 'overdue', 'waived') DEFAULT 'pending',
    payment_method ENUM('cash', 'card', 'transfer', 'other'),
    remarks TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES student(id)
);

-- 通知公告表
CREATE TABLE announcement (
    id INT PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    type ENUM('general', 'urgent', 'maintenance', 'event') DEFAULT 'general',
    priority ENUM('low', 'medium', 'high') DEFAULT 'medium',
    target_audience ENUM('all', 'students', 'administrators') DEFAULT 'all',
    created_by VARCHAR(100) NOT NULL,
    published_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NULL,
    status ENUM('draft', 'published', 'archived') DEFAULT 'draft'
);

-- 插入初始管理员账户 (密码: admin123)
INSERT INTO admin (username, password, real_name, email) 
VALUES ('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewAhdcU3j8H/.2n6', '系统管理员', 'admin@dormitory.com');

-- 插入示例宿舍楼数据
INSERT INTO building (building_name, building_number, floors, description) VALUES
('A栋宿舍楼', 1, 6, '男生宿舍楼'),
('B栋宿舍楼', 2, 6, '女生宿舍楼'),
('C栋宿舍楼', 3, 4, '混合宿舍楼');

-- 插入示例房间数据
INSERT INTO room (building_id, room_number, floor_number, capacity, current_occupancy, room_type, status) VALUES
(1, 'A101', 1, 4, 3, 'standard', 'available'),
(1, 'A102', 1, 4, 4, 'standard', 'full'),
(1, 'A201', 2, 4, 2, 'standard', 'available'),
(2, 'B101', 1, 4, 3, 'standard', 'available'),
(2, 'B102', 1, 2, 1, 'single', 'available'),
(3, 'C101', 1, 4, 4, 'deluxe', 'full');