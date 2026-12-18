# Learning Log

## What I Learned

- FastAPI automatically validates request data using Pydantic.
- HTTP status codes communicate the outcome of a request.
- PATCH allows partial updates.
- `model_dump(exclude_unset=True)` extracts explicitly provided fields.
- pytest fixtures help isolate test cases.
- `pytest.mark.parametrize` allows multiple test cases
  to be defined using a single test function.
- Design separate data models for different purposes.
- Separate code into modules according to their responsibilities.

## Things I Initially Misunderstood

- The difference between nullable fields and fields
  that can be omitted.
- The difference between omitted fields and explicit null values.
- The difference between return type hints and `response_model`.
- The difference between modifying a local variable
  and updating a module-level variable.

## Future Improvements

- Introduce persistent database storage.
- Reject unknown fields in request bodies.
- Add authentication and authorization.