from langgraph.graph import StateGraph, START, END

from med_investigator.graph.state import InvestigationState
from med_investigator.graph import nodes
from med_investigator.graph.routing import (
    route_after_measurement_retrieval,
    route_after_quality,
)



from langgraph.checkpoint.memory import InMemorySaver








def build_graph(checkpointer=None):

    builder = StateGraph(InvestigationState)

    # Register nodes
    builder.add_node("initialize", nodes.initialize_node)

    builder.add_node(
        "retrieve_patient",
        nodes.retrieve_patient_node,
    )

    builder.add_node(
        "retrieve_measurements",
        nodes.retrieve_measurements_node,
    )

    builder.add_node(
        "analyze_quality",
        nodes.data_quality_node,
    )

    builder.add_node(
        "analyze_temporal",
        nodes.temporal_analysis_node,
    )

    builder.add_node(
        "analyze_related_vitals",
        nodes.related_vitals_node,
    )

    builder.add_node(
        "generate_report",
        nodes.report_node,
    )

    # Entry point
    builder.add_edge(START, "initialize")

    # Sequential execution
    builder.add_edge("initialize", "retrieve_patient")

    builder.add_edge(
        "retrieve_patient",
        "retrieve_measurements",
    )

    # Conditional routing
    builder.add_conditional_edges(
        "retrieve_measurements",
        route_after_measurement_retrieval,
        {
            "analyze_quality": "analyze_quality",
            "generate_report": "generate_report",
        },
    )

    builder.add_conditional_edges(
        "analyze_quality",
        route_after_quality,
        {
            "analyze_temporal": "analyze_temporal",
            "generate_report": "generate_report",
        },
    )

    builder.add_edge(
        "analyze_temporal",
        "analyze_related_vitals",
    )

    builder.add_edge(
        "analyze_related_vitals",
        "generate_report",
    )

    builder.add_node("human_review", nodes.human_review_node)

    # Replace the existing final edge:
    builder.add_edge("generate_report", "human_review")
    builder.add_edge("human_review", END)

    if checkpointer is None:
        checkpointer = InMemorySaver()

    return builder.compile(checkpointer=checkpointer)

    

    #builder.add_edge("generate_report", END)

    #return builder.compile()


    