-- ============================================================
-- College Club and Membership Management System
-- Database Schema (MySQL)
-- ============================================================

CREATE DATABASE IF NOT EXISTS college_club_db;
USE college_club_db;

-- Drop tables in reverse dependency order for clean re-creation
DROP TABLE IF EXISTS EVENT_REGISTRATION;
DROP TABLE IF EXISTS EVENT;
DROP TABLE IF EXISTS MEMBERSHIP;
DROP TABLE IF EXISTS CLUB;
DROP TABLE IF EXISTS STUDENT;

-- 1. STUDENT Table
CREATE TABLE STUDENT (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL,
    department VARCHAR(100) NOT NULL,
    CONSTRAINT uq_student_email UNIQUE (email)
) ENGINE=InnoDB;

-- 2. CLUB Table
CREATE TABLE CLUB (
    club_id INT AUTO_INCREMENT PRIMARY KEY,
    club_name VARCHAR(100) NOT NULL,
    description TEXT,
    CONSTRAINT uq_club_name UNIQUE (club_name)
) ENGINE=InnoDB;

-- 3. MEMBERSHIP Table (Junction table for Student <-> Club M:N relationship)
CREATE TABLE MEMBERSHIP (
    membership_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    club_id INT NOT NULL,
    join_date DATE NOT NULL,
    CONSTRAINT fk_membership_student
        FOREIGN KEY (student_id) REFERENCES STUDENT(student_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_membership_club
        FOREIGN KEY (club_id) REFERENCES CLUB(club_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT uq_student_club UNIQUE (student_id, club_id)
) ENGINE=InnoDB;

-- 4. EVENT Table (1:M relationship with CLUB)
CREATE TABLE EVENT (
    event_id INT AUTO_INCREMENT PRIMARY KEY,
    club_id INT NOT NULL,
    event_name VARCHAR(150) NOT NULL,
    event_date DATE NOT NULL,
    venue VARCHAR(150) NOT NULL,
    CONSTRAINT fk_event_club
        FOREIGN KEY (club_id) REFERENCES CLUB(club_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
) ENGINE=InnoDB;

-- 5. EVENT_REGISTRATION Table (Junction table for Student <-> Event M:N relationship)
CREATE TABLE EVENT_REGISTRATION (
    registration_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    event_id INT NOT NULL,
    registration_date DATE NOT NULL,
    CONSTRAINT fk_registration_student
        FOREIGN KEY (student_id) REFERENCES STUDENT(student_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_registration_event
        FOREIGN KEY (event_id) REFERENCES EVENT(event_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT uq_student_event UNIQUE (student_id, event_id)
) ENGINE=InnoDB;
