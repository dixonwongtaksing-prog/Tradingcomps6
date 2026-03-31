"""
fetcher/calculators.py
Financial metric calculations: NTM calendarization, multiples, price changes.
Mirrors the Tech Multiples logic adapted for services universe.
"""

from datetime import date
import logging

logger = logging.getLogger(__name__)

# Validation thresholds
MAX_REASONABLE_TEV_REV = 80.0
MIN_REASONABLE_TEV = 5e6


def calc_ntm_revenue(current_fy_rev_est, next_fy_rev_est, fy_end_month):
    """NTM Revenue via weighted interpolation of FY estimates."""
    if not current_fy_rev_est and not next_fy_rev_est:
        return None
    if not current_fy_rev_est:
        return next_fy_rev_est
    if not next_fy_rev_est:
        return current_fy_rev_est

    today = date.today()
    fy_end_year = today.year if today.month <= fy_end_month else today.year + 1
    months_remaining = max(0, min(12, (fy_end_year - today.year) * 12 + fy_end_month - today.month))

    w_curr = months_remaining / 12.0
    return (w_curr * current_fy_rev_est) + ((1.0 - w_curr) * next_fy_rev_est)


def calc_ntm_ebitda(current_fy_ebitda_est, next_fy_ebitda_est, fy_end_month):
    """NTM EBITDA via weighted interpolation of FY estimates."""
    if not current_fy_ebitda_est and not next_fy_ebitda_est:
        return None
    if not current_fy_ebitda_est:
        return next_fy_ebitda_est
    if not next_fy_ebitda_est:
        return current_fy_ebitda_est

    today = date.today()
    fy_end_year = today.year if today.month <= fy_end_month else today.year + 1
    months_remaining = max(0, min(12, (fy_end_year - today.year) * 12 + fy_end_month - today.month))

    w_curr = months_remaining / 12.0
    return (w_curr * current_fy_ebitda_est) + ((1.0 - w_curr) * next_fy_ebitda_est)


def calc_ntm_revenue_growth(current_fy_rev_growth, next_fy_rev_growth, fy_end_month):
    """NTM Revenue Growth via blended analyst growth rates."""
    today = date.today()
    fy_end_year = today.year if today.month <= fy_end_month else today.year + 1
    months_remaining = max(0, min(12, (fy_end_year - today.year) * 12 + fy_end_month - today.month))

    w_curr = months_remaining / 12.0
    w_next = 1.0 - w_curr

    if current_fy_rev_growth is not None and next_fy_rev_growth is not None:
        return w_curr * current_fy_rev_growth + w_next * next_fy_rev_growth
    return current_fy_rev_growth or next_fy_rev_growth


def calc_tev(market_cap, total_debt, total_cash):
    """TEV = Market Cap + Total Debt  Total Cash."""
    if not market_cap:
        return None
    return market_cap + (total_debt or 0) - (total_cash or 0)


def calc_pct_52wk_high(current_price, fifty_two_week_high):
    if current_price and fifty_two_week_high and fifty_two_week_high > 0:
        return current_price / fifty_two_week_high
    return None


def calc_ev_multiple(tev, denominator):
    """Generic EV / X multiple with validation."""
    if tev and denominator and denominator > 0:
        result = tev / denominator
        if result < MAX_REASONABLE_TEV_REV:
            return result
    return None


def calc_growth_adjusted(ev_multiple, growth_rate):
    """Growth adjusted multiple = EV/Rev / NTM Rev Growth (x100 if decimal)."""
    if ev_multiple and growth_rate and growth_rate > 0:
        g = growth_rate * 100 if growth_rate < 1 else growth_rate
        if g > 0:
            return ev_multiple / g
    return None


def safe_margin(numerator, denominator):
    """Safe division for margin calculations."""
    if numerator is not None and denominator and denominator > 0:
        return numerator / denominator
    return None
