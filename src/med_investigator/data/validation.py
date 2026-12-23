
import numpy as np
import pandas as pd

from med_investigator.data.generator import generate_case


SCENARIO_WINDOWS = {
    "sustained_elevation": 6,
    "transient_spike": 1,
    "gradual_increase": 8,
    "measurement_artifact": 1,
    "insufficient_history": 3,
}


def inspect_scenario(scenario: str) -> dict:
    patient, df, alert = generate_case(scenario)

    event_window = SCENARIO_WINDOWS[scenario]

    baseline = df.iloc[:-event_window]
    event = df.iloc[-event_window:]

    baseline_mean = baseline["heart_rate_bpm"].mean()
    baseline_std = baseline["heart_rate_bpm"].std()

    threshold = baseline_mean + 3 * baseline_std

    event_hr = event["heart_rate_bpm"]

    results = {
        "scenario": scenario,
        "patient_id": patient.patient_id,
        "observations": len(df),
        "baseline_observations": len(baseline),
        "baseline_hr_mean": round(baseline_mean, 2),
        "baseline_hr_std": round(baseline_std, 2),
        "alert_hr": alert.observed_value,
        "event_hr_min": round(event_hr.min(), 2),
        "event_hr_max": round(event_hr.max(), 2),
        "observations_above_threshold": int(
            (event_hr > threshold).sum()
        ),
        "poor_quality_observations": int(
            (event["signal_quality"] == "poor").sum()
        ),
        "baseline_available": len(df) >= 12,
    }

    if len(event) >= 2:
        results["event_hr_slope"] = round(
            np.polyfit(np.arange(len(event)), event_hr, 1)[0],
            2
        )
    else:
        results["event_hr_slope"] = None

    return results


def validate_all_scenarios():
    scenarios = [
        "sustained_elevation",
        "transient_spike",
        "gradual_increase",
        "measurement_artifact",
        "insufficient_history",
    ]

    results = [
        inspect_scenario(scenario)
        for scenario in scenarios
    ]

    return pd.DataFrame(results)


if __name__ == "__main__":
    print(validate_all_scenarios().to_string(index=False))
