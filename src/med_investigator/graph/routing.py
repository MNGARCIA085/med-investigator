def route_after_measurement_retrieval(state):
    if not state.get("measurements"):
        return "generate_report"

    return "analyze_quality"


def route_after_quality(state):
    quality = state.get("data_quality", {})

    if quality.get("status") == "invalid":
        return "generate_report"

    return "analyze_temporal"