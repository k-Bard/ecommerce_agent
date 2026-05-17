"""Google Trends趋势数据工具。pytrends为可选依赖，未安装时使用demo fallback。"""
import random

try:
    from pytrends.request import TrendReq
    _PYTRENDS_AVAILABLE = True
except ImportError:
    _PYTRENDS_AVAILABLE = False


def get_trend_data(keyword: str, timeframe: str = "today 3-m") -> dict:
    if not _PYTRENDS_AVAILABLE:
        return _demo_trend_data(keyword)

    try:
        pytrends = TrendReq(hl="zh-CN", tz=360)
        pytrends.build_payload([keyword], timeframe=timeframe)
        interest = pytrends.interest_over_time()

        if interest is not None and not interest.empty:
            series = interest[keyword]
            return {
                "keyword": keyword,
                "timeframe": timeframe,
                "current_value": int(series.iloc[-1]) if len(series) > 0 else 0,
                "peak_value": int(series.max()),
                "avg_value": int(series.mean()),
                "trend_direction": "上升" if series.iloc[-1] > series.mean() else "下降",
                "has_seasonality": series.std() > series.mean() * 0.3,
                "monthly_data": {str(idx.date()): int(val) for idx, val in series.items()},
                "source": "pytrends",
            }
        else:
            return {"keyword": keyword, "error": "no_data", "source": "pytrends"}
    except Exception as e:
        return _demo_trend_data(keyword)


def get_trending_keywords(category_keywords: list[str]) -> list[dict]:
    results = []
    for kw in category_keywords:
        data = get_trend_data(kw)
        results.append(data)
    results.sort(key=lambda x: x.get("avg_value", 0), reverse=True)
    return results


def _demo_trend_data(keyword: str) -> dict:
    """Demo fallback: 基于品类名生成稳定的模拟数据"""
    seed = sum(ord(c) for c in keyword)
    rng = random.Random(seed)
    avg = rng.randint(25, 80)
    return {
        "keyword": keyword,
        "timeframe": "today 3-m",
        "current_value": avg + rng.randint(-10, 10),
        "peak_value": avg + rng.randint(10, 30),
        "avg_value": avg,
        "trend_direction": rng.choice(["上升", "平稳", "下降"]),
        "has_seasonality": rng.choice([True, False]),
        "source": "demo_fallback",
    }
