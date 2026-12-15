from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Doctor
from app.schemas import DoctorOut, LoginRequest, TokenOut
from app.security import CurrentDoctor, create_access_token, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenOut)
def login(payload: LoginRequest, db: Annotated[Session, Depends(get_db)]):
    doctor = db.scalar(select(Doctor).where(Doctor.username == payload.username))
    if not verify_password(payload.password, doctor.password_hash if doctor else None):
        # One message for both cases: never reveal which part was wrong.
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect username or password.")
    return {"access_token": create_access_token(doctor), "doctor": doctor}


@router.get("/me", response_model=DoctorOut)
def me(doctor: CurrentDoctor):
    return doctor
