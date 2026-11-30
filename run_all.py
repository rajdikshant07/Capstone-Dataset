"""
Top-level entrypoint delegating to LandStack_Module1/run_all.py
"""
import sys
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODULE1_DIR = ROOT / "LandStack_Module1"
RUN_SCRIPT = MODULE1_DIR / "run_all.py"

if __name__ == "__main__":
    if not RUN_SCRIPT.exists():
        print(f"Error: Could not find {RUN_SCRIPT}")
        sys.exit(1)
    # Run the module 1 runner
    ret = subprocess.run([sys.executable, str(RUN_SCRIPT)], cwd=str(MODULE1_DIR))
    sys.exit(ret.returncode)
