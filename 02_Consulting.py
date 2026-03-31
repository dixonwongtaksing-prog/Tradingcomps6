"""
components/formatters.py
Cell formatters for the HTML comp tables.
Each function takes a raw value and returns an HTML string for table cells.
Colour coding follows institutional conventions (green = good, red = bad).
"""

import math


def _is_valid(v):
    return v is not None and not (isinstance(v, float) and math.isnan(v))


def fmt_dollar_m(v):
    """Format dollar value in millions."""
    if not _is_valid(v):
        return '<span style="color:#CBD5E1;">n/a</span>'
    if abs(v) >= 1000:
        return f"${v/1000:,.1f}B"
    return f"${v:,.0f}M"


def fmt_multiple(v):
    """Format a valuation multiple like 12.3x."""
    if not _is_valid(v) or v <= 0:
        return '<span style="color:#CBD5E1;">n/a</span>'
    return f"{v:.1f}x"


def fmt_ga_multiple(v):
    """Format growth-adjusted multiple like 0.45x."""
    if not _is_valid(v) or v <= 0:
        return '<span style="color:#CBD5E1;">n/a</span>'
    return f"{v:.2f}x"


def fmt_pct(v, color_code=False, invert=False):
    """Format a percentage. color_code: green if positive, red if negative."""
    if not _is_valid(v):
        return '<span style="color:#CBD5E1;">n/a</span>'
    pct = v * 100 if abs(v) < 2 else v  # handle both decimal and already-pct
    sign = "+" if pct > 0 else ""
    if color_code:
        if invert:
            color = "#DC2626" if pct > 0 else "#059669"
        else:
            color = "#059669" if pct > 0 else "#DC2626"
        return f'<span style="color:{color};font-weight:500;">{sign}{pct:.1f}%</span>'
    return f"{sign}{pct:.1f}%"


def fmt_margin(v):
    """Format margin as percentage with color coding."""
    if not _is_valid(v):
        return '<span style="color:#CBD5E1;">n/a</span>'
    pct = v * 100 if abs(v) < 2 else v
    if pct >= 30:
        color = "#059669"
    elif pct >= 15:
        color = "#D97706"
    elif pct >= 0:
        color = "#111827"
    else:
        color = "#DC2626"
    return f'<span style="color:{color};">{pct:.1f}%</span>'


def fmt_52wk(v):
    """Format % of 52 week high with gradient colouring."""
    if not _is_valid(v):
        return '<span style="color:#CBD5E1;">n/a</span>'
    pct = v * 100 if v <= 2 else v
    if pct >= 90:
        color = "#059669"
    elif pct >= 75:
        color = "#D97706"
    else:
        color = "#DC2626"
    return f'<span style="color:{color};">{pct:.0f}%</span>'


def fmt_price(v, currency="USD"):
    """Format a stock price."""
    if not _is_valid(v):
        return '<span style="color:#CBD5E1;">n/a</span>'
    sym = "£" if currency in ("GBP", "GBX", "GBp") else "$"
    return f"{sym}{v:,.2f}"


def fmt_pe(v):
    """Format PE ratio."""
    if not _is_valid(v) or v <= 0 or v > 200:
        return '<span style="color:#CBD5E1;">n/a</span>'
    return f"{v:.1f}x"


def fmt_yield(v):
    """Format dividend yield."""
    if not _is_valid(v):
        return '<span style="color:#CBD5E1;">n/a</span>'
    pct = v * 100 if v < 1 else v
    return f"{pct:.1f}%"


def fmt_price_change(v):
    """Format price change with color and sign."""
    return fmt_pct(v, color_code=True)
