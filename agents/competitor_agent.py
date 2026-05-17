"""竞争分析Agent（Self-Ask + LLM提取）。DeepSeek-R1拆子问题，Tavily搜索，LLM结构化提取。"""
import json
from schemas.outputs import CompetitorData
from tools.search_tools import tavily_search
from llm_config import call_reason, call_fast

DECOMPOSE_PROMPT = """你是一个电商竞争分析专家。分析品类: {category}。
将竞争分析拆解为4个独立的子问题，每个用于搜索。直接列出问题，一行一个。"""

EXTRACT_PROMPT = """你是一个数据分析师。根据以下关于"{category}"的搜索数据，提取竞争分析信息。

搜索数据:
{raw_data}

请提取并返回JSON（不要其他内容）:
{{
  "top_players": [{{"name": "品牌名", "note": "一句话定位"}}],
  "price_distribution": {{"低价": "描述", "中价": "描述", "高价": "描述"}},
  "pain_points": ["痛点1", "痛点2", "痛点3"],
  "entry_opportunity": "新卖家切入机会（一句话）",
  "cr5_estimate": 0.5
}}

要求:
- top_players最多5个，按市场份额排序
- pain_points是用户在使用/购买中的核心不满
- cr5_estimate是0-1之间的数字，估算前5名市场份额总和
- 只返回JSON"""


def run_competitor_agent(category: str) -> dict:
    # Step 1: LLM decomposes into sub-questions
    try:
        raw = call_reason(DECOMPOSE_PROMPT.format(category=category)).strip()
        sub_questions = [line.strip("- ").strip() for line in raw.split("\n") if line.strip()]
        if len(sub_questions) < 3:
            raise ValueError("not enough questions")
    except Exception:
        sub_questions = [
            f"{category}头部品牌市场份额排名",
            f"{category}价格区间分布 低中高端",
            f"{category}用户评价 差评 痛点 槽点",
            f"{category}市场机会 新品牌切入 细分赛道",
        ]

    # Step 2: Search each sub-question
    all_raw_text = []
    for i, q in enumerate(sub_questions[:4]):
        results = tavily_search(q, max_results=3)
        for r in results:
            content = r.get("content", "")
            if content:
                all_raw_text.append(content[:400])

    raw_data = "\n---\n".join(all_raw_text)
    if not raw_data.strip():
        raw_data = f"未获取到{category}的竞争数据"

    # Step 3: LLM extracts structured data
    try:
        response = call_fast(EXTRACT_PROMPT.format(category=category, raw_data=raw_data[:3000]))
        clean = response.strip()
        if "```" in clean:
            clean = clean.split("```")[1].replace("json", "").strip()
        extracted = json.loads(clean)
    except Exception:
        extracted = {}

    # Step 4: Build structured output
    top_players = extracted.get("top_players", [])
    if not top_players:
        top_players = [{"name": f"{category}市场数据获取中", "note": "请稍后重试"}]

    pain_points = extracted.get("pain_points", [])
    if not pain_points:
        pain_points = ["数据暂未覆盖该品类差评信息"]

    cr5 = extracted.get("cr5_estimate")
    if cr5 is None:
        cr5 = _estimate_cr5(top_players)

    competitor_data = CompetitorData(
        category=category,
        top_players=top_players,
        price_distribution=extracted.get("price_distribution", {}),
        pain_points=[p[:200] for p in pain_points[:5]],
        entry_opportunity=extracted.get("entry_opportunity", ""),
        cr5_estimate=cr5,
        data_sources=["tavily_search"],
        confidence=0.7 if extracted else 0.5,
    )

    return {
        "competitor_data": competitor_data.model_dump(),
        "sub_questions": sub_questions[:4],
        "confidence": competitor_data.confidence,
    }


def _estimate_cr5(players: list[dict]) -> float | None:
    if not players:
        return None
    n = len(players)
    if n <= 2:
        return 0.85
    elif n == 3:
        return 0.70
    elif n == 4:
        return 0.60
    return 0.50
