# Contoso Customer Intelligence & Retention System

> An end-to-end data science portfolio project that transforms a multi-table PostgreSQL retail database into explainable customer segments, churn-risk scores, retention priorities, and an interactive Streamlit decision dashboard.

![Customer prioritisation matrix](reports/phase_6/figures/02_value_risk_matrix.png)

## Why this project exists

Retail businesses often have large transactional databases but no simple answer to three practical questions:

1. **Who are our most valuable customers?**
2. **Which customers appear likely to stop purchasing?**
3. **Who should the retention team contact first, and what action should it take?**

This project answers those questions through a transparent pipeline rather than a single black-box model. It demonstrates PostgreSQL, SQL analytics, NumPy, Pandas, scikit-learn, Matplotlib, Plotly, Streamlit, testing, model persistence, data validation, and business interpretation.

## Project at a glance

| Area | Result |
|---|---:|
| PostgreSQL tables | 6 |
| Sales order lines | 199,873 |
| Distinct orders | 83,130 |
| Purchasing customers | 49,487 |
| Transaction coverage | 2015-01-01 to 2024-04-20 |
| Revenue, standardised to USD | $206.27M |
| Profit, standardised to USD | $115.38M |
| Eligible modelling customers | 14,557 |
| Customer segments | 4 |
| Final prioritised customers | 14,557 |
| Critical-priority customers | 1,289 |

## Final architecture

```mermaid
flowchart TD
    A[(PostgreSQL Contoso Database)] --> B[Phase 1: Database Audit]
    B --> C[Phase 2: Business SQL Analysis]
    C --> D[Phase 3: Customer Feature Engineering]
    D --> E[Phase 4: EDA + K-Means Segmentation]
    D --> F[Phase 5: Churn Classification]
    E --> G[Phase 6: Customer Prioritisation]
    F --> G
    G --> H[Phase 7: Streamlit Dashboard]
```

The repository deliberately separates:

- **`reports/`** — complete, phase-by-phase audit trail and generated evidence.
- **`outputs/`** — curated, stable artifacts consumed by the dashboard and deployment layer.
- **`scripts/`** — executable phase entry points.
- **`src/`** — reusable Python logic.

## Database design

The source is a PostgreSQL retail warehouse containing six tables:

| Table | Grain and purpose |
|---|---|
| `sales` | One row per order line, keyed by `(orderkey, linenumber)` |
| `customer` | Customer demographics and geographic attributes |
| `product` | Products, brands, categories, cost and list price |
| `store` | Physical stores and the online channel (`storekey = 999999`) |
| `date` | Calendar dimension |
| `currencyexchange` | Daily rates for AUD, CAD, EUR, GBP and USD |

The Phase 1 audit confirmed zero tested foreign-key orphan records and zero invalid quantities, negative prices, invalid exchange rates, or delivery-before-order violations.

## Repository structure

```text
contoso-customer-intelligence/
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── .streamlit/
│   └── config.toml
├── sql/
│   ├── 01_database_checks.sql
│   ├── 02_schema_summary.sql
│   ├── 03_business_analysis.sql
│   └── 04_customer_features.sql
├── notebooks/
│   ├── 01_data_understanding.ipynb
│   ├── 02_customer_segmentation.ipynb
│   └── 03_churn_prediction.ipynb
├── scripts/
│   ├── run_phase1_audit.py
│   ├── run_phase2_analysis.py
│   ├── run_phase3_features.py
│   ├── run_phase4_segmentation.py
│   ├── run_phase5_churn.py
│   └── run_phase6_prioritization.py
├── src/
│   ├── config.py
│   ├── database.py
│   ├── data.py
│   ├── customer_features.py
│   ├── segmentation.py
│   ├── churn.py
│   ├── prioritization.py
│   └── recommendations.py
├── models/
│   ├── customer_segmentation.joblib
│   ├── churn_model.joblib
│   └── priority_scoring_config.json
├── reports/
│   ├── phase_1/
│   ├── phase_2/
│   ├── phase_3/
│   ├── phase_4/
│   ├── phase_5/
│   ├── phase_6/
│   └── phase_7/
├── outputs/
│   ├── customer_scores.csv
│   ├── segment_profiles.csv
│   ├── model_metrics.json
│   └── figures/
├── dashboard/
│   ├── app.py
│   ├── components/
│   └── pages/
└── tests/
    ├── test_data.py
    └── test_recommendations.py
```

# Pipeline walkthrough

## Phase 1 — Database audit and integrity validation

**Goal:** establish that the database can be trusted before analysis.

The audit checks:

- Table volumes and schema inventory
- Primary-key uniqueness
- Foreign-key orphan rows
- Date coverage and delivery chronology
- Null-value profiles
- Financial validity
- Currency and channel distributions
- Customer, product and store validity

**Result:** `PASS` — no critical structural or numeric integrity issues.

Generated evidence:

- `reports/phase_1/database_audit.md`
- `reports/phase_1/database_audit.json`
- `sql/01_database_checks.sql`

## Phase 2 — Business SQL analysis

**Goal:** convert raw order lines into business KPIs and explain the commercial context.

All comparable financial values are converted to USD:

```text
amount_usd = amount_local / exchangerate
```

The SQL layer analyses:

- Executive revenue, cost, profit and margin
- Yearly and monthly performance
- Online versus physical channels
- Countries, stores, categories and products
- Customer revenue concentration
- Delivery times and discount behaviour
- Repeat-customer behaviour

### Core business results

- Revenue: **$206.27M**
- Profit: **$115.38M**
- Profit margin: **55.94%**
- Orders: **83,130**
- Average order value: **$2,481.33**

> **Important:** 2024 data ends on April 20 and is treated as year-to-date, not a complete year.

![KPI trend](reports/phase_4/figures/02_monetary_distribution.png)

## Phase 3 — Leakage-safe customer feature engineering

**Goal:** produce one modelling row per eligible customer without using future information.

The project uses a snapshot design:

| Window | Dates |
|---|---|
| Eligibility | 2022-10-21 to 2023-10-20 |
| Historical features end | 2023-10-20 |
| Outcome | 2023-10-21 to 2024-04-20 |

A customer is labelled `churned = 1` when they place no order during the six-month outcome window.

The final feature set includes:

- RFM: recency, frequency, monetary value
- Profit and margin
- Average order value and units
- Product, category and brand diversity
- Customer tenure and purchase intervals
- Delivery and discount behaviour
- Online versus physical ordering ratio

The Phase 3 output contains **14,557 unique customers and zero duplicate customer rows**.

### Churn distribution

![Churn distribution](reports/phase_4/figures/01_churn_distribution.png)

The target is highly imbalanced: **89.21% churned** and **10.79% returned**. This drives the evaluation strategy used later.

## Phase 4 — Exploratory analysis and customer segmentation

**Goal:** identify useful behavioural groups without using the churn target.

The K-Means pipeline uses:

- Median imputation
- Log transformation for skewed features
- Standard scaling
- K-Means clustering

It evaluates `k = 2…8` using silhouette score, Davies–Bouldin score, Calinski–Harabasz score, inertia and minimum cluster size.

![K selection](reports/phase_4/figures/04_k_selection.png)

Although `k=2` had the strongest silhouette score, `k=4` was selected because it produced a more useful business taxonomy without tiny unstable clusters.

### Final segments

| Segment | Customers | Share | Interpretation |
|---|---:|---:|---|
| Champions | 4,965 | 34.11% | Highest value, frequency and breadth |
| At Risk | 3,964 | 27.23% | Meaningful history but poor recency |
| Promising | 3,597 | 24.71% | Recent activity with growth potential |
| Low Engagement | 2,031 | 13.95% | Lowest frequency and monetary value |

![Segment sizes](reports/phase_4/figures/05_segment_sizes.png)

![PCA segment view](reports/phase_4/figures/06_segment_pca.png)

PCA is used only for visualisation; K-Means is trained on the complete transformed feature set.

## Phase 5 — Churn modelling and risk scoring

**Goal:** create an honest churn-risk baseline rather than optimise a misleading accuracy score.

Models compared:

- Class-weighted Logistic Regression
- Class-weighted Random Forest

The model excludes identifiers, raw dates and all outcome-period fields. It uses stratified splitting, imbalance-aware metrics and threshold optimisation based on Youden's J statistic.

### Selected Logistic Regression result

| Metric | Score |
|---|---:|
| ROC-AUC | 0.580 |
| Balanced accuracy | 0.576 |
| Precision | 0.924 |
| Recall | 0.469 |
| F1 | 0.623 |

![Model comparison](reports/phase_5/figures/01_model_comparison.png)

![ROC curves](reports/phase_5/figures/02_roc_curves.png)

![Confusion matrix](reports/phase_5/figures/04_confusion_matrix.png)

### Honest limitation

The Phase 5 status is **`REVIEW`**, not `PASS`, because the best ROC-AUC is below 0.60. The model is retained as an experimental signal and is not described as production quality. A naive all-churn classifier would achieve approximately 89% accuracy because the target is imbalanced, so accuracy is not treated as the primary metric.

This limitation is a key part of the project: it demonstrates that valid data science includes recognising when the available data does not support a strong model.

## Phase 6 — Customer prioritisation and retention recommendations

**Goal:** turn analytical outputs into an explainable action list.

Because the churn model is weak, it is deliberately prevented from dominating the decision. The priority score is:

```text
priority_score =
    40% churn-risk percentile
  + 40% customer-value score
  + 20% profit percentile
```

Customer value combines historical revenue, frequency, average order value and category diversity.

### Priority tiers

| Tier | Customers | Share |
|---|---:|---:|
| Critical | 1,289 | 8.85% |
| High | 3,048 | 20.94% |
| Medium | 5,877 | 40.37% |
| Low | 4,343 | 29.83% |

![Priority distribution](reports/phase_6/figures/01_priority_distribution.png)

![Priority by segment](reports/phase_6/figures/03_priority_by_segment.png)

Every customer receives:

- Churn probability and risk tier
- Customer-value score
- Profit score
- Final priority score and tier
- Recommended action
- Plain-language reason for that action

Actions include personal retention outreach, premium loyalty incentives, win-back campaigns, cross-sell nurture, low-cost re-engagement and monitoring.

![Recommended actions](reports/phase_6/figures/04_recommended_actions.png)

## Phase 7 — Interactive Streamlit dashboard

The dashboard contains five pages:

1. **Executive Overview** — commercial KPIs, trends, channels, countries, products and priority distribution.
2. **Database & Pipeline Explorer** — database model, integrity checks, leakage-safe windows and phase explanations.
3. **Customer Segments** — k-selection, segment profiles, PCA view and customer exploration.
4. **Churn Intelligence** — model comparison, limitations, confusion matrix, feature influence and risk explorer.
5. **Customer Prioritisation** — value-risk matrix, filters, actions and downloadable intervention list.

The dashboard reads committed reports and outputs. It therefore does **not** require a live PostgreSQL connection when deployed.

# Installation and execution

## 1. Create and activate an environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

## 2. Install dependencies

```bash
pip install -r requirements.txt
```

## 3. Configure PostgreSQL for pipeline execution

Copy `.env.example` to `.env` and provide local credentials:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=contoso
DB_USER=postgres
DB_PASSWORD=your_password
DB_SCHEMA=public
```

Never commit `.env`.

## 4. Run the analytical pipeline

```bash
python -m scripts.run_phase1_audit
python -m scripts.run_phase2_analysis
python -m scripts.run_phase3_features
python -m scripts.run_phase4_segmentation
python -m scripts.run_phase5_churn
python -m scripts.run_phase6_prioritization
python -m scripts.run_phase7_validation
```

Expected statuses:

```text
Phase 1: PASS
Phase 3: PASS
Phase 4: PASS
Phase 5: REVIEW  # model-quality warning, not execution failure
Phase 6: PASS
Phase 7: PASS
```

## 5. Launch the dashboard

```bash
streamlit run dashboard/app.py
```

## 6. Run tests

```bash
pytest -q
```

# Notebooks

The notebooks are intentionally explanatory companions rather than a second implementation of the pipeline:

- `01_data_understanding.ipynb` — executive metrics, trends, channels and countries.
- `02_customer_segmentation.ipynb` — k evaluation, segment profiles and interpretation.
- `03_churn_prediction.ipynb` — model metrics, feature influence and final priority outputs.

The production logic remains in `src/` and is executed through `scripts/`.

# Deployment

For Streamlit Community Cloud or another static app host:

1. Commit the repository, including `reports/`, `outputs/`, and dashboard code.
2. Do not commit `.env` or database credentials.
3. Set the entry point to `dashboard/app.py`.
4. Install from `requirements.txt`.

A hosted database is optional because the dashboard uses generated analytical artifacts. PostgreSQL is only required to reproduce Phases 1–3 from the original source.

# Testing and reproducibility

The test suite validates:

- One row per customer in the final output
- Valid probability and score ranges
- Valid priority tiers
- Reconciliation between segment profiles and customer scores
- Representative recommendation rules

The saved artifacts include:

- `models/customer_segmentation.joblib`
- `models/churn_model.joblib`
- `models/priority_scoring_config.json`

# Skills demonstrated

## SQL and PostgreSQL

- Relational modelling and table grain
- Primary and foreign-key validation
- Multi-table joins
- CTEs and window functions
- Conditional aggregation
- Percentiles and Pareto analysis
- Date-window design
- Multi-currency standardisation

## Python data science

- NumPy percentile and weighted scoring
- Pandas validation, transformation and merging
- Matplotlib diagnostics
- Plotly interactive visualisation
- Scikit-learn pipelines, preprocessing, K-Means, Logistic Regression and Random Forest
- Model persistence with Joblib
- Pytest validation
- Streamlit application design

## Data-science judgement

- Target-leakage prevention
- Cohort and snapshot design
- Handling class imbalance
- Avoiding misleading accuracy
- Separating clustering from supervised objectives
- Documenting a weak model honestly
- Combining model output with transparent business rules

# Resume-ready description

**Contoso Customer Intelligence & Retention System** — Built an end-to-end data science pipeline over a PostgreSQL retail warehouse containing 199K+ sales lines. Engineered leakage-safe RFM, profitability, channel and behavioural features using SQL CTEs and window functions; performed analysis with NumPy, Pandas and visualisations; developed K-Means customer segmentation and class-weighted churn baselines using scikit-learn; and created explainable customer-priority scores, retention recommendations and a five-page Streamlit dashboard.

# Interview talking points

- Why is `sales` treated as an order-line table rather than an order table?
- How were currencies converted before global revenue comparisons?
- How did the snapshot design prevent leakage?
- Why was a 12-month eligibility window used before a six-month outcome window?
- Why was `k=4` selected when `k=2` had a higher silhouette score?
- Why is 89% accuracy meaningless for this churn target?
- Why was Logistic Regression retained over Random Forest?
- Why does churn risk receive only 40% of the final priority score?
- What is the difference between a prediction model and a decision-support rule?
- What changes would be required before production deployment?

# Limitations and future improvements

- The Contoso data is synthetic and may not reflect real customer causality.
- The churn target has limited predictive signal and severe class imbalance.
- Campaign recommendations are rules, not estimated causal treatment effects.
- No campaign response or marketing-cost table is available.
- The project uses a single historical snapshot rather than rolling temporal backtests.

Strong next improvements would include:

1. Rolling-snapshot training and temporal cross-validation.
2. Better customer-contact and campaign-response features.
3. Calibrated probability models and lift-at-k evaluation.
4. Uplift modelling to estimate who benefits from an intervention.
5. MLflow or another model registry for production operations.
6. Scheduled pipeline execution and dashboard refresh.

---

This repository is designed so a reviewer can understand the full reasoning path—from relational data validation to business action—without needing to reverse-engineer a large production platform.
