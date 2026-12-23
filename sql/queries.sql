-- ============================================================
-- College Club and Membership Management System
-- Demonstration SQL Queries (DDL, DML, DQL, Joins, Aggregates, Transactions)
-- ============================================================

USE college_club_db;

-- ------------------------------------------------------------
-- SECTION A: DQL & JOIN QUERIES (10+ Meaningful Queries)
-- ------------------------------------------------------------

-- 1. Display all students ordered by name
SELECT student_id, name, email, department
FROM STUDENT
ORDER BY name ASC;

-- 2. Display all clubs ordered by club name
SELECT club_id, club_name, description
FROM CLUB
ORDER BY club_name ASC;

-- 3. Find students belonging to each club (INNER JOIN across 3 tables)
SELECT
    c.club_name,
    s.student_id,
    s.name AS student_name,
    s.department,
    m.join_date
FROM MEMBERSHIP m
INNER JOIN STUDENT s ON m.student_id = s.student_id
INNER JOIN CLUB c ON m.club_id = c.club_id
ORDER BY c.club_name ASC, s.name ASC;

-- 4. Count members in each club (LEFT JOIN + GROUP BY + COUNT)
SELECT
    c.club_id,
    c.club_name,
    COUNT(m.membership_id) AS total_members
FROM CLUB c
LEFT JOIN MEMBERSHIP m ON c.club_id = m.club_id
GROUP BY c.club_id, c.club_name
ORDER BY total_members DESC, c.club_name ASC;

-- 5. Find clubs joined by a particular student (e.g., student_id = 1)
SELECT
    s.name AS student_name,
    c.club_id,
    c.club_name,
    m.join_date
FROM MEMBERSHIP m
INNER JOIN STUDENT s ON m.student_id = s.student_id
INNER JOIN CLUB c ON m.club_id = c.club_id
WHERE s.student_id = 1
ORDER BY m.join_date ASC;

-- 6. Display events organized by each club (INNER JOIN + ORDER BY)
SELECT
    c.club_name,
    e.event_id,
    e.event_name,
    e.event_date,
    e.venue
FROM EVENT e
INNER JOIN CLUB c ON e.club_id = c.club_id
ORDER BY e.event_date ASC;

-- 7. Find registered students for a particular event (e.g., event_id = 1)
SELECT
    e.event_name,
    s.student_id,
    s.name AS student_name,
    s.email,
    s.department,
    er.registration_date
FROM EVENT_REGISTRATION er
INNER JOIN STUDENT s ON er.student_id = s.student_id
INNER JOIN EVENT e ON er.event_id = e.event_id
WHERE e.event_id = 1
ORDER BY er.registration_date ASC;

-- 8. Count registrations per event (LEFT JOIN + GROUP BY + COUNT)
SELECT
    e.event_id,
    e.event_name,
    e.event_date,
    c.club_name,
    COUNT(er.registration_id) AS total_registrations
FROM EVENT e
INNER JOIN CLUB c ON e.club_id = c.club_id
LEFT JOIN EVENT_REGISTRATION er ON e.event_id = er.event_id
GROUP BY e.event_id, e.event_name, e.event_date, c.club_name
ORDER BY total_registrations DESC, e.event_date ASC;

-- 9. Find students who have not joined any club (LEFT JOIN + WHERE IS NULL)
SELECT
    s.student_id,
    s.name,
    s.email,
    s.department
FROM STUDENT s
LEFT JOIN MEMBERSHIP m ON s.student_id = m.student_id
WHERE m.membership_id IS NULL
ORDER BY s.name ASC;

-- 10. Find events with no registrations (LEFT JOIN + WHERE IS NULL)
SELECT
    e.event_id,
    e.event_name,
    e.event_date,
    e.venue,
    c.club_name
FROM EVENT e
INNER JOIN CLUB c ON e.club_id = c.club_id
LEFT JOIN EVENT_REGISTRATION er ON e.event_id = er.event_id
WHERE er.registration_id IS NULL
ORDER BY e.event_date ASC;

-- 11. Bonus: Count total events and total registrations per student
SELECT
    s.student_id,
    s.name,
    COUNT(DISTINCT m.club_id) AS clubs_joined,
    COUNT(DISTINCT er.event_id) AS events_registered
FROM STUDENT s
LEFT JOIN MEMBERSHIP m ON s.student_id = m.student_id
LEFT JOIN EVENT_REGISTRATION er ON s.student_id = er.student_id
GROUP BY s.student_id, s.name
ORDER BY clubs_joined DESC, events_registered DESC;

-- ------------------------------------------------------------
-- SECTION B: DML & TRANSACTION DEMONSTRATION
-- ------------------------------------------------------------

-- 12. Transaction example: Add a student and enroll them in a club atomically
START TRANSACTION;
INSERT INTO STUDENT (name, email, department)
VALUES ('Karan Malhotra', 'karan.malhotra@college.edu', 'Computer Science');
SET @new_student_id = LAST_INSERT_ID();
INSERT INTO MEMBERSHIP (student_id, club_id, join_date)
VALUES (@new_student_id, 1, CURDATE());
COMMIT;

-- Update the student's department
UPDATE STUDENT
SET department = 'Artificial Intelligence'
WHERE email = 'karan.malhotra@college.edu';

-- Clean up the test student (must delete membership first due to ON DELETE RESTRICT)
START TRANSACTION;
DELETE FROM MEMBERSHIP WHERE student_id = @new_student_id;
DELETE FROM STUDENT WHERE student_id = @new_student_id;
COMMIT;

-- ------------------------------------------------------------
-- SECTION C: DDL (CREATE, ALTER, DROP) DEMONSTRATION
-- ------------------------------------------------------------

-- Example DDL lifecycle on a temporary audit table
CREATE TABLE IF NOT EXISTS CLUB_ARCHIVE_LOG (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    club_name VARCHAR(100) NOT NULL
);

ALTER TABLE CLUB_ARCHIVE_LOG
    ADD COLUMN archived_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP;

DROP TABLE IF EXISTS CLUB_ARCHIVE_LOG;
