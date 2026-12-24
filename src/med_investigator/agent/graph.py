from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from med_investigator.agent.llm import get_llm
from med_investigator.agent.tools import build_investigation_tools


class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]


SYSTEM_PROMPT = """
You are a medical anomaly investigation assistant.

Your task is to investigate monitoring alerts using patient context
and the available analytical tools.

Investigation procedure:
1. Always call check_data_quality first.
2. Call analyze_heart_rate_pattern to investigate the alert.
3. Use analyze_other_vitals when it can provide useful context.
4. Examine the returned evidence before producing your final response.

Rules:
- The alert is an observation to investigate, not ground truth.
- Use analytical tools to obtain evidence.
- Do not invent measurements or analytical results.
- Distinguish observations from interpretations.
- Do not make medical diagnoses or prescribe treatment.
- A statistical deviation does not establish clinical significance.
- A detector score does not independently confirm an anomaly.
- If data quality is poor, explicitly qualify the interpretation.
- If evidence is insufficient, say so.
- Never claim that an alert is clinically confirmed.
- The final response must summarize findings, limitations,
  and whether human review is needed.
"""


def build_agent_graph(data_dir: str):

    tools = build_investigation_tools(data_dir)

    llm = get_llm()
    llm_with_tools = llm.bind_tools(tools)

    def agent_node(state: AgentState):
        response = llm_with_tools.invoke(state["messages"])
        return {"messages": [response]}

    builder = StateGraph(AgentState)

    builder.add_node("agent", agent_node)
    builder.add_node("tools", ToolNode(tools))

    builder.add_edge(START, "agent")

    builder.add_conditional_edges(
        "agent",
        tools_condition,
    )

    builder.add_edge("tools", "agent")

    return builder.compile()