from __future__ import annotations
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
import plotly.express as px
import streamlit as st
from dashboard.components.data import read_csv, read_json, image_path
from dashboard.components.ui import configure_page, hero, sidebar_about
configure_page("Churn Intelligence","⚠️"); sidebar_about(); hero("Churn Intelligence", "Evaluate the experimental churn baseline honestly, including imbalance, thresholding, diagnostics, and customer risk scores.")
report=read_json("reports/phase_5/churn_model_report.json"); models=read_csv("reports/phase_5/model_comparison.csv"); importance=read_csv("reports/phase_5/feature_importance.csv"); scores=read_csv("reports/phase_5/customer_churn_scores.csv")
st.warning("The selected churn model is an experimental baseline. ROC-AUC is below 0.60, so probability scores should be treated as one signal—not a production decision by themselves.")
selected_info = report.get("selected_model", {})
selected = selected_info.get("name", "logistic_regression") if isinstance(selected_info, dict) else str(selected_info)
row=models.loc[models.model==selected].iloc[0]
c1,c2,c3,c4=st.columns(4)
c1.metric("Selected model", selected.replace("_"," ").title()); c2.metric("ROC-AUC",f"{row.roc_auc:.3f}"); c3.metric("Balanced accuracy",f"{row.balanced_accuracy:.3f}"); c4.metric("F1 score",f"{row.f1_score:.3f}")
left,right=st.columns(2)
with left:
    st.subheader("Model comparison")
    melted=models.melt(id_vars="model", value_vars=["roc_auc","balanced_accuracy","precision","recall","f1_score"], var_name="metric", value_name="score")
    st.plotly_chart(px.bar(melted,x="metric",y="score",color="model",barmode="group"),use_container_width=True)
with right:
    st.subheader("Confusion matrix")
    st.image(image_path("reports/phase_5/figures/04_confusion_matrix.png"),use_container_width=True)
st.subheader("Most influential features")
top=importance.nlargest(15,"absolute_value").sort_values("absolute_value")
st.plotly_chart(px.bar(top,x="absolute_value",y="feature",orientation="h",color="value"),use_container_width=True)
st.subheader("Customer risk explorer")
fig=px.histogram(scores,x="churn_probability",color="risk_tier",nbins=40)
st.plotly_chart(fig,use_container_width=True)
risk=st.multiselect("Risk tiers",sorted(scores.risk_tier.unique()),default=sorted(scores.risk_tier.unique()))
st.dataframe(scores[scores.risk_tier.isin(risk)].sort_values("churn_probability",ascending=False),use_container_width=True,hide_index=True)
