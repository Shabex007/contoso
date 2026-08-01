from __future__ import annotations
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))
import plotly.express as px
import streamlit as st
from dashboard.components.charts import segment_bar
from dashboard.components.data import read_csv, image_path
from dashboard.components.ui import configure_page, hero, sidebar_about
configure_page("Customer Segments", "🧩"); sidebar_about(); hero("Customer Segments", "Explore the four behavioural groups produced by the K-Means customer segmentation pipeline.")
profiles=read_csv("reports/phase_4/segment_profiles.csv"); customers=read_csv("reports/phase_4/customer_segments.csv"); k_eval=read_csv("reports/phase_4/k_evaluation.csv")
st.plotly_chart(segment_bar(profiles), use_container_width=True)
cols=st.columns(4)
for col, row in zip(cols, profiles.sort_values("customers", ascending=False).itertuples()):
    col.metric(row.segment, f"{int(row.customers):,}", f"{row.customer_share_pct:.2f}% of cohort")
left,right=st.columns(2)
with left:
    st.subheader("Cluster selection evidence")
    st.plotly_chart(px.line(k_eval, x="k", y=["silhouette_score","davies_bouldin_score"], markers=True), use_container_width=True)
    st.caption("k=2 gave the strongest silhouette; k=4 was retained for more actionable business differentiation.")
with right:
    st.subheader("PCA view")
    st.image(image_path("reports/phase_4/figures/06_segment_pca.png"), use_container_width=True)
st.subheader("Segment profiles")
st.dataframe(profiles, use_container_width=True, hide_index=True)
st.subheader("Explore customers")
selected=st.multiselect("Segments", sorted(customers.segment.unique()), default=sorted(customers.segment.unique()))
country=st.multiselect("Countries", sorted(customers.country.dropna().unique()))
view=customers[customers.segment.isin(selected)]
if country: view=view[view.country.isin(country)]
st.dataframe(view[["customerkey","country","segment","recency_days","frequency","monetary_value_usd","total_profit_usd","churned"]], use_container_width=True, hide_index=True)
