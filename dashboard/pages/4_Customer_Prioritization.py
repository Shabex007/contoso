from __future__ import annotations
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
import plotly.express as px
import streamlit as st 
from dashboard.components.charts import priority_bar,value_risk_scatter
from dashboard.components.data import read_csv,currency
from dashboard.components.ui import configure_page,hero,sidebar_about
configure_page("Customer Prioritisation","🎯"); sidebar_about(); hero("Customer Prioritisation", "Turn analytical signals into an explainable, downloadable retention action list.")
data=read_csv("reports/phase_6/customer_priority_scores.csv"); summary=read_csv("reports/phase_6/priority_summary.csv"); actions=read_csv("reports/phase_6/segment_action_summary.csv")
c1,c2,c3,c4=st.columns(4)
c1.metric("Prioritised customers",f"{len(data):,}"); c2.metric("Critical",f"{(data.priority_tier=='Critical').sum():,}"); c3.metric("High",f"{(data.priority_tier=='High').sum():,}"); c4.metric("Critical + High revenue",currency(data[data.priority_tier.isin(['Critical','High'])].monetary_value_usd.sum()))
left,right=st.columns([1,1.5])
with left: st.plotly_chart(priority_bar(summary),use_container_width=True)
with right: st.plotly_chart(value_risk_scatter(data),use_container_width=True)
st.subheader("Recommended action portfolio")
action_counts=data.recommended_action.value_counts().rename_axis("action").reset_index(name="customers")
st.plotly_chart(px.bar(action_counts.sort_values("customers"),x="customers",y="action",orientation="h"),use_container_width=True)
st.subheader("Filter and export action list")
cols=st.columns(4)
priority=cols[0].multiselect("Priority",sorted(data.priority_tier.unique()),default=sorted(data.priority_tier.unique()))
segments=cols[1].multiselect("Segment",sorted(data.segment.unique()),default=sorted(data.segment.unique()))
countries=cols[2].multiselect("Country",sorted(data.country.dropna().unique()))
min_score=cols[3].slider("Minimum priority score",0,100,0)
view=data[data.priority_tier.isin(priority)&data.segment.isin(segments)&(data.priority_score>=min_score)]
if countries: view=view[view.country.isin(countries)]
view=view.sort_values("priority_score",ascending=False)
st.dataframe(
    view,
    use_container_width=True,
    hide_index=True,
    column_config={
        "priority_score": st.column_config.ProgressColumn(
            "Priority",
            min_value=0.0,
            max_value=100.0,
            format="%.2f",
        ),
        "churn_probability": st.column_config.NumberColumn(
            "Churn probability",
            format="%.3f",
            min_value=0.0,
            max_value=1.0,
        ),
    },
)
st.download_button("Download filtered action list",view.to_csv(index=False).encode("utf-8"),"contoso_customer_actions.csv","text/csv")
