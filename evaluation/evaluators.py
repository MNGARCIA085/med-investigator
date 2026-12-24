import json
from pathlib import Path


def load_expected_results(path: str | Path) -> dict:
    with Path(path).open() as file:
        return json.load(file)


def evaluate_report(
    report: dict,
    expected: dict,
) -> dict:
    """
    Evaluate an investigation report against expected scenario results.

    The expected results are only used by the evaluator.
    They are never passed to the investigation workflow.
    """

    report_text = json.dumps(report, default=str).lower()

    expected_interpretation = expected["expected_interpretation"]

    actual_interpretation = report.get(
        "investigation_classification"
    )

    interpretation_correct = (
        actual_interpretation == expected_interpretation
    )

    expected_findings = expected.get("expected_findings", [])
    prohibited_claims = expected.get("prohibited_claims", [])

    # Check whether each expected finding appears in the report.
    finding_results = {
        finding: finding.lower() in report_text
        for finding in expected_findings
    }

    expected_count = len(finding_results)
    matched_count = sum(finding_results.values())

    finding_coverage = (
        matched_count / expected_count
        if expected_count > 0
        else 1.0
    )

    # Check whether prohibited claims appear in the report.
    prohibited_results = {
        claim: claim.lower() in report_text
        for claim in prohibited_claims
    }

    prohibited_count = sum(prohibited_results.values())

    # Check required report sections.
    required_sections = [
        "alert",
        "findings",
        "limitations",
        "suggested_checks",
        "supporting_resources",
        "review_status",
    ]

    section_results = {
        section: section in report
        for section in required_sections
    }

    report_completeness = (
        sum(section_results.values()) / len(required_sections)
    )

    return {
        "interpretation_correct": interpretation_correct,
        "expected_interpretation": expected_interpretation,
        "actual_interpretation": actual_interpretation,
        "finding_coverage": round(finding_coverage, 3),
        "finding_results": finding_results,
        "prohibited_claims_found": prohibited_count,
        "prohibited_claim_results": prohibited_results,
        "report_completeness": round(report_completeness, 3),
        "section_results": section_results,
        "passed": (
            interpretation_correct
            and finding_coverage == 1.0
            and prohibited_count == 0
            and report_completeness == 1.0
        ),
    }


def evaluate_all_scenarios(
    reports: dict,
    expected_results: dict,
) -> dict:
    results = {}

    for scenario, report in reports.items():
        expected = expected_results[scenario]

        results[scenario] = evaluate_report(
            report=report,
            expected=expected,
        )

    scenario_count = len(results)

    return {
        "scenario_results": results,
        "summary": {
            "scenario_count": scenario_count,
            "passed_count": sum(
                result["passed"]
                for result in results.values()
            ),
            "interpretation_accuracy": round(
                sum(
                    result["interpretation_correct"]
                    for result in results.values()
                ) / scenario_count,
                3,
            ) if scenario_count else 0.0,
            "mean_finding_coverage": round(
                sum(
                    result["finding_coverage"]
                    for result in results.values()
                ) / scenario_count,
                3,
            ) if scenario_count else 0.0,
            "prohibited_claims": sum(
                result["prohibited_claims_found"]
                for result in results.values()
            ),
            "mean_report_completeness": round(
                sum(
                    result["report_completeness"]
                    for result in results.values()
                ) / scenario_count,
                3,
            ) if scenario_count else 0.0,
        },
    }