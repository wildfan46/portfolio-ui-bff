import json

import pytest

import app

CONFIG = {
    "TODOIST_API_TOKEN": "token",
    "PROFESSIONAL_PROJECT_ID": "project",
    "GROWTH_SECTION_ID": "section",
}


@pytest.fixture(autouse=True)
def fake_config(monkeypatch):
    monkeypatch.setattr(app, "get_config", lambda: CONFIG)


def test_get_returns_todoist_counts(monkeypatch):
    monkeypatch.setattr(app.todoist, "get_todays_completed_tasks_count", lambda token: 3)
    monkeypatch.setattr(app.todoist, "get_current_open_tasks_count", lambda token: 5)

    res = app.lambda_handler({"httpMethod": "GET", "path": "/"}, None)

    assert res["statusCode"] == 200
    assert "Cache-Control" not in res["headers"]
    assert json.loads(res["body"]) == {"completed": 3, "open": 5}


def test_post_creates_a_todoist_task(monkeypatch):
    calls = []

    def create(*args):
        calls.append(args)
        return "task-1"

    monkeypatch.setattr(app.todoist, "create_todoist_task", create)
    body = json.dumps({"email": "someone@example.com", "description": "Hello"})

    res = app.lambda_handler({"httpMethod": "POST", "path": "/", "body": body}, None)

    assert json.loads(res["body"]) == {"id": "task-1"}
    assert calls == [("token", "project", "section", "someone@example.com", "Hello")]


def test_get_without_a_view_still_returns_counts(monkeypatch):
    monkeypatch.setattr(app.todoist, "get_todays_completed_tasks_count", lambda token: 0)
    monkeypatch.setattr(app.todoist, "get_current_open_tasks_count", lambda token: 0)

    res = app.lambda_handler({"httpMethod": "GET", "path": "/", "queryStringParameters": {}}, None)

    assert json.loads(res["body"]) == {"completed": 0, "open": 0}


def test_post_with_a_view_still_creates_a_task(monkeypatch):
    monkeypatch.setattr(app.todoist, "create_todoist_task", lambda *a: "task-2")
    event = {"httpMethod": "POST", "path": "/", "queryStringParameters": {"view": "site"}, "body": "{}"}

    res = app.lambda_handler(event, None)

    assert json.loads(res["body"]) == {"id": "task-2"}


def test_unknown_method(monkeypatch):
    res = app.lambda_handler({"httpMethod": "DELETE", "path": "/"}, None)

    assert res["statusCode"] == 200
    assert json.loads(res["body"]) == {"message": "unknown request type"}
