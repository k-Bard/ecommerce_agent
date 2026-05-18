"""中期记忆（Episodic Memory）：token驱动的LLM会话摘要压缩。

触发条件：当累计消息的估算token数超过阈值时，将旧消息压缩为一段结构化摘要。
保留最近4轮对话不压缩，只压缩更早的内容。
"""
from llm_config import call_fast

COMPRESS_PROMPT = """你是电商选品对话摘要器。将以下历史对话压缩为一段要点摘要（200字以内）。

只保留：
- 分析过哪些品类
- 每个品类的主要结论（推荐指数、风险等级、关键建议）
- 用户表露的偏好（如：只看低价品类、要避开红海、关注利润）

历史对话:
{old_messages}

摘要:"""


class EpisodicMemory:
    """中期记忆：token阈值驱动的LLM摘要压缩"""

    def __init__(self, max_tokens: int = 3200):
        self.summary: str = ""
        self.max_tokens = max_tokens
        self.compress_count: int = 0

    def should_compress(self, messages: list[dict]) -> bool:
        """判断是否需要压缩"""
        if len(messages) < 6:
            return False
        return self._estimate_tokens(messages) > self.max_tokens

    def compress(self, messages: list[dict]) -> str:
        """压缩旧消息：LLM将旧消息提取为要点摘要，保留最近4条不压缩"""
        if len(messages) <= 4:
            return self.summary

        old = messages[:-4]
        recent = messages[-4:]

        old_text = "\n".join(
            f"[{m.get('role','?')}]: {m.get('content','')[:300]}"
            for m in old if m.get("content")
        )[:3000]

        if len(old_text) < 100:
            return self.summary

        try:
            result = call_fast(COMPRESS_PROMPT.format(old_messages=old_text))
            if result and len(result) > 10:
                new_summary = result.strip()
                if self.summary:
                    self.summary = f"{self.summary[:200]}；{new_summary[:300]}"
                else:
                    self.summary = new_summary[:500]
                self.compress_count += 1
        except Exception:
            pass

        return self.summary

    def get_prompt_prefix(self) -> str:
        """返回可注入LLM prompt的上下文前缀"""
        if not self.summary:
            return ""
        return f"[历史会话摘要] {self.summary} [/摘要]"

    def _estimate_tokens(self, messages: list[dict]) -> int:
        """粗略token估算：总字符数作为保守估计"""
        total = 0
        for m in messages:
            content = m.get("content", "")
            if isinstance(content, str):
                total += len(content)
        return total
