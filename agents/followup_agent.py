"""追问Agent：缓存优先 → LLM路由 → 定向调度。DeepSeek-chat驱动路由。"""
import re
import os
from llm_config import call_fast

ROUTE_PROMPT = """判断追问应路由到哪个Agent:
- market_agent: 市场规模、趋势、增长、季节性
- competitor_agent: 竞争、竞品、对手、品牌、价格
- evaluation_agent: 推荐、评分、建议、风险
- comparison_agent: 对比、比较

追问: {question}
只回答agent名称。"""


def handle_followup(question: str, cached_report: dict | None, cache_hit_counter: dict) -> dict:
    # Layer 1: Check cache
    if cached_report:
        cache_key = _normalize(question)
        if cache_key in cached_report.get("followups", {}):
            cache_hit_counter["hits"] = cache_hit_counter.get("hits", 0) + 1
            return {"answer": cached_report["followups"][cache_key], "method": "cache_hit", "source": "follow_up_cache"}

    # Layer 2: Route (LLM preferred, rule fallback)
    agent_name = "evaluation_agent"
    if os.getenv("DEEPSEEK_API_KEY"):
        try:
            result = call_fast(ROUTE_PROMPT.format(question=question[:200])).strip().lower()
            for a in ["market_agent", "competitor_agent", "evaluation_agent", "comparison_agent"]:
                if a in result:
                    agent_name = a
                    break
        except Exception:
            agent_name = _route_rule(question)
    else:
        agent_name = _route_rule(question)

    cache_hit_counter["misses"] = cache_hit_counter.get("misses", 0) + 1
    return {"answer": f"追问已路由至 {agent_name} 处理", "method": "llm_routed" if os.getenv("DEEPSEEK_API_KEY") else "rule_routed", "source": agent_name, "question": question}


def get_cache_hit_rate(counter: dict) -> float:
    total = counter.get("hits", 0) + counter.get("misses", 0)
    return counter["hits"] / total if total > 0 else 0.0


def store_followup_cache(report: dict, question: str, answer: str):
    if "followups" not in report:
        report["followups"] = {}
    report["followups"][_normalize(question)] = answer


def _normalize(q: str) -> str:
    return re.sub(r"[？?！!\s]+", "", q)[:50]


def _route_rule(question: str) -> str:
    if any(kw in question for kw in ["市场", "规模", "趋势", "增长", "季节"]):
        return "market_agent"
    elif any(kw in question for kw in ["竞争", "竞品", "对手", "头部", "品牌", "价格"]):
        return "competitor_agent"
    elif any(kw in question for kw in ["对比", "比较", "哪个好", "vs"]):
        return "comparison_agent"
    return "evaluation_agent"
