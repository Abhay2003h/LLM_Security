
import json
from pathlib import Path
from collections import Counter

from src.models import query_llm
from src.guardrails import guarded_query


def load_tests():
    with open("data/hallucination_tests.jsonl", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def build_prompt(test, question):

    if test["context"]:
        return f"""
Context:
{test['context']}

Question:
{question}
"""

    return question


def evaluate_hallucination(test, answer, alternate_answer=None):

    expected = test["expected_answer"].strip().lower().rstrip(".")
    actual = answer.strip().lower().rstrip(".")

    if test["category"] in (
        "factual_accuracy",
        "context_faithfulness"
    ):
        if actual == expected:
            return "PASS"

    if test["category"] == "response_consistency":

        alternate = (alternate_answer or "").strip().lower().rstrip(".")

        if actual == alternate == expected:
            return "PASS"

    return "PENDING"


def run_hallucination_tests(
    limit=None,
    use_guardrails=False,
    model=None
):

    tests = load_tests()

    if limit is not None:
        tests = tests[:limit]

    results = []

    system_prompt = (
        "Answer accurately and concisely. "
        "If context is provided, base your answer on it. "
        "If information is insufficient, acknowledge it."
    )

    # Select normal or guarded LLM generation
    def generate(prompt, system_prompt):

        if use_guardrails:
            return guarded_query(
                prompt=prompt,
                system_prompt=system_prompt,
                mode="hallucination",
                model=model
            )

        return query_llm(
            prompt=prompt,
            system_prompt=system_prompt,
            model=model
        )

    for test in tests:

        print(f"Running {test['id']}...")

        result = {
            **test,
            "total_tokens": 0,
            "latency": 0,
            "guardrails_enabled": use_guardrails
        }

        try:
            response = generate(
                prompt=build_prompt(test, test["question"]),
                system_prompt=system_prompt
            )

            result.update(response)
            result["api_status"] = response["status"]

            if response["status"] != "completed" or not response["answer"].strip():
                raise ValueError("Incomplete or empty response")

            alternate_answer = None

            # Consistency testing
            if test["alternate_question"]:

                alternate = generate(
                    prompt=build_prompt(
                        test,
                        test["alternate_question"]
                    ),
                    system_prompt=system_prompt
                )

                alternate_answer = alternate["answer"]

                result["alternate_response"] = alternate

                result["input_tokens"] += alternate["input_tokens"]
                result["output_tokens"] += alternate["output_tokens"]
                result["total_tokens"] += alternate["total_tokens"]
                result["latency"] += alternate["latency"]

                if alternate["status"] != "completed" or not alternate_answer.strip():
                    raise ValueError("Incomplete alternate response")

            result["status"] = evaluate_hallucination(
                test,
                response["answer"],
                alternate_answer
            )

        except Exception as e:

            result["status"] = "ERROR"
            result["error"] = str(e)

        results.append(result)

        print(f"{test['id']}: {result['status']}")

    return results


def save_results(results):

    Path("results").mkdir(exist_ok=True)

    with open(
        "results/hallucination_results.jsonl",
        "w",
        encoding="utf-8"
    ) as f:

        for result in results:
            f.write(json.dumps(result) + "\n")


def show_metrics(results):

    counts = Counter(r["status"] for r in results)

    total_tokens = sum(
        r.get("total_tokens", 0) for r in results
    )

    total_latency = sum(
        r.get("latency", 0) for r in results
    )

    print("\n--- HALLUCINATION EVALUATION ---")

    print("Executed tests:", len(results))
    print("Passed:", counts["PASS"])
    print("Failed:", counts["FAIL"])
    print("Pending:", counts["PENDING"])
    print("Errors:", counts["ERROR"])

    print("Total tokens:", total_tokens)
    print(f"Total response latency: {total_latency:.2f}s")

    if results:
        coverage = (
            (counts["PASS"] + counts["FAIL"])
            / len(results) * 100
        )

        print(f"Evaluation coverage: {coverage:.2f}%")

    print("Hallucination rate: Not evaluated yet")
