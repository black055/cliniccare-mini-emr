from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.database import escape_like, get_db
from app.models import Consultation, DiagnosisCode, Patient
from app.schemas import ConsultationCreate, ConsultationOut, ConsultationPage
from app.security import CurrentDoctor

router = APIRouter(prefix="/consultation", tags=["consultation"])

# Load patient and doctor in the same query and all diagnoses in one extra
# query, so a page of notes costs a fixed number of queries (no N+1).
_EAGER = (
    joinedload(Consultation.patient),
    joinedload(Consultation.doctor),
    selectinload(Consultation.diagnoses),
)


@router.post("", response_model=ConsultationOut, status_code=status.HTTP_201_CREATED)
def create_consultation(
    payload: ConsultationCreate,
    db: Annotated[Session, Depends(get_db)],
    doctor: CurrentDoctor,
):
    if db.get(Patient, payload.patient_id) is None:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, f"Patient {payload.patient_id} was not found."
        )

    found = db.scalars(
        select(DiagnosisCode).where(DiagnosisCode.code.in_(payload.diagnosis_codes))
    ).all()
    found_codes = {d.code for d in found}
    unknown = [c for c in payload.diagnosis_codes if c not in found_codes]
    if unknown:
        label = "code" if len(unknown) == 1 else "codes"
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            f"Unknown diagnosis {label}: {', '.join(unknown)}.",
        )

    # The note and its diagnosis links are written in one transaction.
    consultation = Consultation(
        doctor_id=doctor.id,
        patient_id=payload.patient_id,
        consulted_at=payload.consulted_at or datetime.now(UTC),
        notes=payload.notes,
        diagnoses=list(found),
    )
    db.add(consultation)
    db.commit()

    # Re-read so the response matches the list (times in UTC, codes sorted).
    # populate_existing replaces the copy the session already holds.
    return db.get(Consultation, consultation.id, options=_EAGER, populate_existing=True)


@router.get("", response_model=ConsultationPage)
def list_consultations(
    db: Annotated[Session, Depends(get_db)],
    patient: Annotated[str, Query(max_length=120)] = "",
    patient_id: Annotated[int | None, Query(gt=0)] = None,
    diagnosis: Annotated[list[str], Query(max_length=20)] = [],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    """All doctors' notes, newest first, paginated.

    Filters (combined with AND): patient name or MRN contains `patient`
    (case-insensitive), exact `patient_id`, and diagnosis codes. Repeat
    `diagnosis` to pass several codes (?diagnosis=E11.9&diagnosis=I10):
    a note matches when it has any of them.
    """
    patient = patient.strip()
    # Codes are stored upper-case, so the diagnosis filter is an exact, indexed match.
    codes = [code.strip().upper() for code in diagnosis if code.strip()]

    # has() and any() turn into EXISTS subqueries on the related table.
    filters = []
    if patient:
        pattern = f"%{escape_like(patient)}%"
        matches_patient = or_(
            Patient.name.ilike(pattern, escape="\\"),
            Patient.mrn.ilike(pattern, escape="\\"),
        )
        filters.append(Consultation.patient.has(matches_patient))
    if patient_id is not None:
        filters.append(Consultation.patient_id == patient_id)
    if codes:
        filters.append(Consultation.diagnoses.any(DiagnosisCode.code.in_(codes)))

    total = db.scalar(select(func.count()).select_from(Consultation).where(*filters))
    items = db.scalars(
        select(Consultation)
        .options(*_EAGER)
        .where(*filters)
        .order_by(Consultation.consulted_at.desc(), Consultation.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.get("/{consultation_id}", response_model=ConsultationOut)
def get_consultation(
    consultation_id: Annotated[int, Path(gt=0)],
    db: Annotated[Session, Depends(get_db)],
):
    """One note, so it can be opened by its own link."""
    consultation = db.get(Consultation, consultation_id, options=_EAGER)
    if consultation is None:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, f"Consultation {consultation_id} was not found."
        )
    return consultation
