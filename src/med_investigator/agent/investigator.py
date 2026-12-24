from langchain_core.messages import (
    HumanMessage,
    SystemMessage,
    ToolMessage,
)

from med_investigator.agent.llm import get_llm
from med_investigator.agent.tools import build_investigation_tools
from med_investigator.tools.patient_tools import get_patient_profile


SYSTEM_PROMPT = """
You are a medical anomaly investigation assistant.

Your task is to investigate an incoming monitoring alert
using the available patient context and analytical tools.

Rules:
- The alert is an observation to investigate, not ground truth.
- Use analytical tools to obtain evidence.
- Do not invent measurements or analytical results.
- Do not make medical diagnoses or prescribe treatment.
- Distinguish observations from interpretations.
- If evidence is insufficient, explicitly acknowledge it.
- Decide when you have sufficient information to summarize
  the investigation.

You can use the available tools to investigate the alert.
"""






from langchain_core.messages import (
    AIMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)

from med_investigator.agent.graph import (
    SYSTEM_PROMPT,
    build_agent_graph,
)
from med_investigator.tools.patient_tools import get_patient_profile


def run_investigation(
    alert: dict,
    data_dir: str,
    max_iterations: int = 12,
):
    graph = build_agent_graph(data_dir)

    patient_profile = get_patient_profile(data_dir)

    initial_messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(
            content=f"""
Investigate this monitoring alert.

ALERT:
{alert}

PATIENT PROFILE:
{patient_profile}

Use the available tools to investigate the alert.
Summarize the evidence and limitations.
"""
        ),
    ]

    result = graph.invoke(
        {"messages": initial_messages},
        config={"recursion_limit": max_iterations},
    )

    messages = result["messages"]

    # Reconstruct the tool execution trace.
    pending_calls = {}
    execution_trace = []

    for message in messages:

        if isinstance(message, AIMessage):
            for call in message.tool_calls:
                pending_calls[call["id"]] = {
                    "tool": call["name"],
                    "arguments": call["args"],
                }

        elif isinstance(message, ToolMessage):
            call = pending_calls.get(message.tool_call_id, {})

            execution_trace.append({
                "tool": call.get("tool", message.name),
                "arguments": call.get("arguments", {}),
                "result": message.content,
            })

    final_message = messages[-1]

    return {
        "final_response": final_message.content,
        "execution_trace": execution_trace,
        "messages": messages,
    }





# bfroe graph
def run_investigationv0(alert: dict, data_dir: str, max_iterations=5):

    llm = get_llm()

    tools = build_investigation_tools(data_dir)

    tool_map = {
        tool.name: tool
        for tool in tools
    }

    llm_with_tools = llm.bind_tools(tools)

    patient_profile = get_patient_profile(data_dir)

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(
            content=f"""
            Investigate this alert.

            ALERT:
            {alert}

            PATIENT PROFILE:
            {patient_profile}

            Select appropriate analytical tools,
            examine their results, and summarize your findings.
            """
        ),
    ]

    execution_trace = []

    for iteration in range(max_iterations):

        print(f"\nAgent iteration: {iteration + 1}")

        response = llm_with_tools.invoke(messages)

        messages.append(response)

        # No tool calls: the LLM has produced its final response.
        if not response.tool_calls:
            return {
                "final_response": response.content,
                "execution_trace": execution_trace,
            }

        # Execute every tool selected by the LLM.
        for tool_call in response.tool_calls:

            tool_name = tool_call["name"]
            tool_args = tool_call["args"]

            print(f"Selected tool: {tool_name}")
            print(f"Arguments: {tool_args}")

            selected_tool = tool_map[tool_name]

            tool_result = selected_tool.invoke(tool_args)

            execution_trace.append({
                "iteration": iteration + 1,
                "tool": tool_name,
                "arguments": tool_args,
                "result": tool_result,
            })

            messages.append(
                ToolMessage(
                    content=str(tool_result),
                    tool_call_id=tool_call["id"],
                )
            )

    raise RuntimeError(
        f"Agent exceeded maximum iterations ({max_iterations})."
    )