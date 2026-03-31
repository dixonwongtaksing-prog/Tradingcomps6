"""
fetcher/excel_override.py
Load FactSet override spreadsheet and apply values on top of Yahoo Finance data.
When you receive FactSet data, paste it into data/factset_overrides.xlsx and
this module will merge it into the DB snapshots.

Designed as a bridge: once full FactSet API integration is built,
this module can be retired.
"""

import pandas as pd
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def load_overrides(path: str | Path) -> dict[str, dict]:
    """Load factset_overrides.xlsx and return {ticker: {field: value}} dict.
    
    The Excel should have columns matching DB field names, with 'ticker' as key.
    Blank cells are ignored (only non-null values override).
    """
    path = Path(path)
    if not path.exists():
        return {}

    try:
        df = pd.read_excel(path, sheet_name=0)
    except Exception as e:
        logger.warning(f"Could not read overrides file: {e}")
        return {}

    if "ticker" not in df.columns:
        logger.warning("Override file missing 'ticker' column")
        return {}

    overrides = {}
    for _, row in df.iterrows():
        ticker = row.get("ticker")
        if pd.isna(ticker):
            continue
        ticker = str(ticker).strip()
        vals = {}
        for col in df.columns:
            if col == "ticker":
                continue
            v = row[col]
            if pd.notna(v):
                vals[col] = v
        if vals:
            overrides[ticker] = vals
    return overrides


def apply_overrides(snapshots: list[dict], overrides: dict[str, dict]) -> list[dict]:
    """Merge override values into snapshot dicts. Overrides win."""
    if not overrides:
        return snapshots
    for snap in snapshots:
        ticker = snap.get("ticker", "")
        if ticker in overrides:
            snap.update(overrides[ticker])
    return snapshots
