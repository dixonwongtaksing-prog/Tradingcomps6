"""
views/01_Overview.py
Sector overview dashboard: market snapshot cards, sector summary stats,
and top movers across the entire services universe.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
import pandas as pd
import numpy as np
import math

from components.sidebar import render_sidebar
from config.settings import DB_PATH, SECTOR_DISPLAY, SECTOR_SHORT
from config.color_palette import (
    SECTOR_COLORS, BADGE_STYLES, MIDNIGHT_BLUE, VIBRANT_ORANGE,
    GREEN, RED, MUTED,
)
from fetcher.db_manager import DBManager

render_sidebar()

# ── Page header ───────────────────────────────────────────────────────────────
st.markdown(
    f'<div style="background:linear-gradient(135deg, #E5E7F0 0%, #FAF0E5 100%);'
    f'border-radius:12px;padding:24px 32px;margin-bottom:24px;'
    f'border:1px solid #D1D5DB;">'
    f'<div style="font-size:28px;font-weight:800;color:{MIDNIGHT_BLUE};margin-bottom:4px;">'
    f'Services Universe Overview</div>'
    f'<div style="font-size:14px;color:#64748B;font-weight:500;">'
    f'Market snapshot across all 10 sectors</div>'
    f'</div>',
    unsafe_allow_html=True,
)

# ── Load data ─────────────────────────────────────────────────────────────────
db = DBManager(DB_PATH)
all_data = db.get_latest_snapshots()

if not all_data:
    st.warning(
        "No data in the database yet. Run the fetcher to populate:\n\n"
        "```bash\npython -m fetcher.yf_fetcher\n```"
    )
    st.stop()

df = pd.DataFrame(all_data)

# ── Universe stat cards ───────────────────────────────────────────────────────
total_cos = len(df)
total_mktcap = df["market_cap"].dropna().sum()
median_ev_rev = df["ntm_ev_revenue"].dropna().median()
median_ev_ebitda = df["ntm_ev_ebitda"].dropna().median()
median_growth = df["ntm_revenue_growth"].dropna().median()

def _stat_card(label, value, sub=""):
    return (
        f'<div style="background:#FFFFFF;border:1px solid #E5E7EB;border-radius:10px;'
        f'padding:18px 22px;flex:1;min-width:140px;box-shadow:0 1px 3px rgba(0,0,0,0.04);">'
        f'<div style="font-size:10px;font-weight:700;text-transform:uppercase;'
        f'letter-spacing:0.06em;color:#64748B;margin-bottom:8px;">{label}</div>'
        f'<div style="font-size:26px;font-weight:800;color:{MIDNIGHT_BLUE};">{value}</div>'
        f'{"<div style=font-size:12px;color:#94A3B8;margin-top:4px;>" + sub + "</div>" if sub else ""}'
        f'</div>'
    )

mktcap_str = f"${total_mktcap/1e6:,.0f}T" if total_mktcap > 1e6 else f"${total_mktcap:,.0f}B"
ev_rev_str = f"{median_ev_rev:.1f}x" if median_ev_rev and not math.isnan(median_ev_rev) else "n/a"
ev_ebitda_str = f"{median_ev_ebitda:.1f}x" if median_ev_ebitda and not math.isnan(median_ev_ebitda) else "n/a"
growth_str = f"{median_growth*100:.1f}%" if median_growth and not math.isnan(median_growth) else "n/a"

st.markdown(
    f'<div style="display:flex;gap:12px;margin-bottom:28px;flex-wrap:wrap;">'
    f'{_stat_card("Companies", str(total_cos), "US + UK listed")}'
    f'{_stat_card("Agg. Market Cap", mktcap_str)}'
    f'{_stat_card("Median NTM EV/Rev", ev_rev_str)}'
    f'{_stat_card("Median NTM EV/EBITDA", ev_ebitda_str)}'
    f'{_stat_card("Median NTM Growth", growth_str)}'
    f'</div>',
    unsafe_allow_html=True,
)

# ── Sector summary table ─────────────────────────────────────────────────────
st.markdown(
    f'<div style="font-size:16px;font-weight:700;color:{MIDNIGHT_BLUE};'
    f'margin-bottom:12px;">Sector Summary</div>',
    unsafe_allow_html=True,
)

sector_rows = []
for key, display_name in SECTOR_DISPLAY.items():
    sdf = df[df["sector"] == key]
    if sdf.empty:
        continue
    sector_rows.append({
        "Sector": display_name,
        "key": key,
        "Count": len(sdf),
        "Median EV/Rev": sdf["ntm_ev_revenue"].dropna().median(),
        "Median EV/EBITDA": sdf["ntm_ev_ebitda"].dropna().median(),
        "Median Growth": sdf["ntm_revenue_growth"].dropna().median(),
        "Median Gross Margin": sdf["gross_margin"].dropna().median(),
        "Median EBITDA Margin": sdf["ebitda_margin"].dropna().median(),
        "Median 2W Chg": sdf["price_change_2w"].dropna().median(),
    })

if sector_rows:
    def _fmt_or_na(v, fmt=".1f", suffix="x", pct=False):
        if v is None or (isinstance(v, float) and math.isnan(v)):
            return '<span style="color:#CBD5E1;">n/a</span>'
        if pct:
            val = v * 100 if abs(v) < 2 else v
            color = GREEN if val > 0 else RED if val < 0 else "#111827"
            sign = "+" if val > 0 else ""
            return f'<span style="color:{color};font-weight:500;">{sign}{val:.1f}%</span>'
        return f"{v:{fmt}}{suffix}"

    # Build HTML table
    th_style = (
        f"padding:8px 10px;font-size:10px;font-weight:600;text-transform:uppercase;"
        f"letter-spacing:0.04em;color:#64748B;background:#FAFBFC;"
        f"border-bottom:2px solid #E5E7EB;white-space:nowrap;text-align:right;"
    )
    td_style = "padding:7px 10px;font-size:12px;border-bottom:1px solid #F3F4F6;text-align:right;"

    headers = ["Sector", "Count", "EV/Rev", "EV/EBITDA", "Growth", "Gross Mgn", "EBITDA Mgn", "2W Chg"]
    hdr_html = "".join(
        f'<th style="{th_style}{"text-align:left;" if h == "Sector" else ""}">{h}</th>'
        for h in headers
    )

    rows_html = ""
    for r in sorted(sector_rows, key=lambda x: -(x["Median EV/Rev"] or 0)):
        bg, txt = BADGE_STYLES.get(r["key"], ("#F3F4F6", "#111827"))
        badge = (
            f'<span style="background:{bg};color:{txt};padding:2px 8px;'
            f'border-radius:4px;font-size:11px;font-weight:500;">'
            f'{SECTOR_SHORT.get(r["key"], r["Sector"])}</span>'
        )
        rows_html += (
            f'<tr>'
            f'<td style="{td_style}text-align:left;">{badge} {r["Sector"]}</td>'
            f'<td style="{td_style}">{r["Count"]}</td>'
            f'<td style="{td_style}">{_fmt_or_na(r["Median EV/Rev"])}</td>'
            f'<td style="{td_style}">{_fmt_or_na(r["Median EV/EBITDA"])}</td>'
            f'<td style="{td_style}">{_fmt_or_na(r["Median Growth"], pct=True)}</td>'
            f'<td style="{td_style}">{_fmt_or_na(r["Median Gross Margin"], pct=True)}</td>'
            f'<td style="{td_style}">{_fmt_or_na(r["Median EBITDA Margin"], pct=True)}</td>'
            f'<td style="{td_style}">{_fmt_or_na(r["Median 2W Chg"], pct=True)}</td>'
            f'</tr>'
        )

    st.markdown(
        f'<div style="overflow-x:auto;border:1px solid #E5E7EB;border-radius:10px;'
        f'background:#FFFFFF;box-shadow:0 1px 3px rgba(0,0,0,0.04);">'
        f'<table style="border-collapse:collapse;width:100%;font-family:\'Helvetica Neue\',Arial,sans-serif;">'
        f'<thead><tr>{hdr_html}</tr></thead>'
        f'<tbody>{rows_html}</tbody>'
        f'</table></div>',
        unsafe_allow_html=True,
    )

# ── Top movers ────────────────────────────────────────────────────────────────
st.markdown('<div style="height:28px;"></div>', unsafe_allow_html=True)
st.markdown(
    f'<div style="font-size:16px;font-weight:700;color:{MIDNIGHT_BLUE};'
    f'margin-bottom:12px;">Top Movers (2 Week)</div>',
    unsafe_allow_html=True,
)

chg_col = "price_change_2w"
valid = df.dropna(subset=[chg_col]).copy()

if not valid.empty:
    col1, col2 = st.columns(2)

    for col, title, ascending, color in [
        (col1, "Winners", False, GREEN),
        (col2, "Losers", True, RED),
    ]:
        with col:
            st.markdown(
                f'<div style="font-size:13px;font-weight:700;color:{color};'
                f'margin-bottom:8px;">{title}</div>',
                unsafe_allow_html=True,
            )
            top = valid.sort_values(chg_col, ascending=ascending).head(10)
            rows = ""
            for _, r in top.iterrows():
                chg = r[chg_col]
                pct = chg * 100 if abs(chg) < 2 else chg
                sign = "+" if pct > 0 else ""
                rows += (
                    f'<tr>'
                    f'<td style="padding:4px 8px;font-size:11px;font-weight:600;color:{MIDNIGHT_BLUE};">{r["ticker"]}</td>'
                    f'<td style="padding:4px 8px;font-size:11px;color:#374151;">{r.get("name", "")[:28]}</td>'
                    f'<td style="padding:4px 8px;font-size:11px;color:{color};font-weight:600;text-align:right;">{sign}{pct:.1f}%</td>'
                    f'</tr>'
                )
            st.markdown(
                f'<table style="width:100%;border-collapse:collapse;font-family:\'Helvetica Neue\',Arial,sans-serif;">'
                f'<tbody>{rows}</tbody></table>',
                unsafe_allow_html=True,
            )
