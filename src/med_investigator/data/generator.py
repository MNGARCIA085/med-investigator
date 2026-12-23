
from pathlib import Path
import json

import numpy as np
import pandas as pd

from med_investigator.schemas.patient import PatientProfile
from med_investigator.schemas.alert import AnomalyAlert


SCENARIOS = [
    "sustained_elevation",
    "transient_spike",
    "gradual_increase",
    "measurement_artifact",
    "insufficient_history",
]


def generate_case(scenario: str, seed: int = 42):
    if scenario not in SCENARIOS:
        raise ValueError(f"Unknown scenario: {scenario}")

    rng = np.random.default_rng(seed)

    patient = PatientProfile(
        patient_id="P001",
        age_years=64,
        context=["synthetic_patient"]
    )

    # Six hours of observations, sampled every five minutes.
    timestamps = pd.date_range(
        start="2026-12-22 08:35:00",
        periods=73,
        freq="5min"
    )

    if scenario == "insufficient_history":
        timestamps = timestamps[-6:]

    n = len(timestamps)

    # Generate baseline measurements.
    heart_rate = rng.normal(75, 3, n)
    spo2 = rng.normal(98, 0.4, n)
    respiratory_rate = rng.normal(16, 1, n)
    systolic_bp = rng.normal(118, 3, n)
    diastolic_bp = rng.normal(76, 2, n)

    quality = np.array(["good"] * n, dtype=object)

    # Modify the final observations according to the scenario.
    if scenario == "sustained_elevation":
        heart_rate[-6:] = rng.normal(122, 3, 6)

    elif scenario == "transient_spike":
        heart_rate[-1] = 128

    elif scenario == "gradual_increase":
        heart_rate[-8:] = (
            np.linspace(82, 122, 8)
            + rng.normal(0, 1.5, 8)
        )

    elif scenario == "measurement_artifact":
        heart_rate[-1] = 145
        quality[-1] = "poor"

    elif scenario == "insufficient_history":
        heart_rate[-3:] = rng.normal(115, 2, 3)

    measurements = pd.DataFrame({
        "patient_id": patient.patient_id,
        "timestamp": timestamps,
        "heart_rate_bpm": np.round(heart_rate, 1),
        "spo2_pct": np.round(spo2, 1),
        "respiratory_rate_bpm": np.round(
            respiratory_rate, 1
        ),
        "systolic_bp_mmhg": np.round(systolic_bp, 1),
        "diastolic_bp_mmhg": np.round(diastolic_bp, 1),
        "signal_quality": quality,
    })

    last = measurements.iloc[-1]

    alert = AnomalyAlert(
        alert_id=f"ALERT-{scenario.upper()}",
        patient_id=patient.patient_id,
        timestamp=last["timestamp"].to_pydatetime(),
        detector_name="synthetic_hr_detector",
        anomaly_detected=True,
        anomaly_score=0.94,
        variable="heart_rate",
        observed_value=float(last["heart_rate_bpm"]),
        unit="bpm",
        severity="high",
    )

    return patient, measurements, alert




# generate syntehtic data

def generate_dataset():
    project_root = Path(__file__).resolve().parents[3]

    for scenario in SCENARIOS:
        patient, measurements, alert = generate_case(scenario)

        output_dir = (
            project_root
            / "data"
            / "scenarios"
            / scenario
            / "agent_input"
        )

        output_dir.mkdir(parents=True, exist_ok=True)

        (output_dir / "patient.json").write_text(
            patient.model_dump_json(indent=2)
        )

        measurements.to_csv(
            output_dir / "measurements.csv",
            index=False
        )

        (output_dir / "alert.json").write_text(
            alert.model_dump_json(indent=2)
        )

        print(f"Generated scenario: {scenario}")


if __name__ == "__main__":
    generate_dataset()


#python -m med_investigator.data.generator