# Task Management API

## Project Overview

This project is a REST API built with FastAPI, designed to manage tasks using in-memory storage. It supports CRUD operations and filtering by completion status.

## Features

* 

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


## Getting Started


## Testing


## Limitations
