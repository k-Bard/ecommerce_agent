"""发现Agent：LIVE模式用Tavily+DeepSeek动态发现，DEMO模式用本地fallback。"""
from typing import Optional
from schemas.outputs import DiscoveryCard
from tools.trend_tools import get_trending_keywords
from tools.search_tools import tavily_search

DISCOVERY_PROMPT = """你是一个电商选品专家。根据以下实时搜索数据，找出5个当前有潜力的电商品类。

搜索数据中提到了多个品类。选出5个最具潜力的，给出:
1. 品类名称
2. 热度判断 (上升/平稳/下降)
3. 入门难度 (低/中/高)
4. 一句话推荐理由（20字以内）

只返回JSON数组（不要其他内容）:
[{"category_name":"XX","trend_direction":"上升","entry_difficulty":"低","reason":"推荐理由"}]"""


def run_discovery(user_type: str = "未知") -> dict:
    import os
    if os.getenv("TAVILY_API_KEY") and os.getenv("DEEPSEEK_API_KEY"):
        result = _dynamic_discovery(user_type)
        if result and len(result.get("cards", [])) >= 3:
            return result
    return _static_discovery(user_type)


def _dynamic_discovery(user_type: str) -> dict | None:
    """Tavily搜索 + DeepSeek分析 → 动态品类发现"""
    try:
        from llm_config import call_fast

        queries = [
            "2025年电商热门品类排行 增长最快",
            "电商平台近期热销品类 新手卖家",
            "最有潜力的电商品类推荐",
        ]
        all_results = []
        for q in queries:
            results = tavily_search(q, max_results=3)
            all_results.extend(results)

        if not all_results:
            return None

        context = "\n".join(
            r.get("content", "")[:300] for r in all_results if r.get("content")
        )
        if len(context) < 100:
            return None

        response = call_fast(DISCOVERY_PROMPT + f"\n数据:\n{context[:2000]}")
        import json
        raw = response.strip()
        if "```" in raw:
            raw = raw.split("```")[1].replace("json", "").strip()
        categories = json.loads(raw)

        cards = []
        for item in categories[:5]:
            name = item.get("category_name", "")
            if not name:
                continue
            cards.append(DiscoveryCard(
                category_name=name,
                trend_90d=f"实时数据分析 {name} 近期热度",
                entry_difficulty=item.get("entry_difficulty", "中"),
                reason=item.get("reason", f"{name}当前值得关注"),
                trend_direction=item.get("trend_direction", "平稳"),
            ).model_dump())

        if len(cards) >= 3:
            return {"cards": cards, "user_type": user_type, "method": "tavily_llm"}
    except Exception:
        pass
    return None


def _static_discovery(user_type: str) -> dict:
    """本地fallback"""
    candidate_categories = [
        "蓝牙耳机", "充电宝", "智能手表", "筋膜枪", "香薰机",
        "瑜伽垫", "宠物用品", "收纳盒", "LED台灯", "手机壳",
        "保温杯", "加湿器", "无线鼠标", "背包", "电动牙刷",
    ]
    trend_data = get_trending_keywords(candidate_categories)
    top5 = trend_data[:5]

    cards = []
    for item in top5:
        category = item.get("keyword", "未知品类")
        avg_value = item.get("avg_value", 0)
        trend_dir = item.get("trend_direction", "平稳")
        source = item.get("source", "demo")

        entry_difficulty = _estimate_difficulty(category, avg_value)
        reason = _generate_reason(category, trend_dir, entry_difficulty, user_type)

        cards.append(DiscoveryCard(
            category_name=category,
            trend_90d=f"热度指数均值 {avg_value}，趋势{trend_dir}",
            entry_difficulty=entry_difficulty,
            reason=reason,
            trend_direction=trend_dir,
        ).model_dump())

    method = "pytrends" if any(t.get("source") == "pytrends" for t in trend_data[:5]) else "demo"
    return {"cards": cards, "user_type": user_type, "method": method}


def _estimate_difficulty(category: str, avg_value: int) -> str:
    low_barrier = ["手机壳", "收纳盒", "瑜伽垫", "背包", "保温杯"]
    medium_barrier = ["充电宝", "LED台灯", "宠物用品", "加湿器", "无线鼠标"]
    high_barrier = ["蓝牙耳机", "智能手表", "筋膜枪", "电动牙刷", "香薰机"]
    if category in low_barrier:
        return "低"
    elif category in medium_barrier:
        return "中"
    elif category in high_barrier:
        return "高"
    return "高" if avg_value > 50 else ("中" if avg_value > 25 else "低")


def _generate_reason(category: str, trend: str, difficulty: str, user_type: str) -> str:
    if user_type == "新手":
        if difficulty == "低":
            return f"{category}入门门槛低、试错成本小，适合初期积累经验"
        elif difficulty == "中":
            return f"{category}有一定竞争但做好差异化仍有机会，新手可小批量试水"
        else:
            return f"{category}竞争激烈但利润可观，建议先研究细分赛道再入场"
    else:
        if trend == "上升":
            return f"{category}处于增长期，应尽快布局抢占品类心智"
        elif trend == "下降":
            return f"{category}热度下滑，优先排查是否因季节因素或品类进入衰退期"
        else:
            return f"{category}热度平稳，重点寻找差异化切口（如功能升级、场景细分）"


def select_category(card_index: int, cards: list[dict]) -> Optional[str]:
    if 0 <= card_index < len(cards):
        return cards[card_index]["category_name"]
    return None
