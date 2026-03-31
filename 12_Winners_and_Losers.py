"""
views/08_Supply_Chain.py
Sector comp table page for supply_chain.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from components.sector_page import render_sector_page

render_sector_page("supply_chain")
