"""
components/sector_page.py
Reusable renderer for a single-sector comp table page.
Each sector view file is a thin wrapper that calls this with a sector key.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import pandas as pd
import numpy as np
import math

from components.sidebar import render_sidebar
from components.comp_table import render_comp_table
from config.settings import DB_PATH, SECTOR_DISPLAY, SECTOR_SHORT, FACTSET_OVERRIDE_PATH
from config.color_palette import (
    SECTOR_COLORS, BADGE_STYLES, MIDNIGHT_BLUE, VIBRANT_ORANGE,
    GREEN, RED,
)
from fetcher.db_manager import DBManager
from fetcher.excel_override import load_overrides, apply_overrides


def render_sector_page(sector_key: str):
    """Render a full sector comps page with header, stats, and table."""

    render_sidebar()

    display_name = SECTOR_DISPLAY.get(sector_key, sector_key)
    short_name = SECTOR_SHORT.get(sector_key, sector_key)
    accent = SECTOR_COLORS.get(sector_key, MIDNIGHT_BLUE)

    # ── Page header ───────────────────────────────────────────────────────
    st.markdown(
        f'<div style="background:#FFFFFF;border-radius:12px;padding:24px 32px;'
        f'margin-bottom:24px;border:1px solid #E5E7EB;'
        f'border-left:4px solid {accent};">'
        f'<div style="font-size:26px;font-weight:800;color:{MIDNIGHT_BLUE};margin-bottom:4px;">'
        f'{display_name}</div>'
        f'<div style="font-size:13px;color:#64748B;font-weight:500;">'
        f'Trading comps for the {short_name} sector</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # ── Load data ─────────────────────────────────────────────────────────
    db = DBManager(DB_PATH)
    snapshots = db.get_latest_snapshots(sector=sector_key)

    # Apply FactSet overrides if available
    overrides = load_overrides(FACTSET_OVERRIDE_PATH)
    snapshots = apply_overrides(snapshots, overrides)

    if not snapshots:
        st.warning(
            f"No data for {display_name}. Run the fetcher:\n\n"
            f"```bash\npython -m fetcher.yf_fetcher --sector {sector_key}\n```"
        )
        return

    df = pd.DataFrame(snapshots)

    # ── Stat cards ────────────────────────────────────────────────────────
    n = len(df)
    med_ev_rev = df["ntm_ev_revenue"].dropna().median()
    med_ev_ebitda = df["ntm_ev_ebitda"].dropna().median()
    med_growth = df["ntm_revenue_growth"].dropna().median()
    med_ebitda_m = df["ebitda_margin"].dropna().median()

    def _val(v, fmt=".1f", sfx="x", pct=False):
        if v is None or (isinstance(v, float) and math.isnan(v)):
            return "n/a"
        if pct:
            return f"{v*100:{fmt}}%"
        return f"{v:{fmt}}{sfx}"

    cards = [
        ("Companies", str(n), ""),
        ("Med. EV/Rev", _val(med_ev_rev), "NTM"),
        ("Med. EV/EBITDA", _val(med_ev_ebitda), "NTM"),
        ("Med. Growth", _val(med_growth, pct=True), "NTM Rev"),
        ("Med. EBITDA Mgn", _val(med_ebitda_m, pct=True), ""),
    ]

    cards_html = ""
    for label, value, sub in cards:
        cards_html += (
            f'<div style="background:#FFFFFF;border:1px solid #E5E7EB;border-radius:10px;'
            f'padding:16px 20px;flex:1;min-width:120px;box-shadow:0 1px 3px rgba(0,0,0,0.04);">'
            f'<div style="font-size:10px;font-weight:700;text-transform:uppercase;'
            f'letter-spacing:0.06em;color:#64748B;margin-bottom:6px;">{label}</div>'
            f'<div style="font-size:22px;font-weight:800;color:{MIDNIGHT_BLUE};">{value}</div>'
            f'{"<div style=font-size:11px;color:#94A3B8;margin-top:3px;>" + sub + "</div>" if sub else ""}'
            f'</div>'
        )
    st.markdown(
        f'<div style="display:flex;gap:12px;margin-bottom:24px;flex-wrap:wrap;">{cards_html}</div>',
        unsafe_allow_html=True,
    )

    # ── Sub-sector filter ─────────────────────────────────────────────────
    sub_sectors = sorted(df["sub_sector"].dropna().unique().tolist())
    if len(sub_sectors) > 1:
        selected = st.multiselect(
            "Filter by sub sector",
            options=sub_sectors,
            default=sub_sectors,
            key=f"subsector_{sector_key}",
        )
        if selected:
            df = df[df["sub_sector"].isin(selected)]

    # ── Country filter ────────────────────────────────────────────────────
    countries = sorted(df["listing_country"].dropna().unique().tolist())
    if len(countries) > 1:
        col1, col2 = st.columns([1, 3])
        with col1:
            sel_countries = st.multiselect(
                "Country",
                options=countries,
                default=countries,
                key=f"country_{sector_key}",
            )
        if sel_countries:
            df = df[df["listing_country"].isin(sel_countries)]

    # ── Sort control ──────────────────────────────────────────────────────
    sort_options = {
        "Enterprise Value (desc)": ("enterprise_value", False),
        "NTM EV/Revenue (desc)": ("ntm_ev_revenue", False),
        "NTM EV/Revenue (asc)": ("ntm_ev_revenue", True),
        "NTM EV/EBITDA (desc)": ("ntm_ev_ebitda", False),
        "Revenue Growth (desc)": ("ntm_revenue_growth", False),
        "Market Cap (desc)": ("market_cap", False),
        "2W Price Change (desc)": ("price_change_2w", False),
    }
    sort_choice = st.selectbox(
        "Sort by",
        options=list(sort_options.keys()),
        index=0,
        key=f"sort_{sector_key}",
    )
    sort_col, sort_asc = sort_options[sort_choice]
    df = df.sort_values(sort_col, ascending=sort_asc, na_position="last")

    # ── Render comp table ─────────────────────────────────────────────────
    data = df.to_dict("records")
    render_comp_table(data, title=display_name, height=max(500, min(900, 50 + 32 * len(data))))
