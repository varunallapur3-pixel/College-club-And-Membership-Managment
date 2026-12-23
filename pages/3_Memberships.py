"""
Membership Management Page
"""

from datetime import date
import pandas as pd
import streamlit as st
import database as db
import ui_helpers as ui

st.set_page_config(page_title="Memberships | Campus Clubs", page_icon="🤝", layout="wide")

ui.apply_theme()
ui.render_sidebar()
ui.render_page_header(
    "🤝 Membership Management",
    "Enroll students into clubs, inspect club rosters or student memberships, and remove memberships.",
)

if "mem_flash" in st.session_state:
    st.success(st.session_state.pop("mem_flash"))

students_ok, students = db.get_all_students()
clubs_ok, clubs = db.get_all_clubs()

tab_all, tab_add, tab_by_club, tab_by_student, tab_remove = st.tabs(
    [
        "📋 All Memberships",
        "➕ Register Membership",
        "🏛️ Members by Club",
        "👩‍🎓 Clubs by Student",
        "🗑️ Remove Membership",
    ]
)

# 1. All Memberships
with tab_all:
    ok, memberships = db.get_all_memberships()
    if not ok:
        st.error(memberships)
    elif memberships:
        st.caption(f"Total active memberships: {len(memberships)}")
        df = pd.DataFrame(memberships)
        df.columns = [
            "Membership ID",
            "Student ID",
            "Student Name",
            "Department",
            "Club ID",
            "Club Name",
            "Join Date",
        ]
        st.dataframe(df, width="stretch", hide_index=True)
    else:
        st.info("No memberships recorded yet. Use the 'Register Membership' tab to enroll a student.")

# 2. Register a student into a club
with tab_add:
    if not students_ok or not clubs_ok:
        st.error(students if not students_ok else clubs)
    elif not students or not clubs:
        st.info("Both students and clubs must exist before creating a membership.")
    else:
        student_opts = {
            f"{s['student_id']} - {s['name']} ({s['department']})": s["student_id"]
            for s in students
        }
        club_opts = {f"{c['club_id']} - {c['club_name']}": c["club_id"] for c in clubs}

        with st.form("add_membership_form"):
            col1, col2, col3 = st.columns([2, 2, 1])
            with col1:
                s_choice = st.selectbox("Select Student *", list(student_opts.keys()))
            with col2:
                c_choice = st.selectbox("Select Club *", list(club_opts.keys()))
            with col3:
                join_date = st.date_input("Join Date *", value=date.today())

            submitted = st.form_submit_button("Register Membership", type="primary")
            if submitted:
                ok, msg = db.add_membership(
                    student_opts[s_choice], club_opts[c_choice], join_date
                )
                if ok:
                    st.session_state["mem_flash"] = msg
                    st.rerun()
                else:
                    st.error(msg)

# 3. Members belonging to a particular club
with tab_by_club:
    if not clubs_ok:
        st.error(clubs)
    elif not clubs:
        st.info("No clubs available.")
    else:
        club_map = {f"{c['club_id']} - {c['club_name']}": c["club_id"] for c in clubs}
        selected_club = st.selectbox("Select Club", list(club_map.keys()), key="mem_club_filter")
        ok, rows = db.get_members_by_club(club_map[selected_club])
        if not ok:
            st.error(rows)
        elif rows:
            st.caption(f"{len(rows)} member(s) in this club")
            df = pd.DataFrame(rows)
            df.columns = ["Membership ID", "Student ID", "Student Name", "Email", "Department", "Join Date"]
            st.dataframe(df, width="stretch", hide_index=True)
        else:
            st.info("This club has no members yet.")

# 4. Clubs joined by a particular student
with tab_by_student:
    if not students_ok:
        st.error(students)
    elif not students:
        st.info("No students available.")
    else:
        student_map = {f"{s['student_id']} - {s['name']}": s["student_id"] for s in students}
        selected_student = st.selectbox("Select Student", list(student_map.keys()), key="mem_student_filter")
        ok, rows = db.get_clubs_by_student(student_map[selected_student])
        if not ok:
            st.error(rows)
        elif rows:
            st.caption(f"Joined {len(rows)} club(s)")
            df = pd.DataFrame(rows)
            df.columns = ["Membership ID", "Club ID", "Club Name", "Description", "Join Date"]
            st.dataframe(df, width="stretch", hide_index=True)
        else:
            st.info("This student has not joined any clubs yet.")

# 5. Remove a membership
with tab_remove:
    ok, memberships = db.get_all_memberships()
    if not ok:
        st.error(memberships)
    elif not memberships:
        st.info("No memberships available to remove.")
    else:
        mem_map = {
            f"ID {m['membership_id']}: {m['student_name']} → {m['club_name']} (Joined {m['join_date']})": m
            for m in memberships
        }
        selected_mem = st.selectbox("Select Membership to Remove", list(mem_map.keys()))
        mem = mem_map[selected_mem]

        st.warning(
            f"Remove **{mem['student_name']}** from **{mem['club_name']}** "
            f"(Membership ID: {mem['membership_id']})?"
        )
        confirm = st.checkbox("I confirm I want to remove this membership.")
        if st.button("Remove Membership", type="primary", disabled=not confirm):
            ok, msg = db.delete_membership(mem["membership_id"])
            if ok:
                st.session_state["mem_flash"] = msg
                st.rerun()
            else:
                st.error(msg)
