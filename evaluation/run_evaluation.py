import json
from pathlib import Path

from med_investigator.graph.workflow import build_graph
from .evaluators import (
    evaluate_all_scenarios,
    load_expected_results,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]

SCENARIOS = [
    "sustained_elevation",
    "transient_spike",
    "gradual_increase",
    "measurement_artifact",
    "insufficient_history",
]




from langgraph.types import Command


def run_scenario(graph, scenario):
    print(f"\nStarting scenario: {scenario}", flush=True)

    data_dir = (
        PROJECT_ROOT
        / "data"
        / "scenarios"
        / scenario
        / "agent_input"
    )

    with (data_dir / "alert.json").open() as file:
        alert = json.load(file)

    config = {
        "configurable": {
            "thread_id": f"evaluation-{scenario}",
        }
    }

    print("Invoking investigation...", flush=True)

    result = graph.invoke(
        {
            "alert": alert,
            "data_dir": str(data_dir),
        },
        config=config,
    )

    print("Investigation returned.", flush=True)

    if "__interrupt__" in result:
        print("Human-review interrupt detected. Resuming...", flush=True)

        result = graph.invoke(
            Command(resume={
                "decision": "approved",
                "feedback": "Automated evaluation approval.",
            }),
            config=config,
        )

        print("Graph resumed successfully.", flush=True)

    print(f"Scenario completed: {scenario}", flush=True)

    return result["investigation_report"]








def main():
    graph = build_graph()

    reports = {
        scenario: run_scenario(graph, scenario)
        for scenario in SCENARIOS
    }

    expected_path = (
        PROJECT_ROOT
        / "evaluation"
        / "expected_results"
        / "scenarios.json"
    )

    expected_results = load_expected_results(expected_path)

    evaluation = evaluate_all_scenarios(
        reports,
        expected_results,
    )

    output_dir = PROJECT_ROOT / "outputs" / "evaluation"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / "deterministic_baseline.json"

    with output_path.open("w") as file:
        json.dump(evaluation, file, indent=2)

    print(json.dumps(evaluation, indent=2))
    print(f"\nResults saved to: {output_path}")


if __name__ == "__main__":
    main()




"""
def run_scenario(graph, scenario):
    data_dir = (
        PROJECT_ROOT
        / "data"
        / "scenarios"
        / scenario
        / "agent_input"
    )

    with (data_dir / "alert.json").open() as file:
        alert = json.load(file)

    config = {
        "configurable": {
            "thread_id": f"evaluation-{scenario}",
        }
    }

    result = graph.invoke(
        {
            "alert": alert,
            "data_dir": str(data_dir),
        },
        config=config,
    )

    if "__interrupt__" in result:
        # Simulate a reviewer approving the report.
        result = graph.invoke(
            {
                "decision": "approved",
                "feedback": "Automated evaluation approval.",
            },
            config=config,
        )

    return result["investigation_report"]



"""