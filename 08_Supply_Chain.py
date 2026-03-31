"""
components/comp_table.py
Institutional HTML comp table renderer with sticky columns,
group headers, mean/median summary rows, and Permira styling.
"""

import html as _html_lib
import math
import numpy as np
import streamlit as st
import streamlit.components.v1 as _st_comps

from components.formatters import (
    fmt_dollar_m, fmt_multiple, fmt_ga_multiple,
    fmt_pct, fmt_margin, fmt_52wk, fmt_price,
    fmt_pe, fmt_yield, fmt_price_change,
)
from config.color_palette import BADGE_STYLES, MIDNIGHT_BLUE, VIBRANT_ORANGE


# ── Column definitions ────────────────────────────────────────────────────────
# (header_label, data_key, min_width_px, is_sticky, align, formatter_fn)
COLUMNS = [
    ("Company",         "name",             170, True,  "left",  lambda v: _html_lib.escape(str(v)) if v else ""),
    ("Ticker",          "ticker",            70, True,  "left",  lambda v: f'<b style="color:{MIDNIGHT_BLUE};">{v}</b>' if v else ""),
    ("Sub Sector",      "sub_sector",       130, False, "left",  lambda v: _html_lib.escape(str(v)[:30]) if v else ""),
    ("Mkt Cap",         "market_cap",        80, False, "right", fmt_dollar_m),
    ("TEV",             "enterprise_value",  80, False, "right", fmt_dollar_m),
    ("% 52W Hi",        "pct_52wk_high",     70, False, "right", fmt_52wk),
    ("NTM\nEV/Rev",     "ntm_ev_revenue",    76, False, "right", fmt_multiple),
    ("NTM\nEV/EBITDA",  "ntm_ev_ebitda",     76, False, "right", fmt_multiple),
    ("LTM\nEV/Rev",     "ltm_ev_revenue",    76, False, "right", fmt_multiple),
    ("LTM\nEV/EBITDA",  "ltm_ev_ebitda",     76, False, "right", fmt_multiple),
    ("GA\nEV/Rev",      "growth_adj_rev",    76, False, "right", fmt_ga_multiple),
    ("Rev\nGrowth",     "ntm_revenue_growth",76, False, "right", lambda v: fmt_pct(v, color_code=True)),
    ("Gross\nMargin",   "gross_margin",      76, False, "right", fmt_margin),
    ("EBITDA\nMargin",  "ebitda_margin",     76, False, "right", fmt_margin),
    ("PE",              "pe_ratio",          66, False, "right", fmt_pe),
    ("Div\nYield",      "dividend_yield",    66, False, "right", fmt_yield),
    ("2W Chg",          "price_change_2w",   70, False, "right", fmt_price_change),
    ("1M Chg",          "price_change_1m",   70, False, "right", fmt_price_change),
    ("3M Chg",          "price_change_3m",   70, False, "right", fmt_price_change),
    ("YTD",             "price_change_ytd",  70, False, "right", fmt_price_change),
]

# Column group headers: (label, col_span, bg_color, text_color, accent)
GROUPS = [
    ("",               3, "transparent", "transparent", "transparent"),  # sticky cols
    ("Market Data",    3, "#E5E7F0",     MIDNIGHT_BLUE, MIDNIGHT_BLUE),
    ("NTM Multiples",  2, "#FAF0E5",     "#A0600A",     VIBRANT_ORANGE),
    ("LTM Multiples",  2, "#F1F5F9",     "#334155",     "#64748B"),
    ("Growth Adj.",    1, "#EEF2FF",     "#3730A3",     "#6366F1"),
    ("Fundamentals",   3, "#ECFDF5",     "#065F46",     "#059669"),
    ("Valuation",      2, "#FDF2F8",     "#9D174D",     "#EC4899"),
    ("Price Perf.",    4, "#FEE2E2",     "#991B1B",     "#EF4444"),
]

GROUP_START_INDICES = set()
_idx = 0
for _, span, *_ in GROUPS:
    GROUP_START_INDICES.add(_idx)
    _idx += span

# Numeric columns for mean/median
NUMERIC_KEYS = [
    "market_cap", "enterprise_value", "pct_52wk_high",
    "ntm_ev_revenue", "ntm_ev_ebitda", "ltm_ev_revenue", "ltm_ev_ebitda",
    "growth_adj_rev", "ntm_revenue_growth", "gross_margin", "ebitda_margin",
    "pe_ratio", "dividend_yield",
    "price_change_2w", "price_change_1m", "price_change_3m", "price_change_ytd",
]


def _compute_summary(data: list[dict]) -> dict[str, dict]:
    """Compute mean and median for numeric columns."""
    summary = {"mean": {}, "median": {}}
    for key in NUMERIC_KEYS:
        vals = [d[key] for d in data if d.get(key) is not None
                and isinstance(d.get(key), (int, float))
                and not math.isnan(d[key])]
        if vals:
            summary["mean"][key] = float(np.mean(vals))
            summary["median"][key] = float(np.median(vals))
    return summary


def _render_group_header() -> str:
    """Build the top group header row."""
    cells = []
    for label, span, bg, txt, accent in GROUPS:
        if not label:
            cells.append(f'<th colspan="{span}" style="background:transparent;border:none;"></th>')
        else:
            cells.append(
                f'<th colspan="{span}" style="'
                f"background:{bg};color:{txt};font-size:9px;font-weight:700;"
                f"text-transform:uppercase;letter-spacing:0.06em;padding:6px 8px;"
                f"text-align:center;border-bottom:2px solid {accent};"
                f'white-space:nowrap;">{label}</th>'
            )
    return f"<tr>{''.join(cells)}</tr>"


def _render_col_headers() -> str:
    """Build the column header row."""
    cells = []
    for i, (label, key, min_w, sticky, align, _) in enumerate(COLUMNS):
        lbl = label.replace("\n", "<br>")
        border_left = "border-left:2px solid #E5E7EB;" if i in GROUP_START_INDICES and i > 0 else ""
        sticky_css = ""
        if sticky:
            left = 0 if i == 0 else 170
            sticky_css = f"position:sticky;left:{left}px;z-index:3;background:#FAFBFC;"
        cells.append(
            f'<th style="min-width:{min_w}px;padding:8px 6px;font-size:10px;'
            f"font-weight:600;text-transform:uppercase;letter-spacing:0.04em;"
            f"color:#64748B;text-align:{align};white-space:nowrap;"
            f"border-bottom:1px solid #E5E7EB;{border_left}{sticky_css}"
            f'">{lbl}</th>'
        )
    return f"<tr>{''.join(cells)}</tr>"


def _render_summary_row(label: str, values: dict, color: str) -> str:
    """Build a mean or median summary row."""
    cells = []
    for i, (_, key, min_w, sticky, align, fmt_fn) in enumerate(COLUMNS):
        border_left = "border-left:2px solid #E5E7EB;" if i in GROUP_START_INDICES and i > 0 else ""
        sticky_css = ""
        if sticky:
            left = 0 if i == 0 else 170
            sticky_css = f"position:sticky;left:{left}px;z-index:2;"
        if i == 0:
            content = f'<b style="color:{color};font-size:11px;">{label}</b>'
        elif key in values:
            content = fmt_fn(values[key])
        else:
            content = ""
        cells.append(
            f'<td style="padding:6px;text-align:{align};font-size:11px;'
            f"background:#F8FAFC;border-bottom:1px solid #E5E7EB;"
            f'{border_left}{sticky_css}">{content}</td>'
        )
    return f"<tr>{''.join(cells)}</tr>"


def _render_data_row(row: dict, idx: int) -> str:
    """Render a single company data row."""
    bg = "#FFFFFF" if idx % 2 == 0 else "#FAFBFC"
    cells = []
    for i, (_, key, min_w, sticky, align, fmt_fn) in enumerate(COLUMNS):
        border_left = "border-left:2px solid #E5E7EB;" if i in GROUP_START_INDICES and i > 0 else ""
        sticky_css = ""
        if sticky:
            left = 0 if i == 0 else 170
            sticky_css = f"position:sticky;left:{left}px;z-index:1;"
        val = row.get(key)
        try:
            content = fmt_fn(val) if val is not None else '<span style="color:#CBD5E1;">n/a</span>'
        except Exception:
            content = '<span style="color:#CBD5E1;">n/a</span>'
        cells.append(
            f'<td style="padding:5px 6px;text-align:{align};font-size:11px;'
            f"color:#111827;background:{bg};border-bottom:1px solid #F3F4F6;"
            f"white-space:nowrap;{border_left}{sticky_css}"
            f'">{content}</td>'
        )
    return f'<tr style="transition:background 0.1s;">{"".join(cells)}</tr>'


def render_comp_table(data: list[dict], title: str = "", height: int = 700):
    """Render a full institutional comp table with group headers, summary, and data rows."""
    if not data:
        st.info("No data available. Run the fetcher first.")
        return

    summary = _compute_summary(data)

    # Build HTML
    group_hdr = _render_group_header()
    col_hdr = _render_col_headers()
    mean_row = _render_summary_row("Mean", summary.get("mean", {}), MIDNIGHT_BLUE)
    median_row = _render_summary_row("Median", summary.get("median", {}), VIBRANT_ORANGE)
    data_rows = "".join(_render_data_row(row, i) for i, row in enumerate(data))

    table_html = f"""
    <div style="overflow-x:auto;border:1px solid #E5E7EB;border-radius:10px;
                background:#FFFFFF;box-shadow:0 1px 3px rgba(0,0,0,0.04);">
      <table style="border-collapse:collapse;width:100%;font-family:'Helvetica Neue',Arial,sans-serif;">
        <thead style="position:sticky;top:0;z-index:4;background:#FAFBFC;">
          {group_hdr}
          {col_hdr}
          {mean_row}
          {median_row}
        </thead>
        <tbody>
          {data_rows}
        </tbody>
      </table>
    </div>
    """

    # Use components.html for scrollable rendering
    full_html = f"""
    <html><head>
    <style>
      body {{ margin:0; padding:0; font-family:'Helvetica Neue',Arial,sans-serif; background:#FAFBFC; }}
      table {{ border-collapse:collapse; }}
      tr:hover td {{ background:#EFF6FF !important; }}
    </style>
    </head><body>{table_html}</body></html>
    """
    _st_comps.html(full_html, height=height, scrolling=True)
