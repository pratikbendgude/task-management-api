# Task Management API

A RESTful Task Management API built with Python and FastAPI. This project is being developed to explore backend engineering concepts, including API design, request validation, automated testing, database integration, and authentication.

## Current Features

- Create tasks.
- Retrieve all tasks.
- Retrieve an individual task by ID.
- Update tasks using partial updates (PATCH).
- Delete tasks.
- Filter tasks by priority.
- Filter tasks by status.
- Validate incoming requests using Pydantic.
- Handle invalid requests and missing resources with appropriate HTTP status codes.
- Automated API tests using pytest.

## Tech Stack

- **Language:** Python
- **Framework:** FastAPI
- **Validation:** Pydantic
- **Testing:** Pytest, FastAPI TestClient
- **HTTP Client:** HTTPX
- **Package & Environment Management:** uv

## Project Structure

```text
task-management-api/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   └── schemas.py
│
├── tests/
│   └── test_main.py
│
├── pyproject.toml
├── uv.lock
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.14 or compatible version satisfying `pyproject.toml`.
- [uv](https://docs.astral.sh/uv/)

### Installation

Clone the repository:

```bash
git clone <repository-url>
cd task-management-api
```

Create the virtual environment and install dependencies:

```bash
uv sync
```

### Running the API

Start the development server:

```bash
uv run uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

Alternative API documentation:

```text
http://127.0.0.1:8000/redoc
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/tasks/list` | Retrieve all tasks |
| GET | `/tasks/{task_id}` | Retrieve a task by ID |
| POST | `/tasks/` | Create a new task |
| PATCH | `/tasks/{task_id}` | Partially update a task |
| DELETE | `/tasks/{task_id}` | Delete a task |
| GET | `/tasks/priority/{priority_level}` | Filter tasks by priority |
| GET | `/tasks/status/{status_level}` | Filter tasks by status |

### Task Fields

| Field | Type | Description |
|---|---|---|
| `id` | Integer | Unique task identifier |
| `title` | String | Task title |
| `description` | String or null | Optional task description |
| `priority` | String | `low`, `medium`, or `high` |
| `status` | String | `pending`, `in_progress`, or `completed` |
| `created_at` | Datetime | Task creation timestamp |
| `due_date` | Date or null | Optional task deadline |

## Running Tests

Run the complete test suite:

```bash
uv run python -m pytest -v
```

The tests currently cover:

- CRUD operations.
- Request validation.
- Invalid and missing resources.
- Partial updates.
- Priority and status filtering.
- Empty filter results.
- Nullable fields in PATCH requests.

## Current Implementation

The API currently uses an in-memory Python list for storing tasks.

**Important:** Data is temporary and will be lost when the application restarts.

Database persistence is planned for a later development stage.

## Roadmap

- [x] Initial FastAPI application.
- [x] Pydantic request and response schemas.
- [x] CRUD endpoints.
- [x] Priority and status filtering.
- [x] Automated tests with pytest.
- [ ] MySQL database integration.
- [ ] SQLAlchemy ORM.
- [ ] Database migrations using Alembic.
- [ ] User authentication and authorization.
- [ ] Pagination and advanced filtering.
- [ ] Docker configuration.
- [ ] CI/CD using GitHub Actions.

## License

This project is currently developed for educational purposes.