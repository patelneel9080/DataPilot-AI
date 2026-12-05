import streamlit as st
import plotly.express as px
from core.data_profiler import profile_dataframe
from core.quality_scorer import quality_score
from utils.formatters import format_bytes


def render():
    st.title("Overview")
    st.caption("A real-time snapshot of the uploaded dataset")
    df = st.session_state.get("df")
    if df is None:
        st.info("Upload a CSV or Excel dataset from the sidebar to begin.")
        st.markdown("### What you can do")
        c1, c2, c3 = st.columns(3)
        c1.markdown("**Understand**\n\nProfile data quality and detect issues.")
        c2.markdown("**Explore**\n\nCreate charts and analyze distributions.")
        c3.markdown("**Predict**\n\nCompare explainable machine learning models.")
        return
    profile = profile_dataframe(df)
    score = quality_score(df)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Rows", f"{profile['rows']:,}")
    m2.metric("Columns", f"{profile['columns']:,}")
    m3.metric("Missing cells", f"{profile['missing_cells']:,}")
    m4.metric("Duplicate rows", f"{profile['duplicate_rows']:,}")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Numerical", profile["numeric_columns"])
    m2.metric("Categorical", profile["categorical_columns"])
    m3.metric("Memory", format_bytes(profile["memory_bytes"]))
    m4.metric("Quality score", f"{score:.1f}/100")
    st.divider()
    left, right = st.columns([1.35, 1])
    with left:
        st.subheader("Dataset preview")
        st.dataframe(df.head(100), use_container_width=True)
    with right:
        st.subheader("Data type distribution")
        dtype_df = profile["dtypes"].rename_axis("type").reset_index(name="count")
        fig = px.pie(dtype_df, names="type", values="count", hole=.62,
                     color_discrete_sequence=["#171717", "#525252", "#a3a3a3", "#d4d4d4"])
        fig.update_layout(template="plotly_white", paper_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="#171717"))
        st.plotly_chart(fig, use_container_width=True)
    st.subheader("Missing values")
    if not profile["missing_by_column"].empty:
        missing_df = profile["missing_by_column"].rename_axis("column").reset_index(name="missing")
        fig = px.bar(missing_df, x="column", y="missing", color_discrete_sequence=["#404040"])
        fig.update_layout(template="plotly_white", paper_bgcolor="rgba(0,0,0,0)",
                          font=dict(color="#171717"))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.success("No missing values detected.")
    if st.checkbox("Show column names and data types"):
        st.dataframe(df.dtypes.rename("Data type").rename_axis("Column").reset_index(), use_container_width=True)
