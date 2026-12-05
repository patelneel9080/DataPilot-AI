import streamlit as st
import pandas as pd
from core.insight_engine import generate_insights


def render():
    st.title("Insights")
    df = st.session_state.get("df")
    if df is None:
        st.info("Upload a dataset first.")
        return
    target = st.session_state.get("target")
    insights = generate_insights(df, target, st.session_state.get("ml_result"))
    st.session_state["insights"] = insights
    if not insights:
        st.success("No notable rules were triggered. This is an evidence-based result, not a claim that every pattern is absent.")
    for index, item in enumerate(insights):
        severity = item["severity"]
        icon = "🔴" if severity == "High" else "🟡" if severity == "Medium" else "🔵"
        with st.container(border=True, key=f"insight_card_{index}"):
            st.markdown(f"**{icon} {item['title']}**")
            st.write(item["explanation"])
            st.caption(f"Evidence: {item['evidence']}")
            st.write(f"**Suggested next step:** {item['next_step']}")
