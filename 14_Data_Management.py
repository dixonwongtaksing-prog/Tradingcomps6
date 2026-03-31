"""
components/sidebar.py
Shared sidebar component with Permira brand styling.
Dark rail, institutional look, always visible.
"""

import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import DB_PATH, DATA_SOURCE
from fetcher.db_manager import DBManager


def render_sidebar():
    """Render the shared sidebar across all pages."""

    st.markdown("""
<style>
/* ── Global scale ── */
html { zoom: 0.9; }

/* ── Tighten page top padding ── */
.block-container {
    padding-top: 1.25rem !important;
    padding-bottom: 0.5rem !important;
}

/* ── Always visible sidebar ── */
[data-testid="stSidebarCollapseButton"] { display: none !important; }
[data-testid="collapsedControl"]        { display: none !important; }
section[data-testid="stSidebar"] {
    transform: none !important;
    min-width: 260px !important;
    max-width: 260px !important;
    visibility: visible !important;
    display: flex !important;
    opacity: 1 !important;
}

/* ── Sidebar shell: Permira Midnight Blue ── */
section[data-testid="stSidebar"] {
    background-color: #001E62 !important;
    border-right: 1px solid #0A2D7A !important;
}

/* ── Default text ── */
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] div,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] li {
    color: #A4C8E1 !important;
}

/* ── Headings ── */
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #FFFFFF !important;
    letter-spacing: -0.01em;
}

/* ── Muted captions ── */
section[data-testid="stSidebar"] small,
section[data-testid="stSidebar"] .stCaption p {
    color: #426DA9 !important;
}

/* ── Dividers ── */
section[data-testid="stSidebar"] hr {
    border-color: #0A2D7A !important;
    opacity: 1 !important;
    margin: 14px 0 !important;
}

/* ── Nav section group labels ── */
section[data-testid="stSidebar"] [data-testid="stSidebarNavSeparator"],
section[data-testid="stSidebar"] [data-testid="stSidebarNavSeparator"] span {
    color: #426DA9 !important;
    font-size: 10px !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.10em !important;
}

/* ── Nav link items ── */
section[data-testid="stSidebar"] [data-testid="stSidebarNavItems"] span {
    color: #A4C8E1 !important;
    font-size: 13px !important;
    font-weight: 400 !important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarNavItems"] a {
    border-radius: 6px !important;
    transition: background 0.12s ease;
}
section[data-testid="stSidebar"] [data-testid="stSidebarNavItems"] a:hover {
    background-color: #0A2D7A !important;
}

/* ── Active nav item ── */
section[data-testid="stSidebar"] [data-testid="stSidebarNavItems"] [aria-selected="true"] {
    background-color: #0A2D7A !important;
    border-left: 2px solid #DC8633 !important;
    border-radius: 0 6px 6px 0 !important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarNavItems"] [aria-selected="true"] span {
    color: #FFFFFF !important;
    font-weight: 600 !important;
}

/* ── Metric widget ── */
section[data-testid="stSidebar"] [data-testid="stMetricValue"],
section[data-testid="stSidebar"] [data-testid="stMetricValue"] * {
    color: #FFFFFF !important;
    font-weight: 700 !important;
}
section[data-testid="stSidebar"] [data-testid="stMetricLabel"] p {
    color: #426DA9 !important;
}
</style>
""", unsafe_allow_html=True)

    # ── Wordmark ───────────────────────────────────────────────────────────
    st.sidebar.markdown(
        "<div style='padding:4px 0 14px 0;'>"
        "<div style='font-size:10px;font-weight:700;text-transform:uppercase;"
        "letter-spacing:0.12em;color:#DC8633;margin-bottom:6px;'>Permira</div>"
        "<div style='font-size:15px;font-weight:600;color:#FFFFFF;line-height:1.4;'>"
        "Services Comps<br>"
        "<span style='color:#426DA9;font-weight:400;font-size:13px;'>Trading Dashboard</span>"
        "</div>"
        "</div>",
        unsafe_allow_html=True,
    )
    st.sidebar.divider()

    # ── Last updated ───────────────────────────────────────────────────────
    db = DBManager(DB_PATH)
    try:
        last_fetch = db.get_last_fetch_time()
        count = db.get_snapshot_count()
        if last_fetch:
            date_str = last_fetch[:10]
            time_str = last_fetch[11:16]
            st.sidebar.markdown(
                "<p style='font-size:10px;font-weight:700;color:#426DA9;"
                "text-transform:uppercase;letter-spacing:0.10em;margin:0 0 5px 0;'>"
                "Last Updated</p>"
                f"<p style='font-size:13px;font-weight:600;color:#FFFFFF;margin:0 0 1px 0;'>"
                f"{date_str}</p>"
                f"<p style='font-size:11px;color:#426DA9;margin:0;'>{time_str} UTC</p>"
                f"<p style='font-size:11px;color:#A4C8E1;margin:4px 0 0 0;'>{count} companies</p>",
                unsafe_allow_html=True,
            )
        else:
            st.sidebar.markdown(
                "<p style='font-size:12px;color:#426DA9;margin:0;'>No data yet. Run the fetcher.</p>",
                unsafe_allow_html=True,
            )
    except Exception:
        st.sidebar.markdown(
            "<p style='font-size:12px;color:#426DA9;margin:0;'>DB not initialized.</p>",
            unsafe_allow_html=True,
        )

    st.sidebar.divider()

    # ── Data source ────────────────────────────────────────────────────────
    st.sidebar.markdown(
        "<p style='font-size:10px;font-weight:700;color:#426DA9;"
        "text-transform:uppercase;letter-spacing:0.10em;margin:0 0 5px 0;'>"
        "Data Source</p>"
        f"<p style='font-size:13px;font-weight:600;color:#FFFFFF;margin:0;'>{DATA_SOURCE}</p>",
        unsafe_allow_html=True,
    )
