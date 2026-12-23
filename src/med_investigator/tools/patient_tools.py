import json
from pathlib import Path

import pandas as pd


def get_patient_profile(data_dir: str) -> dict:
    path = Path(data_dir) / "patient.json"

    with path.open() as file:
        return json.load(file)


def get_measurement_history(data_dir: str) -> pd.DataFrame:
    path = Path(data_dir) / "measurements.csv"

    df = pd.read_csv(path)
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    return df