-- ============================================================
-- College Club and Membership Management System
-- Sample Seed Data
-- ============================================================

USE college_club_db;

-- Clear existing data in reverse dependency order (optional for fresh seed)
SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE EVENT_REGISTRATION;
TRUNCATE TABLE EVENT;
TRUNCATE TABLE MEMBERSHIP;
TRUNCATE TABLE CLUB;
TRUNCATE TABLE STUDENT;
SET FOREIGN_KEY_CHECKS = 1;

-- 1. Insert 10 Students
INSERT INTO STUDENT (name, email, department) VALUES
('Aarav Sharma', 'aarav.sharma@college.edu', 'Computer Science'),
('Priya Nair', 'priya.nair@college.edu', 'Information Technology'),
('Rohan Verma', 'rohan.verma@college.edu', 'Electronics'),
('Sneha Iyer', 'sneha.iyer@college.edu', 'Computer Science'),
('Kabir Mehta', 'kabir.mehta@college.edu', 'Mechanical Engineering'),
('Ananya Gupta', 'ananya.gupta@college.edu', 'Data Science'),
('Vikram Joshi', 'vikram.joshi@college.edu', 'Civil Engineering'),
('Meera Krishnan', 'meera.krishnan@college.edu', 'Information Technology'),
('Aditya Kulkarni', 'aditya.kulkarni@college.edu', 'Computer Science'),
('Divya Menon', 'divya.menon@college.edu', 'Electronics');

-- 2. Insert 3 Clubs
INSERT INTO CLUB (club_name, description) VALUES
('Coding & AI Club', 'A student community focused on competitive programming, software development, and artificial intelligence projects.'),
('Robotics Society', 'Hands-on club for designing, building, and programming autonomous robots and embedded systems.'),
('Cultural & Arts Forum', 'Promotes music, drama, photography, and fine arts across the college campus.');

-- 3. Insert 8 Memberships (Students 9 and 10 intentionally have no memberships for LEFT JOIN demo)
INSERT INTO MEMBERSHIP (student_id, club_id, join_date) VALUES
(1, 1, '2026-01-15'),
(1, 2, '2026-01-20'),
(2, 1, '2026-01-18'),
(3, 2, '2026-02-01'),
(4, 1, '2026-02-05'),
(4, 3, '2026-02-10'),
(5, 2, '2026-02-12'),
(6, 3, '2026-02-14'),
(7, 3, '2026-02-20'),
(8, 1, '2026-03-01');

-- 4. Insert 5 Events (Event 5 intentionally has no registrations for LEFT JOIN demo)
INSERT INTO EVENT (club_id, event_name, event_date, venue) VALUES
(1, 'Campus Hackathon 2026', '2026-04-10', 'Main Auditorium'),
(1, 'Intro to SQL & Databases Workshop', '2026-04-18', 'CS Lab 2'),
(2, 'Line Follower Bot Challenge', '2026-04-25', 'Robotics Arena'),
(3, 'Annual Photography Exhibition', '2026-05-02', 'Student Activity Center'),
(3, 'Open Mic & Acoustic Night', '2026-05-15', 'Open Air Theatre');

-- 5. Insert Event Registrations
INSERT INTO EVENT_REGISTRATION (student_id, event_id, registration_date) VALUES
(1, 1, '2026-03-20'),
(2, 1, '2026-03-21'),
(4, 1, '2026-03-22'),
(8, 1, '2026-03-23'),
(1, 2, '2026-03-25'),
(6, 2, '2026-03-26'),
(3, 3, '2026-03-28'),
(5, 3, '2026-03-29'),
(4, 4, '2026-04-01'),
(7, 4, '2026-04-02');
