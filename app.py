"""Root Streamlit entry point for the BTC Event paper-trading dashboard.

This shim keeps the original source package intact while making the documented
project-root launch command work: ``streamlit run app.py``.
"""

from pathlib import Path
import runpy
import sys


SOURCE_DIR = Path(__file__).resolve().parent / "gate_btc_event_bot_v5_binance"
if not SOURCE_DIR.is_dir():
    raise RuntimeError(f"Application source directory is missing: {SOURCE_DIR}")

sys.path.insert(0, str(SOURCE_DIR))
runpy.run_path(str(SOURCE_DIR / "dashboard.py"), run_name="__main__")
