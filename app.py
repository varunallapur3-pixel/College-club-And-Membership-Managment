"""
Campus Clubs – College Club Management System
Main Streamlit entry point (Dashboard).
"""

import pandas as pd
import streamlit as st
import database as db
import ui_helpers as ui

st.set_page_config(
    page_title="Dashboard | Campus Clubs",
    page_icon="🎓",
    layout="wide",
)

ui.apply_theme()
ui.render_sidebar()
ui.render_page_header(
    "Campus Clubs – College Club Management System",
    "Administrative overview of students, campus clubs, memberships, events, and registrations.",
)

# Verify database connection
conn_ok, conn_msg = db.check_connection()
if not conn_ok:
    st.error(conn_msg)
    st.info(
        "Setup checklist:\n"
        "1. Ensure MySQL Server is running on `127.0.0.1:3306`.\n"
        "2. Run `sql/schema.sql` and `sql/sample_data.sql`.\n"
        "3. Verify your `.env` credentials."
    )
    st.stop()

st.success(f"Database Status: {conn_msg}")

# Real-time 3D KPI Statistic Cards from MySQL
stats_ok, stats = db.get_dashboard_stats()
if not stats_ok:
    st.error(stats)
else:
    ui.render_3d_kpi_row(
        [
            {"label": "Total Students", "value": stats["total_students"], "icon": "👩‍🎓"},
            {"label": "Total Clubs", "value": stats["total_clubs"], "icon": "🏛️"},
            {"label": "Total Memberships", "value": stats["total_memberships"], "icon": "🤝"},
            {"label": "Total Events", "value": stats["total_events"], "icon": "📅"},
        ]
    )

# Charts Row: Club Membership Distribution & Event Registration Overview
chart_left, chart_right = st.columns(2)

with chart_left:
    st.markdown("<div class='section-title'>📊 Club Membership Distribution</div>", unsafe_allow_html=True)
    clubs_ok, club_counts = db.get_club_member_counts()
    if not clubs_ok:
        st.error(club_counts)
    elif club_counts:
        df_clubs = pd.DataFrame(club_counts)
        chart_df = df_clubs.set_index("club_name")[["member_count"]]
        chart_df.columns = ["Members"]
        st.bar_chart(chart_df, color=ui.CYAN_ACCENT)
    else:
        st.info("No clubs found yet. Add clubs in the Clubs page to see membership distribution.")

with chart_right:
    st.markdown("<div class='section-title'>🎟️ Event Registration Overview</div>", unsafe_allow_html=True)
    events_ok, event_counts = db.get_event_registration_counts()
    if not events_ok:
        st.error(event_counts)
    elif event_counts:
        df_events = pd.DataFrame(event_counts)
        ev_chart_df = df_events.set_index("event_name")[["registration_count"]]
        ev_chart_df.columns = ["Registrations"]
        st.bar_chart(ev_chart_df, color=ui.CYAN_LIGHT)
    else:
        st.info("No events scheduled yet. Create events in the Events page to track registrations.")

st.divider()

# Bottom Row: Event Details & Recent Registrations
bottom_left, bottom_right = st.columns(2)

with bottom_left:
    st.markdown("<div class='section-title'>📅 Upcoming &amp; Scheduled Events</div>", unsafe_allow_html=True)
    if not events_ok:
        st.error(event_counts)
    elif event_counts:
        df_ev_table = pd.DataFrame(event_counts)[
            ["event_name", "club_name", "event_date", "venue", "registration_count"]
        ]
        df_ev_table.columns = ["Event", "Club", "Date", "Venue", "Registrations"]
        st.dataframe(df_ev_table, width="stretch", hide_index=True)
    else:
        st.info("No events available to display.")

with bottom_right:
    st.markdown("<div class='section-title'>🕒 Recent Event Registrations</div>", unsafe_allow_html=True)
    regs_ok, regs = db.get_all_registrations()
    if not regs_ok:
        st.error(regs)
    elif regs:
        df_regs = pd.DataFrame(regs).sort_values(
            by=["registration_date", "registration_id"], ascending=[False, False]
        ).head(8)
        df_recent = df_regs[["student_name", "event_name", "club_name", "registration_date"]]
        df_recent.columns = ["Student", "Event", "Club", "Registered On"]
        st.dataframe(df_recent, width="stretch", hide_index=True)
    else:
        st.info("No event registrations recorded yet.")
