"""评估主脚本：跑全量用例并输出报告"""
from eval.test_cases import EVAL_CASES
from eval.metrics import (
    check_format_compliance, check_facts,
    calculate_fact_accuracy, calculate_citation_rate, compute_report,
)
from graph.orchestrator import recognize_intent


def run_intent_evaluation() -> dict:
    correct = 0
    total = len(EVAL_CASES)
    for case in EVAL_CASES:
        result = recognize_intent(case["input"])
        if result["intent_mode"] == case["expected"]["intent_mode"]:
            correct += 1
    return {"accuracy": correct / total if total > 0 else 0, "total": total, "correct": correct}


def run_full_evaluation(agent_runner=None) -> dict:
    print("=" * 50)
    print("电商选品助手 - 评估报告")
    print("=" * 50)

    intent_result = run_intent_evaluation()
    print(f"\n[L1] 意图识别准确率: {intent_result['accuracy']:.0%} "
          f"({intent_result['correct']}/{intent_result['total']})")

    if agent_runner is None:
        print("\n[L2] Agent未连接，跳过内容质量评估")
        return {"intent_accuracy": intent_result["accuracy"]}

    agent_results = []
    for case in EVAL_CASES:
        if "analysis" == case["expected"]["intent_mode"]:
            result = agent_runner(case["input"])
            if result:
                fact_results = check_facts(result, case["expected"].get("fact_checks", []))
                result["fact_accuracy"] = calculate_fact_accuracy(fact_results)
                result["citation_rate"] = calculate_citation_rate(result)
                result["format_pass"] = check_format_compliance(result, case["expected"])
                agent_results.append(result)

    report = compute_report(agent_results)
    print(f"\n[L2] 格式合规率: {report.format_pass_rate:.0%}")
    print(f"[L2] 事实准确率: {report.fact_accuracy:.0%}")
    print(f"[L2] 信息引用率: {report.citation_rate:.0%}")
    print(f"[L2] 通过用例: {report.passed_cases}/{report.total_cases}")

    return {"intent_accuracy": intent_result["accuracy"], "report": report}


if __name__ == "__main__":
    run_full_evaluation()
