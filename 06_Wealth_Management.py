"""
views/14_Data_Management.py
Data management page: trigger fetches, view DB status, monitor coverage.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import pandas as pd
import math

from components.sidebar import render_sidebar
from config.settings import DB_PATH, SECTOR_DISPLAY, SECTOR_SHORT
from config.color_palette import MIDNIGHT_BLUE, VIBRANT_ORANGE, GREEN, RED
from config.company_registry import COMPANY_REGISTRY
from fetcher.db_manager import DBManager

render_sidebar()

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(
    f'<div style="background:#FFFFFF;border-radius:12px;padding:24px 32px;'
    f'margin-bottom:24px;border:1px solid #E5E7EB;'
    f'border-left:4px solid {VIBRANT_ORANGE};">'
    f'<div style="font-size:26px;font-weight:800;color:{MIDNIGHT_BLUE};margin-bottom:4px;">'
    f'Data Management</div>'
    f'<div style="font-size:13px;color:#64748B;font-weight:500;">'
    f'Fetch data, monitor coverage, and manage overrides</div>'
    f'</div>',
    unsafe_allow_html=True,
)

db = DBManager(DB_PATH)

# ── Universe stats ────────────────────────────────────────────────────────────
total_registry = len(COMPANY_REGISTRY)

try:
    db_count = db.get_snapshot_count()
    last_fetch = db.get_last_fetch_time()
except Exception:
    db_count = 0
    last_fetch = None

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Universe Size", f"{total_registry} companies")
with col2:
    st.metric("In Database", f"{db_count} companies")
with col3:
    coverage = f"{db_count/total_registry*100:.0f}%" if total_registry else "0%"
    st.metric("Coverage", coverage)

if last_fetch:
    st.caption(f"Last fetch: {last_fetch[:19]}")
else:
    st.caption("No fetches recorded yet.")

st.divider()

# ── Fetch controls ────────────────────────────────────────────────────────────
st.markdown(
    f'<div style="font-size:16px;font-weight:700;color:{MIDNIGHT_BLUE};'
    f'margin-bottom:12px;">Fetch Data</div>',
    unsafe_allow_html=True,
)

st.markdown(
    "Run the Yahoo Finance fetcher from your terminal. "
    "This page will reflect updated data after each fetch."
)

st.code("# Fetch all sectors\npython -m fetcher.yf_fetcher\n\n# Fetch a single sector\npython -m fetcher.yf_fetcher --sector insurance", language="bash")

st.divider()

# ── Sector coverage breakdown ─────────────────────────────────────────────────
st.markdown(
    f'<div style="font-size:16px;font-weight:700;color:{MIDNIGHT_BLUE};'
    f'margin-bottom:12px;">Sector Coverage</div>',
    unsafe_allow_html=True,
)

# Count registry by sector
registry_counts = {}
for t, m in COMPANY_REGISTRY.items():
    s = m["sector"]
    registry_counts[s] = registry_counts.get(s, 0) + 1

# Count DB by sector
try:
    all_snaps = db.get_latest_snapshots()
    db_sector_counts = {}
    for snap in all_snaps:
        s = snap.get("sector", "unknown")
        db_sector_counts[s] = db_sector_counts.get(s, 0) + 1
except Exception:
    db_sector_counts = {}

rows = []
for key in sorted(SECTOR_DISPLAY.keys()):
    reg = registry_counts.get(key, 0)
    fetched = db_sector_counts.get(key, 0)
    pct = f"{fetched/reg*100:.0f}%" if reg > 0 else "0%"
    rows.append({
        "Sector": SECTOR_DISPLAY[key],
        "Universe": reg,
        "Fetched": fetched,
        "Coverage": pct,
    })

if rows:
    cov_df = pd.DataFrame(rows)
    st.dataframe(cov_df, use_container_width=True, hide_index=True)

st.divider()

# ── Data quality ──────────────────────────────────────────────────────────────
st.markdown(
    f'<div style="font-size:16px;font-weight:700;color:{MIDNIGHT_BLUE};'
    f'margin-bottom:12px;">Data Quality</div>',
    unsafe_allow_html=True,
)

if all_snaps:
    df = pd.DataFrame(all_snaps)
    critical_fields = [
        "market_cap", "enterprise_value", "ntm_ev_revenue",
        "ntm_revenue_growth", "gross_margin", "ebitda_margin",
    ]
    quality_rows = []
    for field in critical_fields:
        filled = df[field].dropna().shape[0]
        total = len(df)
        quality_rows.append({
            "Field": field.replace("_", " ").title(),
            "Filled": filled,
            "Total": total,
            "Completeness": f"{filled/total*100:.0f}%" if total > 0 else "0%",
        })
    q_df = pd.DataFrame(quality_rows)
    st.dataframe(q_df, use_container_width=True, hide_index=True)
else:
    st.info("No data to analyse yet.")
