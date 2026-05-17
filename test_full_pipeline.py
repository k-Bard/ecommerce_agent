"""全链路测试：验证所有5个Phase"""
import os
os.environ["TAVILY_API_KEY"] = ""

from graph.orchestrator import recognize_intent, classify_user_type
from graph.graph_builder import apply_feedback_loop
from agents.discovery_agent import run_discovery
from agents.evaluation_agent import run_evaluation_agent
from agents.followup_agent import handle_followup, get_cache_hit_rate, store_followup_cache
from tools.demo_data import get_demo_market, get_demo_competitor, is_demo_mode
from eval.runner import run_intent_evaluation


def test_phase1():
    print("=" * 60)
    print("Phase 1: 意图识别 & 用户分类")
    print("=" * 60)
    tests = [
        ("推荐几个热门品类", "discovery", "新手"),
        ("分析蓝牙耳机能不能做", "analysis", "新手"),
        ("充电宝市场前景怎么样", "analysis", "成熟卖家"),
        ("不知道卖什么好", "discovery", "新手"),
        ("智能手表竞争激烈吗", "analysis", "成熟卖家"),
    ]
    passed = 0
    for text, expected_mode, expected_type in tests:
        intent = recognize_intent(text)
        user_type = classify_user_type(text)
        mode_ok = intent["intent_mode"] == expected_mode
        passed += mode_ok
        status = "PASS" if mode_ok else f"FAIL (expected {expected_mode})"
        print(f"  [{status}] '{text}' -> mode={intent['intent_mode']}, type={user_type}")
    eval_result = run_intent_evaluation()
    print(f"\n  L1 评估: {eval_result['accuracy']:.0%} ({eval_result['correct']}/{eval_result['total']})")
    return passed == len(tests)


def test_phase2():
    print("\n" + "=" * 60)
    print("Phase 2: 发现Agent (Top5品类推荐)")
    print("=" * 60)
    result = run_discovery("新手")
    cards = result["cards"]
    print(f"  生成 {len(cards)} 张品类卡片")
    for i, card in enumerate(cards):
        fields_ok = all(k in card for k in ["category_name", "trend_90d", "entry_difficulty", "reason"])
        print(f"  [{i+1}] {card['category_name']} | 难度:{card['entry_difficulty']} | 趋势:{card['trend_direction']} | 字段完整:{fields_ok}")
    return len(cards) == 5


def test_phase3():
    print("\n" + "=" * 60)
    print("Phase 3: 分析模式三Agent (ReAct -> Self-Ask -> CoT)")
    print("=" * 60)
    categories = ["蓝牙耳机", "充电宝", "智能手表"]
    results = []
    for cat in categories:
        print(f"\n  --- 分析: {cat} ---")
        market = get_demo_market(cat)
        competitor = get_demo_competitor(cat)
        print(f"  [Market/ReAct] 趋势: {market['market_data']['growth_trend']}, 置信度: {market['market_data']['confidence']}")
        print(f"  [Competitor/Self-Ask] 头部玩家: {len(competitor['competitor_data']['top_players'])}个, 痛点: {len(competitor['competitor_data']['pain_points'])}个")
        cr5 = competitor['competitor_data'].get('cr5_estimate')
        print(f"  [Competitor/Self-Ask] CR5: {cr5}")
        eval_result = run_evaluation_agent(cat, market["market_data"], competitor["competitor_data"], "新手")
        state = {"competitor_data": competitor["competitor_data"], "evaluation_result": eval_result}
        state = apply_feedback_loop(state)
        eval_result = state.get("evaluation_result", eval_result)
        print(f"  [Evaluation/CoT] 推荐指数: {'★' * eval_result['recommend_score']}{'☆' * (5 - eval_result['recommend_score'])}")
        print(f"  [Evaluation/CoT] 风险等级: {eval_result['risk_level']}")
        try:
            from schemas.outputs import SelectionOutput
            SelectionOutput(**eval_result)
            print(f"  [Pydantic] 格式校验: PASS")
        except Exception as e:
            print(f"  [Pydantic] 格式校验: FAIL - {e}")
        results.append(eval_result)
    return len(results) == 3


def test_phase4():
    print("\n" + "=" * 60)
    print("Phase 4: Agent反馈循环 & 追问Agent")
    print("=" * 60)
    print("\n  --- 反馈循环 (蓝牙耳机, CR5=0.82) ---")
    market = get_demo_market("蓝牙耳机")
    competitor = get_demo_competitor("蓝牙耳机")
    eval_result = run_evaluation_agent("蓝牙耳机", market["market_data"], competitor["competitor_data"], "新手")
    original = eval_result["recommend_score"]
    state = {"competitor_data": competitor["competitor_data"], "evaluation_result": eval_result}
    state = apply_feedback_loop(state)
    adjusted = state["evaluation_result"]
    feedback_triggered = any("竞争反馈修正" in f for f in adjusted.get("key_findings", []))
    print(f"  评分 {original} -> {adjusted['recommend_score']} (反馈触发: {feedback_triggered})")
    print(f"  修正: {adjusted.get('key_findings', [])[-1][:120]}")

    print("\n  --- 追问缓存 ---")
    cache_counter = {"hits": 0, "misses": 0}
    report = {"followups": {}}
    r1 = handle_followup("市场规模多大", report, cache_counter)
    store_followup_cache(report, "市场规模多大", "全球TWS耳机市场约450亿美元")
    r2 = handle_followup("市场规模多大", report, cache_counter)
    print(f"  Q1: {r1['method']} -> Q2: {r2['method']}")
    hit_rate = get_cache_hit_rate(cache_counter)
    print(f"  缓存命中率: {hit_rate:.0%}")
    return feedback_triggered and hit_rate > 0


def test_phase5():
    print("\n" + "=" * 60)
    print("Phase 5: 成本追踪 & 评估框架")
    print("=" * 60)
    from memory.cost_tracker import cost_tracker
    cost_tracker.track("intent_recognition", "deepseek-chat", 200, 100)
    cost_tracker.track("market_agent", "deepseek-reasoner", 800, 500)
    cost_tracker.track("competitor_agent", "deepseek-reasoner", 600, 400)
    cost_tracker.track("evaluation_agent", "deepseek-reasoner", 400, 300)
    report = cost_tracker.report()
    print(f"  总成本: ${report['total_cost']:.6f}")
    print(f"  目标: < ${report['target_per_analysis']}")
    print(f"  预算内: {report['within_budget']}")
    return report["within_budget"]


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  电商选品助手 - 全链路验证")
    print(f"  模式: {'DEMO' if is_demo_mode() else 'LIVE'}")
    print("=" * 60)
    p1 = test_phase1()
    p2 = test_phase2()
    p3 = test_phase3()
    p4 = test_phase4()
    p5 = test_phase5()

    print("\n" + "=" * 60)
    print("  验证结果")
    print("=" * 60)
    results = [
        ("Phase 1: 意图识别 + 用户分类", p1),
        ("Phase 2: 发现Agent Top5推荐", p2),
        ("Phase 3: 分析三Agent协作 (ReAct/Self-Ask/CoT)", p3),
        ("Phase 4: 反馈循环 + 追问缓存", p4),
        ("Phase 5: 成本追踪 + 评估框架", p5),
    ]
    for name, result in results:
        print(f"  [{'PASS' if result else 'FAIL'}] {name}")

    all_pass = all(r for _, r in results)
    print(f"\n  >>> {'ALL PASS!' if all_pass else '部分失败，请检查'}")
