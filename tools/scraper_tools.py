"""BeautifulSoup爬虫工具：竞品差评抓取，含Tavily降级策略"""
import requests
from bs4 import BeautifulSoup


def scrape_reviews(url: str, max_reviews: int = 20) -> list[dict]:
    reviews = []
    try:
        resp = requests.get(url, timeout=10, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup.find_all(["p", "div", "span"], class_=lambda c:
            c and any(kw in str(c).lower() for kw in ["review", "comment", "评价", "评论"])):
            text = tag.get_text(strip=True)
            if len(text) > 15:
                reviews.append({"text": text, "source": url})
        if len(reviews) > max_reviews:
            reviews = reviews[:max_reviews]
    except Exception as e:
        reviews.append({"error": str(e), "source": url})
    return reviews


def get_competitor_reviews(category: str) -> dict:
    try:
        reviews = scrape_reviews(f"https://www.jd.com/search?keyword={category}", max_reviews=10)
        if reviews and "error" not in reviews[0]:
            return {"method": "scraping", "reviews": reviews, "count": len(reviews)}
    except Exception:
        pass

    from tools.search_tools import tavily_search
    fallback = tavily_search(f"{category} 用户评价 差评 投诉", max_results=5)
    return {"method": "tavily_fallback", "reviews": fallback, "count": len(fallback)}
