"""选品评估Agent（CoT推理模式）。DeepSeek-R1链式推理生成最终评分。

评分公式: 推荐指数 = 市场热度×0.3 + 竞争强度×0.3 + 利润空间×0.4
"""
from schemas.outputs import SelectionOutput
from llm_config import call_reason

COT_PROMPT = """你是一个资深电商选品分析师。评估品类: {category}。

市场数据: {market_data}
竞争数据: {competitor_data}
目标用户类型: {user_type}

请给出专业、可操作的选品评估。按以下JSON格式输出:

{{
  "market_score": <1-5>,
  "competition_score": <1-5, 越高表示竞争越弱越容易进入>,
  "profit_score": <1-5>,
  "recommend_score": <1-5, 综合=市场×0.3+竞争×0.3+利润×0.4>,
  "risk_level": "<低/中/高>",
  "suggestion": "<给{user_type}的100字以内实操建议>",
  "findings": ["<发现1>", "<发现2>", "<发现3>"]
}}

要求:
- 建议要具体可执行，不要空泛
- 关键发现要基于数据，每条不超过60字
- 如果CR5>80%，风险等级必须为"高"

只输出JSON。"""


def run_evaluation_agent(category: str, market_data: dict, competitor_data: dict, user_type: str = "未知") -> dict:
    llm_used = False

    # Default rule-based scores
    market_score = _score_market(market_data)
    competition_score = _score_competition(competitor_data)
    profit_score = _estimate_profit(market_data, competitor_data)
    recommend_score = max(1, min(5, round(market_score * 0.3 + competition_score * 0.3 + profit_score * 0.4)))
    risk_level = _determine_risk(competition_score, market_score)
    key_findings = _synthesize_findings(category, market_data, competitor_data, market_score, competition_score, profit_score)
    suggestion_b = _suggest_for_beginner(category, recommend_score, risk_level, competition_score)
    suggestion_e = _suggest_for_experienced(category, competitor_data, recommend_score)

    # Attempt LLM-driven CoT (falls back to rules on failure)
    try:
        prompt = COT_PROMPT.format(
            category=category,
            market_data=str(market_data)[:600],
            competitor_data=str(competitor_data)[:600],
            user_type=user_type,
        )
        raw = call_reason(prompt).strip()
        if "```" in raw:
            raw = raw.split("```")[1].replace("json", "").strip()

        import json
        cot = json.loads(raw)

        market_score = cot.get("market_score", market_score)
        competition_score = cot.get("competition_score", competition_score)
        profit_score = cot.get("profit_score", profit_score)
        recommend_score = max(1, min(5, int(cot.get("recommend_score", recommend_score))))
        risk_level = cot.get("risk_level", risk_level)
        key_findings = cot.get("findings", key_findings)
        llm_suggestion = cot.get("suggestion", "")
        if user_type == "新手":
            suggestion_b = llm_suggestion or suggestion_b
        else:
            suggestion_e = llm_suggestion or suggestion_e
        llm_used = True
    except Exception:
        pass

    output = SelectionOutput(
        recommend_score=recommend_score,
        risk_level=risk_level,
        key_findings=key_findings,
        suggestion_for_beginner=suggestion_b,
        suggestion_for_experienced=suggestion_e,
        confidence=min(market_data.get("confidence", 0.5), competitor_data.get("confidence", 0.5)),
        data_sources=list(set(
            market_data.get("data_sources", []) + competitor_data.get("data_sources", [])
        )),
    )

    return {
        "evaluation_result": output.model_dump(),
        "recommend_score": recommend_score,
        "risk_level": risk_level,
        "confidence": output.confidence,
        "data_sources": output.data_sources,
        "key_findings": key_findings,
        "suggestion_for_beginner": suggestion_b,
        "suggestion_for_experienced": suggestion_e,
        "market_data": market_data,
        "competitor_data": competitor_data,
        "llm_used": llm_used,
    }


def _score_market(md: dict) -> float:
    trend = md.get("growth_trend", "平稳")
    conf = md.get("confidence", 0.5)
    base = {"增长": 4.5, "平稳": 3.0, "衰退": 1.5, "饱和": 2.0}.get(trend, 3.0)
    return base * conf


def _score_competition(cd: dict) -> float:
    cr5 = cd.get("cr5_estimate")
    pain_count = len(cd.get("pain_points", []))
    base = 1.5 if (cr5 and cr5 > 0.8) else (2.5 if (cr5 and cr5 > 0.5) else (4.0 if cr5 else 3.0))
    if pain_count >= 3:
        base += 0.5
    return min(5.0, max(1.0, base))


def _estimate_profit(md: dict, cd: dict) -> float:
    trend = md.get("growth_trend", "平稳")
    cr5 = cd.get("cr5_estimate", 0.5)
    if trend == "增长" and (cr5 is None or cr5 < 0.5):
        return 4.5
    elif trend == "衰退":
        return 1.5
    elif cr5 and cr5 > 0.8:
        return 2.0
    return 3.0


def _determine_risk(cs: float, ms: float) -> str:
    avg = (cs + ms) / 2
    return "低" if avg >= 3.5 else ("中" if avg >= 2.0 else "高")


def _synthesize_findings(cat: str, md: dict, cd: dict, ms: float, cs: float, ps: float) -> list[str]:
    f = [f"{cat}市场趋势: {md.get('growth_trend', '未知')}（市场评分 {ms:.1f}/5）"]
    players = cd.get("top_players", [])
    if players:
        f.append(f"识别到{len(players)}个主要竞争者，竞争评分 {cs:.1f}/5")
    pain = cd.get("pain_points", [])
    if pain:
        f.append(f"用户核心痛点: {pain[0][:80]}")
    opp = cd.get("entry_opportunity")
    if opp:
        f.append(f"切入机会: {opp[:120]}")
    f.append(f"利润空间评分: {ps:.1f}/5")
    return f


def _suggest_for_beginner(cat: str, score: int, risk: str, cs: float) -> str:
    if score >= 4 and risk == "低":
        return f"{cat}品类推荐指数高、风险低，非常适合新手入场。建议从小批量开始测试，关注细分需求。"
    elif score >= 3:
        return f"{cat}品类可以尝试，建议先做竞品调研，找到差异化切入点再投入。"
    elif cs < 2.0:
        return f"{cat}竞争激烈，新手不建议直接入场。可考虑细分赛道或配件市场。"
    return f"{cat}当前不建议新手入场。可持续关注，等待新机会窗口。"


def _suggest_for_experienced(cat: str, cd: dict, score: int) -> str:
    pain = cd.get("pain_points", [])
    opp = cd.get("entry_opportunity", "")
    if score >= 4:
        s = f"{cat}当前是优质扩品方向。"
        if pain:
            s += f"用户痛点集中在「{pain[0][:60]}」，可作为产品优化方向。"
        return s
    elif score >= 2:
        s = f"{cat}机会与风险并存。"
        if opp:
            s += f"建议聚焦细分场景: {opp[:100]}"
        return s
    return f"{cat}当前不推荐作为扩品方向，竞争格局不利于新进入者。"
