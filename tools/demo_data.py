"""Demo模式模拟数据：不依赖API Key即可演示全链路。"""
import os

DEMO_MARKET_DATA = {
    "蓝牙耳机": {
        "market_data": {
            "category": "蓝牙耳机",
            "market_size_estimate": "2025年全球TWS耳机市场规模约450亿美元，中国市场约930亿人民币，年复合增长率约15%",
            "growth_trend": "增长",
            "seasonal_pattern": "Q4（双十一/圣诞节）为销售旺季，Q1为淡季",
            "data_sources": ["tavily_search", "pytrends"],
            "confidence": 0.85,
        },
        "trend": {"trend_direction": "上升", "avg_value": 72, "has_seasonality": True},
    },
    "充电宝": {
        "market_data": {
            "category": "充电宝",
            "market_size_estimate": "中国充电宝市场规模约280亿元，共享充电宝占比约40%，零售市场增速放缓至8%",
            "growth_trend": "平稳",
            "seasonal_pattern": "出行旺季（暑期、春节）需求明显上涨",
            "data_sources": ["tavily_search", "pytrends"],
            "confidence": 0.80,
        },
        "trend": {"trend_direction": "平稳", "avg_value": 45, "has_seasonality": True},
    },
    "智能手表": {
        "market_data": {
            "category": "智能手表",
            "market_size_estimate": "全球智能手表市场约350亿美元，Apple Watch占50%+份额",
            "growth_trend": "增长",
            "seasonal_pattern": "无明显季节性，新品发布驱动销售脉冲",
            "data_sources": ["tavily_search", "pytrends"],
            "confidence": 0.82,
        },
        "trend": {"trend_direction": "上升", "avg_value": 65, "has_seasonality": False},
    },
    "筋膜枪": {
        "market_data": {
            "category": "筋膜枪",
            "market_size_estimate": "中国筋膜枪市场约80亿元，增速回落至10%",
            "growth_trend": "饱和",
            "seasonal_pattern": "健身旺季（3-6月）需求略高",
            "data_sources": ["tavily_search", "pytrends"],
            "confidence": 0.75,
        },
        "trend": {"trend_direction": "下降", "avg_value": 38, "has_seasonality": True},
    },
    "香薰机": {
        "market_data": {
            "category": "香薰机",
            "market_size_estimate": "香薰/香薰机市场约60亿元，受益于居家生活方式趋势，年增速约18%",
            "growth_trend": "增长",
            "seasonal_pattern": "秋冬为旺季（室内活动增多）",
            "data_sources": ["tavily_search", "pytrends"],
            "confidence": 0.78,
        },
        "trend": {"trend_direction": "上升", "avg_value": 55, "has_seasonality": True},
    },
}

DEMO_COMPETITOR_DATA = {
    "蓝牙耳机": {
        "competitor_data": {
            "category": "蓝牙耳机",
            "top_players": [
                {"name": "Apple AirPods — 市场份额~30%，高端定位", "source": "tavily_search"},
                {"name": "小米/Redmi — 性价比路线，中低价位强势", "source": "tavily_search"},
                {"name": "漫步者 — 专注音频，中端市场口碑好", "source": "tavily_search"},
                {"name": "华为FreeBuds — 生态绑定+主动降噪", "source": "tavily_search"},
            ],
            "price_distribution": {
                "低价": "50-150元：白牌/公模产品为主，利润薄",
                "中价": "150-500元：小米、漫步者、OPPO等品牌主力价位",
                "高价": "500-2000元：Apple、Sony、Bose等，品牌溢价高",
            },
            "pain_points": [
                "续航虚标：标称6小时实际3-4小时，用户差评第一痛点",
                "连接不稳定：低价产品断连频繁",
                "佩戴舒适度差：入耳式长时间佩戴不适",
                "降噪效果差：宣传ANC实际效果微弱",
            ],
            "entry_opportunity": "细分场景耳机（睡眠耳机、运动开放式耳机）仍有蓝海机会，大厂未充分覆盖",
            "cr5_estimate": 0.82,
            "data_sources": ["tavily_search"],
            "confidence": 0.80,
        },
    },
    "充电宝": {
        "competitor_data": {
            "category": "充电宝",
            "top_players": [
                {"name": "罗马仕 — 销量第一，性价比+大容量", "source": "tavily_search"},
                {"name": "小米 — 品牌信任+快充协议兼容", "source": "tavily_search"},
                {"name": "Anker安克 — 高端定位+氮化镓技术", "source": "tavily_search"},
            ],
            "price_distribution": {
                "低价": "30-80元：10000mAh以下基础款",
                "中价": "80-200元：20000mAh+快充协议",
                "高价": "200-500元：氮化镓+多口输出+大功率",
            },
            "pain_points": [
                "容量虚标是最大痛点，标称20000实际可用仅12000",
                "充电速度慢于宣传",
                "体积重量大不便携",
                "使用半年后电池衰减严重",
            ],
            "entry_opportunity": "磁吸无线充电宝、超薄卡片式充电宝等细分形态竞争尚不激烈",
            "cr5_estimate": 0.55,
            "data_sources": ["tavily_search"],
            "confidence": 0.78,
        },
    },
    "智能手表": {
        "competitor_data": {
            "category": "智能手表",
            "top_players": [
                {"name": "Apple Watch — 高端垄断，生态锁定", "source": "tavily_search"},
                {"name": "华为Watch — 健康监测差异化", "source": "tavily_search"},
                {"name": "小米手环/手表 — 性价比入口级", "source": "tavily_search"},
                {"name": "小天才 — 儿童手表细分冠军", "source": "tavily_search"},
            ],
            "price_distribution": {
                "低价": "100-400元：基础健康监测+通知",
                "中价": "400-1500元：GPS+eSIM+运动模式",
                "高价": "1500-6000元：旗舰健康+生态深度整合",
            },
            "pain_points": [
                "续航焦虑：多数产品1-2天一充",
                "健康数据不准：心率/血氧误差大",
                "App生态弱：第三方应用少且体验差",
                "eSIM开通流程复杂、月费高",
            ],
            "entry_opportunity": "老年健康手表（跌倒检测+紧急呼叫）和儿童安全手表是增量市场",
            "cr5_estimate": 0.75,
            "data_sources": ["tavily_search"],
            "confidence": 0.82,
        },
    },
}

DEMO_MARKET_DATA["加湿器"] = {
    "market_data": {
        "category": "加湿器",
        "market_size_estimate": "中国加湿器市场规模约120亿元，受益于健康家居趋势年增速约12%",
        "growth_trend": "增长",
        "seasonal_pattern": "秋冬为旺季（11月-3月），北方供暖季需求激增",
        "data_sources": ["tavily_search", "pytrends"],
        "confidence": 0.82,
    },
}

DEMO_COMPETITOR_DATA["加湿器"] = {
    "competitor_data": {
        "category": "加湿器",
        "top_players": [
            {"name": "小熊电器 — 线上份额第一，高颜值+性价比", "source": "tavily_search"},
            {"name": "德尔玛 — 除菌加湿器细分领先", "source": "tavily_search"},
            {"name": "小米/米家 — 智能互联+极简设计", "source": "tavily_search"},
            {"name": "飞利浦 — 高端+健康概念", "source": "tavily_search"},
        ],
        "price_distribution": {
            "低价": "30-80元：USB桌面加湿器，功能基础",
            "中价": "80-250元：大容量+UV除菌+静音",
            "高价": "250-800元：智能App控制+香薰+湿度传感器",
        },
        "pain_points": [
            "水箱清洗困难，容易滋生细菌产生异味",
            "加湿量虚标严重，实际效果远低于宣传",
            "低价产品噪音大，影响睡眠",
            "超声波加湿器产生白粉（水垢粉尘）",
        ],
        "entry_opportunity": "静音卧室加湿器、母婴专用加湿器（恒湿+安全）是增长最快的细分赛道",
        "cr5_estimate": 0.45,
        "data_sources": ["tavily_search"],
        "confidence": 0.80,
    },
}

DEFAULT_MARKET = {
    "market_data": {
        "category": "",
        "market_size_estimate": "该品类市场数据获取中，建议配置 TAVILY_API_KEY 获取真实数据",
        "growth_trend": "平稳",
        "seasonal_pattern": None,
        "data_sources": ["demo_mode"],
        "confidence": 0.60,
    },
}

DEFAULT_COMPETITOR = {
    "competitor_data": {
        "category": "",
        "top_players": [{"name": "配置 TAVILY_API_KEY 以获取真实竞品数据", "source": "demo_mode"}],
        "price_distribution": {},
        "pain_points": ["请设置 TAVILY_API_KEY 环境变量获取真实数据"],
        "entry_opportunity": "配置 API Key 后即可显示基于真实搜索数据的切入机会分析",
        "data_sources": ["demo_mode"],
        "confidence": 0.50,
    },
}


def get_demo_market(category: str) -> dict:
    return DEMO_MARKET_DATA.get(category, DEFAULT_MARKET)


def get_demo_competitor(category: str) -> dict:
    return DEMO_COMPETITOR_DATA.get(category, DEFAULT_COMPETITOR)


def is_demo_mode() -> bool:
    return not os.getenv("TAVILY_API_KEY")
