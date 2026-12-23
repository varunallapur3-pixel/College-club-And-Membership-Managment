"""
Club Management Page
"""

import html
import pandas as pd
import streamlit as st
import database as db
import ui_helpers as ui

st.set_page_config(page_title="Clubs | Campus Clubs", page_icon="🏛️", layout="wide")

ui.apply_theme()
ui.render_sidebar()
ui.render_page_header(
    "🏛️ Club Management",
    "Create and manage campus clubs, view member counts, and update club descriptions.",
)

if "club_flash" in st.session_state:
    st.success(st.session_state.pop("club_flash"))

tab_view, tab_add, tab_update, tab_delete = st.tabs(
    ["📋 Club Directory", "➕ Add Club", "✏️ Edit Club", "🗑️ Delete Club"]
)

# Helper: build club_id -> member_count lookup from existing DB query
counts_ok, counts_rows = db.get_club_member_counts()
member_count_map = (
    {row["club_id"]: row["member_count"] for row in counts_rows}
    if counts_ok and counts_rows
    else {}
)

# 1. View & Search
with tab_view:
    col_search, col_mode = st.columns([3, 1])
    with col_search:
        search_term = st.text_input(
            "Search Clubs",
            placeholder="Search by Club Name, Description, or Club ID",
        )
    with col_mode:
        view_mode = st.radio("View", ["Cards", "Table"], horizontal=True)

    ok, clubs = db.get_all_clubs(search_term)
    if not ok:
        st.error(clubs)
    elif clubs:
        st.caption(f"Showing {len(clubs)} club(s)")
        if view_mode == "Cards":
            cols = st.columns(2)
            for idx, club in enumerate(clubs):
                m_count = member_count_map.get(club["club_id"], 0)
                desc = club["description"] or "No description provided."
                with cols[idx % 2]:
                    st.markdown(
                        f"""
                        <div class="info-card">
                            <p class="info-card-title">{html.escape(club['club_name'])}</p>
                            <p class="info-card-meta">
                                <span class="badge-navy">ID: {club['club_id']}</span>
                                &nbsp;
                                <span class="badge-navy">👥 {m_count} Member(s)</span>
                            </p>
                            <p class="info-card-meta">{html.escape(desc)}</p>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
        else:
            table_rows = [
                {
                    "Club ID": c["club_id"],
                    "Club Name": c["club_name"],
                    "Members": member_count_map.get(c["club_id"], 0),
                    "Description": c["description"] or "",
                }
                for c in clubs
            ]
            st.dataframe(pd.DataFrame(table_rows), width="stretch", hide_index=True)
    else:
        st.info("No matching clubs found. Try another search term or add a new club.")

# 2. Add Club
with tab_add:
    with st.form("add_club_form", clear_on_submit=True):
        club_name = st.text_input("Club Name *", placeholder="e.g., Coding & AI Club")
        description = st.text_area(
            "Description",
            placeholder="Describe the club's mission, activities, and focus areas...",
        )
        submitted = st.form_submit_button("Add Club", type="primary")

        if submitted:
            name_ok, name_msg = db.validate_required_text(club_name, "Club name")
            if not name_ok:
                st.warning(name_msg)
            else:
                ok, msg = db.add_club(club_name, description)
                if ok:
                    st.session_state["club_flash"] = msg
                    st.rerun()
                else:
                    st.error(msg)

all_ok, all_clubs = db.get_all_clubs()

# 3. Edit Club
with tab_update:
    if not all_ok:
        st.error(all_clubs)
    elif not all_clubs:
        st.info("No clubs available to edit.")
    else:
        club_map = {f"{c['club_id']} - {c['club_name']}": c for c in all_clubs}
        selected_label = st.selectbox("Select Club to Edit", list(club_map.keys()))
        selected = club_map[selected_label]

        with st.form("update_club_form"):
            new_name = st.text_input("Club Name *", value=selected["club_name"])
            new_desc = st.text_area("Description", value=selected["description"] or "")
            update_btn = st.form_submit_button("Save Changes", type="primary")

            if update_btn:
                ok, msg = db.update_club(selected["club_id"], new_name, new_desc)
                if ok:
                    st.session_state["club_flash"] = msg
                    st.rerun()
                else:
                    st.error(msg)

# 4. Delete Club
with tab_delete:
    if not all_ok:
        st.error(all_clubs)
    elif not all_clubs:
        st.info("No clubs available to delete.")
    else:
        del_map = {f"{c['club_id']} - {c['club_name']}": c for c in all_clubs}
        del_label = st.selectbox("Select Club to Delete", list(del_map.keys()))
        del_club = del_map[del_label]

        st.warning(
            f"You are about to permanently delete **{del_club['club_name']}** "
            f"(ID: {del_club['club_id']}). Clubs with existing memberships or events cannot be deleted."
        )
        confirm_delete = st.checkbox("I confirm I want to permanently delete this club.")
        if st.button("Delete Club", type="primary", disabled=not confirm_delete):
            ok, msg = db.delete_club(del_club["club_id"])
            if ok:
                st.session_state["club_flash"] = msg
                st.rerun()
            else:
                st.error(msg)
