from typing import TypedDict, Any


class InvestigationState(TypedDict, total=False):
    # Input
    alert: dict[str, Any]
    data_dir: str

    # Retrieved information
    patient_profile: dict[str, Any]
    measurements: list[dict[str, Any]]

    # Analytical results
    data_quality: dict[str, Any]
    temporal_analysis: dict[str, Any]
    related_vitals: dict[str, Any]

    # Final output
    investigation_report: dict[str, Any]

    # Execution metadata
    status: str
    errors: list[str]

    human_review: dict[str, Any]
    review_status: str