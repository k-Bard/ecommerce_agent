class ShortTermMemory:
    """短期记忆：最近N轮对话 + 压缩机制"""

    def __init__(self, max_messages: int = 8):
        self.messages: list[dict] = []
        self.max_messages = max_messages
        self.summary: str = ""

    def add(self, message: dict) -> None:
        self.messages.append(message)
        if len(self.messages) > self.max_messages:
            self._compress()

    def _compress(self) -> None:
        oldest = self.messages[:-4]
        recent = self.messages[-4:]
        topics = set()
        for msg in oldest:
            content = msg.get("content", "")
            if "市场" in content:
                topics.add("市场规模")
            if "竞争" in content:
                topics.add("竞争分析")
            if "推荐" in content:
                topics.add("品类推荐")
        self.summary = f"历史讨论主题: {', '.join(topics)}" if topics else ""
        self.messages = recent

    def get_context(self, current_query: str) -> str:
        parts = []
        if self.summary:
            parts.append(f"历史要点: {self.summary}")
        recent = "\n".join(
            f"{m.get('role', '?')}: {m.get('content', '')[:200]}"
            for m in self.messages
        )
        if recent:
            parts.append(f"近期对话:\n{recent}")
        parts.append(f"当前问题: {current_query}")
        return "\n\n".join(parts)
