from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

PRIORITY_ORDER = ["Critical", "High", "Medium", "Low"]
SEGMENT_ORDER = ["Champions", "Promising", "At Risk", "Low Engagement"]


def revenue_trend(df: pd.DataFrame) -> go.Figure:
    fig = px.line(df, x="year", y=["revenue_usd", "profit_usd"], markers=True)
    fig.update_layout(legend_title_text="Metric", yaxis_title="USD", xaxis_title="Year")
    return fig


def priority_bar(df: pd.DataFrame) -> go.Figure:
    work = df.copy()
    work["priority_tier"] = pd.Categorical(work["priority_tier"], PRIORITY_ORDER, ordered=True)
    work = work.sort_values("priority_tier")
    return px.bar(work, x="priority_tier", y="customers", text="customer_share_pct", labels={"priority_tier": "Priority", "customers": "Customers"})


def segment_bar(df: pd.DataFrame) -> go.Figure:
    work = df.copy()
    work["segment"] = pd.Categorical(work["segment"], SEGMENT_ORDER, ordered=True)
    work = work.sort_values("segment")
    return px.bar(work, x="segment", y="customers", text="customer_share_pct", labels={"customers": "Customers"})


def value_risk_scatter(df: pd.DataFrame) -> go.Figure:
    sample = df.sample(min(5000, len(df)), random_state=42) if len(df) > 5000 else df
    fig = px.scatter(
        sample,
        x="customer_value_score",
        y="churn_risk_score",
        color="priority_tier",
        symbol="segment",
        hover_data=["customerkey", "country", "priority_score", "recommended_action"],
        category_orders={"priority_tier": PRIORITY_ORDER},
        opacity=.65,
    )
    fig.update_layout(xaxis_title="Customer value score", yaxis_title="Churn-risk percentile")
    return fig
