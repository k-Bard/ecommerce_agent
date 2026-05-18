"""长期记忆（Semantic Memory）：跨会话分析结论持久化与检索。

每次分析完成后自动保存品类+关键发现。新品类分析前检索相似品类的历史结论，
作为上下文参考注入分析链路。

存储：JSON文件持久化，启动时加载。检索：关键词重叠度排序。
"""
import json
import os
from datetime import datetime

STORE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "semantic_store.json")

CATEGORY_ALIASES = {
    "蓝牙耳机": ["耳机", "TWS", "无线耳机", "音频"],
    "充电宝": ["移动电源", "共享充电宝", "充电"],
    "智能手表": ["手表", "可穿戴", "智能穿戴", "手环"],
    "筋膜枪": ["按摩仪", "按摩器", "肩颈按摩"],
    "香薰机": ["香薰", "精油", "无火香薰"],
    "加湿器": ["除湿机", "空气净化", "加湿"],
    "智能眼镜": ["AR眼镜", "VR眼镜", "眼镜"],
    "宠物用品": ["宠物玩具", "宠物零食", "猫粮", "狗粮", "猫砂"],
    "瑜伽垫": ["瑜伽", "健身器材", "哑铃", "跳绳"],
    "手机壳": ["手机配件", "数据线", "充电器"],
    "保温杯": ["水杯", "咖啡杯", "随行杯"],
    "电动牙刷": ["冲牙器", "口腔护理"],
    "背包": ["双肩包", "书包", "行李箱"],
    "化妆品": ["口红", "粉底", "眼影", "彩妆"],
    "护肤品": ["面膜", "精华", "面霜", "防晒"],
    "露营": ["帐篷", "户外", "登山", "徒步"],
}


class SemanticMemory:
    """长期记忆：保存分析结论，检索相似品类"""

    def __init__(self):
        self.records: list[dict] = []
        self._load()

    def add(self, category: str, key_findings: list[str],
            recommend_score: int = 0, risk_level: str = "",
            market_trend: str = "", cr5: float = None) -> None:
        """保存一次分析的结论"""
        record = {
            "category": category,
            "key_findings": key_findings[:5],
            "recommend_score": recommend_score,
            "risk_level": risk_level,
            "market_trend": market_trend,
            "cr5_estimate": cr5,
            "saved_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        self.records = [r for r in self.records if r["category"] != category]
        self.records.append(record)
        self._save()

    def search(self, category: str, k: int = 3) -> list[dict]:
        """搜索与目标品类最相似的历史分析结论"""
        if not self.records:
            return []

        target_terms = set(CATEGORY_ALIASES.get(category, [category]))
        target_terms.add(category)

        scored = []
        for r in self.records:
            record_terms = set(CATEGORY_ALIASES.get(r["category"], [r["category"]]))
            record_terms.add(r["category"])
            overlap = len(target_terms & record_terms)
            if overlap > 0:
                scored.append((overlap, r))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [r for _, r in scored[:k]]

    def get_all(self) -> list[dict]:
        """返回所有历史记录，按时间倒序"""
        return sorted(self.records, key=lambda r: r.get("saved_at", ""), reverse=True)

    def _save(self) -> None:
        try:
            os.makedirs(os.path.dirname(STORE_PATH), exist_ok=True)
            with open(STORE_PATH, "w", encoding="utf-8") as f:
                json.dump(self.records, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _load(self) -> None:
        if os.path.isfile(STORE_PATH):
            try:
                with open(STORE_PATH, "r", encoding="utf-8") as f:
                    self.records = json.load(f)
            except Exception:
                self.records = []
