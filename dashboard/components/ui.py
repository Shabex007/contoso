from __future__ import annotations

import streamlit as st


def configure_page(title: str, icon: str = "📊") -> None:
    st.set_page_config(
        page_title=f"{title} | Contoso Intelligence",
        page_icon=icon,
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(
        """
        <style>
        .block-container {padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1500px;}
        [data-testid="stMetric"] {background: rgba(127,127,127,.06); border: 1px solid rgba(127,127,127,.18); padding: 1rem; border-radius: 14px;}
        [data-testid="stSidebar"] {border-right: 1px solid rgba(127,127,127,.15);}
        .hero {padding: 1.3rem 1.5rem; border-radius: 18px; background: linear-gradient(120deg, rgba(14,100,209,.20), rgba(54,162,235,.08)); border: 1px solid rgba(14,100,209,.28); margin-bottom: 1rem;}
        .hero h1 {margin: 0; font-size: 2.25rem;}
        .hero p {margin: .5rem 0 0 0; opacity: .82; font-size: 1.05rem;}
        .note {padding: .9rem 1rem; border-left: 4px solid #0E64D1; background: rgba(14,100,209,.08); border-radius: 8px;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def hero(title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def sidebar_about() -> None:
    st.sidebar.markdown("### Contoso Intelligence")
    st.sidebar.caption("PostgreSQL → SQL analytics → features → segmentation → churn → prioritisation")
    st.sidebar.divider()
    st.sidebar.markdown("**Portfolio status**")
    st.sidebar.success("Pipeline complete")
    st.sidebar.caption("The dashboard reads committed analytical artifacts and does not require a live database connection.")
