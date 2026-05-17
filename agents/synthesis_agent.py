"""报告合成Agent：用DeepSeek-chat清洗原始数据，生成专业选品调研报告。"""
from llm_config import call_fast, chat

SYNTHESIS_PROMPT = """你是一个电商选品调研分析师。基于以下数据，为品类"{category}"生成一份专业选品调研报告。

市场数据: {raw_market}
竞争数据: {raw_competitor}
综合评分: {recommend_score}/5 | 风险: {risk_level} | 用户类型: {user_type}

严格按以下结构输出Markdown报告:

## 调研概览
- 品类当前所处阶段（导入期/成长期/成熟期/衰退期）
- 核心市场规模数据（如有具体数字务必引用）
- 2-3个关键驱动力（政策/技术/消费趋势）

## 市场规模与趋势
- 市场规模: 有具体数字则用数字，无则说明"行业估算"
- 增长趋势: 确认为增长/平稳/衰退/饱和，并简要说明原因
- 关键趋势: 列出2-3条（如供应链变化、价格下沉、消费升级等）
- 增长驱动: 政策/技术突破/消费心态，各一句话

## 竞争格局
- 主要玩家: 按细分赛道列出，包含品牌名+市场定位+核心卖点（用表格）
  - 如有具体品牌名务必列出
  - 如无细分赛道数据，则平铺列出头部玩家
- 市场集中度: 描述集中度及竞争特征
- 供应链状况: 如有信息则说明国产替代/产能情况

## 价格区间分析
- 按品类列出低/中/高三档价格区间
- 每档附带简要说明（配置/功能差异）
- 如有价格策略建议则补充

## 选品建议
- 推荐方向（高潜力）: 列出2-3个，附带理由
- 待验证选项: 列出1-2个需谨慎进入的方向
- 需避免的陷阱: 列出2-3个常见的选品误区

## 风险提示
- 列出3-4条具体风险，标注风险等级（高/中）
- 每条一句话说明影响

## 综合建议
- 推荐指数: {recommend_score}/5 | 风险等级: {risk_level}
- 针对{user_type}的操作建议（具体可执行，80字以内）

要求:
- 基于提供的数据，不编造
- 有具体数字则引用，无则诚实说明
- 每个章节都要有实质内容，不要空洞
- 直接输出Markdown，不要代码块包裹"""


def synthesize_report(category, market_data, competitor_data, recommend_score, risk_level, user_type):
    try:
        prompt = SYNTHESIS_PROMPT.format(
            category=category,
            user_type=user_type,
            raw_market=str(market_data)[:1200],
            raw_competitor=str(competitor_data)[:1200],
            recommend_score=recommend_score,
            risk_level=risk_level,
        )
        report = chat("deepseek-chat", prompt, max_tokens=2048, temperature=0.1)
        if report and len(report) > 100:
            return report.strip()
    except Exception:
        pass
    return _fallback(category, market_data, competitor_data, recommend_score, risk_level, user_type)


def _fallback(category, market_data, competitor_data, score, risk, user_type):
    """LLM不可用时的模板渲染"""
    trend = market_data.get("growth_trend", "未知")
    players = competitor_data.get("top_players", [])
    pain = competitor_data.get("pain_points", [])
    opportunity = competitor_data.get("entry_opportunity", "")
    cr5 = competitor_data.get("cr5_estimate")
    size = market_data.get("market_size_estimate", "")
    seasonal = market_data.get("seasonal_pattern", "")
    price = competitor_data.get("price_distribution", {})

    lines = [
        "## 调研概览",
        f"{category}品类分析。{size[:150] if size else '市场规模数据获取中。'}",
        "",
        "## 市场规模与趋势",
        f"- 市场规模: {size[:200] if size else '数据获取中'}",
        f"- 增长趋势: **{trend}**",
    ]
    if seasonal:
        lines.append(f"- 季节性: {seasonal}")

    lines.append("")
    lines.append("## 竞争格局")

    if cr5 is not None:
        level = "高" if cr5 > 0.7 else ("中" if cr5 > 0.4 else "低")
        lines.append(f"- 市场集中度: **{level}** (CR5约{cr5:.0%})")

    if players:
        lines.append("- 主要玩家:")
        for p in players[:5]:
            name = p.get("name", "") if isinstance(p, dict) else str(p)
            note = p.get("note", "") if isinstance(p, dict) else ""
            lines.append(f"  - **{name}**{' — ' + note if note else ''}")

    if price:
        lines.append("")
        lines.append("## 价格区间分析")
        for tier, desc in price.items():
            if desc:
                lines.append(f"- **{tier}**: {desc[:150]}")

    if pain:
        lines.append("")
        lines.append("## 用户痛点")
        for p in pain[:4]:
            lines.append(f"- {p[:150]}")

    if opportunity:
        lines.append("")
        lines.append("## 市场机会")
        lines.append(opportunity[:300])

    lines.append("")
    lines.append("## 风险提示")
    lines.append("- 同质化风险: 需关注品类竞争是否过热")
    lines.append("- 供应链风险: 核心零部件国产替代进度不确定")
    lines.append("- 消费预期风险: 产品功能不能过度宣传")

    lines.append("")
    lines.append("## 综合建议")
    stars = "★" * score + "☆" * (5 - score)
    lines.append(f"- 推荐指数: **{stars}** | 风险等级: **{risk}**")
    lines.append(f"- {_default_suggestion(score, risk, user_type)}")

    return "\n".join(lines)


def _default_suggestion(score, risk, user_type):
    if user_type == "新手":
        if score >= 4:
            return "可尝试小批量入场，注意控制库存"
        elif score >= 2:
            return "建议做差异化定位后再入场"
        return "当前风险较高，建议观望或选细分赛道"
    else:
        if score >= 4:
            return "可加大投入，重点打造差异化"
        elif score >= 2:
            return "可选择性布局，关注细分机会"
        return "不建议大规模投入，保持观察"
