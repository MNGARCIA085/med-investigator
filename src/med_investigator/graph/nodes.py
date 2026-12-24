


"""
Each node is an ordinary Python function:
- Receives the current state.
- Executes an operation.
- Returns a dictionary containing state updates.
"""






from med_investigator.tools.patient_tools import (
    get_patient_profile,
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


def initialize_node(state):
    return {
        "status": "running",
        "errors": [],
    }


def retrieve_patient_node(state):
    patient = get_patient_profile(state["data_dir"])

    return {
        "patient_profile": patient,
    }


def retrieve_measurements_node(state):
    df = get_measurement_history(state["data_dir"])

    return {
        "measurements": df.to_dict(orient="records"),
    }


def data_quality_node(state):
    import pandas as pd

    df = pd.DataFrame(state["measurements"])

    result = analyze_data_quality(df)

    return {
        "data_quality": result,
    }


def temporal_analysis_node(state):
    import pandas as pd

    df = pd.DataFrame(state["measurements"])
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    result = analyze_temporal_pattern(df)

    return {
        "temporal_analysis": result,
    }


def related_vitals_node(state):
    import pandas as pd

    df = pd.DataFrame(state["measurements"])
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    result = analyze_related_vitals(df)

    return {
        "related_vitals": result,
    }


def report_node(state):
    quality = state.get("data_quality", {})
    temporal = state.get("temporal_analysis", {})
    related = state.get("related_vitals", {})

    findings = []
    suggested_checks = []
    limitations = []

    if quality.get("status") == "invalid":
        limitations.append(
            "Data validation failed. "
            "The available measurements cannot support an analysis."
        )

    if quality.get("poor_quality_observations", 0) > 0:
        findings.append(
            "Poor signal quality was identified in the dataset."
        )
        suggested_checks.append({
            "action": "Verify the affected measurements.",
            "reason": "Poor signal quality may compromise reliability.",
        })

    if temporal.get("status") == "insufficient_history":
        limitations.append(
            "Insufficient historical observations for "
            "patient-specific baseline analysis."
        )
        suggested_checks.append({
            "action": "Obtain additional historical measurements.",
            "reason": "A reliable patient-specific reference "
                     "could not be established.",
        })

    elif temporal.get("status") == "analyzed":
        event = temporal["event"]
        baseline = temporal["baseline"]

        if event["observations_above_threshold"] > 0:
            findings.append(
                "Heart rate exceeded the statistical reference "
                "threshold during the event window."
            )

        findings.append(
            f"Event mean: {event['mean_bpm']} BPM; "
            f"historical mean: {baseline['mean_bpm']} BPM."
        )

        if event["linear_slope_bpm_per_sample"] > 1:
            findings.append(
                "Heart rate exhibited an increasing temporal trend."
            )

        suggested_checks.append({
            "action": "Verify the elevated measurements and "
                      "review the patient's clinical context.",
            "reason": "The observed deviation requires "
                      "contextual assessment.",
        })

    else:
        limitations.append(
            "Temporal analysis was not completed."
        )

    return {
        "investigation_report": {
            "alert": state["alert"],
            "patient": state.get("patient_profile"),
            "findings": findings,
            "data_quality": quality,
            "temporal_analysis": temporal,
            "related_vitals": related,
            "suggested_checks": suggested_checks,
            "supporting_resources": [],
            "limitations": limitations,
            "review_status": "pending_human_review",
            "clinical_decision": None,
            "investigation_classification": classify_investigation(state), # new
        },
        "status": "completed",
    }





#
from langgraph.types import interrupt


from .state import InvestigationState


def human_review_node(state: InvestigationState) -> dict:
    report = state["investigation_report"]

    review = interrupt({
        "type": "human_review",
        "question": "Please review the investigation report.",
        "report": report,
        "allowed_decisions": [
            "approved",
            "rejected",
            "revision_requested",
        ],
    })

    decision = review.get("decision")

    if decision not in {
        "approved",
        "rejected",
        "revision_requested",
    }:
        raise ValueError(f"Invalid review decision: {decision}")

    updated_report = {
        **report,
        "review_status": decision,
        "reviewer_feedback": review.get("feedback", ""),
    }

    return {
        "human_review": review,
        "review_status": decision,
        "investigation_report": updated_report,
        "status": "reviewed",
    }





########################################


def classify_investigation(state):
    quality = state.get("data_quality", {})
    temporal = state.get("temporal_analysis", {})

    # Poor signal quality takes precedence over physiological interpretation.
    if quality.get("poor_quality_observations", 0) > 0:
        return "data_quality_concern"

    if temporal.get("status") == "insufficient_history":
        return "insufficient_context"

    if temporal.get("status") != "analyzed":
        return "additional_analysis_required"

    event = temporal["event"]

    # A progressive trend takes precedence over an isolated deviation.
    if event["linear_slope_bpm_per_sample"] > 1:
        return "increasing_trend"

    if event["observations_above_threshold"] >= 3:
        return "persistent_deviation"

    return "isolated_deviation"