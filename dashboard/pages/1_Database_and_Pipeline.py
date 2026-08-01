from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import plotly.express as px
import streamlit as st

from dashboard.components.data import read_csv, read_json
from dashboard.components.ui import configure_page, hero, sidebar_about

configure_page("Database & Pipeline", "🧭")
sidebar_about()
hero("Database & Pipeline Explorer", "Understand the data model, quality gates, analytical grain, leakage controls, and every stage of the project.")

audit = read_json("reports/phase_1/database_audit.json")
features = read_json("reports/phase_3/feature_validation.json")

st.subheader("Relational database")
st.markdown(
    """
The project starts from a PostgreSQL retail warehouse with **sales** as the order-line fact table and five supporting dimensions:

- **customer** — demographics and geography
- **product** — products, brands, categories, cost and list price
- **store** — physical stores plus the online channel
- **date** — calendar attributes
- **currencyexchange** — daily rates for AUD, CAD, EUR, GBP and USD

The primary sales grain is **one row per `(orderkey, linenumber)`**, not one row per order. Financial comparisons are standardised to USD using the recorded exchange rate.
"""
)

counts = read_csv("reports/phase_1/database_audit.json") if False else None
row_counts = audit["results"]["table_row_counts"]
st.plotly_chart(px.bar(row_counts, x="table_name", y="row_count", log_y=True, text="row_count"), use_container_width=True)

st.subheader("Pipeline architecture")
st.markdown(
    """
```text
PostgreSQL retail database
        ↓
Phase 1 — Database audit and integrity validation
        ↓
Phase 2 — Multi-currency business SQL analysis
        ↓
Phase 3 — Leakage-safe customer feature engineering
        ↓
Phase 4 — Exploratory analysis and K-Means segmentation
        ↓
Phase 5 — Churn classification and probability scoring
        ↓
Phase 6 — Customer prioritisation and retention recommendations
        ↓
Phase 7 — Interactive Streamlit decision dashboard
```
"""
)

phases = [
    ("1", "Database audit", "Validated keys, orphan records, dates, numerical fields, channels, and currencies.", "PASS"),
    ("2", "Business analysis", "Created executive, temporal, geographic, channel, product, store, delivery, discount, and customer analyses in USD.", "PASS"),
    ("3", "Feature engineering", "Built one leakage-safe row per eligible customer using a historical feature window and a future outcome window.", features["status"]),
    ("4", "Segmentation", "Evaluated k=2–8 and selected four actionable customer segments using a reusable K-Means pipeline.", "PASS"),
    ("5", "Churn modelling", "Compared class-weighted Logistic Regression and Random Forest with imbalance-aware evaluation.", "REVIEW"),
    ("6", "Prioritisation", "Combined churn-risk percentile, customer value and profit into explainable intervention tiers and actions.", "PASS"),
]
for number, name, description, status in phases:
    with st.expander(f"Phase {number} — {name} · {status}", expanded=number == "1"):
        st.write(description)

st.subheader("Leakage-safe prediction design")
window = features["window"]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Eligibility start", window["eligibility_start_date"])
c2.metric("Features end", window["feature_end_date"])
c3.metric("Outcome starts", window["outcome_start_date"])
c4.metric("Outcome ends", window["outcome_end_date"])
st.markdown('<div class="note">The model only sees transactions available by the feature snapshot. Outcome orders and outcome revenue are retained for validation but excluded from model training.</div>', unsafe_allow_html=True)

st.subheader("What each technology demonstrates")
st.dataframe(
    {
        "Technology": ["PostgreSQL", "NumPy", "Pandas", "scikit-learn", "Matplotlib / Plotly", "Streamlit"],
        "Use": [
            "Joins, CTEs, windows, aggregations, integrity checks and analytical feature extraction",
            "Percentile scoring, numerical transformations and transparent decision rules",
            "Validation, feature inspection, merging model outputs and report generation",
            "Preprocessing pipelines, K-Means, Logistic Regression, Random Forest and evaluation",
            "Static model diagnostics and interactive decision visualisations",
            "Deployable recruiter-facing dashboard over curated outputs",
        ],
    },
    use_container_width=True,
    hide_index=True,
)
