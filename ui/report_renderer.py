"""分层报告Streamlit渲染"""
import streamlit as st


def render_discovery_cards(cards: list[dict]) -> int | None:
    """渲染Top5品类卡片"""
    st.subheader("为你推荐以下热门品类")
    cols = st.columns(len(cards))
    selected = None

    for i, (col, card) in enumerate(zip(cols, cards)):
        with col:
            trend_emoji = {"上升": "📈", "平稳": "📊", "下降": "📉"}.get(
                card.get("trend_direction", ""), "📊"
            )
            difficulty_emoji = {"低": "🟢", "中": "🟡", "高": "🔴"}.get(
                card.get("entry_difficulty", ""), "⚪"
            )

            with st.container(border=True):
                st.markdown(f"**{card.get('category_name', '')}**")
                st.caption(f"{trend_emoji} {card.get('trend_90d', '')}")
                st.caption(f"{difficulty_emoji} 入门难度: {card.get('entry_difficulty', '')}")
                st.caption(card.get("reason", ""))

                if st.button("分析这个品类", key=f"card_{i}", use_container_width=True):
                    selected = i

    return selected


def render_layered_report(report: dict, user_type: str):
    """分层报告"""
    stars = report.get("recommend_score", 0)
    risk = report.get("risk_level", "unknown")
    conf = report.get("confidence", 0)
    is_newbie = user_type == "新手"
    label = "新手建议" if is_newbie else "卖家建议"
    suggestion = report.get(f"suggestion_for_{'beginner' if is_newbie else 'experienced'}", "")

    # Layer 1: Score card
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("推荐指数", "★" * stars + "☆" * (5 - stars))
    with col2:
        st.metric("风险等级", risk)
    with col3:
        st.metric("置信度", f"{conf:.0%}")
    with col4:
        st.metric(label, (suggestion or "")[:50] + "...")

    st.divider()

    # Layer 2: Synthesized report
    synthesis = report.get("synthesis")
    if synthesis:
        st.markdown(synthesis)
    else:
        _render_fallback(report)

    # Layer 3: Category data — business intelligence users care about
    with st.expander("查看更多品类数据", expanded=False):
        market = report.get("market_data", {})
        competitor = report.get("competitor_data", {})

        tab1, tab2 = st.tabs(["竞争情报", "市场数据"])

        with tab1:
            _render_competitor_detail(competitor)

        with tab2:
            _render_market_detail(market)

    # Data source credit line
    sources = report.get("data_sources", [])
    if sources:
        source_labels = {"tavily_search": "Tavily实时搜索", "pytrends": "Google Trends"}
        labels = [source_labels.get(s, s) for s in sources]
        st.caption(f"数据来自: {', '.join(labels)}")


def _render_competitor_detail(competitor: dict):
    """竞争情报 — 用户关心的实际品类竞争数据"""
    players = competitor.get("top_players", [])
    price = competitor.get("price_distribution", {})
    pain = competitor.get("pain_points", [])
    opportunity = competitor.get("entry_opportunity", "")
    cr5 = competitor.get("cr5_estimate")

    # Market concentration — plain language description
    if cr5 is not None:
        if cr5 > 0.7:
            desc = "市场高度集中，头部玩家占据主导地位，新进入者面临较大壁垒"
        elif cr5 > 0.4:
            desc = "市场中等集中，存在差异化空间，新玩家有机会通过细分领域切入"
        else:
            desc = "市场较为分散，竞争格局尚未固化，新进入者机会较大"
        st.markdown(f"**市场集中度**: {desc}")

    # Competitor list
    if players:
        st.markdown("**主要竞争者**")
        for i, p in enumerate(players):
            name = p.get("name", "") if isinstance(p, dict) else str(p)
            note = p.get("note", "") if isinstance(p, dict) else ""
            if note:
                st.markdown(f"{i+1}. **{name}** — {note}")
            else:
                st.markdown(f"{i+1}. **{name}**")

    # Price tiers
    if price:
        st.markdown("**价格带分布**")
        for tier, desc in price.items():
            if desc:
                st.markdown(f"- **{tier}**: {desc[:200]}")

    # User pain points (from real reviews)
    if pain:
        st.markdown("**用户反馈的核心问题**")
        for p in pain:
            clean = p.split(".")[0].split("。")[0][:200]
            st.markdown(f"- {clean}")

    # Market opportunity
    if opportunity:
        st.markdown("**市场机会**")
        st.info(opportunity[:300])


def _render_market_detail(market: dict):
    """市场数据详情"""
    size = market.get("market_size_estimate", "")
    trend = market.get("growth_trend", "")
    seasonal = market.get("seasonal_pattern")

    if trend:
        trend_desc = {
            "增长": "该品类处于上升期，整体需求在扩大",
            "平稳": "该品类市场趋于稳定，增速平缓",
            "衰退": "该品类呈下滑趋势，需谨慎进入",
            "饱和": "该品类市场已接近饱和，增量空间有限",
        }
        desc = trend_desc.get(trend, f"该品类趋势: {trend}")
        st.markdown(f"**增长趋势**: {desc}")

    if seasonal:
        st.markdown(f"**季节性规律**: {seasonal}")

    if size:
        st.markdown("**市场规模参考**")
        st.markdown(f"> {size[:600]}")


def _render_fallback(report: dict):
    """LLM不可用时的模板渲染"""
    market = report.get("market_data", {})
    competitor = report.get("competitor_data", {})

    st.markdown("### 市场概况")
    st.markdown(f"- 增长趋势: **{market.get('growth_trend', 'unknown')}**")
    seasonal = market.get("seasonal_pattern")
    if seasonal:
        st.markdown(f"- 季节性: {seasonal}")

    st.markdown("### 竞争格局")
    cr5 = competitor.get("cr5_estimate")
    if cr5 is not None:
        level = "高" if cr5 > 0.7 else ("中" if cr5 > 0.4 else "低")
        st.markdown(f"- 头部集中度: **{level}** (CR5={cr5:.0%})")

    players = competitor.get("top_players", [])
    if players:
        for p in players[:5]:
            name = p.get("name", "") if isinstance(p, dict) else str(p)
            st.caption(f"- {name[:120]}")

    pain = competitor.get("pain_points", [])
    if pain:
        st.markdown("**用户痛点:**")
        for p in pain[:3]:
            st.caption(f"- {p[:120]}")

    opportunity = competitor.get("entry_opportunity")
    if opportunity:
        st.markdown(f"**切入机会:** {opportunity[:200]}")
