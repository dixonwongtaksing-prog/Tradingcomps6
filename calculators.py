"""
config/settings.py
Centralised configuration for the Services Trading Comps dashboard.
All paths, sector definitions, display names, and feature flags live here.
"""

from pathlib import Path

# ── Paths ─────────────────────────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "services_comps.db"
UNIVERSE_PATH = DATA_DIR / "expanded_services_universe_us_uk.xlsx"
FACTSET_OVERRIDE_PATH = DATA_DIR / "factset_overrides.xlsx"

# ── Sector registry (internal key → display name) ────────────────────────────
SECTOR_DISPLAY: dict[str, str] = {
    "consulting":       "Consulting & Professional Services",
    "insurance":        "Insurance Services",
    "it_services":      "IT Services",
    "info_data":        "Information & Data Services",
    "wealth_mgmt":      "Wealth Management & Advisory",
    "alt_asset_mgmt":   "Alternative Asset Management",
    "supply_chain":     "Supply Chain Services",
    "field_engineering": "Field Services, Engineering & TIC",
    "property":         "Property Services",
    "education":        "Education",
}

# Short labels for badges and tight spaces
SECTOR_SHORT: dict[str, str] = {
    "consulting":       "Consulting",
    "insurance":        "Insurance",
    "it_services":      "IT Services",
    "info_data":        "Info & Data",
    "wealth_mgmt":      "Wealth Mgmt",
    "alt_asset_mgmt":   "Alt Assets",
    "supply_chain":     "Supply Chain",
    "field_engineering": "Field & Eng",
    "property":         "Property",
    "education":        "Education",
}

# ── Data source flag (swap when migrating to FactSet) ─────────────────────────
DATA_SOURCE = "Yahoo Finance"  # Change to "FactSet" after migration
