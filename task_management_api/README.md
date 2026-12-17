# Task Management API

## Project Overview

This project is a REST API built with FastAPI, designed to manage tasks using in-memory storage. It supports CRUD operations and filtering by completion status.

## Features

* CRUD operations for task management
* Input validation using Pydantic
* Filtering by completion status
* Automatic assignment of unique, sequential IDs
* Prevention of ID reuse after deletion within a server session
* Recording of creation timestamps in UTC
* In-memory data storage
* Automated testing with pytest

## Tech Stack

* Programming language: Python (>=3.14)
* Web framework: FastAPI
* Data modeling and input validation: Pydantic
* ASGI server: Uvicorn
* Testing framework: pytest
* Dependency and environment management: uv
* HTTP client for testing: httpx2


## Project Structure

```text
task_management_api/
├── main.py
├── models.py
├── task_store.py
├── test_main.py
├── README.md
└── LEARNING_LOG.md
```

* `main.py`: FastAPI application, routing, and CRUD operations
* `models.py`: Data models and input validation
* `task_store.py`: In-memory storage and ID management
* `test_main.py`: Automated API tests
* `README.md`: Project documentation
* `LEARNING_LOG.md`: Learning notes and development progress

## API Endpoints

| Method | Endpoint | Description | Success Status |
|---|---|---|---|
| GET | `/` | Return a welcome message | 200 |
| POST | `/tasks` | Create a new task | 201 |
| GET | `/tasks` | Retrieve all tasks | 200 |
| GET | `/tasks?completed=true` | Retrieve completed tasks | 200 |
| GET | `/tasks?completed=false` | Retrieve incomplete tasks | 200 |
| GET | `/tasks/{task_id}` | Retrieve a specific task | 200 |
| PATCH | `/tasks/{task_id}` | Partially update a task | 200 |
| DELETE | `/tasks/{task_id}` | Delete a task | 204 |

### Error Responses

* `404 Not Found`: The specified task does not exist.
* `422 Unprocessable Entity`: The request contains invalid input.

### Partial Updates

Only the fields explicitly provided in the request
are updated. Omitted fields remain unchanged.

The following fields can be updated:

* `title`
* `description`
* `completed`

The description can be cleared by setting it to `null`.
The ID and creation timestamp cannot be modified.

## Getting Started

### Prerequisites

* Python 3.14 or later
* [uv](https://docs.astral.sh/uv/)
* Git

### Procedure

1. Clone the repository

   ```bash
   git clone https://github.com/miki-engine/Backend-Learning-Log.git
   cd Backend-Learning-Log
   ```

2. Install dependencies

   ```bash
   uv sync
   ```

3. Start the development server

   ```bash
   cd task_management_api
   uv run uvicorn main:app --reload
   ```

4. Access Swagger UI

   Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) in a web browser.

5. Stop the server

   Press `Ctrl+C` in the terminal.

## Testing

The API is tested using pytest and FastAPI's TestClient.

Run the following command from the `task_management_api`
directory:

```bash
uv run python -m pytest -v
```

### Tested Scenarios

* CRUD operations
* Input validation and boundary values
* Filtering by completion status
* Partial updates
* Data integrity after invalid requests
* Prevention of ID reuse after deletion

Tests are isolated by resetting the in-memory storage
and ID counter before each test.

### Test Results

All 45 test cases passed.

## Limitations

* Data is stored in memory and is not persisted
  across server restarts.
* The ID counter is reset when the server restarts.
* Authentication and authorization are not implemented.