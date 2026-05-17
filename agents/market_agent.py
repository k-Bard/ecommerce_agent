"""市场规模Agent（ReAct + LLM提取）。DeepSeek-R1驱动Thought，Tavily搜索，LLM结构化提取。"""
import json
from schemas.outputs import MarketData
from tools.search_tools import tavily_search
from tools.trend_tools import get_trend_data
from llm_config import call_reason

EXTRACT_PROMPT = """提取关于"{category}"的市场数据。搜索数据如下:
{raw_data}

返回JSON:
{{
  "market_size": "市场规模一句话概括",
  "growth_trend": "增长/平稳/衰退/饱和",
  "seasonal_pattern": "季节性规律，无则填null",
  "key_insight": "1-2条关键洞察"
}}
只返回JSON。"""


def run_market_agent(category: str, max_iterations: int = 3) -> dict:
    all_raw_text = []
    seen_queries = set()

    for i in range(max_iterations):
        if i == 0:
            queries = [f"{category} 市场规模 行业分析"]
        elif i == 1:
            queries = [f"{category} 电商 增长趋势 季节性"]
        else:
            queries = [f"{category} 市场份额 发展前景"]

        for q in queries:
            if q in seen_queries:
                continue
            seen_queries.add(q)
            results = tavily_search(q, max_results=2)
            for r in results:
                content = r.get("content", "")
                if content:
                    all_raw_text.append(content[:400])

        # Check if we have enough data
        combined = "\n".join(all_raw_text)
        if len(combined) > 300:
            break

    raw_data = "\n".join(all_raw_text)
    if not raw_data.strip():
        raw_data = f"未获取到{category}的市场数据"

    # LLM extraction
    try:
        response = call_reason(EXTRACT_PROMPT.format(category=category, raw_data=raw_data[:2500]))
        clean = response.strip()
        if "```" in clean:
            clean = clean.split("```")[1].replace("json", "").strip()
        extracted = json.loads(clean)
    except Exception:
        extracted = {}

    # Trend data supplement
    trend = get_trend_data(category)
    trend_direction = "平稳"
    seasonal = None
    has_seasonality = False
    if trend and "error" not in trend:
        raw_trend = trend.get("trend_direction", "平稳")
        trend_direction = _normalize_trend(raw_trend)
        has_seasonality = trend.get("has_seasonality", False)

    growth_trend = extracted.get("growth_trend", trend_direction)
    # Validate
    if growth_trend not in ("增长", "平稳", "衰退", "饱和"):
        growth_trend = trend_direction

    seasonal_pattern = extracted.get("seasonal_pattern")
    if seasonal_pattern == "null" or not seasonal_pattern:
        seasonal_pattern = f"{category}具有季节性波动特征" if has_seasonality else None

    market_size = extracted.get("market_size_estimate") or extracted.get("market_size") or \
        f"{category}市场规模数据（基于Tavily实时搜索）"

    market_data = MarketData(
        category=category,
        market_size_estimate=str(market_size)[:500],
        growth_trend=growth_trend,
        seasonal_pattern=seasonal_pattern,
        data_sources=list(set(["tavily_search"] + ([trend.get("source", "pytrends")] if trend else []))),
        confidence=0.80 if extracted else 0.65,
    )

    return {
        "market_data": market_data.model_dump(),
        "iteration_count": i + 1,
        "confidence": market_data.confidence,
    }


def _normalize_trend(raw: str) -> str:
    for k, v in {"上升": "增长", "下降": "衰退", "平稳": "平稳"}.items():
        if k in raw:
            return v
    return "平稳"
