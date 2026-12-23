"""
Event Management Page
"""

from datetime import date
import html
import pandas as pd
import streamlit as st
import database as db
import ui_helpers as ui

st.set_page_config(page_title="Events | Campus Clubs", page_icon="📅", layout="wide")

ui.apply_theme()
ui.render_sidebar()
ui.render_page_header(
    "📅 Event Management",
    "Schedule club events, search or filter by organizing club, and update or remove events.",
)

if "event_flash" in st.session_state:
    st.success(st.session_state.pop("event_flash"))

clubs_ok, clubs = db.get_all_clubs()

tab_view, tab_add, tab_update, tab_delete = st.tabs(
    ["📋 Events Schedule", "➕ Add Event", "✏️ Edit Event", "🗑️ Delete Event"]
)

# 1. View, Search & Filter Events
with tab_view:
    col_search, col_filter, col_mode = st.columns([2, 2, 1])
    with col_search:
        event_search = st.text_input(
            "Search Events",
            placeholder="Search by event name or venue...",
        )
    with col_filter:
        filter_club_id = None
        if clubs_ok and clubs:
            filter_opts = {"All Clubs": None}
            for c in clubs:
                filter_opts[f"{c['club_id']} - {c['club_name']}"] = c["club_id"]
            chosen_filter = st.selectbox("Filter by Club", list(filter_opts.keys()))
            filter_club_id = filter_opts[chosen_filter]
    with col_mode:
        view_mode = st.radio("View", ["Table", "Cards"], horizontal=True, key="ev_view_mode")

    ok, events = db.get_all_events(filter_club_id)
    if not ok:
        st.error(events)
    else:
        term = (event_search or "").strip().lower()
        if term and events:
            events = [
                e for e in events
                if term in e["event_name"].lower() or term in e["venue"].lower()
            ]

        if events:
            st.caption(f"Showing {len(events)} event(s)")
            if view_mode == "Cards":
                cols = st.columns(2)
                for idx, ev in enumerate(events):
                    with cols[idx % 2]:
                        st.markdown(
                            f"""
                            <div class="info-card">
                                <p class="info-card-title">{html.escape(ev['event_name'])}</p>
                                <p class="info-card-meta">
                                    <span class="badge-navy">🏛️ {html.escape(ev['club_name'])}</span>
                                    &nbsp;
                                    <span class="badge-navy">📅 {ev['event_date']}</span>
                                </p>
                                <p class="info-card-meta">📍 Venue: {html.escape(ev['venue'])}</p>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
            else:
                df = pd.DataFrame(events)
                df.columns = ["Event ID", "Club ID", "Club Name", "Event Name", "Event Date", "Venue"]
                st.dataframe(df, width="stretch", hide_index=True)
        else:
            st.info("No matching events found.")

# 2. Add Event
with tab_add:
    if not clubs_ok:
        st.error(clubs)
    elif not clubs:
        st.info("Please create at least one club before adding an event.")
    else:
        club_opts = {f"{c['club_id']} - {c['club_name']}": c["club_id"] for c in clubs}
        with st.form("add_event_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                event_name = st.text_input("Event Name *", placeholder="e.g., Campus Hackathon 2026")
                event_date = st.date_input("Event Date *", value=date.today())
            with col2:
                club_choice = st.selectbox("Organizing Club *", list(club_opts.keys()))
                venue = st.text_input("Venue *", placeholder="e.g., Main Auditorium")

            submitted = st.form_submit_button("Create Event", type="primary")
            if submitted:
                name_ok, name_msg = db.validate_required_text(event_name, "Event name")
                venue_ok, venue_msg = db.validate_required_text(venue, "Venue")
                if not name_ok:
                    st.warning(name_msg)
                elif not venue_ok:
                    st.warning(venue_msg)
                else:
                    ok, msg = db.add_event(
                        club_opts[club_choice], event_name, event_date, venue
                    )
                    if ok:
                        st.session_state["event_flash"] = msg
                        st.rerun()
                    else:
                        st.error(msg)

all_ok, all_events = db.get_all_events()

# 3. Edit Event
with tab_update:
    if not all_ok or not clubs_ok:
        st.error(all_events if not all_ok else clubs)
    elif not all_events or not clubs:
        st.info("No events available to edit.")
    else:
        club_opts = {f"{c['club_id']} - {c['club_name']}": c["club_id"] for c in clubs}
        club_id_to_label = {v: k for k, v in club_opts.items()}
        event_map = {
            f"{e['event_id']} - {e['event_name']} ({e['event_date']})": e for e in all_events
        }
        selected_label = st.selectbox("Select Event to Edit", list(event_map.keys()))
        selected = event_map[selected_label]

        default_club_label = club_id_to_label.get(selected["club_id"], list(club_opts.keys())[0])
        default_club_idx = list(club_opts.keys()).index(default_club_label)

        with st.form("update_event_form"):
            col1, col2 = st.columns(2)
            with col1:
                new_name = st.text_input("Event Name *", value=selected["event_name"])
                new_date = st.date_input("Event Date *", value=selected["event_date"])
            with col2:
                new_club = st.selectbox(
                    "Organizing Club *", list(club_opts.keys()), index=default_club_idx
                )
                new_venue = st.text_input("Venue *", value=selected["venue"])

            update_btn = st.form_submit_button("Save Changes", type="primary")
            if update_btn:
                ok, msg = db.update_event(
                    selected["event_id"],
                    club_opts[new_club],
                    new_name,
                    new_date,
                    new_venue,
                )
                if ok:
                    st.session_state["event_flash"] = msg
                    st.rerun()
                else:
                    st.error(msg)

# 4. Delete Event
with tab_delete:
    if not all_ok:
        st.error(all_events)
    elif not all_events:
        st.info("No events available to delete.")
    else:
        del_map = {
            f"{e['event_id']} - {e['event_name']} ({e['event_date']})": e for e in all_events
        }
        del_label = st.selectbox("Select Event to Delete", list(del_map.keys()))
        del_event = del_map[del_label]

        st.warning(
            f"You are about to permanently delete **{del_event['event_name']}** "
            f"(ID: {del_event['event_id']}). Events with existing student registrations cannot be deleted."
        )
        confirm = st.checkbox("I confirm I want to permanently delete this event.")
        if st.button("Delete Event", type="primary", disabled=not confirm):
            ok, msg = db.delete_event(del_event["event_id"])
            if ok:
                st.session_state["event_flash"] = msg
                st.rerun()
            else:
                st.error(msg)
