import numpy as np
import pandas as pd


def analyze_temporal_pattern(
    df: pd.DataFrame,
    event_window: int = 8,
    min_baseline: int = 12,
) -> dict:

    df = df.sort_values("timestamp").copy()

    if len(df) <= event_window:
        return {
            "status": "insufficient_history",
            "observation_count": len(df),
            "baseline_observations": 0,
        }

    baseline = df.iloc[:-event_window]
    event = df.iloc[-event_window:]

    hr_baseline = baseline["heart_rate_bpm"]
    hr_event = event["heart_rate_bpm"]

    if len(baseline) < min_baseline:
        return {
            "status": "insufficient_history",
            "observation_count": len(df),
            "baseline_observations": len(baseline),
        }

    baseline_mean = float(hr_baseline.mean())
    baseline_std = float(hr_baseline.std())

    event_mean = float(hr_event.mean())

    threshold = baseline_mean + 3 * baseline_std

    observations_above_threshold = int(
        (hr_event > threshold).sum()
    )

    slope = float(
        np.polyfit(
            np.arange(len(hr_event)),
            hr_event.to_numpy(),
            1,
        )[0]
    )

    return {
        "status": "analyzed",

        "baseline": {
            "mean_bpm": round(baseline_mean, 2),
            "std_bpm": round(baseline_std, 2),
            "observation_count": len(baseline),
        },

        "event": {
            "mean_bpm": round(event_mean, 2),
            "max_bpm": round(float(hr_event.max()), 2),
            "min_bpm": round(float(hr_event.min()), 2),
            "observations_above_threshold": (
                observations_above_threshold
            ),
            "observation_count": len(event),
            "linear_slope_bpm_per_sample": round(slope, 3),
        },

        "reference_threshold_bpm": round(threshold, 2),
    }