import sys
from pathlib import Path

# The Lambda runs with src/ as its root, so import the handler the same way.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
