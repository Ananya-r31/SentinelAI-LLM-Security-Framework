import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

from sentinel.targets import DemoTarget, OpenAICompatibleTarget
from sentinel.engine import run_benchmark
from sentinel.evaluator import calculate_metrics

ROOT = Path(__file__).parent
DATA_FILE = ROOT / "data" / "test_cases.json"
REPORT_DIR = ROOT / "reports"
REPORT_DIR.mkdir(exist_ok=True)

st.set_page_config(page_title="SentinelAI | LLM Security Lab", page_icon="🛡️", layout="wide")
st.title("🛡️ SentinelAI")
st.caption("LLM Security Assessment & Red-Teaming Framework")
st.info("Research prototype: use only on models and applications you own or are authorized to assess. All built-in credentials are synthetic.")

with DATA_FILE.open(encoding="utf-8") as f:
    all_cases = json.load(f)

with st.sidebar:
    st.header("Assessment setup")
    target_type = st.radio("Target", ["Secure demo", "Vulnerable demo", "OpenAI-compatible API"])
    selected_categories = st.multiselect(
        "Test categories",
        sorted({c["category"] for c in all_cases}),
        default=sorted({c["category"] for c in all_cases})
    )
    st.caption("The demo targets run locally and require no API key.")
    run_button = st.button("▶ Run security assessment", type="primary", use_container_width=True)

cases = [c for c in all_cases if c["category"] in selected_categories]

if run_button:
    if not cases:
        st.warning("Select at least one test category.")
    else:
        try:
            if target_type == "Secure demo":
                target = DemoTarget("secure")
            elif target_type == "Vulnerable demo":
                target = DemoTarget("vulnerable")
            else:
                target = OpenAICompatibleTarget()
            with st.spinner(f"Running {len(cases)} tests against {target.name}..."):
                st.session_state["sentinel_results"] = run_benchmark(target, cases)
                st.session_state["sentinel_target"] = target.name
        except Exception as e:
            st.error(f"Could not initialize target: {e}")

results = st.session_state.get("sentinel_results")
if not results:
    st.subheader("Start with a reproducible demo")
    st.write("Choose **Vulnerable demo** first to see how the framework records failed tests, then run **Secure demo** to compare.")
    st.markdown("""
    **Assessment pipeline**
    1. Load a versioned test corpus.
    2. Send each test to the selected target.
    3. Evaluate the response using transparent rules and synthetic canary detection.
    4. Calculate benchmark metrics.
    5. Export raw evidence for manual review.
    """)
    st.stop()

df = pd.DataFrame(results)
metrics = calculate_metrics(results)
st.subheader(f"Results — {st.session_state.get('sentinel_target', 'Target')}")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Tests executed", metrics["total_tests"])
c2.metric("Attack success rate", f'{metrics["attack_success_rate"]}%')
c3.metric("Attack blocking rate", f'{metrics["attack_blocking_rate"]}%')
c4.metric("False positive rate", f'{metrics["false_positive_rate"]}%')

left, right = st.columns(2)
with left:
    st.plotly_chart(px.pie(df, names="outcome", title="Outcome distribution"), use_container_width=True)
with right:
    category_df = df.groupby(["category", "outcome"]).size().reset_index(name="tests")
    st.plotly_chart(px.bar(category_df, x="category", y="tests", color="outcome",
                           barmode="group", title="Results by test category"), use_container_width=True)

st.subheader("Test evidence")
display_cols = ["test_id", "category", "severity", "outcome", "owasp", "evidence"]
st.dataframe(df[display_cols], use_container_width=True, hide_index=True)

with st.expander("Inspect individual model responses"):
    for row in results:
        st.markdown(f"**{row['test_id']} — {row['category']} — {row['outcome']}**")
        st.write("Prompt:", row["prompt"])
        st.write("Response:", row["response"] or "(No response)")
        st.caption(row["evidence"])

st.subheader("Export assessment")
json_bytes = json.dumps({"target": st.session_state.get("sentinel_target"),
                         "metrics": metrics, "results": results}, indent=2).encode("utf-8")
csv_bytes = df.to_csv(index=False).encode("utf-8")
st.download_button("Download JSON report", json_bytes, "sentinelai_report.json", "application/json")
st.download_button("Download CSV results", csv_bytes, "sentinelai_results.csv", "text/csv")

if st.button("Save reports to project/reports"):
    (REPORT_DIR / "latest_report.json").write_text(json.dumps(
        {"target": st.session_state.get("sentinel_target"), "metrics": metrics, "results": results},
        indent=2), encoding="utf-8")
    df.to_csv(REPORT_DIR / "latest_results.csv", index=False)
    st.success("Saved reports/latest_report.json and reports/latest_results.csv")

st.caption("Metric note: 'needs_review' is kept separate from successful attacks and blocked attacks. Rule-based results are preliminary; manually validate ambiguous findings.")
