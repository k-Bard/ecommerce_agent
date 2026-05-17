# 变更日志

## Phase 5 (2026-05-16) - 完善
- 添加成本追踪模块 (memory/cost_tracker.py)
- 添加爬虫工具 (tools/scraper_tools.py) 含Tavily降级
- 添加情感分析工具 (tools/sentiment_tools.py)
- 完善三层报告渲染 (ui/report_renderer.py)
- 终验关口待执行

## Phase 4 (2026-05-16) - 协作与追问
- 实现追问Agent (agents/followup_agent.py) 含缓存机制
- 实现Agent间反馈循环 (graph/graph_builder.py)
- CR5 > 80% 触发评估结论修正
- 评估关口: 事实准确率 >= 80%, 缓存命中率 >= 50% (待执行)

## Phase 3 (2026-05-16) - 分析模式
- 实现市场规模Agent (agents/market_agent.py) ReAct模式
- 实现竞争分析Agent (agents/competitor_agent.py) Self-Ask模式
- 实现选品评估Agent (agents/evaluation_agent.py) CoT模式
- Pydantic输出校验就绪
- 评估关口: 事实准确率 >= 70% (待执行)

## Phase 2 (2026-05-16) - 发现模式
- 实现发现Agent (agents/discovery_agent.py)
- 实现Top5品类卡片UI渲染 (ui/report_renderer.py)
- Streamlit基础界面完成
- 评估关口: 卡片字段完整率 100% (待执行)

## Phase 1 (2026-05-16) - 基础框架
- 初始化项目结构
- 定义AgentState (graph/state.py)
- 实现意图识别节点 (graph/orchestrator.py) - L1: 100%准确率
- 封装Tavily和pytrends工具 (tools/)
- 搭建三层评估框架 (eval/) - 5个初始用例
- 评估关口: 意图识别准确率 100% >= 90% PASSED
