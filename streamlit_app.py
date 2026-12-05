import streamlit as st

st.set_page_config(
    page_title="DataPilot AI",
    page_icon="DP",
    layout="wide",
    initial_sidebar_state="expanded",
)

from components.sidebar import render_sidebar
from core.data_loader import load_dataset, excel_sheet_names
from app_pages import overview, data_health, explore, ml_lab, insights, reports


st.markdown("""
<style>
:root { --navy: #0b1220; --panel: #111827; --accent: #38bdf8; }
.stApp { background: #0b1120; }
[data-testid="stSidebar"] { background: #111827; border-right: 1px solid #1f2937; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #aeb8c7; }
[data-testid="stMetric"] {
  background: #111827;
  border: 1px solid #202a3a;
  border-radius: 10px;
  padding: 14px;
  box-shadow: none;
}
[data-testid="stMetricLabel"] { color: #96a0b4; }
[data-testid="stMetricValue"] { color: #f8fafc; font-size: 1.55rem; }
.stButton>button, .stDownloadButton>button {
  border-radius: 8px;
  border: 1px solid #334155;
  background: #172033;
  color: #f8fafc;
}
.stButton>button[kind="primary"], .stDownloadButton>button[kind="primary"] {
  background: #2563eb;
  border-color: #2563eb;
}
.block-container { padding-top: 1.5rem; padding-bottom: 2.5rem; max-width: 1180px; }
h1, h2, h3 { letter-spacing: -0.02em; }
[data-testid="stDataFrame"] { border: 1px solid #202a3a; border-radius: 8px; }
.creator-credit {
  position: fixed; bottom: 14px; left: 18px; z-index: 999;
  color: #8792a5; font-size: 12px; font-weight: 500;
}
.creator-credit span { color: #60a5fa; }
</style>
""", unsafe_allow_html=True)

render_sidebar()
st.markdown('<div class="creator-credit">Made by <span>Raj Wagh</span></div>', unsafe_allow_html=True)

pending = st.session_state.get("pending_upload")
if pending is not None and st.session_state.get("df") is None:
    sheet_name = None
    if pending.name.lower().endswith((".xlsx", ".xls")):
        try:
            sheets = excel_sheet_names(pending)
            sheet_name = st.sidebar.selectbox("Excel sheet", sheets)
        except Exception as exc:
            st.sidebar.error(f"Could not inspect Excel workbook: {exc}")
    if st.sidebar.button("Load dataset", type="primary", use_container_width=True):
        try:
            df = load_dataset(pending, sheet_name)
            st.session_state["original_df"] = df.copy()
            st.session_state["df"] = df
            st.session_state["cleaned_df"] = None
            st.session_state["pending_upload"] = None
            st.sidebar.success("Dataset loaded.")
            st.rerun()
        except Exception as exc:
            st.sidebar.error(str(exc))


pages = [
    st.Page(overview.render, title="Overview", icon=":material/dashboard:", url_path="overview", default=True),
    st.Page(data_health.render, title="Data Health", icon=":material/health_and_safety:", url_path="data-health"),
    st.Page(explore.render, title="Explore", icon=":material/analytics:", url_path="explore"),
    st.Page(ml_lab.render, title="ML Lab", icon=":material/model_training:", url_path="ml-lab"),
    st.Page(insights.render, title="Insights", icon=":material/lightbulb:", url_path="insights"),
    st.Page(reports.render, title="Reports", icon=":material/description:", url_path="reports"),
]

navigation = st.navigation(pages)
navigation.run()
