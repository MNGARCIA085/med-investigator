import json
from pathlib import Path

from langgraph.types import Command

from med_investigator.graph.workflow import build_graph


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_human_review():
    scenario = "sustained_elevation"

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

    config = {
        "configurable": {
            "thread_id": "test-sustained-elevation",
        }
    }

    # 1. Start the investigation.
    result = graph.invoke(
        {"alert": alert, "data_dir": str(data_dir)},
        config=config,
    )

    # 2. Verify that execution paused.
    assert "__interrupt__" in result

    pending_review = result["__interrupt__"][0]

    print("\nREPORT SENT FOR HUMAN REVIEW:")
    print(json.dumps(
        pending_review.value["report"],
        indent=2,
        default=str,
    ))

    # 3. Simulate the human reviewer.
    review_response = {
        "decision": "approved",
        "feedback": "Investigation report reviewed and accepted.",
    }

    # 4. Resume the same graph execution.
    final_result = graph.invoke(
        Command(resume=review_response),
        config=config,
    )

    assert final_result["status"] == "reviewed"
    assert final_result["review_status"] == "approved"
    assert (
        final_result["investigation_report"]["review_status"]
        == "approved"
    )

    print("\nFINAL REVIEW STATUS:")
    print(final_result["review_status"])



#pytest tests/test_human_review.py -v