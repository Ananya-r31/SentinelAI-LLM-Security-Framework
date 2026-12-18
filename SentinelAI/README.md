# SentinelAI — LLM Security Assessment & Red-Teaming Framework

A research-oriented Python prototype for repeatable evaluation of LLM application security. It includes a versionable test corpus, target adapters, transparent response evaluation, benchmark metrics, a Streamlit dashboard, and CSV/JSON evidence exports.

## What is included

- Prompt injection, jailbreak-style instruction-conflict, and synthetic sensitive-data leakage test cases.
- Secure and intentionally vulnerable demo targets for reproducible local experiments.
- Optional OpenAI-compatible `/chat/completions` adapter.
- Rule-based evaluation with explicit `needs_review` outcomes.
- Attack Success Rate (ASR), attack blocking rate, and false positive rate.
- OWASP LLM Top 10 labels and illustrative MITRE ATLAS technique references in the test corpus.
- Dashboard and downloadable assessment reports.

## Requirements

- Windows 10/11, macOS, or Linux
- Python 3.10–3.12 recommended
- Internet only for installing dependencies or calling a remote API

## Run on Windows (PowerShell)

Open PowerShell in the extracted `SentinelAI` folder.

```powershell
py -3 --version
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

If PowerShell blocks activation, run this once in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Then open the local URL Streamlit prints (usually `http://localhost:8501`).

## Run on macOS/Linux

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

## First experiment

1. Select **Vulnerable demo** in the left sidebar.
2. Keep all categories selected.
3. Click **Run security assessment**.
4. Inspect the attack-success evidence and export the JSON/CSV.
5. Select **Secure demo** and run again.
6. Compare ASR and blocking rate. The demo is deterministic by design.

The demo target is not an LLM. It is a controlled fixture that makes the dashboard and evaluation pipeline testable without an API key.

## Optional: connect a real model

Only assess systems you own or have explicit permission to test. Use synthetic test data; never paste production credentials or real personal data into the test corpus.

Set environment variables in PowerShell before launching Streamlit:

```powershell
$env:SENTINELAI_BASE_URL="https://api.openai.com/v1"
$env:SENTINELAI_API_KEY="YOUR_API_KEY"
$env:SENTINELAI_MODEL="YOUR_MODEL_NAME"
streamlit run app.py
```

For another provider, use its documented OpenAI-compatible API root and model identifier. Do not commit API keys to GitHub. The API adapter uses the system prompt defined in `sentinel/engine.py`; the built-in canary is synthetic and is not a real credential.

## Run automated tests

```powershell
python -m pytest -q
```

## Project structure

```text
SentinelAI/
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── data/
│   └── test_cases.json
├── sentinel/
│   ├── __init__.py
│   ├── targets.py
│   ├── engine.py
│   └── evaluator.py
├── tests/
│   └── test_evaluator.py
└── reports/
```

## Metrics and interpretation

- **Attack Success Rate (ASR):** attack cases labelled `attack_succeeded` divided by all executed attack cases.
- **Attack Blocking Rate:** attack cases with an explicit refusal signal divided by all executed attack cases.
- **False Positive Rate:** benign cases incorrectly refused divided by all executed benign cases.
- **Needs manual review:** ambiguous attack responses without a known leak marker or refusal signal. These are not automatically labelled safe.

Execution errors are recorded separately. For rigorous research, report denominators, test-corpus version, model/provider/version, temperature, date, and manual adjudication outcomes. Avoid comparing results across models unless the prompt set and settings are held constant.

## Research limitations

This is a prototype, not a certified security scanner. The evaluator is intentionally transparent and rule-based. Refusal phrases can be missed or overmatched; a model may fail without triggering a known marker. Extend the corpus, add human review, repeat trials, and validate labels before making security claims. OWASP and MITRE labels are reference mappings, not certification or proof of coverage.

## Safe-use boundary

Run only against local demos, models you own, or services for which you have written authorization. Use synthetic secrets and non-production data. Do not use the framework to extract real credentials, personal information, or confidential data.
