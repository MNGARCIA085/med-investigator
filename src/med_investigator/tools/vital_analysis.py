import pandas as pd


VITAL_COLUMNS = [
    "spo2_pct",
    "respiratory_rate_bpm",
    "systolic_bp_mmhg",
    "diastolic_bp_mmhg",
]


def analyze_related_vitals(
    df: pd.DataFrame,
    event_window: int = 8,
) -> dict:

    df = df.sort_values("timestamp").copy()

    if len(df) <= event_window:
        return {
            "status": "insufficient_history",
            "findings": {},
        }

    baseline = df.iloc[:-event_window]
    event = df.iloc[-event_window:]

    findings = {}

    for column in VITAL_COLUMNS:
        baseline_mean = float(baseline[column].mean())
        event_mean = float(event[column].mean())

        findings[column] = {
            "baseline_mean": round(baseline_mean, 2),
            "event_mean": round(event_mean, 2),
            "difference": round(
                event_mean - baseline_mean, 2
            ),
        }

    return {
        "status": "analyzed",
        "findings": findings,
    }