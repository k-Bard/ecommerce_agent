from typing import TypedDict, Annotated, Optional
import operator


class AgentState(TypedDict):
    # Input
    user_input: str
    user_type: str                     # "新手" | "成熟卖家" | "未知"
    intent_mode: str                   # "discovery" | "analysis"
    target_category: Optional[str]

    # Agent outputs
    market_data: Optional[dict]
    competitor_data: Optional[dict]
    evaluation_result: Optional[dict]
    discovery_cards: Optional[list]

    # Flow control
    iteration_count: int
    confidence: float
    plan: Optional[list]

    # Conversation
    messages: Annotated[list, operator.add]
    follow_up_cache: dict
    final_report: Optional[dict]
