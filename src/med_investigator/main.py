import argparse
import json
from pathlib import Path

from med_investigator.graph.workflow import build_graph

import uuid
from langgraph.types import Command


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--scenario",
        required=True,
        help="Synthetic scenario to investigate",
    )
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[2]

    data_dir = (
        project_root
        / "data"
        / "scenarios"
        / args.scenario
        / "agent_input"
    )

    with (data_dir / "alert.json").open() as file:
        alert = json.load(file)

    # Initial graph state
    initial_state = {
        "alert": alert,
        "data_dir": str(data_dir),
    }

    # Build graph and configure checkpointing
    graph = build_graph()

    config = {
        "configurable": {
            "thread_id": str(uuid.uuid4()),
        }
    }

    # Execute investigation
    result = graph.invoke(initial_state, config=config)

    # Human review
    if "__interrupt__" in result:
        pending = result["__interrupt__"][0]

        print("\nREPORT AWAITING HUMAN REVIEW\n")
        print(json.dumps(
            pending.value["report"],
            indent=2,
            default=str,
        ))

        decision = input(
            "\nReview decision "
            "(approved/rejected/revision_requested): "
        ).strip()

        feedback = input("Reviewer feedback: ").strip()

        result = graph.invoke(
            Command(resume={
                "decision": decision,
                "feedback": feedback,
            }),
            config=config,
        )

    print("\nFINAL INVESTIGATION REPORT\n")
    print(json.dumps(
        result["investigation_report"],
        indent=2,
        default=str,
    ))


if __name__ == "__main__":
    main()

"""
python -m med_investigator.main \
    --scenario sustained_elevation



for scenario in \
    sustained_elevation \
    transient_spike \
    gradual_increase \
    measurement_artifact \
    insufficient_history
do
    python -m med_investigator.main --scenario "$scenario"
done



graph struct

python -c "
from med_investigator.graph.workflow import build_graph
print(build_graph().get_graph().draw_mermaid())
"


"""



"""
Test all 5 scenarios



for scenario in sustained_elevation transient_spike gradual_increase measurement_artifact insufficient_history; do
    echo "======================================"
    echo "SCENARIO: $scenario"
    python -m med_investigator.main --scenario "$scenario"
done


"""