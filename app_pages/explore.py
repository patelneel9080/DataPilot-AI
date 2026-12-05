import streamlit as st
import pandas as pd
import numpy as np
from core.visualization import make_chart
from core.data_profiler import descriptive_stats


def render():
    st.title("Explore")
    df = st.session_state.get("df")
    if df is None:
        st.info("Upload a dataset first.")
        return
    chart_type = st.selectbox("Chart type", [
        "Histogram", "Bar", "Line", "Scatter", "Box", "Violin",
        "Correlation heatmap", "Pie"
    ])
    cols = ["None"] + df.columns.tolist()
    c1, c2, c3, c4 = st.columns(4)
    x = c1.selectbox("X-axis", cols)
    y = c2.selectbox("Y-axis", cols)
    category = c3.selectbox("Category", cols)
    aggregation = c4.selectbox("Aggregation", ["count", "sum", "mean", "median"])
    try:
        fig, sampled = make_chart(df, chart_type,
                                  None if x == "None" else x,
                                  None if y == "None" else y,
                                  None if category == "None" else category,
                                  aggregation,
                                  st.session_state.get("theme_mode", "System"))
        st.plotly_chart(fig, use_container_width=True)
    except Exception as exc:
        st.error(f"The chart could not be created: {exc}")
        sampled = False
    if sampled:
        st.caption("Visualization uses a reproducible random sample of 30,000 rows; statistics below use the full dataset.")
    st.divider()
    left, right = st.columns(2)
    with left:
        st.subheader("Descriptive statistics")
        selected = st.selectbox("Column", df.columns, key="describe_col")
        st.write(descriptive_stats(df[selected]))
    with right:
        st.subheader("Value counts")
        count_col = st.selectbox("Column", df.columns, key="count_col")
        st.dataframe(df[count_col].value_counts(dropna=False).head(100).rename_axis("value").reset_index(name="count"),
                     use_container_width=True)
