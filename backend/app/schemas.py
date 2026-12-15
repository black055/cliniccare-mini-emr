"""Pydantic request and response models."""

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    """Response model that can be built straight from a SQLAlchemy object."""

    model_config = ConfigDict(from_attributes=True)


# --- Diagnosis codes -------------------------------------------------------


class DiagnosisOut(ORMModel):
    code: str
    description: str
