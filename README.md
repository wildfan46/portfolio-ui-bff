# portfolio-ui-bff

[![CI/CD](https://github.com/wildfan46/portfolio-ui-bff/actions/workflows/deploy-lambda.yml/badge.svg)](https://github.com/wildfan46/portfolio-ui-bff/actions/workflows/deploy-lambda.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A backend-for-frontend (BFF) service for the portfolio-ui project. This service acts as an intermediary between the frontend and backend APIs, providing tailored endpoints and aggregating data as needed for the portfolio-ui.

## Features

- Aggregates and transforms backend API responses for frontend consumption
- Handles authentication and session management
- Provides custom endpoints optimized for luing-ui
- Simplifies frontend logic by centralizing backend interactions

## Endpoints

| Method | Path | What it does |
| --- | --- | --- |
| `GET` | `/?view=site` | Returns the site's content sections from `src/content/`: `profile`, `experience`, `projects`, `skills` and `offTheClock`. Needs no Todoist config. Any other `view` is a 404. |
| `POST` | `/` | Turns a contact form note (`email`, `description`) into a Todoist task. |
| `GET` | `/` | Returns today's completed and open Todoist task counts. |

### Moving a section to the BFF

The site asks for `?view=site` once on load and uses each section in the response. Any section that's missing keeps the copy built into portfolio-ui. Every section the site reads (`profile`, `experience`, `projects`, `skills` and `offTheClock`) is served from here now. To change the site's content, edit the JSON file in `src/content/` and merge to main. The tests check each file has the shape the site accepts, because the site quietly falls back to its own copy of a section it can't use.

## Requirements

- Python 3.7+
- pip (Python package manager)
- (Add other dependencies here, e.g., Flask, FastAPI, etc.)

## Installation

1. Clone the repository:
    ```sh
    git clone https://github.com/wildfan46/portfolio-ui-bff.git
    cd portfolio-ui-bff
    ```

2. Install dependencies:
    ```sh
    pip install -r requirements.txt
    ```

## Usage

1. Start the BFF service:
    ```sh
    python main.py
    ```
    (Replace `main.py` with your actual entry point if different.)

2. The service will be available at `http://localhost:8000` (or your configured port).

3. Example API request:
    ```sh
    curl http://localhost:8000/api/example-endpoint
    ```

## Development

- To run tests (they run on every pull request too, and need no AWS credentials):
    ```sh
    pip install -r requirements-dev.txt
    pytest
    ```

- To contribute:
    1. Fork the repository.
    2. Create a new branch for your feature or bugfix.
    3. Submit a pull request with a clear description of your changes.

## Project Structure

- `main.py` - Application entry point
- `app/` - Main application code
- `tests/` - Test suite
- `requirements.txt` - Python dependencies

## License

This project is licensed under the MIT License. See `LICENSE` for details.

## Contact

For questions or support, open an issue on GitHub or contact the maintainer at [wildfan46](https://github.com/wildfan46).