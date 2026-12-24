import json

from langchain_core.tools import tool

from med_investigator.tools.patient_tools import (
    get_measurement_history,
)
from med_investigator.tools.data_quality import (
    analyze_data_quality,
)
from med_investigator.tools.temporal_analysis import (
    analyze_temporal_pattern,
)
from med_investigator.tools.vital_analysis import (
    analyze_related_vitals,
)





import json

import pandas as pd
from langchain_core.tools import tool

from med_investigator.tools.patient_tools import get_measurement_history
from med_investigator.tools.data_quality import analyze_data_quality
from med_investigator.tools.temporal_analysis import analyze_temporal_pattern
from med_investigator.tools.vital_analysis import analyze_related_vitals


def build_investigation_tools(data_dir: str):

    def load_measurements(
        patient_id: str | None = None,
        start_time: str | None = None,
    ) -> pd.DataFrame:
        df = get_measurement_history(data_dir)

        if patient_id and "patient_id" in df.columns:
            df = df[df["patient_id"] == patient_id]

        if start_time:
            timestamps = pd.to_datetime(df["timestamp"], utc=True)
            cutoff = pd.to_datetime(start_time, utc=True)
            df = df.loc[timestamps <= cutoff].copy()

        return df

    @tool
    def check_data_quality() -> str:
        """Check measurement quality, missing values, poor signal
        quality and duplicate timestamps. Use this before interpreting
        the physiological measurements."""
        df = load_measurements()
        return json.dumps(analyze_data_quality(df))

    @tool
    def analyze_heart_rate_pattern(
        patient_id: str | None = None,
        start_time: str | None = None,
        variable: str = "heart_rate",
    ) -> str:
        """Analyze the temporal behavior of heart rate, including
        historical baseline, deviations and increasing trends.
        Use the patient_id and timestamp from the alert."""
        if variable != "heart_rate":
            return json.dumps({"status": "unsupported_variable"})

        df = load_measurements(patient_id, start_time)
        return json.dumps(analyze_temporal_pattern(df))

    @tool
    def analyze_other_vitals(
        patient_id: str | None = None,
        start_time: str | None = None,
    ) -> str:
        """Compare other vital signs between the historical baseline
        and the recent event window."""
        df = load_measurements(patient_id, start_time)
        return json.dumps(analyze_related_vitals(df))

    return [
        check_data_quality,
        analyze_heart_rate_pattern,
        analyze_other_vitals,
    ]




"""
def build_investigation_tools(data_dir: str):

    @tool
    def check_data_quality() -> str:
        Analyze measurement quality, missing values,
        poor signal quality and duplicate timestamps.
        df = get_measurement_history(data_dir)
        result = analyze_data_quality(df)
        return json.dumps(result)

    @tool
    def analyze_heart_rate_pattern() -> str:
        Analyze heart rate temporal behavior, historical
        baseline, deviations and increasing trends.
        df = get_measurement_history(data_dir)
        result = analyze_temporal_pattern(df)
        return json.dumps(result)

    @tool
    def analyze_other_vitals() -> str:
        Compare other vital signs between the historical
        baseline and the recent event window.
        df = get_measurement_history(data_dir)
        result = analyze_related_vitals(df)
        return json.dumps(result)

    return [
        check_data_quality,
        analyze_heart_rate_pattern,
        analyze_other_vitals,
    ]
"""