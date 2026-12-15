from fastapi import FastAPI, HTTPException, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import DataError, SQLAlchemyError
from starlette.middleware.base import BaseHTTPMiddleware

from app import errors
from app.config import settings
from app.database import engine
from app.routers import diagnosis, patients

app = FastAPI(title="ClinicCare Mini EMR API", version="1.0.0")

app.add_exception_handler(RequestValidationError, errors.validation_error_handler)
app.add_exception_handler(DataError, errors.database_value_error_handler)

# The middleware added last runs first. CORS goes last so that it also wraps
# the 500 responses from catch_unexpected_errors.
app.add_middleware(BaseHTTPMiddleware, dispatch=errors.catch_unexpected_errors)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_methods=["*"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(diagnosis.router)
app.include_router(patients.router)


@app.get("/health", tags=["health"])
def health():
    """Liveness plus a database round trip."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Database unavailable") from None
    return {"status": "ok"}
