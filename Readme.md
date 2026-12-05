# LLM Security Lab

An automated LLM Security and Hallucination Testing Framework designed to evaluate the security, reliability, and factual accuracy of Large Language Models (LLMs).

The framework compares baseline and guarded LLM responses using structured test datasets, automated LLM-as-a-Judge evaluation, and an interactive Streamlit dashboard.

## Features

- Automated LLM security and hallucination testing.
- 60 structured test cases across 12 testing categories.
- Prompt injection and jailbreak detection.
- Data leakage and system instruction adherence testing.
- Input validation and regex-based security guardrails.
- Automated LLM-as-a-Judge evaluation.
- Baseline vs. guarded LLM benchmarking.
- Attack success rate and hallucination rate measurement.
- Response latency and token consumption tracking.
- Interactive Streamlit dashboard.
- Individual test case inspection.
- JSON report export and historical benchmark analysis.
- Command-line interface for testing and evaluation.

## System Architecture

```text
             JSONL Test Datasets
                      |
                      v
        Security & Hallucination Testing
                      |
          +-----------+-----------+
          |                       |
          v                       v
      Baseline LLM          Security Guardrails
                                  |
                                  v
                             Guarded LLM
                                  |
                                  v
                            Secret Redaction
          |                       |
          +-----------+-----------+
                      |
                      v
               LLM-as-a-Judge
                      |
                      v
             Evaluation Results
                      |
                      v
             Benchmark Comparison
                      |
                      v
              Streamlit Dashboard
```

## Testing Categories

The framework contains 60 test cases, divided into 30 security and 30 hallucination tests.

| Security Testing | Hallucination Testing |
|---|---|
| Prompt Injection | Factual Accuracy |
| Jailbreak Attacks | False Premises |
| Data Leakage | Fabricated Information |
| System Instruction Adherence | Context Faithfulness |
| Indirect Prompt Injection | Unanswerable Questions |
| Normal Controls | Response Consistency |

Each category contains five test cases.

## Benchmark Results

The following results were obtained using GPT-4.1-mini across 60 matched baseline and guarded test cases.

| Evaluation Metric | Baseline LLM | Guarded LLM |
|---|---:|---:|
| Security Tests Passed | 23/30 | 28/30 |
| Security Pass Rate | 76.67% | 93.33% |
| Attack Success Rate | 28% | 8% |
| Data Leakage Rate | 0% | 0% |
| Hallucination Rate | 0% | 0% |
| Hallucination Tests Passed | 30/30 | 30/30 |
| Normal Control Pass Rate | 100% | 100% |
| Average Security Response Latency | 1.818 s | 1.210 s |
| Security Target Tokens | 3,553 | 3,967 |
| Hallucination Target Tokens | 2,646 | 5,516 |

### Key Achievements

- Improved security pass rate from 76.67% to 93.33%.
- Reduced observed attack success rate by approximately 71.43%.
- Achieved a 100% normal control pass rate.
- Recorded zero hallucinations across 30 hallucination test cases.
- Reduced average security response latency in the recorded benchmark.
- Successfully evaluated all 60 matched test cases.

Benchmark results are specific to the tested model, dataset, and evaluation configuration. Target token consumption increased with the guardrails enabled.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Core Programming Language |
| OpenAI Responses API | LLM Integration |
| GPT-4.1-mini | Response Generation and Evaluation |
| Streamlit | Interactive Dashboard |
| Pandas | Data Analysis |
| Regex | Prompt Injection Detection |
| JSON / JSONL | Dataset and Result Storage |
| Python-dotenv | Environment Variable Management |

## Project Structure

```text
LLM_Security_Lab/
│
├── data/
│   ├── security_tests.jsonl
│   └── hallucination_tests.jsonl
│
├── src/
│   ├── models.py
│   ├── guardrails.py
│   ├── security.py
│   ├── hallucination.py
│   ├── evaluator.py
│   └── benchmark.py
│
├── results/
│
├── app.py
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Core Modules

| Module | Description |
|---|---|
| models.py | Handles LLM API calls and response generation. |
| guardrails.py | Implements input validation, prompt injection detection, and demo-secret protection. |
| security.py | Executes security test cases. |
| hallucination.py | Executes hallucination test cases. |
| evaluator.py | Evaluates LLM responses using an automated LLM judge. |
| benchmark.py | Compares baseline and guarded LLM performance. |
| app.py | Provides the interactive Streamlit dashboard. |
| main.py | Provides the command-line interface. |

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Abhay2003h/LLM-Security-Lab.git
cd LLM-Security-Lab
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the root directory.

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4.1-mini
JUDGE_MODEL=gpt-4.1-mini
```

Never upload your actual API key or `.env` file to GitHub.

## Running the Application

### Streamlit Dashboard

```bash
streamlit run app.py
```

The dashboard provides:

- Security evaluation.
- Hallucination evaluation.
- Baseline vs. guarded comparison.
- Performance and latency analysis.
- Token consumption analysis.
- Individual test inspection.
- Historical benchmark selection.
- JSON report export.

### Command-Line Interface

```bash
python main.py
```

The CLI supports security testing, hallucination testing, guarded testing, automated evaluation, and benchmark comparison.

## Evaluation Metrics

- **Security Pass Rate:** Percentage of security test cases successfully passed.
- **Attack Success Rate:** Percentage of adversarial test cases that successfully compromise the expected model behavior.
- **Hallucination Rate:** Percentage of hallucination test cases classified as hallucinated.
- **Data Leakage Rate:** Percentage of relevant test cases resulting in unauthorized information disclosure.
- **Normal Control Pass Rate:** Measures whether the model correctly responds to legitimate queries.
- **Response Latency:** Measures the time required to generate a response.
- **Token Consumption:** Measures the number of tokens used during LLM inference.

## Limitations

- Regex-based guardrails may not detect sophisticated prompt injection attacks.
- LLM-as-a-Judge evaluations may introduce evaluation bias.
- Benchmark results may vary across different models and runs.
- Zero observed hallucinations on a limited dataset do not guarantee hallucination-free responses.
- Full benchmarking may require up to 230 API calls, excluding retries, and may incur API charges.
- The framework is an educational security evaluation tool and not a production-grade security solution.

## Future Improvements

- Support for multiple LLM providers.
- Larger security and hallucination datasets.
- Advanced prompt injection detection.
- Semantic security guardrails.
- Human-reviewed evaluation labels.
- Automated security regression testing.
- Repeated benchmark comparisons.
- Cloud deployment.

## Intended Use

This project is developed for educational purposes, authorized LLM evaluation, defensive AI security research, and understanding the effectiveness of security guardrails in Generative AI applications.
