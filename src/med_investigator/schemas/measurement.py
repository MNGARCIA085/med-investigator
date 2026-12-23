from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class VitalMeasurement(BaseModel):
    patient_id: str
    timestamp: datetime

    heart_rate_bpm: float = Field(gt=0)
    spo2_pct: float = Field(gt=0, le=100)
    respiratory_rate_bpm: float = Field(gt=0)

    systolic_bp_mmhg: float = Field(gt=0)
    diastolic_bp_mmhg: float = Field(gt=0)

    signal_quality: Literal["good", "poor"]