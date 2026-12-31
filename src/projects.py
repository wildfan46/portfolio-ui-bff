import json
from functools import lru_cache
from pathlib import Path

PROJECTS_FILE = Path(__file__).with_name("projects.json")


@lru_cache(maxsize=1)
def load_projects() -> list:
    """Project cards shown on the site, read once per Lambda container."""
    with PROJECTS_FILE.open(encoding="utf-8") as f:
        return json.load(f)
