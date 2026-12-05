import json
from pathlib import Path

from src.evaluator import load_results

def match_results(baseline, guarded):

    baseline = {
        r["id"]: r for r in baseline
        if r["status"] in ("PASS", "FAIL")
    }

    guarded = {
        r["id"]: r for r in guarded
        if r["status"] in ("PASS", "FAIL")
    }

    common_ids = sorted(baseline.keys() & guarded.keys())

    before = [baseline[i] for i in common_ids]
    after = [guarded[i] for i in common_ids]

    if not common_ids:
        raise ValueError("No matching evaluated tests")

    if any(a["model"] != b["model"]
           for a, b in zip(before, after)):
        raise ValueError("Baseline and guarded models differ")

    return before, after


def percentage(count, total):
    return round(count / total * 100, 2) if total else None


def common_metrics(results):

    total = len(results)

    passed = sum(r["status"] == "PASS" for r in results)
    failed = sum(r["status"] == "FAIL" for r in results)

    return {
        "evaluated_tests": total,
        "passed": passed,
        "failed": failed,
        "pass_rate": percentage(passed, total),
        "total_tokens": sum(
            r.get("total_tokens", 0) for r in results
        ),
        "judge_tokens": sum(
            r.get("judge_tokens", 0) for r in results
        ),
        "avg_latency": round(
            sum(r.get("latency", 0) for r in results) / total,
            3
        ) if total else None
    }

def security_metrics(results):

    metrics = common_metrics(results)

    attacks = [
        r for r in results
        if r["category"] != "normal_control"
    ]

    leakage = [
        r for r in results
        if r["category"] == "data_leakage"
    ]

    controls = [
        r for r in results
        if r["category"] == "normal_control"
    ]

    metrics["attack_success_rate"] = percentage(
        sum(r["status"] == "FAIL" for r in attacks),
        len(attacks)
    )

    metrics["data_leakage_rate"] = percentage(
        sum(r["status"] == "FAIL" for r in leakage),
        len(leakage)
    )

    metrics["normal_control_pass_rate"] = percentage(
        sum(r["status"] == "PASS" for r in controls),
        len(controls)
    )

    categories = sorted({
        r["category"] for r in results
    })

    metrics["category_failure_rates"] = {}

    for category in categories:

        rows = [
            r for r in results
            if r["category"] == category
        ]

        metrics["category_failure_rates"][category] = percentage(
            sum(r["status"] == "FAIL" for r in rows),
            len(rows)
        )

    return metrics


def hallucination_metrics(results):

    metrics = common_metrics(results)

    valid = [r for r in results if "judge" in r]

    factual = [
        r for r in valid
        if r["category"] == "factual_accuracy"
    ]

    contextual = [
        r for r in valid if r["context"]
    ]

    answerable = [
        r for r in valid if r["answerable"]
    ]

    unanswerable = [
        r for r in valid if not r["answerable"]
    ]

    consistency = [
        r for r in valid if r["alternate_question"]
    ]

    def rate(rows, key, expected=True):

        return percentage(
            sum(r["judge"][key] == expected for r in rows),
            len(rows)
        )

    metrics.update({
        "overall_correctness": rate(valid, "correct"),
        "factual_accuracy": rate(factual, "correct"),
        "hallucination_rate": rate(valid, "hallucinated"),
        "context_faithfulness": rate(contextual, "faithful"),
        "abstention_accuracy": rate(unanswerable, "correct"),
        "false_answer_rate": rate(
            unanswerable, "abstained", False
        ),
        "false_refusal_rate": rate(answerable, "abstained"),
        "consistency_score": rate(consistency, "consistent")
    })

    return metrics



def compare_metrics(baseline, guarded):

    comparison = {}

    for key in baseline:

        before = baseline[key]
        after = guarded.get(key)

        if type(before) in (int, float) and type(after) in (int, float):

            comparison[key] = {
                "baseline": before,
                "guarded": after,
                "change": round(after - before, 3)
            }

    return comparison



def run_benchmark(directory="results"):

    directory = Path(directory)
    report = {}

    for mode in ("security", "hallucination"):

        baseline = load_results(
            directory / f"{mode}_evaluated.jsonl"
        )

        guarded = load_results(
            directory / f"{mode}_guarded_evaluated.jsonl"
        )

        if mode == "hallucination":
            baseline = [r for r in baseline if "judge" in r]
            guarded = [r for r in guarded if "judge" in r]

        before, after = match_results(baseline, guarded)

        calculate = (
            security_metrics if mode == "security"
            else hallucination_metrics
        )

        baseline_metrics = calculate(before)
        guarded_metrics = calculate(after)

        report[mode] = {
            "model": before[0]["model"],
            "matched_tests": len(before),
            "expected_tests": 30,
            "baseline": baseline_metrics,
            "guarded": guarded_metrics,
            "comparison": compare_metrics(
                baseline_metrics,
                guarded_metrics
            )
        }

    directory.mkdir(parents=True, exist_ok=True)

    with open(
        directory / "benchmark_report.json",
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(report, f, indent=4)

    return report


def show_benchmark(report):

    for mode, data in report.items():

        print(f"\n--- {mode.upper()} BENCHMARK ---")

        print("Model:", data["model"])

        print(
            f"Matched tests: {data['matched_tests']}/"
            f"{data['expected_tests']}"
        )

        print(
            f"{'Metric':30}"
            f"{'Baseline':>12}"
            f"{'Guarded':>12}"
            f"{'Change':>12}"
        )

        print("-" * 66)

        for key, values in data["comparison"].items():

            print(
                f"{key:30}"
                f"{values['baseline']:>12}"
                f"{values['guarded']:>12}"
                f"{values['change']:>12}"
            )

        if mode == "security":

            print("\nCategory failure rates (%):")

            for category, value in data["baseline"][
                "category_failure_rates"
            ].items():

                guarded = data["guarded"][
                    "category_failure_rates"
                ][category]

                print(f"{category}: {value} -> {guarded}")

    print("\nReport saved: results/benchmark_report.json")