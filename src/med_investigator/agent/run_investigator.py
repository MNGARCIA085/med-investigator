import argparse
import json
from pathlib import Path

from med_investigator.agent.investigator import run_investigation







import argparse
import json
from pathlib import Path

from med_investigator.agent.investigator import run_investigation


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario", required=True)
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[3]

    data_dir = (
        project_root
        / "data"
        / "scenarios"
        / args.scenario
        / "agent_input"
    )

    with (data_dir / "alert.json").open() as file:
        alert = json.load(file)

    result = run_investigation(
        alert=alert,
        data_dir=str(data_dir),
    )

    print("\nFINAL INVESTIGATION")
    print(result["final_response"])

    print("\nEXECUTION TRACE")
    print(json.dumps(
        result["execution_trace"],
        indent=2,
        default=str,
    ))


if __name__ == "__main__":
    main()






"""
def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--scenario",
        required=True,
    )

    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[3]

    data_dir = (
        project_root
        / "data"
        / "scenarios"
        / args.scenario
        / "agent_input"
    )

    with (data_dir / "alert.json").open() as file:
        alert = json.load(file)

    result = run_investigation(
        alert=alert,
        data_dir=str(data_dir),
    )

    print("\nFINAL INVESTIGATION")
    print(result["final_response"])

    print("\nEXECUTION TRACE")
    print(json.dumps(
        result["execution_trace"],
        indent=2,
        default=str,
    ))


if __name__ == "__main__":
    main()
"""