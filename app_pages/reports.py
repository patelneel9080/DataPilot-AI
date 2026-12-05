import streamlit as st
from core.data_profiler import profile_dataframe
from core.quality_scorer import health_issues
from core.insight_engine import generate_insights
from core.report_generator import generate_pdf_report


def render():
    st.title("Reports")
    df = st.session_state.get("df")
    if df is None:
        st.info("Upload a dataset and complete at least one analysis before generating a report.")
        return
    target = st.session_state.get("target")
    issues = health_issues(df, target)
    insights = generate_insights(df, target, st.session_state.get("ml_result"))
    st.success("Report sections will include only analyses derived from the uploaded data.")
    if st.button("Generate PDF report", type="primary", use_container_width=True):
        with st.spinner("Generating professional PDF report..."):
            try:
                pdf = generate_pdf_report(
                    df,
                    issues,
                    insights,
                    ml_result=st.session_state.get("ml_result"),
                    profile=profile_dataframe(df),
                )
                st.session_state["report_pdf"] = pdf.getvalue()
                st.success("PDF report generated.")
            except Exception as exc:
                st.error(f"PDF generation failed: {exc}")
    if st.session_state.get("report_pdf"):
        st.download_button("Download PDF report", st.session_state["report_pdf"],
                           file_name="datapilot_report.pdf", mime="application/pdf",
                           use_container_width=True)
    cleaned = st.session_state.get("cleaned_df")
    if cleaned is not None:
        st.download_button("Download cleaned CSV", cleaned.to_csv(index=False).encode("utf-8"),
                           file_name="datapilot_cleaned.csv", mime="text/csv",
                           use_container_width=True)
