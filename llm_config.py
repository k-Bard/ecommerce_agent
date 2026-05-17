"""LLM配置：DeepSeek双模型分级策略。
使用openai包直接调用（避免langchain_openai带来的numpy/tensorflow依赖冲突）。
"""
import os
from openai import OpenAI


def _get_client(model: str) -> OpenAI:
    return OpenAI(
        base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
        api_key=os.getenv("DEEPSEEK_API_KEY", ""),
    )


def chat(model: str, prompt: str, max_tokens: int = 512, temperature: float = 0.1) -> str:
    """通用LLM调用"""
    client = _get_client(model)
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=max_tokens,
        temperature=temperature,
    )
    return response.choices[0].message.content


def call_fast(prompt: str) -> str:
    """低成本模型：意图识别、追问Agent"""
    return chat("deepseek-chat", prompt, max_tokens=512, temperature=0.1)


def call_reason(prompt: str) -> str:
    """强推理模型：竞争分析、选品评估"""
    return chat("deepseek-reasoner", prompt, max_tokens=2048, temperature=0.0)
