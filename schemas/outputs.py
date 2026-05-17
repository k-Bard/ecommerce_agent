from pydantic import BaseModel, Field, field_validator
from typing import Literal, Optional


VALID_RISKS = ("低", "中", "高")
VALID_DIFFICULTY = ("低", "中", "高")
VALID_DIRECTIONS = ("上升", "平稳", "下降")

class SelectionOutput(BaseModel):
    recommend_score: int = Field(ge=1, le=5, description="推荐指数 1-5")
    risk_level: str = "中"
    key_findings: list[str] = Field(min_length=1)
    suggestion_for_beginner: str = Field(min_length=1)
    suggestion_for_experienced: str = Field(min_length=1)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    data_sources: list[str] = Field(default_factory=list)

    @field_validator("key_findings")
    @classmethod
    def must_have_findings(cls, v):
        if len(v) == 0:
            raise ValueError("key_findings cannot be empty")
        return v

    @field_validator("suggestion_for_beginner", "suggestion_for_experienced")
    @classmethod
    def must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError("suggestion cannot be empty")
        return v.strip()

    @field_validator("risk_level")
    @classmethod
    def check_risk(cls, v):
        if not any(r in v for r in VALID_RISKS):
            return "中"
        return v


class DiscoveryCard(BaseModel):
    category_name: str = Field(min_length=1)
    trend_90d: str = Field(description="近90天热度趋势描述")
    entry_difficulty: str = "中"
    reason: str = Field(min_length=1)
    trend_direction: str = "平稳"

    @field_validator("reason")
    @classmethod
    def reason_not_empty(cls, v):
        if not v.strip():
            raise ValueError("reason cannot be empty")
        return v.strip()

    @field_validator("entry_difficulty")
    @classmethod
    def check_difficulty(cls, v):
        if not any(d in v for d in VALID_DIFFICULTY):
            return "中"
        return v

    @field_validator("trend_direction")
    @classmethod
    def check_direction(cls, v):
        if not any(d in v for d in VALID_DIRECTIONS):
            return "平稳"
        return v


VALID_TRENDS = ("增长", "平稳", "衰退", "饱和")

class MarketData(BaseModel):
    category: str
    market_size_estimate: str
    growth_trend: str = "平稳"
    seasonal_pattern: Optional[str] = None
    data_sources: list[str] = Field(default_factory=list)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)

    @field_validator("growth_trend")
    @classmethod
    def check_trend(cls, v):
        if not any(t in v for t in VALID_TRENDS):
            return "平稳"
        return v


class CompetitorData(BaseModel):
    category: str
    top_players: list[dict] = Field(default_factory=list)
    price_distribution: dict = Field(default_factory=dict)
    pain_points: list[str] = Field(default_factory=list)
    entry_opportunity: Optional[str] = None
    cr5_estimate: Optional[float] = Field(default=None, description="CR5集中度估算")
    data_sources: list[str] = Field(default_factory=list)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)


class EvaluationReport(BaseModel):
    format_pass_rate: float
    fact_accuracy: float
    citation_rate: float
    per_agent_scores: dict = Field(default_factory=dict)
    total_cases: int
    passed_cases: int
