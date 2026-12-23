from pydantic import BaseModel, Field


class PatientProfile(BaseModel):
    patient_id: str
    age_years: int = Field(ge=0, le=120)
    context: list[str] = Field(default_factory=list)