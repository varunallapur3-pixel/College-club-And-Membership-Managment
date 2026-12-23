# Campus Clubs – College Club and Membership Management System

## 1. Project Introduction

**Campus Clubs** is a beginner-friendly, relational database-driven web application built with **Python**, **Streamlit**, and **MySQL**. It is designed for a small college environment to manage students, campus clubs, student club memberships, club events, and student event registrations.

## 2. Project Objectives

- Demonstrate core Relational Database Management System (RDBMS) concepts in a practical, easy-to-explain academic project.
- Maintain strict data integrity using Primary Keys, Foreign Keys (`ON DELETE RESTRICT`), `NOT NULL`, `UNIQUE`, and composite `UNIQUE` constraints.
- Provide a clean, intuitive web interface for performing full CRUD (Create, Read, Update, Delete) operations, relational lookups, and real-time dashboard analytics.
- Use parameterized SQL queries and explicit transaction management (`COMMIT` / `ROLLBACK`) to ensure security and reliability.

## 3. Technology Stack

| Layer | Technology |
| :--- | :--- |
| Frontend | Streamlit |
| Backend | Python 3.10+ |
| Database | MySQL 8.x |
| DB Connectivity | `mysql-connector-python` |
| Config Management | `python-dotenv` |
| Tabular Display | `pandas` |

## 4. Database Schema & ER Diagram

The database is named `college_club_db` and consists of **five** normalized tables.

### Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    STUDENT ||--o{ MEMBERSHIP : "joins"
    CLUB ||--o{ MEMBERSHIP : "has"
    CLUB ||--o{ EVENT : "organizes"
    STUDENT ||--o{ EVENT_REGISTRATION : "registers_for"
    EVENT ||--o{ EVENT_REGISTRATION : "receives"

    STUDENT {
        int student_id PK
        varchar name
        varchar email UK
        varchar department
    }

    CLUB {
        int club_id PK
        varchar club_name UK
        text description
    }

    MEMBERSHIP {
        int membership_id PK
        int student_id FK
        int club_id FK
        date join_date
    }

    EVENT {
        int event_id PK
        int club_id FK
        varchar event_name
        date event_date
        varchar venue
    }

    EVENT_REGISTRATION {
        int registration_id PK
        int student_id FK
        int event_id FK
        date registration_date
    }
```

### Table Descriptions

1. **`STUDENT`**: Stores registered student details (`student_id` PK, `name`, `email` UNIQUE, `department`).
2. **`CLUB`**: Stores campus clubs (`club_id` PK, `club_name` UNIQUE, `description`).
3. **`MEMBERSHIP`**: Junction table resolving the Many-to-Many relationship between `STUDENT` and `CLUB` (`membership_id` PK, `student_id` FK, `club_id` FK, `join_date`, composite `UNIQUE (student_id, club_id)`).
4. **`EVENT`**: Stores events organized by clubs (`event_id` PK, `club_id` FK, `event_name`, `event_date`, `venue`).
5. **`EVENT_REGISTRATION`**: Junction table resolving the Many-to-Many relationship between `STUDENT` and `EVENT` (`registration_id` PK, `student_id` FK, `event_id` FK, `registration_date`, composite `UNIQUE (student_id, event_id)`).

All foreign keys use `ON DELETE RESTRICT` and `ON UPDATE CASCADE` so related student, club, or event history is never silently deleted.

## 5. Installation Instructions

1. **Navigate to the project directory:**
   ```bash
   cd college_club_management
   ```

2. **(Optional) Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## 6. MySQL Database Setup

1. Start your MySQL Server (e.g., MySQL Workbench, MySQL Command Line Client, or XAMPP/WAMP).
2. Run the schema script to create `college_club_db` and the 5 tables:
   ```bash
   mysql -u root -p < sql/schema.sql
   ```
3. *(Optional)* Load the sample seed data (10 students, 3 clubs, 10 memberships, 5 events, 10 event registrations):
   ```bash
   mysql -u root -p < sql/sample_data.sql
   ```
4. *(Optional)* Run the demonstration queries in `sql/queries.sql` inside MySQL Workbench or the MySQL CLI to inspect `INNER JOIN`, `LEFT JOIN`, `GROUP BY`, `COUNT()`, DDL, and transaction examples.

## 7. Configure Credentials

1. Copy `.env.example` to `.env`:
   ```bash
   # On Windows (Command Prompt / PowerShell):
   copy .env.example .env
   # On macOS/Linux:
   cp .env.example .env
   ```
2. Open `.env` and update the values with your actual MySQL credentials:
   ```ini
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=your_actual_password
   DB_NAME=college_club_db
   ```
   > **Note:** `.env` is listed in `.gitignore` and must never be committed to version control.

## 8. Run the Application

Start the Streamlit web application from inside `college_club_management/`:

```bash
streamlit run app.py
```

Open the local URL shown in the terminal (typically `http://localhost:8501`) in your browser.

## 9. Screenshots

*(Add screenshots of your running application here after starting Streamlit)*

- **Dashboard**: Real-time counts for Students, Clubs, Memberships, Events, and summary tables.
- **Students / Clubs / Events Pages**: Search, Add, Update, and Delete tabs with confirmation prompts.
- **Memberships / Event Registrations Pages**: Junction views filtered by student, club, or event.

## 10. Features & Limitations

### Features
- Full CRUD for Students, Clubs, and Events.
- Many-to-Many Membership and Event Registration management with duplicate prevention.
- Real-time MySQL aggregate statistics on the Dashboard.
- Input validation (required fields, email format, valid dates) and graceful MySQL error handling.
- Delete confirmation checkboxes and `ON DELETE RESTRICT` referential integrity protection.

### Limitations
- Designed for a small college environment without user login or role-based access control.
- Requires a running MySQL server instance (does not use SQLite).
- No automated email notifications or calendar export.
