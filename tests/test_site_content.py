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


# The checks below mirror portfolio-ui's src/site/parse.ts. A section that
# fails them there is dropped and the site shows its bundled copy instead.

def is_text(value):
    return isinstance(value, str) and value.strip() != ""


def is_text_list(value):
    return isinstance(value, list) and all(is_text(v) for v in value)


def test_site_serves_every_section_it_reads():
    assert set(site_content()) == {"profile", "experience", "projects", "skills", "offTheClock"}


def test_profile_matches_what_the_site_expects():
    profile = site_content()["profile"]

    assert set(profile) == {"name", "location", "summary", "links"}
    for key in ("name", "location", "summary"):
        assert is_text(profile[key])
    links = profile["links"]
    assert set(links) == {"github", "linkedin", "email"}
    assert links["github"].startswith("https://")
    assert links["linkedin"].startswith("https://")
    assert links["email"].startswith("mailto:")


def test_experience_matches_what_the_site_expects():
    experience = site_content()["experience"]

    assert experience
    assert experience[0]["roles"][0]["date"].endswith("Present"), "current role first"
    for company in experience:
        assert set(company) == {"company", "location", "roles"}
        assert is_text(company["company"]) and is_text(company["location"])
        assert company["roles"]
        for role in company["roles"]:
            assert set(role) <= {"title", "team", "date", "impact", "highlights", "tags"}
            for key in ("title", "date", "impact"):
                assert is_text(role[key]), (company["company"], key)
            assert isinstance(role["team"], str)
            assert role["impact"].endswith(".")
            assert is_text_list(role["tags"]) and len(role["tags"]) == len(set(role["tags"]))
            if "highlights" in role:
                assert is_text_list(role["highlights"])


def test_skills_match_what_the_site_expects():
    skills = site_content()["skills"]

    assert skills
    assert skills[0]["skills"][0] == "Java", "Java leads the skills list"
    for group in skills:
        assert set(group) == {"label", "skills"}
        assert is_text(group["label"]) and is_text_list(group["skills"]) and group["skills"]


def test_off_the_clock_matches_what_the_site_expects():
    items = site_content()["offTheClock"]

    assert items
    for item in items:
        assert set(item) == {"title", "description"}
        assert is_text(item["title"]) and is_text(item["description"])
