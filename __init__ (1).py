"""
config/color_palette.py
Centralised colour definitions for the Services Trading Comps dashboard.
Uses Permira brand palette: Midnight Blue + Vibrant Orange as primaries.
Secondary palette for chart data series differentiation.
"""

# ── Permira brand primaries ───────────────────────────────────────────────────
MIDNIGHT_BLUE   = "#001E62"
VIBRANT_ORANGE  = "#DC8633"
WHITE           = "#FFFFFF"

# Midnight Blue tints
MB_80 = "#334B81"
MB_40 = "#9999B1"
MB_25 = "#BFC5D8"
MB_10 = "#E5E7F0"

# Vibrant Orange tints
VO_80 = "#E39E5C"
VO_40 = "#EDC399"
VO_25 = "#F3D5B4"
VO_10 = "#FAF0E5"

# ── Permira secondary palette (charts and graphs only) ────────────────────────
PERMIRA_BLUE        = "#426DA9"
PERMIRA_TEAL        = "#41748D"
PERMIRA_LIGHT_BLUE  = "#A4C8E1"
PERMIRA_LIGHT_GREEN = "#B1C0BC"
PERMIRA_GREEN       = "#B7CE95"

# Chart colour sequence (for multi series plots)
CHART_COLORS = [
    MIDNIGHT_BLUE, VIBRANT_ORANGE, PERMIRA_BLUE,
    PERMIRA_TEAL, PERMIRA_LIGHT_BLUE, PERMIRA_GREEN,
    PERMIRA_LIGHT_GREEN,
]

# ── Sector colours (keyed by internal sector key) ────────────────────────────
SECTOR_COLORS: dict[str, str] = {
    "consulting":       MIDNIGHT_BLUE,
    "insurance":        VIBRANT_ORANGE,
    "it_services":      PERMIRA_BLUE,
    "info_data":        PERMIRA_TEAL,
    "wealth_mgmt":      "#6366F1",
    "alt_asset_mgmt":   "#8B5CF6",
    "supply_chain":     PERMIRA_GREEN,
    "field_engineering": "#D97706",
    "property":         "#059669",
    "education":        "#EC4899",
}

# ── Badge styles (light mode: bg, text) ───────────────────────────────────────
BADGE_STYLES: dict[str, tuple[str, str]] = {
    "consulting":       (MB_10,   MIDNIGHT_BLUE),
    "insurance":        (VO_10,   "#A0600A"),
    "it_services":      ("#E8F0FE", PERMIRA_BLUE),
    "info_data":        ("#E6F3F0", PERMIRA_TEAL),
    "wealth_mgmt":      ("#EEF2FF", "#4338CA"),
    "alt_asset_mgmt":   ("#F3EEFF", "#6D28D9"),
    "supply_chain":     ("#F0F9E8", "#4D7C0F"),
    "field_engineering": ("#FEF3C7", "#92400E"),
    "property":         ("#ECFDF5", "#065F46"),
    "education":        ("#FDF2F8", "#9D174D"),
}

# ── Plotly theme tokens ───────────────────────────────────────────────────────
PLOTLY_BG   = WHITE
PLOTLY_GRID = "#F3F4F6"
PLOTLY_TEXT = "#64748B"

# ── Semantic accent colours ───────────────────────────────────────────────────
GREEN  = "#059669"
YELLOW = "#D97706"
RED    = "#DC2626"
MUTED  = "#94A3B8"
TICKER_COLOR = MIDNIGHT_BLUE
