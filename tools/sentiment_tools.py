"""SnowNLP情感分析工具：中文评论情感打分"""
from snownlp import SnowNLP


def analyze_sentiment(text: str) -> dict:
    s = SnowNLP(text)
    score = s.sentiments
    label = "正面" if score > 0.6 else ("负面" if score < 0.4 else "中性")
    return {"text": text[:200], "sentiment_score": round(score, 3), "sentiment_label": label}


def batch_sentiment_analysis(reviews: list[str]) -> dict:
    results = [analyze_sentiment(r) for r in reviews]
    scores = [r["sentiment_score"] for r in results]
    return {
        "total": len(results),
        "positive": sum(1 for r in results if r["sentiment_label"] == "正面"),
        "negative": sum(1 for r in results if r["sentiment_label"] == "负面"),
        "neutral": sum(1 for r in results if r["sentiment_label"] == "中性"),
        "average_score": round(sum(scores) / len(scores), 3) if scores else 0,
        "details": results,
    }
