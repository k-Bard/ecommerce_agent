"""长期记忆：FAISS向量库，存储历史品类分析结论"""
import numpy as np


class LongTermMemory:
    """FAISS向量存储的轻量封装。生产环境依赖 faiss-cpu，当前用 numpy 模拟核心逻辑。"""

    def __init__(self, dim: int = 768):
        self.dim = dim
        self.records: list[dict] = []
        self._initialized = False

    def _init_index(self):
        try:
            import faiss
            self.index = faiss.IndexFlatL2(self.dim)
        except ImportError:
            self.index = None
        self._initialized = True

    def add(self, category: str, analysis_summary: str, embedding: list[float] = None):
        if not self._initialized:
            self._init_index()
        record = {
            "category": category,
            "summary": analysis_summary,
            "embedding": embedding or np.zeros(self.dim).tolist(),
        }
        self.records.append(record)
        if self.index is not None and embedding:
            vec = np.array([embedding], dtype=np.float32)
            self.index.add(vec)

    def search(self, query_embedding: list[float], k: int = 3) -> list[dict]:
        if not self._initialized:
            self._init_index()
        if self.index is not None and len(self.records) > 0:
            vec = np.array([query_embedding], dtype=np.float32)
            k = min(k, self.index.ntotal)
            if k > 0:
                distances, indices = self.index.search(vec, k)
                return [self.records[i] for i in indices[0] if i < len(self.records)]
        return self.records[-k:] if self.records else []

    def get_by_category(self, category: str) -> dict | None:
        for record in self.records:
            if record["category"] == category:
                return record
        return None
