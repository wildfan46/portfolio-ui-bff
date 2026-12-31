import json
from functools import lru_cache
from pathlib import Path

CONTENT_DIR = Path(__file__).with_name("content")

# Response key -> file in src/content/. The site keeps its own copy of any
# section that isn't listed here, so sections can move over one at a time.
SECTIONS = {
    "profile": "profile.json",
    "experience": "experience.json",
    "projects": "projects.json",
    "skills": "skills.json",
    "offTheClock": "offTheClock.json",
}


@lru_cache(maxsize=1)
def site_content() -> dict:
    """The sections the site loads from GET /?view=site, read once per Lambda container."""
    content = {}
    for key, filename in SECTIONS.items():
        with (CONTENT_DIR / filename).open(encoding="utf-8") as f:
            content[key] = json.load(f)
    return content
