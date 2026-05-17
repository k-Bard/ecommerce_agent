from schemas.outputs import EvaluationReport


def check_format_compliance(result: dict, expected_schema: dict) -> bool:
    required_fields = expected_schema.get("must_include_fields", [])
    return all(field in result for field in required_fields)


def check_facts(result: dict, fact_checks: list[dict]) -> dict:
    findings = {}
    for check in fact_checks:
        keyword = check.get("claim_keyword", "")
        expected_source = check.get("source_tool", "")
        data_sources = result.get("data_sources", [])
        if not data_sources:
            findings[keyword] = "no_source"
        elif expected_source in str(data_sources):
            findings[keyword] = "verified"
        else:
            findings[keyword] = "unverified"
    return findings


def count_tool_citations(result: dict) -> int:
    return len(result.get("data_sources", []))


def count_claims(result: dict) -> int:
    return max(len(result.get("key_findings", [])), 1)


def calculate_fact_accuracy(fact_results: dict) -> float:
    if not fact_results:
        return 0.0
    verified = sum(1 for v in fact_results.values() if v == "verified")
    return verified / len(fact_results)


def calculate_citation_rate(result: dict) -> float:
    citations = count_tool_citations(result)
    claims = count_claims(result)
    return citations / claims if claims > 0 else 0.0


def compute_report(results: list[dict]) -> EvaluationReport:
    total = len(results)
    if total == 0:
        return EvaluationReport(
            format_pass_rate=0.0, fact_accuracy=0.0, citation_rate=0.0,
            total_cases=0, passed_cases=0,
        )
    format_passes = sum(1 for r in results if r.get("format_pass", False))
    fact_accuracies = [r.get("fact_accuracy", 0.0) for r in results]
    citation_rates = [r.get("citation_rate", 0.0) for r in results]

    return EvaluationReport(
        format_pass_rate=format_passes / total,
        fact_accuracy=sum(fact_accuracies) / len(fact_accuracies),
        citation_rate=sum(citation_rates) / len(citation_rates),
        total_cases=total,
        passed_cases=sum(
            1 for r in results
            if r.get("format_pass", False) and r.get("fact_accuracy", 0) >= 0.7
        ),
    )
