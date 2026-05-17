"""LangGraph图构建器：组装所有Agent节点和条件边。

流程: Intent → [Discovery | Market → Competitor → Evaluation → END]
                                  └── Feedback: CR5>80% 触发评估修正
"""
from langgraph.graph import StateGraph, END
from graph.state import AgentState
from graph.edges import should_continue, after_intent, after_market, after_competitor, after_evaluation


def build_graph() -> StateGraph:
    workflow = StateGraph(AgentState)

    workflow.add_node("intent_recognition", _intent_node)
    workflow.add_node("discovery_agent", _discovery_node)
    workflow.add_node("market_agent", _market_node)
    workflow.add_node("competitor_agent", _competitor_node)
    workflow.add_node("evaluation_agent", _evaluation_node)

    workflow.set_entry_point("intent_recognition")

    workflow.add_conditional_edges("intent_recognition", after_intent, {
        "discovery_agent": "discovery_agent",
        "market_agent": "market_agent",
    })

    workflow.add_conditional_edges("market_agent", after_market, {
        "competitor_agent": "competitor_agent",
        "evaluation_agent": "evaluation_agent",
    })

    workflow.add_conditional_edges("competitor_agent", after_competitor, {
        "evaluation_agent": "evaluation_agent",
    })

    workflow.add_conditional_edges("evaluation_agent", after_evaluation, {"end": END})
    workflow.add_edge("discovery_agent", END)

    return workflow.compile()


def apply_feedback_loop(state: AgentState) -> AgentState:
    """Agent间反馈循环：竞品CR5>80%时修正评估结论"""
    competitor = state.get("competitor_data", {})
    cr5 = competitor.get("cr5_estimate")

    if cr5 is not None and cr5 > 0.8 and state.get("evaluation_result"):
        eval_result = state["evaluation_result"]
        original_score = eval_result.get("recommend_score", 0)
        if original_score > 0:
            eval_result["recommend_score"] = max(1, original_score - 1)
            eval_result["risk_level"] = "高"
            eval_result["key_findings"] = eval_result.get("key_findings", []) + [
                f"竞争反馈修正: 头部集中度CR5≈{cr5:.0%}，竞争壁垒高，评分从{original_score}下调至{eval_result['recommend_score']}"
            ]
            state["evaluation_result"] = eval_result
    return state


# Internal node stubs (wired by main.py)
def _intent_node(state): return state
def _discovery_node(state): return state
def _market_node(state): state["iteration_count"] = state.get("iteration_count", 0) + 1; return state
def _competitor_node(state): return state
def _evaluation_node(state): return state
