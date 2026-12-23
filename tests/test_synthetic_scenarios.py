
from med_investigator.data.generator import generate_case
from med_investigator.data.validation import inspect_scenario


def test_all_scenarios_generate_valid_data():
    scenarios = [
        "sustained_elevation",
        "transient_spike",
        "gradual_increase",
        "measurement_artifact",
        "insufficient_history",
    ]

    for scenario in scenarios:
        patient, measurements, alert = generate_case(scenario)

        assert len(measurements) > 0
        assert patient.patient_id == alert.patient_id
        assert measurements["timestamp"].is_monotonic_increasing
        assert measurements["timestamp"].is_unique
        assert not measurements.isnull().any().any()


def test_sustained_elevation():
    result = inspect_scenario("sustained_elevation")

    assert result["observations_above_threshold"] == 6


def test_transient_spike():
    result = inspect_scenario("transient_spike")

    assert result["observations_above_threshold"] == 1


def test_gradual_increase():
    result = inspect_scenario("gradual_increase")

    assert result["event_hr_slope"] > 0


def test_measurement_artifact():
    result = inspect_scenario("measurement_artifact")

    assert result["poor_quality_observations"] == 1


def test_insufficient_history():
    result = inspect_scenario("insufficient_history")

    assert result["observations"] == 6
    assert result["baseline_available"] is False
