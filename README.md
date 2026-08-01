# Contoso Customer Intelligence and Retention System

A clean, end-to-end data science portfolio project built on PostgreSQL retail transactions.

## Completed phases

1. **Database audit** — schema, key integrity, dates, currencies, channels, and numeric quality.
2. **Business SQL analysis** — revenue, profit, products, stores, channels, customers, and delivery.
3. **Customer feature engineering** — leakage-safe RFM, behavioural, profitability, and churn features.
4. **Exploratory analysis and segmentation** — K-Means evaluation, four business segments, profiles, figures, and a reusable model.

## Run the project

```bash
python -m scripts.run_phase1_audit
python -m scripts.run_phase2_analysis
python -m scripts.run_phase3_features
python -m scripts.run_phase4_segmentation
```

Phase reports are stored under `reports/phase_<number>/`. Reusable Python logic is in `src/`, while executable entry points are in `scripts/`.

## Phase 4 outputs

- `reports/phase_4/customer_segments.csv`
- `reports/phase_4/segment_profiles.csv`
- `reports/phase_4/k_evaluation.csv`
- `reports/phase_4/eda_summary.csv`
- `reports/phase_4/segmentation_report.md`
- `reports/phase_4/segmentation_report.json`
- `reports/phase_4/figures/`
- `models/customer_segmentation.joblib`
