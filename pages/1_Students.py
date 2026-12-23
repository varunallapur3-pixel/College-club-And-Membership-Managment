"""
Student Management Page
"""

import pandas as pd
import streamlit as st
import database as db
import ui_helpers as ui

st.set_page_config(page_title="Students | Campus Clubs", page_icon="👩‍🎓", layout="wide")

ui.apply_theme()
ui.render_sidebar()
ui.render_page_header(
    "👩‍🎓 Student Management",
    "Register new students, search the student directory, update profiles, or remove inactive records.",
)

if "student_flash" in st.session_state:
    st.success(st.session_state.pop("student_flash"))

tab_view, tab_add, tab_update, tab_delete = st.tabs(
    ["📋 Student Directory", "➕ Add Student", "✏️ Edit Student", "🗑️ Delete Student"]
)

# 1. View & Search
with tab_view:
    search_term = st.text_input(
        "Search Students",
        placeholder="Search by Student Name or Student ID (e.g., Aarav or 1)",
    )
    ok, students = db.get_all_students(search_term)
    if not ok:
        st.error(students)
    elif students:
        st.caption(f"Showing {len(students)} student(s)")
        df = pd.DataFrame(students)
        df.columns = ["Student ID", "Full Name", "Email", "Department"]
        st.dataframe(df, width="stretch", hide_index=True)
    else:
        st.info("No matching students found. Try clearing the search filter or add a new student.")

# 2. Add Student
with tab_add:
    st.markdown("Add a new student to the college directory. Fields marked with `*` are required.")
    with st.form("add_student_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full Name *", placeholder="e.g., Aarav Sharma")
            department = st.text_input("Department *", placeholder="e.g., Computer Science")
        with col2:
            email = st.text_input("College Email *", placeholder="e.g., aarav.sharma@college.edu")

        submitted = st.form_submit_button("Add Student", type="primary")
        if submitted:
            name_ok, name_msg = db.validate_required_text(name, "Student name")
            email_ok, email_msg = db.validate_email(email)
            dept_ok, dept_msg = db.validate_required_text(department, "Department")

            if not name_ok:
                st.warning(name_msg)
            elif not email_ok:
                st.warning(email_msg)
            elif not dept_ok:
                st.warning(dept_msg)
            else:
                ok, msg = db.add_student(name, email, department)
                if ok:
                    st.session_state["student_flash"] = msg
                    st.rerun()
                else:
                    st.error(msg)

all_ok, all_students = db.get_all_students()

# 3. Edit Student
with tab_update:
    if not all_ok:
        st.error(all_students)
    elif not all_students:
        st.info("No students available to edit.")
    else:
        student_map = {
            f"{s['student_id']} - {s['name']} ({s['email']})": s for s in all_students
        }
        selected_label = st.selectbox("Select Student to Edit", list(student_map.keys()))
        selected = student_map[selected_label]

        with st.form("update_student_form"):
            col1, col2 = st.columns(2)
            with col1:
                new_name = st.text_input("Full Name *", value=selected["name"])
                new_dept = st.text_input("Department *", value=selected["department"])
            with col2:
                new_email = st.text_input("College Email *", value=selected["email"])

            update_btn = st.form_submit_button("Save Changes", type="primary")
            if update_btn:
                ok, msg = db.update_student(
                    selected["student_id"], new_name, new_email, new_dept
                )
                if ok:
                    st.session_state["student_flash"] = msg
                    st.rerun()
                else:
                    st.error(msg)

# 4. Delete Student
with tab_delete:
    if not all_ok:
        st.error(all_students)
    elif not all_students:
        st.info("No students available to delete.")
    else:
        del_map = {
            f"{s['student_id']} - {s['name']} ({s['email']})": s for s in all_students
        }
        del_label = st.selectbox("Select Student to Delete", list(del_map.keys()))
        del_student = del_map[del_label]

        st.warning(
            f"You are about to permanently delete **{del_student['name']}** "
            f"(ID: {del_student['student_id']}). Students with active club memberships or event registrations cannot be deleted."
        )
        confirm_delete = st.checkbox("I confirm I want to permanently delete this student.")
        if st.button("Delete Student", type="primary", disabled=not confirm_delete):
            ok, msg = db.delete_student(del_student["student_id"])
            if ok:
                st.session_state["student_flash"] = msg
                st.rerun()
            else:
                st.error(msg)
