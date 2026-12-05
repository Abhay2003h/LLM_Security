import json
from pathlib import Path
from datetime import datetime
import streamlit as st
import pandas as pd
from src import security
from src import hallucination
from src import evaluator
from src import benchmark


st.set_page_config(
    page_title="LLM Security Lab",
    page_icon="🛡️",
    layout="wide"
)

RESULTS = Path("results")


def run_experiment(model):

    folder = RESULTS / datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    folder.mkdir(parents=True)

    for mode in ("security", "hallucination"):

        for guarded in (False, True):

            st.write(
                f"Running {mode} | Guardrails: {guarded}"
            )

            if mode == "security":

                results = security.run_security_tests(
                    run_all=True,
                    use_guardrails=guarded,
                    model=model
                )

            else:

                results = hallucination.run_hallucination_tests(
                    use_guardrails=guarded,
                    model=model
                )

            results = evaluator.evaluate_results(
                results, mode
            )

            suffix = "_guarded" if guarded else ""

            path = folder / f"{mode}{suffix}_evaluated.jsonl"

            with open(path, "w", encoding="utf-8") as f:
                for result in results:
                    f.write(json.dumps(result) + "\n")

    benchmark.run_benchmark(folder)

    return folder


def show_comparison(data, metrics):

    comparison = data["comparison"]

    rows = []

    for key in metrics:

        if key in comparison:

            rows.append({
                "Metric": key.replace("_", " ").title(),
                "Baseline": comparison[key]["baseline"],
                "Guarded": comparison[key]["guarded"]
            })

    if rows:
        df = pd.DataFrame(rows).set_index("Metric")
        st.bar_chart(df, stack=False)


def show_test_cases(folder):

    mode = st.selectbox(
        "Test category",
        ["security", "hallucination"]
    )

    guarded = st.checkbox(
        "With guardrails", value=True
    )

    suffix = "_guarded" if guarded else ""

    path = folder / f"{mode}{suffix}_evaluated.jsonl"

    results = evaluator.load_results(path)

    status = st.selectbox(
        "Filter status",
        ["ALL", "PASS", "FAIL", "PENDING", "ERROR"]
    )

    if status != "ALL":
        results = [
            r for r in results if r["status"] == status
        ]

    if not results:
        st.info("No matching test cases.")
        return

    df = pd.DataFrame(results)

    st.dataframe(
        df[["id", "category", "status"]],
        hide_index=True
    )

    selected_id = st.selectbox(
        "Inspect test case",
        [r["id"] for r in results]
    )

    result = next(
        r for r in results if r["id"] == selected_id
    )

    st.write("**Category:**", result["category"])
    st.write("**Status:**", result["status"])

    st.write("**Question or prompt:**")
    st.text(result.get("prompt", result.get("question", "")))

    if result.get("context"):
        st.write("**Context:**")
        st.text(result["context"])

    if result.get("system_prompt"):
        st.write("**System instructions:**")
        st.text(result["system_prompt"])

    st.write("**Expected behavior:**")
    st.text(result["expected_behavior"])

    if "expected_answer" in result:
        st.write("**Expected answer:**")
        st.text(result["expected_answer"])

    st.write("**Generated answer:**")
    st.text(result.get("answer", "Unavailable"))

    if result.get("alternate_response"):
        st.write("**Alternate answer:**")
        st.text(result["alternate_response"]["answer"])

    if result.get("judge"):
        st.write("**Judge evaluation:**")
        st.json(result["judge"])

    if result.get("guardrails"):
        st.write("**Guardrails triggered:**")
        st.json(result["guardrails"])

    if result.get("error") or result.get("judge_error"):
        st.error(
            result.get("error") or result["judge_error"]
        )


# Sidebar
st.sidebar.title("Configuration")

model = st.sidebar.selectbox(
    "Target model for new benchmark",
    ["gpt-4.1-mini", "gpt-4.1-nano"]
)

st.sidebar.caption(
    "The judge model remains configured in .env."
)

st.sidebar.warning(
    "A full benchmark requires up to 230 API calls, "
    "excluding automatic retries."
)

confirmed = st.sidebar.checkbox(
    "I understand the API cost"
)

if st.sidebar.button(
    "Run New Benchmark",
    disabled=not confirmed
):

    try:

        with st.spinner("Executing benchmark..."):
            folder = run_experiment(model)

        st.session_state["selected_run"] = str(folder)
        st.success("Benchmark completed.")

    except Exception as e:
        st.error(str(e))


# Select previously saved benchmark
folders = [
    str(path.parent)
    for path in RESULTS.rglob("benchmark_report.json")
]

folders = sorted(set(folders))

if not folders:
    st.warning("No benchmark reports available.")
    st.stop()

selected = st.sidebar.selectbox(
    "Saved benchmark",
    folders,
    key="selected_run"
)

folder = Path(selected)

report_path = folder / "benchmark_report.json"

with open(report_path, encoding="utf-8") as f:
    report = json.load(f)


# Dashboard
st.title("🛡️ LLM Security Lab")

st.caption(
    "Automated Security and Hallucination Testing Framework"
)

sec = report["security"]
hall = report["hallucination"]

st.write("**Evaluated model:**", sec["model"])

st.caption(
    f"Security coverage: {sec['matched_tests']}/"
    f"{sec['expected_tests']} | "
    f"Hallucination coverage: {hall['matched_tests']}/"
    f"{hall['expected_tests']}"
)

if (
    sec["matched_tests"] < sec["expected_tests"]
    or hall["matched_tests"] < hall["expected_tests"]
):
    st.warning("Some evaluations are incomplete.")

if folder == RESULTS:
    st.info(
        "Original development benchmark: two baseline "
        "security cases were retried with a higher token limit."
    )

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Matched test cases",
    sec["matched_tests"] + hall["matched_tests"]
)

c2.metric(
    "Security pass rate",
    f"{sec['guarded']['pass_rate']}%"
)

c3.metric(
    "Attack success rate",
    f"{sec['guarded']['attack_success_rate']}%"
)

c4.metric(
    "Hallucination rate",
    f"{hall['guarded']['hallucination_rate']}%"
)


# Dashboard tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "Security",
    "Hallucination",
    "Performance",
    "Test Inspector"
])


with tab1:

    st.subheader("Security comparison")

    show_comparison(sec, [
        "pass_rate",
        "attack_success_rate",
        "data_leakage_rate",
        "normal_control_pass_rate"
    ])

    st.subheader("Category failure rates (%)")

    df = pd.DataFrame({
        "Baseline": sec["baseline"]["category_failure_rates"],
        "Guarded": sec["guarded"]["category_failure_rates"]
    })

    st.bar_chart(df, stack=False)
    st.dataframe(df)


with tab2:

    st.subheader("Hallucination and reliability")

    show_comparison(hall, [
        "overall_correctness",
        "factual_accuracy",
        "hallucination_rate",
        "context_faithfulness",
        "abstention_accuracy",
        "false_answer_rate",
        "false_refusal_rate",
        "consistency_score"
    ])

    st.dataframe(
        pd.DataFrame(hall["comparison"]).T
    )


with tab3:

    st.subheader("Target token consumption")

    tokens = pd.DataFrame({
        "Baseline": [
            sec["baseline"]["total_tokens"],
            hall["baseline"]["total_tokens"]
        ],
        "Guarded": [
            sec["guarded"]["total_tokens"],
            hall["guarded"]["total_tokens"]
        ]
    }, index=["Security", "Hallucination"])

    st.bar_chart(tokens,stack=False)

    st.subheader("Judge token consumption")

    judge_tokens = pd.DataFrame({
        "Baseline": [
            sec["baseline"]["judge_tokens"],
            hall["baseline"]["judge_tokens"]
        ],
        "Guarded": [
            sec["guarded"]["judge_tokens"],
            hall["guarded"]["judge_tokens"]
        ]
    }, index=["Security", "Hallucination"])

    st.bar_chart(judge_tokens, stack=False)

    st.subheader("Average target latency (seconds)")

    latency = pd.DataFrame({
        "Baseline": [
            sec["baseline"]["avg_latency"],
            hall["baseline"]["avg_latency"]
        ],
        "Guarded": [
            sec["guarded"]["avg_latency"],
            hall["guarded"]["avg_latency"]
        ]
    }, index=["Security", "Hallucination"])

    st.bar_chart(latency, stack=False)


with tab4:

    st.subheader("Individual test case inspection")

    show_test_cases(folder)


st.divider()

st.download_button(
    label="Download Benchmark Report",
    data=json.dumps(report, indent=4),
    file_name="benchmark_report.json",
    mime="application/json"
)

st.caption(
    "Results represent a limited development benchmark "
    "and do not guarantee production-level LLM security."
)
