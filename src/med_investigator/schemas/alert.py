from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class AnomalyAlert(BaseModel):
    alert_id: str
    patient_id: str
    timestamp: datetime

    detector_name: str
    anomaly_detected: bool
    anomaly_score: float = Field(ge=0, le=1)

    variable: str
    observed_value: float
    unit: str

    severity: Literal["low", "medium", "high"]