"""成本追踪工具：记录每个Agent的token消耗和成本。

目标: 单次完整分析 < $0.05
"""
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(message)s")
logger = logging.getLogger("cost_tracker")

# DeepSeek pricing (USD per 1M tokens)
PRICING = {
    "deepseek-chat": {"input": 0.14, "output": 0.28},
    "deepseek-reasoner": {"input": 0.55, "output": 2.19},
}


class CostTracker:
    def __init__(self):
        self.entries: list[dict] = []
        self.total_cost = 0.0

    def track(self, agent_name: str, model: str, input_tokens: int, output_tokens: int) -> float:
        prices = PRICING.get(model, {"input": 0.0, "output": 0.0})
        cost = (input_tokens / 1_000_000) * prices["input"] + (output_tokens / 1_000_000) * prices["output"]
        self.total_cost += cost

        entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": agent_name,
            "model": model,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "cost_usd": round(cost, 6),
        }
        self.entries.append(entry)
        logger.info(f"{agent_name}: {input_tokens}+{output_tokens} tokens, ${cost:.6f}")
        return cost

    def report(self) -> dict:
        per_agent = {}
        for entry in self.entries:
            agent = entry["agent"]
            per_agent[agent] = per_agent.get(agent, 0.0) + entry["cost_usd"]
        return {
            "total_cost": round(self.total_cost, 6),
            "per_agent": per_agent,
            "total_entries": len(self.entries),
            "target_per_analysis": 0.05,
            "within_budget": self.total_cost < 0.05,
        }


cost_tracker = CostTracker()
