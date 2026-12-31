import json
import re

import pytest

import app
from content import CONTENT_DIR, SECTIONS, site_content


def get(params=None, path="/"):
    return {"httpMethod": "GET", "path": path, "queryStringParameters": params}


@pytest.fixture(autouse=True)
def no_config(monkeypatch):
    """Site content requests must never touch SSM or Todoist."""
    def fail():
        raise AssertionError("get_config should not be called for site content")
    monkeypatch.setattr(app, "get_config", fail)


def test_site_view_returns_every_section():
    res = app.lambda_handler(get({"view": "site"}), None)

    assert res["statusCode"] == 200
    assert res["headers"]["Access-Control-Allow-Origin"] == "https://www.austinluing.com"
    assert res["headers"]["Cache-Control"] == "public, max-age=300"
    body = json.loads(res["body"])
    assert body == site_content()
    assert set(body) == set(SECTIONS)


@pytest.mark.parametrize("view", ["projects", "experience", ""])
def test_unknown_view_is_a_404_without_calling_todoist(view):
    res = app.lambda_handler(get({"view": view}), None)

    assert res["statusCode"] == 404
    assert res["headers"]["Access-Control-Allow-Origin"] == "https://www.austinluing.com"
    assert json.loads(res["body"]) == {"message": f"unknown view: {view}"}


def test_every_section_file_exists():
    for filename in SECTIONS.values():
        assert (CONTENT_DIR / filename).is_file(), filename


def test_projects_match_what_the_site_expects():
    projects = site_content()["projects"]

    assert projects, "projects.json should not be empty"
    titles = [p["title"] for p in projects]
    assert len(titles) == len(set(titles))
    for project in projects:
        assert set(project) == {"title", "description", "tech", "type", "link"}
        assert project["type"] in {"Full Stack", "Backend", "Automation", "Front End"}
        for key in ("title", "description", "type"):
            assert isinstance(project[key], str) and project[key].strip()
        assert project["tech"] and all(isinstance(t, str) and t.strip() for t in project["tech"])
        assert len(project["tech"]) == len(set(project["tech"]))
        # The site drops any link that isn't https.
        assert re.match(r"^https://github\.com/wildfan46/", project["link"])
