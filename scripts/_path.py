# Lets `python scripts/xyz.py` find the `tutor` package without installing it.
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
