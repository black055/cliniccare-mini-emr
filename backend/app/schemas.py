"""Pydantic request and response models.

A ValueError raised in a validator is sent to the client as that field's
message (see errors.py), so write it for the user.
"""

from datetime import UTC, date, datetime, timedelta
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

Gender = Literal["male", "female", "other"]


class ORMModel(BaseModel):
    """Response model that can be built straight from a SQLAlchemy object."""

    model_config = ConfigDict(from_attributes=True)


# --- Diagnosis codes -------------------------------------------------------


class DiagnosisOut(ORMModel):
    code: str
    description: str


# --- Patients --------------------------------------------------------------


class PatientCreate(BaseModel):
    name: str
    dob: date
    gender: Gender

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Name is required.")
        if len(value) > 120:
            raise ValueError("Name must be at most 120 characters.")
        return value

    @field_validator("dob")
    @classmethod
    def dob_not_in_future(cls, value: date) -> date:
        if value > date.today():
            raise ValueError("Date of birth cannot be in the future.")
        return value


class PatientOut(ORMModel):
    id: int
    mrn: str
    name: str
    dob: date
    gender: Gender


# --- Doctors and auth ------------------------------------------------------


class DoctorBrief(ORMModel):
    id: int
    full_name: str


class DoctorOut(ORMModel):
    id: int
    username: str
    full_name: str


class LoginRequest(BaseModel):
    username: str = Field(max_length=150)
    password: str = Field(max_length=128)

    @field_validator("username")
    @classmethod
    def clean_username(cls, value: str) -> str:
        value = value.strip().lower()
        if not value:
            raise ValueError("Username is required.")
        return value

    @field_validator("password")
    @classmethod
    def password_present(cls, value: str) -> str:
        if not value:
            raise ValueError("Password is required.")
        return value


class TokenOut(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    doctor: DoctorOut


# --- Consultations ---------------------------------------------------------


class ConsultationCreate(BaseModel):
    # strict: JSON true/false or "12" is not taken as a patient id
    patient_id: int = Field(gt=0, strict=True)
    consulted_at: datetime | None = None
    notes: str
    diagnosis_codes: list[str]

    @field_validator("notes")
    @classmethod
    def clean_notes(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Notes are required.")
        if len(value) > 5000:
            raise ValueError("Notes must be at most 5000 characters.")
        return value

    @field_validator("consulted_at")
    @classmethod
    def consulted_at_not_in_future(cls, value: datetime | None) -> datetime | None:
        if value is None:
            return None
        if value.tzinfo is None:  # treat a time without offset as UTC
            value = value.replace(tzinfo=UTC)
        # Allow 5 minutes for clock differences between browser and server.
        if value > datetime.now(UTC) + timedelta(minutes=5):
            raise ValueError("Consultation time cannot be in the future.")
        if value.year < 1900:
            raise ValueError("Consultation time is too far in the past.")
        return value

    @field_validator("diagnosis_codes")
    @classmethod
    def clean_codes(cls, value: list[str]) -> list[str]:
        """Trim and upper-case each code; drop blanks and duplicates."""
        codes = []
        for code in value:
            code = code.strip().upper()
            if code and code not in codes:
                codes.append(code)
        if not codes:
            raise ValueError("Select at least one diagnosis code.")
        if len(codes) > 20:
            raise ValueError("Select at most 20 diagnosis codes.")
        return codes


class ConsultationOut(ORMModel):
    id: int
    consulted_at: datetime
    notes: str
    created_at: datetime
    patient: PatientOut
    doctor: DoctorBrief
    diagnoses: list[DiagnosisOut]


class ConsultationPage(BaseModel):
    items: list[ConsultationOut]
    total: int
    page: int
    page_size: int
