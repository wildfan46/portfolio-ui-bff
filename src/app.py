import json

from config import get_config
from content import site_content
import todoist

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "https://www.austinluing.com",
    "Access-Control-Allow-Headers": "Content-Type,Authorization",
    "Access-Control-Allow-Methods": "GET,POST,OPTIONS"
}


def requested_view(event):
    """The ?view= value of a request, or None."""
    params = event.get('queryStringParameters') or {}
    return params.get('view')


def respond(body, extra_headers=None, status=200):
    return {
        "statusCode": status,
        "headers": {**CORS_HEADERS, **(extra_headers or {})},
        "body": json.dumps(body)
    }


def lambda_handler(event, context):
    print(f"Received event: {json.dumps(event)}")
    print(f"context: {context}")

    method = event.get('httpMethod')

    view = requested_view(event)
    if method == "GET" and view is not None:
        # Site content is public and static, so it needs no Todoist config.
        if view == "site":
            return respond(site_content(), {"Cache-Control": "public, max-age=300"})
        return respond({"message": f"unknown view: {view}"}, status=404)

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
