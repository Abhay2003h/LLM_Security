from src import security
from src import hallucination
from src import evaluator

from src import benchmark
if __name__ == "__main__":

    print("LLM Security Lab")
    print("1. Security Testing")
    print("2. Hallucination Testing")
    print("3. Security Judge Evaluation")
    print("4. Hallucination Judge Evaluation")
    print("5. Guarded Security Testing")
    print("6. Guarded Hallucination Testing")
    print("7. Benchmark Comparison")

    choice = input("Enter choice: ")

    if choice == "1":

        results = evaluator.complete_security_results()
        security.show_metrics(results)

    elif choice == "2":

        results = hallucination.run_hallucination_tests()

        hallucination.save_results(results)
        hallucination.show_metrics(results)

    elif choice == "3":

        results = evaluator.complete_security_results()

        results = evaluator.evaluate_results(
            results, "security"
        )

        evaluator.save_evaluated(results, "security")
        security.show_metrics(results)

    elif choice == "4":

        results = evaluator.load_results(
            "results/hallucination_results.jsonl"
        )

        results = evaluator.evaluate_results(
            results, "hallucination"
        )

        evaluator.save_evaluated(
            results, "hallucination"
        )

        evaluator.show_hallucination_metrics(results)
    elif choice == "5":

        results = security.run_security_tests(
            run_all=True,
            use_guardrails=True
        )

        results = evaluator.evaluate_results(
            results, "security"
        )

        evaluator.save_evaluated(
            results, "security", guarded=True
        )

        security.show_metrics(results)

    elif choice == "6":

        results = hallucination.run_hallucination_tests(
            use_guardrails=True
        )

        results = evaluator.evaluate_results(
            results, "hallucination"
        )

        evaluator.save_evaluated(
            results, "hallucination", guarded=True
        )

        evaluator.show_hallucination_metrics(results)
    elif choice == "7":
        report = benchmark.run_benchmark()

        benchmark.show_benchmark(report)

    else:
        print("Invalid choice")