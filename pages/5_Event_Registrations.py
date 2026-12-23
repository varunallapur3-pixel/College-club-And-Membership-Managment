"""
Event Registration Management Page
"""

from datetime import date
import pandas as pd
import streamlit as st
import database as db
import ui_helpers as ui

st.set_page_config(page_title="Event Registrations | Campus Clubs", page_icon="🎟️", layout="wide")

ui.apply_theme()
ui.render_sidebar()
ui.render_page_header(
    "🎟️ Event Registration Management",
    "Register students for campus events, search or filter registrations, and cancel registrations.",
)

if "reg_flash" in st.session_state:
    st.success(st.session_state.pop("reg_flash"))

students_ok, students = db.get_all_students()
events_ok, events = db.get_all_events()

tab_all, tab_add, tab_by_event, tab_by_student, tab_cancel = st.tabs(
    [
        "📋 All Registrations",
        "➕ Register for Event",
        "📅 Students by Event",
        "👩‍🎓 Events by Student",
        "🗑️ Cancel Registration",
    ]
)

# 1. All Event Registrations + Search
with tab_all:
    reg_search = st.text_input(
        "Search Registrations",
        placeholder="Search by student name, event name, or club name...",
    )
    ok, regs = db.get_all_registrations()
    if not ok:
        st.error(regs)
    else:
        term = (reg_search or "").strip().lower()
        if term and regs:
            regs = [
                r for r in regs
                if term in r["student_name"].lower()
                or term in r["event_name"].lower()
                or term in r["club_name"].lower()
            ]
        if regs:
            st.caption(f"Showing {len(regs)} registration(s)")
            df = pd.DataFrame(regs)
            df.columns = [
                "Registration ID",
                "Student ID",
                "Student Name",
                "Event ID",
                "Event Name",
                "Club Name",
                "Event Date",
                "Registration Date",
            ]
            st.dataframe(df, width="stretch", hide_index=True)
        else:
            st.info("No matching event registrations found.")

# 2. Register a student for an event
with tab_add:
    if not students_ok or not events_ok:
        st.error(students if not students_ok else events)
    elif not students or not events:
        st.info("Both students and events must exist before registering.")
    else:
        student_opts = {
            f"{s['student_id']} - {s['name']} ({s['department']})": s["student_id"]
            for s in students
        }
        event_opts = {
            f"{e['event_id']} - {e['event_name']} ({e['event_date']})": e["event_id"]
            for e in events
        }

        with st.form("add_registration_form"):
            col1, col2, col3 = st.columns([2, 2, 1])
            with col1:
                s_choice = st.selectbox("Select Student *", list(student_opts.keys()))
            with col2:
                e_choice = st.selectbox("Select Event *", list(event_opts.keys()))
            with col3:
                reg_date = st.date_input("Registration Date *", value=date.today())

            submitted = st.form_submit_button("Register Student", type="primary")
            if submitted:
                ok, msg = db.add_registration(
                    student_opts[s_choice], event_opts[e_choice], reg_date
                )
                if ok:
                    st.session_state["reg_flash"] = msg
                    st.rerun()
                else:
                    st.error(msg)

# 3. Registered students for a particular event
with tab_by_event:
    if not events_ok:
        st.error(events)
    elif not events:
        st.info("No events available.")
    else:
        event_map = {
            f"{e['event_id']} - {e['event_name']} ({e['event_date']})": e["event_id"]
            for e in events
        }
        selected_event = st.selectbox("Select Event", list(event_map.keys()), key="reg_event_filter")
        ok, rows = db.get_registrations_by_event(event_map[selected_event])
        if not ok:
            st.error(rows)
        elif rows:
            st.caption(f"{len(rows)} registered student(s)")
            df = pd.DataFrame(rows)
            df.columns = [
                "Registration ID",
                "Student ID",
                "Student Name",
                "Email",
                "Department",
                "Registration Date",
            ]
            st.dataframe(df, width="stretch", hide_index=True)
        else:
            st.info("No students registered for this event yet.")

# 4. Events registered by a particular student
with tab_by_student:
    if not students_ok:
        st.error(students)
    elif not students:
        st.info("No students available.")
    else:
        student_map = {f"{s['student_id']} - {s['name']}": s["student_id"] for s in students}
        selected_student = st.selectbox("Select Student", list(student_map.keys()), key="reg_student_filter")
        ok, rows = db.get_registrations_by_student(student_map[selected_student])
        if not ok:
            st.error(rows)
        elif rows:
            st.caption(f"Registered for {len(rows)} event(s)")
            df = pd.DataFrame(rows)
            df.columns = [
                "Registration ID",
                "Event ID",
                "Event Name",
                "Club Name",
                "Event Date",
                "Venue",
                "Registration Date",
            ]
            st.dataframe(df, width="stretch", hide_index=True)
        else:
            st.info("This student has not registered for any events yet.")

# 5. Cancel an event registration
with tab_cancel:
    ok, regs = db.get_all_registrations()
    if not ok:
        st.error(regs)
    elif not regs:
        st.info("No registrations available to cancel.")
    else:
        reg_map = {
            f"ID {r['registration_id']}: {r['student_name']} → {r['event_name']} (Reg {r['registration_date']})": r
            for r in regs
        }
        selected_reg = st.selectbox("Select Registration to Cancel", list(reg_map.keys()))
        reg = reg_map[selected_reg]

        st.warning(
            f"Cancel **{reg['student_name']}**'s registration for **{reg['event_name']}** "
            f"(Registration ID: {reg['registration_id']})?"
        )
        confirm = st.checkbox("I confirm I want to cancel this registration.")
        if st.button("Cancel Registration", type="primary", disabled=not confirm):
            ok, msg = db.delete_registration(reg["registration_id"])
            if ok:
                st.session_state["reg_flash"] = msg
                st.rerun()
            else:
                st.error(msg)
