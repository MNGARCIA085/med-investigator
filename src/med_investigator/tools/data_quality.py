import pandas as pd


def analyze_data_quality(df: pd.DataFrame) -> dict:
    required_columns = [
        "timestamp",
        "heart_rate_bpm",
        "spo2_pct",
        "respiratory_rate_bpm",
        "systolic_bp_mmhg",
        "diastolic_bp_mmhg",
        "signal_quality",
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        return {
            "status": "invalid",
            "missing_columns": missing_columns,
        }

    if df.empty:
        return {
            "status": "invalid",
            "reason": "No measurements available",
        }

    missing_values = df[required_columns].isnull().sum()

    poor_quality = int(
        (df["signal_quality"] == "poor").sum()
    )

    duplicate_timestamps = int(
        df["timestamp"].duplicated().sum()
    )

    return {
        "status": "review_required" if (
            poor_quality > 0
            or duplicate_timestamps > 0
            or missing_values.sum() > 0
        ) else "acceptable",

        "observation_count": len(df),

        "missing_values": {
            key: int(value)
            for key, value in missing_values.items()
        },

        "poor_quality_observations": poor_quality,
        "duplicate_timestamps": duplicate_timestamps,
    }