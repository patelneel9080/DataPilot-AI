import streamlit as st
import pandas as pd
from core.quality_scorer import health_issues, quality_score
from core.data_cleaner import clean_dataframe


def render():
    st.title("Data Health")
    df = st.session_state.get("df")
    if df is None:
        st.info("Upload a dataset first.")
        return
    target = st.session_state.get("target")
    issues = health_issues(df, target)
    st.session_state["issues"] = issues
    left, right = st.columns([1, 3])
    with left:
        st.metric("Quality score", f"{quality_score(df):.1f}/100")
    with right:
        st.metric("Detected findings", len(issues))
    if issues:
        issue_df = pd.DataFrame(issues)
        st.dataframe(issue_df, use_container_width=True)
    else:
        st.success("No issues detected by the built-in rules.")
    st.divider()
    st.subheader("Cleaning workspace")
    operations = {}
    operations["remove_duplicates"] = st.checkbox("Remove duplicate records")
    drop = st.multiselect("Drop selected columns", df.columns)
    operations["drop_columns"] = drop
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    categorical_cols = [c for c in df.columns if c not in numeric_cols]
    numeric_fills, categorical_fills = {}, {}
    fill_numeric = st.multiselect("Numerical columns to fill", numeric_cols)
    for col in fill_numeric:
        method = st.selectbox(f"{col}: numerical fill", ["mean", "median"], key=f"fill_num_{col}")
        numeric_fills[col] = method
    custom_numeric = st.multiselect("Numerical columns with custom fill", numeric_cols)
    for col in custom_numeric:
        value = st.number_input(f"{col}: custom value", value=0.0, key=f"custom_num_{col}")
        numeric_fills[col] = f"custom:{value}"
    fill_categorical = st.multiselect("Categorical columns to fill", categorical_cols)
    for col in fill_categorical:
        method = st.selectbox(f"{col}: categorical fill", ["mode", "custom"], key=f"fill_cat_{col}")
        if method == "custom":
            value = st.text_input(f"{col}: custom value", key=f"custom_cat_{col}")
            categorical_fills[col] = f"custom:{value}"
        else:
            categorical_fills[col] = "mode"
    operations["numeric_fills"] = numeric_fills
    operations["categorical_fills"] = categorical_fills
    conversions = {}
    convert_cols = st.multiselect("Convert selected column types", df.columns)
    for col in convert_cols:
        dtype = st.selectbox(f"{col}: type", ["numeric", "categorical", "datetime", "boolean"], key=f"dtype_{col}")
        conversions[col] = dtype
    operations["conversions"] = conversions
    infinite_cols = [c for c in numeric_cols if df[c].isin([float("inf"), float("-inf")]).any()]
    operations["replace_infinite"] = st.multiselect("Replace infinite values with missing", infinite_cols)
    if st.button("Apply cleaning", type="primary", use_container_width=True):
        cleaned = clean_dataframe(df, operations)
        st.session_state["cleaned_df"] = cleaned
        st.success(f"Cleaned copy created: {len(cleaned):,} rows x {len(cleaned.columns):,} columns")
    cleaned = st.session_state.get("cleaned_df")
    if cleaned is not None:
        st.subheader("Cleaned dataset preview")
        st.dataframe(cleaned.head(100), use_container_width=True)
        csv = cleaned.to_csv(index=False).encode("utf-8")
        st.download_button("Download cleaned CSV", csv, file_name="datapilot_cleaned.csv",
                           mime="text/csv", use_container_width=True)
