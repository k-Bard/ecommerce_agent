"""Tavily搜索工具。langchain-community为可选依赖，未安装时使用demo fallback。"""

try:
    from langchain_community.tools.tavily_search import TavilySearchResults
    _TAVILY_AVAILABLE = True
except ImportError:
    _TAVILY_AVAILABLE = False


def tavily_search(query: str, max_results: int = 5) -> list[dict]:
    if not _TAVILY_AVAILABLE:
        return [{"content": f"[Demo] 搜索结果: {query}", "source": "demo_fallback"}]

    try:
        tool = TavilySearchResults(max_results=max_results, search_depth="advanced")
        results = tool.invoke({"query": query, "max_results": max_results})
        return results if isinstance(results, list) else [results]
    except Exception as e:
        return [{"content": f"[Demo] {query} - 请设置TAVILY_API_KEY获取真实数据", "source": "demo_fallback"}]
