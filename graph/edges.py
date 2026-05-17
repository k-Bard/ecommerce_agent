from graph.state import AgentState


def should_continue(state: AgentState) -> str:
    """决定Agent是否继续循环（ReAct终止逻辑）"""
    if state.get("iteration_count", 0) >= 5:
        return "force_end"
    if state.get("confidence", 0) >= 0.8:
        return "end"
    if state.get("final_report"):
        return "end"
    return "continue"


def after_intent(state: AgentState) -> str:
    """意图识别后的路由"""
    mode = state.get("intent_mode", "unknown")
    if mode == "discovery":
        return "discovery_agent"
    elif mode == "analysis":
        return "market_agent"
    else:
        return "discovery_agent"


def after_market(state: AgentState) -> str:
    """市场规模分析后的路由"""
    plan = state.get("plan", [])
    if "competitor_analysis" in plan:
        return "competitor_agent"
    elif "evaluation" in plan:
        return "evaluation_agent"
    else:
        return "evaluation_agent"


def after_competitor(state: AgentState) -> str:
    """竞争分析后的路由"""
    return "evaluation_agent"


def after_evaluation(state: AgentState) -> str:
    """评估完成后的路由"""
    return "end"
