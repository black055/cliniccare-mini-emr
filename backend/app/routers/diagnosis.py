from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.database import escape_like, get_db
from app.models import DiagnosisCode
from app.schemas import DiagnosisOut

router = APIRouter(prefix="/diagnosis", tags=["diagnosis"])

MAX_RESULTS = 20


@router.get("", response_model=list[DiagnosisOut])
def search_diagnosis(
    db: Annotated[Session, Depends(get_db)],
    search: Annotated[str, Query(max_length=100)] = "",
):
    """Codes starting with the term, or descriptions containing it (case-insensitive)."""
    stmt = select(DiagnosisCode)
    term = search.strip()
    if term:
        escaped = escape_like(term)
        stmt = stmt.where(
            or_(
                DiagnosisCode.code.ilike(f"{escaped}%", escape="\\"),
                DiagnosisCode.description.ilike(f"%{escaped}%", escape="\\"),
            )
        )
    return db.scalars(stmt.order_by(DiagnosisCode.code).limit(MAX_RESULTS)).all()
