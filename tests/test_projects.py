import json
import re

import pytest

import app
from projects import load_projects

REQUIRED_KEYS = {"title", "description", "tech", "type", "link"}


def get(path="/", params=None):
    return {"httpMethod": "GET", "path": path, "queryStringParameters": params}


@pytest.fixture(autouse=True)
def no_config(monkeypatch):
    """Project requests must never touch SSM or Todoist."""
    def fail():
        raise AssertionError("get_config should not be called for projects")
    monkeypatch.setattr(app, "get_config", fail)


@pytest.mark.parametrize("event", [
    get("/projects"),
    get("/projects/"),
    get("/prod/projects"),
    get("/", {"view": "projects"}),
    get(None, {"view": "projects"}),
])
def test_projects_routes_return_project_list(event):
    res = app.lambda_handler(event, None)

    assert res["statusCode"] == 200
    assert res["headers"]["Access-Control-Allow-Origin"] == "https://www.austinluing.com"
    assert res["headers"]["Cache-Control"] == "public, max-age=300"
    assert json.loads(res["body"]) == {"projects": load_projects()}


@pytest.mark.parametrize("event", [
    get("/"),
    get("/", {"view": "other"}),
    get("/projects-old"),
])
def test_other_paths_are_not_projects(event):
    assert app.is_projects_request(event) is False


def test_post_to_projects_is_not_served_projects(monkeypatch):
    monkeypatch.setattr(app, "get_config", lambda: {
        "TODOIST_API_TOKEN": "t", "PROFESSIONAL_PROJECT_ID": "p", "GROWTH_SECTION_ID": "s",
    })
    monkeypatch.setattr(app.todoist, "create_todoist_task", lambda *a: "task-1")

    res = app.lambda_handler({"httpMethod": "POST", "path": "/projects", "body": "{}"}, None)

    assert json.loads(res["body"]) == {"id": "task-1"}


def test_projects_file_matches_what_the_site_expects():
    projects = load_projects()

    assert projects, "projects.json should not be empty"
    titles = [p["title"] for p in projects]
    assert len(titles) == len(set(titles))
    for project in projects:
        assert set(project) == REQUIRED_KEYS
        assert all(isinstance(project[k], str) and project[k] for k in REQUIRED_KEYS - {"tech"})
        assert project["tech"] and all(isinstance(t, str) and t for t in project["tech"])
        assert len(project["tech"]) == len(set(project["tech"]))
        assert re.match(r"^https://github\.com/wildfan46/", project["link"])
