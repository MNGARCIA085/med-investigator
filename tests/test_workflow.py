from pathlib import Path
import json

import pytest

from med_investigator.graph.workflow import build_graph


PROJECT_ROOT = Path(__file__).resolve().parents[1]

SCENARIOS = [
    "sustained_elevation",
    "transient_spike",
    "gradual_increase",
    "measurement_artifact",
    "insufficient_history",
]


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_investigation_workflow(scenario):

    data_dir = (
        PROJECT_ROOT
        / "data"
        / "scenarios"
        / scenario
        / "agent_input"
    )

    with (data_dir / "alert.json").open() as file:
        alert = json.load(file)

    graph = build_graph()

    result = graph.invoke({
        "alert": alert,
        "data_dir": str(data_dir),
    })

    assert result["status"] == "completed"
    assert "investigation_report" in result

    report = result["investigation_report"]

    assert report["review_status"] == "pending_human_review"
    assert report["alert"]["alert_id"] == alert["alert_id"]
    assert isinstance(report["findings"], list)
    assert isinstance(report["limitations"], list)