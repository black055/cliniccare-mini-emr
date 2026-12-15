from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.database import escape_like, get_db
from app.models import Patient
from app.schemas import PatientCreate, PatientOut

router = APIRouter(prefix="/patients", tags=["patients"])

MAX_RESULTS = 20


@router.get("", response_model=list[PatientOut])
def search_patients(
    db: Annotated[Session, Depends(get_db)],
    search: Annotated[str, Query(max_length=120)] = "",
):
    """Patients whose name or MRN contains the term (case-insensitive), first 20 by name."""
    stmt = select(Patient)
    term = search.strip()
    if term:
        pattern = f"%{escape_like(term)}%"
        stmt = stmt.where(
            or_(Patient.name.ilike(pattern, escape="\\"), Patient.mrn.ilike(pattern, escape="\\"))
        )
    return db.scalars(stmt.order_by(Patient.name, Patient.id).limit(MAX_RESULTS)).all()


@router.post("", response_model=PatientOut, status_code=status.HTTP_201_CREATED)
def create_patient(payload: PatientCreate, db: Annotated[Session, Depends(get_db)]):
    patient = Patient(name=payload.name, dob=payload.dob, gender=payload.gender)
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient
