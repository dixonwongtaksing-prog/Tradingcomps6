"""
Services Trading Comps Dashboard
Main Streamlit entrypoint.

Permira branded, multi-page app covering 349 services companies
across 10 sectors (US + UK listed).
"""

import streamlit as st

st.set_page_config(
    page_title="Services Trading Comps",
    page_icon=":material/monitoring:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS: Permira brand, light theme, Helvetica Neue ────────────────────
st.markdown("""
<style>
/* ── Base typography ── */
html, body, [class*="css"] {
    font-family: 'Helvetica Neue', Arial, Helvetica, sans-serif !important;
}
.stApp { background-color: #FAFBFC !important; }
.main .block-container {
    background-color: #FAFBFC !important;
    max-width: 100% !important;
    padding-top: 1rem !important;
    padding-left: 1.5rem !important;
    padding-right: 1.5rem !important;
    padding-bottom: 1rem !important;
    color: #111827 !important;
}
h1 { margin-top: 0 !important; padding-top: 0 !important; }
h1, h2, h3, h4, h5, h6 { color: #001E62 !important; }
h4 {
    font-size: 15px !important;
    font-weight: 600 !important;
    letter-spacing: 0.3px !important;
    border-left: 3px solid #DC8633 !important;
    padding-left: 10px !important;
    margin-top: 1.5rem !important;
    color: #001E62 !important;
}

/* ── Hide Streamlit chrome ── */
#MainMenu { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent !important; }
footer { visibility: hidden; }
[data-testid="stToolbar"] { display: none !important; }
[data-testid="stDecoration"] { display: none !important; }

/* ── Sidebar always visible ── */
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

/* ── Dataframe tables ── */
div[data-testid="stDataFrame"] th {
    font-size: 11px !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.04em !important;
    color: #64748B !important;
    background-color: #FAFBFC !important;
    border-bottom: 2px solid #E5E7EB !important;
    padding: 8px 10px !important;
}
div[data-testid="stDataFrame"] td {
    padding: 6px 10px !important;
    border-bottom: 1px solid #F3F4F6 !important;
    color: #111827 !important;
}

/* ── Metric cards ── */
div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border-radius: 10px;
    padding: 12px 16px;
    border: 1px solid #E5E7EB;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}
div[data-testid="stMetric"] label {
    font-size: 11px !important;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    color: #64748B !important;
}
div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
    font-size: 22px !important;
    font-weight: 700 !important;
    color: #001E62 !important;
}

/* ── Dividers ── */
hr { border-color: #E5E7EB !important; margin: 1.5rem 0 !important; }

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    border-bottom: 1px solid #E5E7EB !important;
    gap: 4px !important;
}
.stTabs [data-baseweb="tab"], button[role="tab"] {
    font-size: 13px !important;
    font-weight: 500 !important;
    color: #9CA3AF !important;
    border-bottom: 2px solid transparent !important;
    padding: 10px 20px !important;
}
.stTabs [aria-selected="true"], button[role="tab"][aria-selected="true"] {
    color: #001E62 !important;
    font-weight: 600 !important;
    border-bottom: 2px solid #DC8633 !important;
}

/* ── Selectbox / multiselect ── */
div[data-testid="stSelectbox"] label,
div[data-testid="stMultiSelect"] label {
    color: #001E62 !important;
    font-size: 12px !important;
    font-weight: 600 !important;
}

/* ── Buttons ── */
.stButton button {
    background: #FFFFFF !important;
    border: 1px solid #E5E7EB !important;
    color: #001E62 !important;
    border-radius: 6px !important;
}
.stButton button:hover {
    border-color: #DC8633 !important;
    background: #FAF0E5 !important;
}
</style>
""", unsafe_allow_html=True)

# ── Navigation ────────────────────────────────────────────────────────────────
pg = st.navigation({
    "Overview": [
        st.Page("views/01_Overview.py",                title="Dashboard",              icon=":material/dashboard:"),
        st.Page("views/12_Winners_and_Losers.py",      title="Winners & Losers",       icon=":material/trending_up:"),
        st.Page("views/13_Valuation_Scatter.py",       title="Valuation Scatter",      icon=":material/scatter_plot:"),
    ],
    "Sector Comps": [
        st.Page("views/02_Consulting.py",              title="Consulting & Prof. Svcs", icon=":material/work:"),
        st.Page("views/03_Insurance.py",               title="Insurance Services",      icon=":material/shield:"),
        st.Page("views/04_IT_Services.py",             title="IT Services",             icon=":material/computer:"),
        st.Page("views/05_Info_and_Data.py",           title="Information & Data",      icon=":material/database:"),
        st.Page("views/06_Wealth_Management.py",       title="Wealth Management",       icon=":material/account_balance:"),
        st.Page("views/07_Alt_Asset_Mgmt.py",          title="Alt. Asset Management",   icon=":material/show_chart:"),
        st.Page("views/08_Supply_Chain.py",            title="Supply Chain",            icon=":material/local_shipping:"),
        st.Page("views/09_Field_and_Engineering.py",   title="Field & Engineering",     icon=":material/engineering:"),
        st.Page("views/10_Property.py",                title="Property Services",       icon=":material/home_work:"),
        st.Page("views/11_Education.py",               title="Education",               icon=":material/school:"),
    ],
    "Manage": [
        st.Page("views/14_Data_Management.py",         title="Data Management",         icon=":material/settings:"),
    ],
})

pg.run()
