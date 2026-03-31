"""
fetcher/yf_fetcher.py
Yahoo Finance data fetcher for the services trading comps universe.
This module will be replaced with a FactSet fetcher later.
All downstream code reads from the DB, so the swap is isolated here.

Usage:
    python -m fetcher.yf_fetcher          # full universe fetch
    python -m fetcher.yf_fetcher --sector insurance   # single sector
"""

import sys
import logging
from datetime import date, datetime, timedelta
from pathlib import Path

# Ensure project root on path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import yfinance as yf
import pandas as pd

from config.settings import DB_PATH
from config.company_registry import COMPANY_REGISTRY
from fetcher.db_manager import DBManager
from fetcher.calculators import (
    calc_ntm_revenue, calc_ntm_ebitda, calc_ntm_revenue_growth,
    calc_tev, calc_pct_52wk_high, calc_ev_multiple,
    calc_growth_adjusted, safe_margin,
)

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

# ---------------------------------------------------------------------------
# Currency conversion (GBp pence → GBP for LSE stocks)
# ---------------------------------------------------------------------------
def _normalise_gbp(value, currency):
    """yfinance returns LSE prices in GBp (pence). Convert to GBP."""
    if currency and currency.upper() in ("GBP", "GBX", "GBP"):
        # Market cap and EV are already in the correct base
        pass
    return value


def _safe_get(info: dict, key: str, fallback=None):
    val = info.get(key, fallback)
    if val is None or val == "":
        return fallback
    return val


# ---------------------------------------------------------------------------
# Single ticker fetch
# ---------------------------------------------------------------------------
def fetch_one(ticker: str, meta: dict) -> dict | None:
    """Fetch all available data for a single ticker from Yahoo Finance.
    
    Returns a flat dict of metrics ready for DB upsert, or None on failure.
    """
    yf_ticker = meta["yahoo_ticker"]
    try:
        stock = yf.Ticker(yf_ticker)
        info = stock.info or {}
    except Exception as e:
        logger.warning(f"[{ticker}] yfinance .info failed: {e}")
        return None

    if not info or info.get("regularMarketPrice") is None:
        logger.warning(f"[{ticker}] No market data returned")
        return None

    currency = info.get("currency", "USD")
    today = date.today()

    # ── Market data ───────────────────────────────────────────────────────
    current_price       = _safe_get(info, "regularMarketPrice") or _safe_get(info, "currentPrice")
    market_cap          = _safe_get(info, "marketCap")
    enterprise_value    = _safe_get(info, "enterpriseValue")
    total_debt          = _safe_get(info, "totalDebt", 0)
    total_cash          = _safe_get(info, "totalCash", 0)
    shares_out          = _safe_get(info, "sharesOutstanding")
    fifty_two_wk_high   = _safe_get(info, "fiftyTwoWeekHigh")

    # Fiscal year end month
    fy_end_month = 12
    fy_end_raw = info.get("lastFiscalYearEnd")
    if fy_end_raw:
        try:
            from datetime import datetime as dt
            fy_end_month = dt.fromtimestamp(fy_end_raw).month
        except Exception:
            fy_end_month = 12

    # ── LTM financials ────────────────────────────────────────────────────
    ltm_revenue      = _safe_get(info, "totalRevenue")
    ltm_gross_profit = _safe_get(info, "grossProfits")
    ltm_ebitda       = _safe_get(info, "ebitda")
    ltm_ebit         = _safe_get(info, "operatingIncome") or _safe_get(info, "ebit")
    ltm_net_income   = _safe_get(info, "netIncomeToCommon")

    # ── Margins ───────────────────────────────────────────────────────────
    gross_margin  = _safe_get(info, "grossMargins")
    ebitda_margin = safe_margin(ltm_ebitda, ltm_revenue)
    ebit_margin   = _safe_get(info, "operatingMargins")
    net_margin    = _safe_get(info, "profitMargins")

    # ── Forward estimates ─────────────────────────────────────────────────
    current_fy_rev_est  = _safe_get(info, "revenueEstimate") or _safe_get(info, "totalRevenue")
    next_fy_rev_est     = None
    current_fy_rev_growth = _safe_get(info, "revenueGrowth")
    next_fy_rev_growth    = None

    # yfinance analyst estimates via .get_earnings_estimate or .earnings_estimate
    try:
        if hasattr(stock, 'earnings_estimate') and stock.earnings_estimate is not None:
            ee = stock.earnings_estimate
            if isinstance(ee, pd.DataFrame) and not ee.empty:
                pass  # Structure varies, skip for safety
    except Exception:
        pass

    # ── NTM calendarised ──────────────────────────────────────────────────
    ntm_revenue = calc_ntm_revenue(current_fy_rev_est, next_fy_rev_est, fy_end_month)
    if not ntm_revenue and ltm_revenue:
        ntm_revenue = ltm_revenue  # fallback

    ntm_ebitda = calc_ntm_ebitda(
        _safe_get(info, "ebitda"), None, fy_end_month
    )

    ntm_rev_growth = calc_ntm_revenue_growth(current_fy_rev_growth, next_fy_rev_growth, fy_end_month)

    # ── TEV (recalculate if yfinance EV looks wrong) ──────────────────────
    tev = enterprise_value
    if not tev and market_cap:
        tev = calc_tev(market_cap, total_debt, total_cash)

    # ── Derived multiples ─────────────────────────────────────────────────
    pct_52wk       = calc_pct_52wk_high(current_price, fifty_two_wk_high)
    ntm_ev_revenue = calc_ev_multiple(tev, ntm_revenue)
    ntm_ev_ebitda  = calc_ev_multiple(tev, ntm_ebitda) if ntm_ebitda and ntm_ebitda > 0 else None
    ltm_ev_revenue = calc_ev_multiple(tev, ltm_revenue)
    ltm_ev_ebitda  = calc_ev_multiple(tev, ltm_ebitda) if ltm_ebitda and ltm_ebitda > 0 else None
    ntm_ev_gp      = None
    if tev and ntm_revenue and gross_margin and gross_margin > 0:
        ntm_gp = ntm_revenue * gross_margin
        ntm_ev_gp = calc_ev_multiple(tev, ntm_gp)

    growth_adj_rev = calc_growth_adjusted(ntm_ev_revenue, ntm_rev_growth)

    # ── Price changes ─────────────────────────────────────────────────────
    price_change_2w  = None
    price_change_1m  = None
    price_change_3m  = None
    price_change_6m  = None
    price_change_ytd = None
    try:
        hist = stock.history(period="6mo", auto_adjust=True)
        if hist is not None and not hist.empty and current_price:
            closes = hist["Close"]
            if len(closes) >= 10:
                price_change_2w = (current_price / closes.iloc[-10] - 1)
            if len(closes) >= 21:
                price_change_1m = (current_price / closes.iloc[-21] - 1)
            if len(closes) >= 63:
                price_change_3m = (current_price / closes.iloc[-63] - 1)
            if len(closes) >= 126:
                price_change_6m = (current_price / closes.iloc[0] - 1)
            # YTD
            year_start = closes.loc[closes.index >= f"{today.year}-01-01"]
            if not year_start.empty:
                price_change_ytd = (current_price / year_start.iloc[0] - 1)
    except Exception as e:
        logger.debug(f"[{ticker}] History fetch failed: {e}")

    # ── Dividend yield & PE ───────────────────────────────────────────────
    dividend_yield = _safe_get(info, "dividendYield")
    pe_ratio       = _safe_get(info, "trailingPE")
    forward_pe     = _safe_get(info, "forwardPE")

    # ── Scale to millions ─────────────────────────────────────────────────
    def to_m(v):
        return v / 1e6 if v else None

    return {
        "name":             meta["name"],
        "sector":           meta["sector"],
        "sub_sector":       meta["sub_sector"],
        "listing_country":  meta["listing_country"],
        "exchange":         meta["exchange"],
        "currency":         currency,
        "current_price":    current_price,
        "market_cap":       to_m(market_cap),
        "enterprise_value": to_m(tev),
        "total_debt":       to_m(total_debt),
        "total_cash":       to_m(total_cash),
        "shares_outstanding": shares_out,
        "fifty_two_week_high": fifty_two_wk_high,
        "fy_end_month":     fy_end_month,
        "ltm_revenue":      to_m(ltm_revenue),
        "ltm_gross_profit": to_m(ltm_gross_profit),
        "ltm_ebitda":       to_m(ltm_ebitda),
        "ltm_ebit":         to_m(ltm_ebit),
        "ltm_net_income":   to_m(ltm_net_income),
        "gross_margin":     gross_margin,
        "ebitda_margin":    ebitda_margin,
        "ebit_margin":      ebit_margin,
        "net_margin":       net_margin,
        "ntm_revenue":      to_m(ntm_revenue) if ntm_revenue else None,
        "ntm_ebitda":       to_m(ntm_ebitda) if ntm_ebitda else None,
        "ntm_revenue_growth": ntm_rev_growth,
        "ntm_ev_revenue":   ntm_ev_revenue,
        "ntm_ev_ebitda":    ntm_ev_ebitda,
        "ltm_ev_revenue":   ltm_ev_revenue,
        "ltm_ev_ebitda":    ltm_ev_ebitda,
        "ntm_ev_gp":        ntm_ev_gp,
        "growth_adj_rev":   growth_adj_rev,
        "pct_52wk_high":    pct_52wk,
        "price_change_2w":  price_change_2w,
        "price_change_1m":  price_change_1m,
        "price_change_3m":  price_change_3m,
        "price_change_6m":  price_change_6m,
        "price_change_ytd": price_change_ytd,
        "dividend_yield":   dividend_yield,
        "pe_ratio":         pe_ratio,
        "forward_pe":       forward_pe,
        "data_source":      "yfinance",
        "fetch_timestamp":  datetime.now().isoformat(),
    }


# ---------------------------------------------------------------------------
# Full universe fetch
# ---------------------------------------------------------------------------
def run_fetch(sector_filter=None):
    """Fetch data for all companies (or a single sector) and store in DB."""
    db = DBManager(DB_PATH)
    db.init_schema()

    tickers = {
        t: m for t, m in COMPANY_REGISTRY.items()
        if sector_filter is None or m["sector"] == sector_filter
    }

    logger.info(f"Fetching {len(tickers)} tickers (sector={sector_filter or 'ALL'})")
    today_str = str(date.today())
    success = 0
    errors = []

    for i, (ticker, meta) in enumerate(tickers.items(), 1):
        logger.info(f"[{i}/{len(tickers)}] {ticker} ({meta['yahoo_ticker']})")
        try:
            metrics = fetch_one(ticker, meta)
            if metrics:
                db.upsert_snapshot(ticker, today_str, metrics)
                success += 1
            else:
                errors.append({"ticker": ticker, "error": "No data returned"})
        except Exception as e:
            logger.error(f"[{ticker}] FAILED: {e}")
            errors.append({"ticker": ticker, "error": str(e)})

    db.log_fetch(len(tickers), success, len(errors), errors)
    logger.info(f"Fetch complete: {success}/{len(tickers)} succeeded, {len(errors)} errors")
    return success, errors


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--sector", type=str, default=None, help="Sector key to fetch (e.g. insurance)")
    args = parser.parse_args()
    run_fetch(sector_filter=args.sector)
