"""意图识别 & 用户分类。规则匹配优先，LLM兜底。"""
import re
import os
from llm_config import call_fast

DISCOVERY_KEYWORDS = [
    "推荐", "不知道", "热门", "哪个好", "有什么", "选什么",
    "哪些", "好卖", "新手", "刚开始", "帮我看", "什么品类",
    "趋势", "最近流行", "有什么好", "介绍一下", "看看有什么",
]
ANALYSIS_KEYWORDS = [
    "分析", "竞争", "市场", "利润", "能不能做", "可以做吗",
    "怎么样", "格局", "前景", "评估", "定价", "差评",
    "好评", "竞品", "头部", "价格带", "切入", "机会",
]

INTENT_PROMPT = """判断用户意图。discovery=无明确品类想获得推荐, analysis=有明确品类想深度分析。
用户输入: {user_input}
只回答一个词: discovery 或 analysis。"""


def recognize_intent(user_input: str) -> dict:
    user_input_lower = user_input.lower()
    discovery_score = sum(1 for kw in DISCOVERY_KEYWORDS if kw in user_input_lower)
    analysis_score = sum(1 for kw in ANALYSIS_KEYWORDS if kw in user_input_lower)
    has_category = detect_category(user_input)

    if has_category and analysis_score >= discovery_score:
        return {"intent_mode": "analysis", "target_category": has_category, "method": "rule"}
    elif discovery_score > analysis_score:
        return {"intent_mode": "discovery", "target_category": None, "method": "rule"}
    elif has_category:
        return {"intent_mode": "analysis", "target_category": has_category, "method": "rule"}

    if os.getenv("DEEPSEEK_API_KEY"):
        try:
            result = call_fast(INTENT_PROMPT.format(user_input=user_input[:200])).strip().lower()
            if "analysis" in result:
                return {"intent_mode": "analysis", "target_category": None, "method": "llm"}
            return {"intent_mode": "discovery", "target_category": None, "method": "llm"}
        except Exception:
            pass

    return {"intent_mode": "unknown", "target_category": None, "method": "rule_fallback"}


def detect_category(user_input: str) -> str | None:
    patterns = [
        # 数码电子
        r"(蓝牙耳机|无线耳机|TWS耳机|耳机)", r"(充电宝|移动电源|共享充电宝)",
        r"(智能手表|手表|手环|可穿戴)", r"(筋膜枪|按摩仪|按摩器|肩颈按摩)",
        r"(智能眼镜|AR眼镜|VR眼镜|眼镜)", r"(手机壳|手机配件|数据线|充电器)",
        r"(无线鼠标|键盘|键鼠|电竞外设)", r"(投影仪|投影|家用投影)",
        # 家居生活
        r"(香薰|香薰机|精油|无火香薰)", r"(加湿器|除湿机|空气净化)",
        r"(收纳|收纳盒|整理箱|储物)", r"(灯|灯具|台灯|氛围灯|落地灯|夜灯)",
        r"(瑜伽|瑜伽垫|健身器材|哑铃|跳绳)", r"(保温杯|水杯|咖啡杯|随行杯)",
        r"(电动牙刷|冲牙器|口腔护理)", r"(背包|双肩包|书包|行李箱)",
        # 宠物母婴食品
        r"(宠物用品|宠物玩具|宠物零食|宠物服装|猫粮|狗粮|猫砂|宠物)", r"(母婴|婴儿|宝宝|奶粉|纸尿裤)",
        r"(保健品|维生素|蛋白粉|益生菌)", r"(茶叶|茶|咖啡|零食|坚果)",
        # 户外美妆
        r"(露营|帐篷|户外|登山|徒步)", r"(骑行|自行车|电动车|电动滑板)",
        r"(护肤品|面膜|精华|面霜|防晒)", r"(化妆品|口红|粉底|眼影|彩妆)",
    ]
    for pattern in patterns:
        match = re.search(pattern, user_input)
        if match:
            return match.group(1) if match.lastindex else match.group(0)
    return None


def classify_user_type(user_input: str) -> str:
    novice_signals = [
        "新手", "刚开始", "不知道", "推荐", "入门", "小白",
        "第一次", "没经验", "好做吗", "容易吗", "简单吗",
    ]
    expert_signals = [
        "扩品", "竞品", "竞争", "利润", "定价", "头部",
        "市场份额", "数据", "对比", "格局", "切入", "差异化",
    ]
    novice_score = sum(1 for s in novice_signals if s in user_input)
    expert_score = sum(1 for s in expert_signals if s in user_input)
    if novice_score > expert_score:
        return "新手"
    elif expert_score > novice_score:
        return "成熟卖家"
    return "未知"
