"""Pydantic request and response models.

A ValueError raised in a validator is sent to the client as that field's
message (see errors.py), so write it for the user.
"""

from datetime import date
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
