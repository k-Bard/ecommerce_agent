# 🛒 电商选品多智能体系统

基于 **LangGraph + DeepSeek** 的专业电商选品分析工具。输入任意品类或需求，多智能体自动协作，生成涵盖市场规模、竞争格局、价格区间、选品建议、风险提示的专业调研报告。

## 功能亮点

- **品类发现** — 不知道卖什么？输入"推荐热门品类"，实时抓取市场趋势，推荐 Top5 高潜力品类
- **单品类深度分析** — 指定任意品类（如"蓝牙耳机"），7 维度深度调研，生成专业报告
- **追问对话** — 分析完成后可继续追问，Agent 自动路由到对应分析模块
- **双模式运行** — LIVE 模式（DeepSeek + Tavily 实时搜索）和 DEMO 模式（预置数据演示）
- **会话管理** — 多会话支持，历史对话持久保留，随时切换回看

## 架构概览

```
用户输入
   │
   ▼
┌──────────────┐
│ Orchestrator │  意图识别 + 品类检测 + 用户分类
└──────┬───────┘
       │
   ┌───┴───────────┐
   │               │
   ▼               ▼
┌─────────┐   ┌──────────┐
│Discovery │   │ Analysis │
│  Agent   │   │ Pipeline │
└─────────┘   └────┬─────┘
                    │
      ┌─────────────┼─────────────┐
      ▼             ▼             ▼
┌──────────┐ ┌───────────┐ ┌──────────────┐
│ Market   │ │Competitor │ │ Evaluation   │
│ Agent    │ │Agent      │ │ Agent        │
│ (ReAct)  │ │(Self-Ask) │ │ (CoT+R1)     │
└────┬─────┘ └─────┬─────┘ └──────┬───────┘
     │             │              │
     └─────────────┼──────────────┘
                   ▼
          ┌──────────────┐
          │ Synthesis    │
          │ Agent        │
          │ (DeepSeek-chat)│
          └──────┬───────┘
                 ▼
          ┌──────────────┐
          │ 专业调研报告  │
          │ (7章节Markdown)│
          └──────────────┘
```

### Agent 推理模式

| Agent | 模式 | 模型 | 职责 |
|-------|------|------|------|
| Orchestrator | 规则+LLM兜底 | deepseek-chat | 意图识别、品类检测 |
| Discovery | Tavily→LLM提取 | deepseek-chat | 发现热门品类 |
| Market | ReAct | deepseek-R1 | 市场规模、增长趋势 |
| Competitor | Self-Ask | deepseek-R1 | 竞争格局、价格分布 |
| Evaluation | CoT | deepseek-R1 | 综合评分、风险评估 |
| Synthesis | 结构化生成 | deepseek-chat | 7章节专业报告合成 |

## 技术栈

| 层 | 技术 |
|---|------|
| Agent 框架 | LangGraph + LangChain |
| LLM | DeepSeek (chat / R1 reasoner) |
| 搜索引擎 | Tavily Search API |
| 前端 | Streamlit |
| 数据校验 | Pydantic v2 |
| LLM 客户端 | OpenAI Python SDK |

## 快速开始

### 环境要求
- Python >= 3.10
- Windows / macOS / Linux

### 1. 克隆项目

```bash
git clone https://github.com/k-Bard/ecommerce_agent.git
cd ecommerce_agent
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置 API Key

```bash
cp .env.example .env
```

编辑 `.env`，填入你的 Key：

```
DEEPSEEK_API_KEY=你的DeepSeek_API_Key
TAVILY_API_KEY=你的Tavily_API_Key
DEEPSEEK_BASE_URL=https://api.deepseek.com
```

> 申请地址：[DeepSeek 开放平台](https://platform.deepseek.com) · [Tavily Search API](https://tavily.com)

### 4. 启动

```bash
streamlit run main.py
```

浏览器访问 `http://localhost:8501`

### 无 API Key？DEMO 模式

不配置 `TAVILY_API_KEY` 和 `DEEPSEEK_API_KEY` 时，系统自动降级为 DEMO 模式，使用预置的品类数据演示完整流程。

## 项目结构

```
ecommerce-selection-agent/
├── main.py                    # Streamlit 入口 + UI
├── llm_config.py              # LLM 配置 (OpenAI SDK)
├── requirements.txt           # 依赖列表
├── .env.example               # 环境变量模板
│
├── agents/                    # 5 个 Agent
│   ├── discovery_agent.py     # 品类发现
│   ├── market_agent.py        # 市场分析 (ReAct)
│   ├── competitor_agent.py    # 竞争分析 (Self-Ask)
│   ├── evaluation_agent.py    # 综合评估 (CoT)
│   ├── synthesis_agent.py     # 报告合成
│   └── followup_agent.py      # 追问路由
│
├── graph/                     # LangGraph 编排
│   ├── orchestrator.py        # 意图识别节点
│   ├── state.py               # AgentState 定义
│   ├── edges.py               # 条件边
│   └── graph_builder.py       # 反馈循环
│
├── tools/                     # 工具层
│   ├── search_tools.py        # Tavily 搜索
│   ├── trend_tools.py         # Google Trends
│   ├── scraper_tools.py       # 网页爬取
│   ├── sentiment_tools.py     # 情感分析
│   └── demo_data.py           # DEMO 预置数据
│
├── schemas/                   # Pydantic 数据模型
│   └── outputs.py
│
├── ui/                        # 前端渲染
│   └── report_renderer.py     # 三层报告渲染
│
├── eval/                      # 效果评估
│   ├── test_cases.py          # 测试用例
│   ├── metrics.py             # 评估指标
│   └── runner.py              # 评估执行器
│
├── memory/                    # 记忆管理
│   ├── short_term.py          # 短期记忆
│   ├── long_term.py           # 长期记忆
│   └── cost_tracker.py        # Token 成本追踪
│
└── test_full_pipeline.py      # 端到端测试
```

## 报告结构

每份分析报告包含 7 个章节：

1. **调研概览** — 品类阶段、市场规模、关键驱动力
2. **市场规模与趋势** — 增长趋势、季节性、驱动因素
3. **竞争格局** — 头部玩家、市场集中度、供应链
4. **价格区间分析** — 低/中/高三档价格分布
5. **选品建议** — 高潜力方向、待验证选项、避坑指南
6. **风险提示** — 同质化、供应链、政策等风险
7. **综合建议** — 针对新手/成熟卖家的可执行方案

## License

MIT
