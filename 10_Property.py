"""
views/11_Education.py
Sector comp table page for education.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from components.sector_page import render_sector_page

render_sector_page("education")
