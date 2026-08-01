from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import plotly.express as px
import streamlit as st

from dashboard.components.charts import priority_bar, revenue_trend
from dashboard.components.data import currency, read_csv
from dashboard.components.ui import configure_page, hero, sidebar_about

configure_page("Executive Overview", "📈")
sidebar_about()
hero(
    "Executive Overview",
    "A decision-focused view of Contoso's commercial performance, customer portfolio, and retention priorities.",
)

summary = read_csv("reports/phase_2/executive_summary.csv").iloc[0]
yearly = read_csv("reports/phase_2/yearly_performance.csv")
channels = read_csv("reports/phase_2/channel_performance.csv")
priority = read_csv("reports/phase_6/priority_summary.csv")
countries = read_csv("reports/phase_2/country_performance.csv")
categories = read_csv("reports/phase_2/category_performance.csv")

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Revenue", currency(summary.revenue_usd))
c2.metric("Profit", currency(summary.profit_usd))
c3.metric("Profit margin", f"{summary.profit_margin_pct:.2f}%")
c4.metric("Orders", f"{int(summary.total_orders):,}")
c5.metric("Purchasing customers", f"{int(summary.purchasing_customers):,}")

left, right = st.columns([1.55, 1])
with left:
    st.subheader("Revenue and profit over time")
    st.plotly_chart(revenue_trend(yearly), use_container_width=True)
    st.caption("2024 is year-to-date through April 20 and should not be compared as a complete year.")
with right:
    st.subheader("Prioritised customer portfolio")
    st.plotly_chart(priority_bar(priority), use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Channel performance")
    fig = px.bar(channels, x="channel", y="revenue_usd", text="revenue_share_pct", color="channel")
    fig.update_layout(showlegend=False, yaxis_title="Revenue (USD)", xaxis_title="")
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Top countries by revenue")
    top = countries.nlargest(8, "revenue_usd").sort_values("revenue_usd")
    st.plotly_chart(px.bar(top, x="revenue_usd", y="country", orientation="h"), use_container_width=True)

st.subheader("Product category performance")
st.dataframe(
    categories.sort_values("revenue_usd", ascending=False),
    use_container_width=True,
    hide_index=True,
    column_config={
        "revenue_usd": st.column_config.NumberColumn("Revenue", format="$%.2f"),
        "profit_usd": st.column_config.NumberColumn("Profit", format="$%.2f"),
        "revenue_share_pct": st.column_config.ProgressColumn("Revenue share", min_value=0, max_value=100, format="%.2f%%"),
    },
)
