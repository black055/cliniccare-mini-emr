"""Pydantic request and response models.

A ValueError raised in a validator is sent to the client as that field's
message (see errors.py), so write it for the user.
"""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, field_validator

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
