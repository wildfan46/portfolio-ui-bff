import json

from config import get_config
from projects import load_projects
import todoist

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "https://www.austinluing.com",
    "Access-Control-Allow-Headers": "Content-Type,Authorization",
    "Access-Control-Allow-Methods": "GET,POST,OPTIONS"
}


def is_projects_request(event) -> bool:
    """GET /projects, or GET /?view=projects for an API with only a root route."""
    path = (event.get('path') or '').rstrip('/')
    params = event.get('queryStringParameters') or {}
    return path.endswith('/projects') or params.get('view') == 'projects'


def respond(body, extra_headers=None):
    return {
        "statusCode": 200,
        "headers": {**CORS_HEADERS, **(extra_headers or {})},
        "body": json.dumps(body)
    }


def lambda_handler(event, context):
    print(f"Received event: {json.dumps(event)}")
    print(f"context: {context}")

    method = event.get('httpMethod')

    # Project cards are public and static, so they need no Todoist config.
    if method == "GET" and is_projects_request(event):
        return respond(
            {"projects": load_projects()},
            {"Cache-Control": "public, max-age=300"}
        )

    config = get_config()

    if method == "GET":
        completed = todoist.get_todays_completed_tasks_count(config['TODOIST_API_TOKEN'])
        today = todoist.get_current_open_tasks_count(config['TODOIST_API_TOKEN'])
        response_body = {
            "completed": completed,
            "open": today
        }
    elif method == "POST":
        body = json.loads(event.get('body', '{}'))
        target_email = body.get('email', 'Unknown Email')
        target_description = body.get('description', None)

        task_id = todoist.create_todoist_task(
            config['TODOIST_API_TOKEN'],
            config['PROFESSIONAL_PROJECT_ID'],
            config['GROWTH_SECTION_ID'],
            target_email,
            target_description
        )
        response_body = {
            "id": task_id
        }
    else:
        response_body = {
            "message": "unknown request type"
        }

    return respond(response_body)
