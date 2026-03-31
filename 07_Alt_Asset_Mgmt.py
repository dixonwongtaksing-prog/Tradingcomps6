"""
views/04_IT_Services.py
Sector comp table page for it_services.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from components.sector_page import render_sector_page

render_sector_page("it_services")
