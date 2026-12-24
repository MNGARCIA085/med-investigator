from langchain_core.tools import tool

from med_investigator.agent.llm import get_llm


@tool
def calculate_average(values: list[float]) -> float:
    """Calculate the arithmetic average of a list of numbers."""
    return sum(values) / len(values)


def test_llm_tool_calling():
    llm = get_llm()

    llm_with_tools = llm.bind_tools([calculate_average])

    response = llm_with_tools.invoke(
        "Calculate the average of 10, 20, and 30. "
        "You must use the calculate_average tool."
    )

    print("\nLLM RESPONSE:")
    print(response)

    assert len(response.tool_calls) > 0

    tool_call = response.tool_calls[0]

    assert tool_call["name"] == "calculate_average"

    print("\nSELECTED TOOL:", tool_call["name"])
    print("ARGUMENTS:", tool_call["args"])