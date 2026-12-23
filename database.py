"""
Database connection, validation, and CRUD operations for the
College Club and Membership Management System.
"""

from datetime import date, datetime
import os
import re
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

# Load environment variables from .env file if present
load_dotenv()

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def get_connection():
    """Create and return a new MySQL database connection."""
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "college_club_db"),
    )


def _format_db_error(err: Error) -> str:
    """Convert MySQL error codes into beginner-friendly messages."""
    errno = getattr(err, "errno", None)
    msg = str(err)

    if errno == 1062:
        if "uq_student_email" in msg or "email" in msg.lower():
            return "A student with this email address already exists."
        if "uq_club_name" in msg or "club_name" in msg.lower():
            return "A club with this name already exists."
        if "uq_student_club" in msg:
            return "This student is already a member of the selected club."
        if "uq_student_event" in msg:
            return "This student is already registered for the selected event."
        return "Duplicate entry: this record already exists."

    if errno == 1451:
        return (
            "Cannot delete this record because related records depend on it "
            "(for example, existing memberships, events, or registrations). "
            "Remove those dependent records first."
        )

    if errno == 1452:
        return "The referenced student, club, or event does not exist."

    if errno == 1049:
        return "Database 'college_club_db' was not found. Please run sql/schema.sql first."

    if errno == 1045:
        return "MySQL access denied. Please verify DB_USER and DB_PASSWORD in your .env file."

    if errno == 2003:
        return "Unable to connect to the MySQL server. Ensure MySQL is running and check DB_HOST/DB_PORT."

    return f"Database error: {err.msg if hasattr(err, 'msg') else msg}"


def _fetch_all(query: str, params=None):
    """Execute a SELECT query and return (True, rows) or (False, error_message)."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        rows = cursor.fetchall()
        return True, rows
    except Error as err:
        return False, _format_db_error(err)
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None and conn.is_connected():
            conn.close()


def _fetch_one(query: str, params=None):
    """Execute a SELECT query returning a single row."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        row = cursor.fetchone()
        return True, row
    except Error as err:
        return False, _format_db_error(err)
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None and conn.is_connected():
            conn.close()


def _execute_write(query: str, params=None, success_msg: str = "Saved successfully."):
    """Execute an INSERT, UPDATE, or DELETE inside a transaction."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        conn.start_transaction()
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        conn.commit()
        return True, success_msg
    except Error as err:
        if conn is not None and conn.is_connected():
            conn.rollback()
        return False, _format_db_error(err)
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None and conn.is_connected():
            conn.close()


# ============================================================
# Validation Helpers
# ============================================================

def validate_required_text(value: str, field_name: str) -> tuple[bool, str]:
    """Ensure a text field is not empty or whitespace-only."""
    if value is None or not str(value).strip():
        return False, f"{field_name} cannot be empty."
    return True, ""


def validate_email(email: str) -> tuple[bool, str]:
    """Validate email presence and format."""
    ok, msg = validate_required_text(email, "Email")
    if not ok:
        return False, msg
    if not EMAIL_REGEX.match(email.strip()):
        return False, "Please enter a valid email address (e.g., name@college.edu)."
    return True, ""


def parse_valid_date(value, field_name: str = "Date") -> tuple[bool, date | str]:
    """Validate and convert a date or YYYY-MM-DD string into a date object."""
    if isinstance(value, datetime):
        return True, value.date()
    if isinstance(value, date):
        return True, value
    if isinstance(value, str) and value.strip():
        try:
            parsed = datetime.strptime(value.strip(), "%Y-%m-%d").date()
            return True, parsed
        except ValueError:
            return False, f"{field_name} must be a valid date in YYYY-MM-DD format."
    return False, f"{field_name} is required and must be a valid date."


# ============================================================
# Connection & Dashboard Queries
# ============================================================

def check_connection() -> tuple[bool, str]:
    """Verify database connectivity and required tables."""
    ok, row = _fetch_one("SELECT DATABASE() AS db_name;")
    if not ok:
        return False, row
    return True, f"Connected to MySQL database `{row['db_name']}`."


def get_dashboard_stats() -> tuple[bool, dict | str]:
    """Fetch real aggregate counts from MySQL for the Dashboard."""
    query = """
        SELECT
            (SELECT COUNT(*) FROM STUDENT) AS total_students,
            (SELECT COUNT(*) FROM CLUB) AS total_clubs,
            (SELECT COUNT(*) FROM MEMBERSHIP) AS total_memberships,
            (SELECT COUNT(*) FROM EVENT) AS total_events;
    """
    return _fetch_one(query)


def get_club_member_counts():
    """Return member count per club using LEFT JOIN and GROUP BY."""
    query = """
        SELECT
            c.club_id,
            c.club_name,
            COUNT(m.membership_id) AS member_count
        FROM CLUB c
        LEFT JOIN MEMBERSHIP m ON c.club_id = m.club_id
        GROUP BY c.club_id, c.club_name
        ORDER BY member_count DESC, c.club_name ASC;
    """
    return _fetch_all(query)


def get_event_registration_counts():
    """Return registration count per event using INNER/LEFT JOIN and GROUP BY."""
    query = """
        SELECT
            e.event_id,
            e.event_name,
            c.club_name,
            e.event_date,
            e.venue,
            COUNT(er.registration_id) AS registration_count
        FROM EVENT e
        INNER JOIN CLUB c ON e.club_id = c.club_id
        LEFT JOIN EVENT_REGISTRATION er ON e.event_id = er.event_id
        GROUP BY e.event_id, e.event_name, c.club_name, e.event_date, e.venue
        ORDER BY e.event_date ASC;
    """
    return _fetch_all(query)


# ============================================================
# A. Student Management
# ============================================================

def get_all_students(search_term: str = ""):
    """Fetch all students or filter by name or student_id."""
    term = (search_term or "").strip()
    if not term:
        return _fetch_all(
            "SELECT student_id, name, email, department FROM STUDENT ORDER BY student_id ASC;"
        )

    if term.isdigit():
        return _fetch_all(
            """
            SELECT student_id, name, email, department
            FROM STUDENT
            WHERE student_id = %s OR name LIKE %s
            ORDER BY student_id ASC;
            """,
            (int(term), f"%{term}%"),
        )

    return _fetch_all(
        """
        SELECT student_id, name, email, department
        FROM STUDENT
        WHERE name LIKE %s
        ORDER BY student_id ASC;
        """,
        (f"%{term}%",),
    )


def add_student(name: str, email: str, department: str) -> tuple[bool, str]:
    """Validate and insert a new student."""
    for ok, msg in (
        validate_required_text(name, "Student name"),
        validate_email(email),
        validate_required_text(department, "Department"),
    ):
        if not ok:
            return False, msg

    query = "INSERT INTO STUDENT (name, email, department) VALUES (%s, %s, %s);"
    return _execute_write(
        query,
        (name.strip(), email.strip().lower(), department.strip()),
        f"Student '{name.strip()}' added successfully.",
    )


def update_student(student_id: int, name: str, email: str, department: str) -> tuple[bool, str]:
    """Validate and update an existing student's details."""
    for ok, msg in (
        validate_required_text(name, "Student name"),
        validate_email(email),
        validate_required_text(department, "Department"),
    ):
        if not ok:
            return False, msg

    query = """
        UPDATE STUDENT
        SET name = %s, email = %s, department = %s
        WHERE student_id = %s;
    """
    return _execute_write(
        query,
        (name.strip(), email.strip().lower(), department.strip(), int(student_id)),
        f"Student ID {student_id} updated successfully.",
    )


def delete_student(student_id: int) -> tuple[bool, str]:
    """Delete a student by ID (blocked by FK if memberships or registrations exist)."""
    query = "DELETE FROM STUDENT WHERE student_id = %s;"
    return _execute_write(
        query,
        (int(student_id),),
        f"Student ID {student_id} deleted successfully.",
    )


# ============================================================
# B. Club Management
# ============================================================

def get_all_clubs(search_term: str = ""):
    """Fetch all clubs or search by club name, description, or ID."""
    term = (search_term or "").strip()
    if not term:
        return _fetch_all(
            "SELECT club_id, club_name, description FROM CLUB ORDER BY club_id ASC;"
        )

    if term.isdigit():
        return _fetch_all(
            """
            SELECT club_id, club_name, description
            FROM CLUB
            WHERE club_id = %s OR club_name LIKE %s OR description LIKE %s
            ORDER BY club_id ASC;
            """,
            (int(term), f"%{term}%", f"%{term}%"),
        )

    return _fetch_all(
        """
        SELECT club_id, club_name, description
        FROM CLUB
        WHERE club_name LIKE %s OR description LIKE %s
        ORDER BY club_id ASC;
        """,
        (f"%{term}%", f"%{term}%"),
    )


def add_club(club_name: str, description: str) -> tuple[bool, str]:
    """Validate and insert a new club."""
    ok, msg = validate_required_text(club_name, "Club name")
    if not ok:
        return False, msg

    query = "INSERT INTO CLUB (club_name, description) VALUES (%s, %s);"
    return _execute_write(
        query,
        (club_name.strip(), (description or "").strip()),
        f"Club '{club_name.strip()}' added successfully.",
    )


def update_club(club_id: int, club_name: str, description: str) -> tuple[bool, str]:
    """Validate and update an existing club."""
    ok, msg = validate_required_text(club_name, "Club name")
    if not ok:
        return False, msg

    query = """
        UPDATE CLUB
        SET club_name = %s, description = %s
        WHERE club_id = %s;
    """
    return _execute_write(
        query,
        (club_name.strip(), (description or "").strip(), int(club_id)),
        f"Club ID {club_id} updated successfully.",
    )


def delete_club(club_id: int) -> tuple[bool, str]:
    """Delete a club by ID (blocked by FK if memberships or events exist)."""
    query = "DELETE FROM CLUB WHERE club_id = %s;"
    return _execute_write(
        query,
        (int(club_id),),
        f"Club ID {club_id} deleted successfully.",
    )


# ============================================================
# C. Membership Management
# ============================================================

def get_all_memberships():
    """Fetch all memberships joined with student and club details."""
    query = """
        SELECT
            m.membership_id,
            s.student_id,
            s.name AS student_name,
            s.department,
            c.club_id,
            c.club_name,
            m.join_date
        FROM MEMBERSHIP m
        INNER JOIN STUDENT s ON m.student_id = s.student_id
        INNER JOIN CLUB c ON m.club_id = c.club_id
        ORDER BY m.membership_id ASC;
    """
    return _fetch_all(query)


def get_members_by_club(club_id: int):
    """Fetch all students belonging to a specific club."""
    query = """
        SELECT
            m.membership_id,
            s.student_id,
            s.name AS student_name,
            s.email,
            s.department,
            m.join_date
        FROM MEMBERSHIP m
        INNER JOIN STUDENT s ON m.student_id = s.student_id
        WHERE m.club_id = %s
        ORDER BY s.name ASC;
    """
    return _fetch_all(query, (int(club_id),))


def get_clubs_by_student(student_id: int):
    """Fetch all clubs joined by a specific student."""
    query = """
        SELECT
            m.membership_id,
            c.club_id,
            c.club_name,
            c.description,
            m.join_date
        FROM MEMBERSHIP m
        INNER JOIN CLUB c ON m.club_id = c.club_id
        WHERE m.student_id = %s
        ORDER BY c.club_name ASC;
    """
    return _fetch_all(query, (int(student_id),))


def add_membership(student_id: int, club_id: int, join_date) -> tuple[bool, str]:
    """Register a student into a club while preventing duplicates."""
    ok, valid_date = parse_valid_date(join_date, "Join date")
    if not ok:
        return False, valid_date

    query = "INSERT INTO MEMBERSHIP (student_id, club_id, join_date) VALUES (%s, %s, %s);"
    return _execute_write(
        query,
        (int(student_id), int(club_id), valid_date),
        "Student registered into club successfully.",
    )


def delete_membership(membership_id: int) -> tuple[bool, str]:
    """Remove a club membership by ID."""
    query = "DELETE FROM MEMBERSHIP WHERE membership_id = %s;"
    return _execute_write(
        query,
        (int(membership_id),),
        f"Membership ID {membership_id} removed successfully.",
    )


# ============================================================
# D. Event Management
# ============================================================

def get_all_events(club_id: int | None = None):
    """Fetch all events, optionally filtered by club_id."""
    base_query = """
        SELECT
            e.event_id,
            e.club_id,
            c.club_name,
            e.event_name,
            e.event_date,
            e.venue
        FROM EVENT e
        INNER JOIN CLUB c ON e.club_id = c.club_id
    """
    if club_id is not None:
        return _fetch_all(
            base_query + " WHERE e.club_id = %s ORDER BY e.event_date ASC;",
            (int(club_id),),
        )
    return _fetch_all(base_query + " ORDER BY e.event_date ASC;")


def add_event(club_id: int, event_name: str, event_date, venue: str) -> tuple[bool, str]:
    """Validate and create a new club event."""
    for ok, msg in (
        validate_required_text(event_name, "Event name"),
        validate_required_text(venue, "Venue"),
    ):
        if not ok:
            return False, msg

    ok, valid_date = parse_valid_date(event_date, "Event date")
    if not ok:
        return False, valid_date

    query = """
        INSERT INTO EVENT (club_id, event_name, event_date, venue)
        VALUES (%s, %s, %s, %s);
    """
    return _execute_write(
        query,
        (int(club_id), event_name.strip(), valid_date, venue.strip()),
        f"Event '{event_name.strip()}' created successfully.",
    )


def update_event(event_id: int, club_id: int, event_name: str, event_date, venue: str) -> tuple[bool, str]:
    """Validate and update an existing event."""
    for ok, msg in (
        validate_required_text(event_name, "Event name"),
        validate_required_text(venue, "Venue"),
    ):
        if not ok:
            return False, msg

    ok, valid_date = parse_valid_date(event_date, "Event date")
    if not ok:
        return False, valid_date

    query = """
        UPDATE EVENT
        SET club_id = %s, event_name = %s, event_date = %s, venue = %s
        WHERE event_id = %s;
    """
    return _execute_write(
        query,
        (int(club_id), event_name.strip(), valid_date, venue.strip(), int(event_id)),
        f"Event ID {event_id} updated successfully.",
    )


def delete_event(event_id: int) -> tuple[bool, str]:
    """Delete an event by ID (blocked by FK if registrations exist)."""
    query = "DELETE FROM EVENT WHERE event_id = %s;"
    return _execute_write(
        query,
        (int(event_id),),
        f"Event ID {event_id} deleted successfully.",
    )


# ============================================================
# E. Event Registration Management
# ============================================================

def get_all_registrations():
    """Fetch all event registrations with student, event, and club details."""
    query = """
        SELECT
            er.registration_id,
            s.student_id,
            s.name AS student_name,
            e.event_id,
            e.event_name,
            c.club_name,
            e.event_date,
            er.registration_date
        FROM EVENT_REGISTRATION er
        INNER JOIN STUDENT s ON er.student_id = s.student_id
        INNER JOIN EVENT e ON er.event_id = e.event_id
        INNER JOIN CLUB c ON e.club_id = c.club_id
        ORDER BY er.registration_id ASC;
    """
    return _fetch_all(query)


def get_registrations_by_event(event_id: int):
    """Fetch all students registered for a specific event."""
    query = """
        SELECT
            er.registration_id,
            s.student_id,
            s.name AS student_name,
            s.email,
            s.department,
            er.registration_date
        FROM EVENT_REGISTRATION er
        INNER JOIN STUDENT s ON er.student_id = s.student_id
        WHERE er.event_id = %s
        ORDER BY s.name ASC;
    """
    return _fetch_all(query, (int(event_id),))


def get_registrations_by_student(student_id: int):
    """Fetch all events registered by a specific student."""
    query = """
        SELECT
            er.registration_id,
            e.event_id,
            e.event_name,
            c.club_name,
            e.event_date,
            e.venue,
            er.registration_date
        FROM EVENT_REGISTRATION er
        INNER JOIN EVENT e ON er.event_id = e.event_id
        INNER JOIN CLUB c ON e.club_id = c.club_id
        WHERE er.student_id = %s
        ORDER BY e.event_date ASC;
    """
    return _fetch_all(query, (int(student_id),))


def add_registration(student_id: int, event_id: int, registration_date) -> tuple[bool, str]:
    """Register an existing student for an existing event, preventing duplicates."""
    ok, valid_date = parse_valid_date(registration_date, "Registration date")
    if not ok:
        return False, valid_date

    query = """
        INSERT INTO EVENT_REGISTRATION (student_id, event_id, registration_date)
        VALUES (%s, %s, %s);
    """
    return _execute_write(
        query,
        (int(student_id), int(event_id), valid_date),
        "Student registered for event successfully.",
    )


def delete_registration(registration_id: int) -> tuple[bool, str]:
    """Cancel an event registration by ID."""
    query = "DELETE FROM EVENT_REGISTRATION WHERE registration_id = %s;"
    return _execute_write(
        query,
        (int(registration_id),),
        f"Registration ID {registration_id} cancelled successfully.",
    )
