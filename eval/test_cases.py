EVAL_CASES = [
    {
        "id": "analysis_001",
        "input": "帮我分析蓝牙耳机能不能做",
        "user_type": "新手",
        "expected": {
            "intent_mode": "analysis",
            "target_category": "蓝牙耳机",
            "must_include_fields": [
                "recommend_score", "risk_level",
                "suggestion_for_beginner", "suggestion_for_experienced",
            ],
            "fact_checks": [
                {"claim_keyword": "市场规模", "source_tool": "tavily_search"},
                {"claim_keyword": "增长趋势", "source_tool": "get_trend_data"},
                {"claim_keyword": "竞争", "source_tool": "tavily_search"},
            ],
        },
    },
    {
        "id": "analysis_002",
        "input": "充电宝市场前景怎么样",
        "user_type": "成熟卖家",
        "expected": {
            "intent_mode": "analysis",
            "target_category": "充电宝",
            "must_include_fields": [
                "recommend_score", "risk_level",
                "suggestion_for_beginner", "suggestion_for_experienced",
            ],
            "fact_checks": [
                {"claim_keyword": "市场规模", "source_tool": "tavily_search"},
                {"claim_keyword": "头部", "source_tool": "tavily_search"},
            ],
        },
    },
    {
        "id": "analysis_003",
        "input": "智能手表这个品类竞争激烈吗",
        "user_type": "成熟卖家",
        "expected": {
            "intent_mode": "analysis",
            "target_category": "智能手表",
            "must_include_fields": [
                "recommend_score", "risk_level", "key_findings",
                "suggestion_for_experienced",
            ],
            "fact_checks": [
                {"claim_keyword": "竞争", "source_tool": "tavily_search"},
                {"claim_keyword": "头部玩家", "source_tool": "tavily_search"},
            ],
        },
    },
    {
        "id": "discovery_001",
        "input": "推荐几个热门品类",
        "user_type": "新手",
        "expected": {
            "intent_mode": "discovery",
            "must_output_cards": 5,
            "each_card_must_have": [
                "category_name", "trend_90d", "entry_difficulty", "reason",
            ],
        },
    },
    {
        "id": "discovery_002",
        "input": "不知道卖什么好，有什么推荐的",
        "user_type": "新手",
        "expected": {
            "intent_mode": "discovery",
            "must_output_cards": 5,
            "each_card_must_have": [
                "category_name", "trend_direction", "entry_difficulty",
            ],
        },
    },
]
