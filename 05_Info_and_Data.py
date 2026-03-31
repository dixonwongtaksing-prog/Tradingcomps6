"""
views/13_Valuation_Scatter.py
Cross-sector valuation scatter plot: EV/Revenue vs Growth, EV/EBITDA vs Margin.
Interactive Plotly chart with sector colour coding.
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
    SECTOR_COLORS, MIDNIGHT_BLUE, VIBRANT_ORANGE,
    PLOTLY_BG, PLOTLY_GRID, PLOTLY_TEXT,
)
from fetcher.db_manager import DBManager

render_sidebar()

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(
    f'<div style="background:#FFFFFF;border-radius:12px;padding:24px 32px;'
    f'margin-bottom:24px;border:1px solid #E5E7EB;'
    f'border-left:4px solid {VIBRANT_ORANGE};">'
    f'<div style="font-size:26px;font-weight:800;color:{MIDNIGHT_BLUE};margin-bottom:4px;">'
    f'Valuation Scatter</div>'
    f'<div style="font-size:13px;color:#64748B;font-weight:500;">'
    f'Cross sector valuation and fundamental analysis</div>'
    f'</div>',
    unsafe_allow_html=True,
)

# ── Load data ─────────────────────────────────────────────────────────────────
db = DBManager(DB_PATH)
all_data = db.get_latest_snapshots()

if not all_data:
    st.warning("No data available. Run the fetcher first.")
    st.stop()

df = pd.DataFrame(all_data)

# ── Chart type selector ──────────────────────────────────────────────────────
chart_type = st.selectbox(
    "Chart type",
    ["EV/Revenue vs Revenue Growth", "EV/EBITDA vs EBITDA Margin", "EV/Revenue vs Gross Margin"],
    key="scatter_type",
)

axis_map = {
    "EV/Revenue vs Revenue Growth": ("ntm_ev_revenue", "ntm_revenue_growth", "NTM EV/Revenue", "NTM Revenue Growth (%)"),
    "EV/EBITDA vs EBITDA Margin": ("ntm_ev_ebitda", "ebitda_margin", "NTM EV/EBITDA", "EBITDA Margin (%)"),
    "EV/Revenue vs Gross Margin": ("ntm_ev_revenue", "gross_margin", "NTM EV/Revenue", "Gross Margin (%)"),
}

y_col, x_col, y_label, x_label = axis_map[chart_type]

# ── Sector filter ─────────────────────────────────────────────────────────────
all_sectors = sorted(df["sector"].dropna().unique().tolist())
selected_sectors = st.multiselect(
    "Sectors",
    options=all_sectors,
    default=all_sectors,
    format_func=lambda s: SECTOR_DISPLAY.get(s, s),
    key="scatter_sectors",
)
if selected_sectors:
    df = df[df["sector"].isin(selected_sectors)]

# ── Filter valid data ─────────────────────────────────────────────────────────
plot_df = df.dropna(subset=[x_col, y_col]).copy()

if plot_df.empty:
    st.info("Insufficient data for this chart. Try a different chart type or sector filter.")
    st.stop()

# Convert margins to percentage
if x_col in ("ntm_revenue_growth", "gross_margin", "ebitda_margin"):
    plot_df[x_col] = plot_df[x_col].apply(lambda v: v * 100 if abs(v) < 2 else v)

# Map sector to display name
plot_df["sector_display"] = plot_df["sector"].map(SECTOR_SHORT)

# ── Build Plotly chart ────────────────────────────────────────────────────────
try:
    import plotly.express as px

    color_map = {SECTOR_SHORT.get(k, k): v for k, v in SECTOR_COLORS.items()}

    fig = px.scatter(
        plot_df,
        x=x_col,
        y=y_col,
        color="sector_display",
        color_discrete_map=color_map,
        hover_name="name",
        hover_data={
            "ticker": True,
            x_col: ":.1f",
            y_col: ":.1f",
            "sector_display": False,
        },
        size="market_cap",
        size_max=20,
        labels={x_col: x_label, y_col: y_label, "sector_display": "Sector"},
    )

    fig.update_layout(
        font=dict(family="Helvetica Neue, Arial, sans-serif", color=PLOTLY_TEXT),
        plot_bgcolor=PLOTLY_BG,
        paper_bgcolor=PLOTLY_BG,
        xaxis=dict(gridcolor=PLOTLY_GRID, zeroline=True, zerolinecolor="#E5E7EB"),
        yaxis=dict(gridcolor=PLOTLY_GRID, zeroline=True, zerolinecolor="#E5E7EB"),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(size=11),
        ),
        margin=dict(l=60, r=30, t=50, b=60),
        height=600,
    )

    # Add ticker annotations for large companies
    top_by_mktcap = plot_df.nlargest(15, "market_cap")
    for _, row in top_by_mktcap.iterrows():
        fig.add_annotation(
            x=row[x_col],
            y=row[y_col],
            text=row["ticker"],
            showarrow=False,
            font=dict(size=9, color="#64748B"),
            yshift=12,
        )

    st.plotly_chart(fig, use_container_width=True)

except ImportError:
    st.error("Plotly is required for scatter charts. Install with: pip install plotly")
