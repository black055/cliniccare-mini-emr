"""Error responses. Every error body has a human-readable "detail"; 422 bodies
also list each invalid field under "errors".

HTTPException (401, 404, ...) needs nothing here: FastAPI's default handler
already returns {"detail": "..."}.
"""

import logging

from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import DataError

logger = logging.getLogger("cliniccare")

# Pydantic error type -> message shown to the user. {placeholders} are filled
# from the error's "ctx". Types not listed keep Pydantic's own message.
VALIDATION_MESSAGES = {
    "value_error": "{error}",  # the text of a ValueError raised in schemas.py
    "missing": "This field is required.",
    "json_invalid": "Request body is not valid JSON.",
    "literal_error": "Must be one of {expected}.",
    "greater_than": "Must be greater than {gt}.",
    "greater_than_equal": "Must be at least {ge}.",
    "less_than_equal": "Must be at most {le}.",
    "string_too_long": "Must be at most {max_length} characters.",
    "string_type": "Must be text.",
    "int_type": "Must be a whole number.",
    "int_parsing": "Must be a whole number.",
    "list_type": "Must be a list.",
    "date_type": "Enter a valid date (YYYY-MM-DD).",
    "date_parsing": "Enter a valid date (YYYY-MM-DD).",
    "date_from_datetime_parsing": "Enter a valid date (YYYY-MM-DD).",
    "datetime_type": "Enter a valid date and time.",
    "datetime_parsing": "Enter a valid date and time.",
    "datetime_from_date_parsing": "Enter a valid date and time.",
}


async def validation_error_handler(request: Request, exc: RequestValidationError):
    """422 as {"detail": "...", "errors": [{"field", "message"}, ...]}."""
    errors = []
    for err in exc.errors():
        # loc is e.g. ("body", "notes"), ("query", "page") or
        # ("body", "diagnosis_codes", 0); just ("body",) if the body is missing.
        loc = err["loc"]
        field = str(loc[1]) if len(loc) > 1 else "body"
        if err["type"] == "json_invalid":
            field = "body"  # loc[1] is a character position here, not a field

        template = VALIDATION_MESSAGES.get(err["type"])
        message = template.format(**err.get("ctx", {})) if template else err["msg"]
        errors.append({"field": field, "message": message})

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": "Some of the submitted values are invalid.", "errors": errors},
    )


async def database_value_error_handler(request: Request, exc: DataError):
    """422 when the database rejects a value that passed validation, such as
    a NUL character in a text or a number too big for its column."""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": "A value in the request is not valid.", "errors": []},
    )


async def catch_unexpected_errors(request: Request, call_next):
    """Middleware: log any unhandled error and return a generic 500.

    A plain exception handler would not do here: Starlette sends unhandled
    errors from outside the CORS middleware, so the browser could not read them.
    """
    try:
        return await call_next(request)
    except Exception:
        logger.exception("Unhandled error on %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Something went wrong. Please try again."},
        )
