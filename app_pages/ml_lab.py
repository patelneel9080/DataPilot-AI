import streamlit as st
import pandas as pd
import plotly.express as px
from core.ml_engine import suggest_problem_type, train_models, feature_importance
from utils.validators import validate_target


def render():
    st.title("Machine Learning Lab")
    df = st.session_state.get("df")
    if df is None:
        st.info("Upload a dataset first.")
        return
    target = st.selectbox("Target column", [""] + df.columns.tolist())
    if target:
        suggested = suggest_problem_type(df, target)
        st.info(f"Suggested problem type: **{suggested}**")
    else:
        suggested = "Classification"
    problem_type = st.radio("Problem type", ["Classification", "Regression"],
                            index=0 if suggested == "Classification" else 1,
                            horizontal=True)
    available_features = [c for c in df.columns if c != target]
    features = st.multiselect("Feature columns", available_features)
    c1, c2, c3 = st.columns(3)
    test_size = c1.slider("Test size", 0.10, 0.40, 0.25, 0.05)
    seed = c2.number_input("Random seed", 0, 9999, 42)
    cv = c3.selectbox("Cross-validation folds", [0, 2, 3, 5, 10], index=3)
    st.warning("Ordinary random splitting may be inappropriate for time series or ordered observations. Use time-aware validation for such data.")
    if problem_type == "Classification":
        choices = ["Logistic Regression", "Decision Tree", "Random Forest", "K-Nearest Neighbors",
                   "Support Vector Machine", "Dummy baseline"]
    else:
        choices = ["Linear Regression", "Decision Tree Regressor", "Random Forest Regressor",
                   "K-Nearest Neighbors Regressor", "Dummy baseline"]
    algorithms = st.multiselect("Algorithms", choices, default=choices)
    metric_options = (["accuracy", "precision", "recall", "f1", "roc_auc"] if problem_type == "Classification"
                      else ["mae", "mse", "rmse", "r2"])
    best_metric = st.selectbox("Best-model selection metric",
                               metric_options, index=0 if problem_type == "Classification" else 3)
    if st.button("Train and compare models", type="primary", use_container_width=True):
        error = validate_target(df, target)
        if error:
            st.error(error)
        elif not features:
            st.error("Select at least one feature column.")
        elif not algorithms:
            st.error("Select at least one algorithm.")
        else:
            with st.spinner("Training reproducible model pipelines..."):
                try:
                    result = train_models(df, target, features, problem_type, test_size,
                                          int(seed), algorithms, int(cv))
                    st.session_state["ml_result"] = result
                    st.session_state["target"] = target
                    st.success("Model comparison completed.")
                except Exception as exc:
                    st.error(f"Training could not be completed: {exc}")
    result = st.session_state.get("ml_result")
    if result:
        comparison = result["comparison"]
        st.subheader("Model comparison")
        st.dataframe(comparison, use_container_width=True)
        valid = comparison.dropna(subset=[best_metric]) if best_metric in comparison.columns else pd.DataFrame()
        if not valid.empty:
            if best_metric in {"mae", "mse", "rmse"}:
                best_row = valid.loc[valid[best_metric].idxmin()]
            else:
                best_row = valid.loc[valid[best_metric].idxmax()]
            st.success(f"Best model by {best_metric}: **{best_row['model']}**")
            best_name = best_row["model"]
            best_result = result["results"].get(best_name, {})
            if "predictions" in best_result:
                if result["problem_type"] == "Regression":
                    plot_df = pd.DataFrame({"Actual": result["y_test"], "Predicted": best_result["predictions"]})
                    fig = px.scatter(plot_df, x="Actual", y="Predicted")
                    fig.add_shape(type="line", x0=plot_df["Actual"].min(), y0=plot_df["Actual"].min(),
                                  x1=plot_df["Actual"].max(), y1=plot_df["Actual"].max(),
                                  line=dict(dash="dash", color="#737373"))
                    fig.update_traces(marker_color="#171717")
                    fig.update_layout(template="plotly_white", paper_bgcolor="rgba(0,0,0,0)",
                                      font=dict(color="#171717"))
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    cm = best_result["confusion_matrix"]
                    if cm is not None:
                        fig = px.imshow(cm, text_auto=True, labels={"x": "Predicted", "y": "Actual"},
                                        title="Confusion matrix", color_continuous_scale="Greys")
                        fig.update_layout(template="plotly_white",
                                          paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#171717"))
                        st.plotly_chart(fig, use_container_width=True)
            importance = feature_importance(best_result)
            if not importance.empty:
                st.subheader("Feature importance")
                st.caption("For tree and linear models; preprocessing-generated names are shown.")
                fig = px.bar(importance.head(15), x="importance", y="feature", orientation="h",
                             color_discrete_sequence=["#404040"])
                fig.update_layout(template="plotly_white", yaxis={"categoryorder": "total ascending"},
                                  paper_bgcolor="rgba(0,0,0,0)", font=dict(color="#171717"))
                st.plotly_chart(fig, use_container_width=True)
            st.caption("Held-out test performance is an estimate for this dataset, not a guarantee of real-world performance.")
