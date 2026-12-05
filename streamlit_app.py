import streamlit as st

st.set_page_config(
    page_title="DataPilot AI",
    page_icon="DP",
    layout="wide",
    initial_sidebar_state="expanded",
)

from components.sidebar import render_sidebar
from core.data_loader import load_dataset, excel_sheet_names
from core.theme import apply_plotly_theme
from app_pages import overview, data_health, explore, ml_lab, insights, reports


theme_mode = st.session_state.get("theme_mode", "System")

st.markdown("""
<style>
:root {
  --ink: #171717;
  --muted: #737373;
  --line: #e5e5e5;
  --surface: #ffffff;
  --subtle: #f5f5f5;
  --sidebar: #fafafa;
  --button: #ffffff;
  --button-hover: #f5f5f5;
  --primary-bg: #171717;
  --primary-fg: #ffffff;
  color-scheme: light;
}
.stApp { background: var(--surface); color: var(--ink); }
header[data-testid="stHeader"] { background: var(--surface); }
[data-testid="stSidebar"] {
  background: var(--sidebar);
  border-right: 1px solid var(--line);
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: var(--muted); }
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: .75rem; }
[data-testid="stMetric"] {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 14px 16px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, .025);
}
[data-testid="stMetricLabel"] { color: var(--muted); }
[data-testid="stMetricValue"] { color: var(--ink); font-size: 1.55rem; }
.stButton>button, .stDownloadButton>button {
  border-radius: 7px;
  border: 1px solid var(--line);
  background: var(--button);
  color: var(--ink);
  transition: background .15s ease, border-color .15s ease;
}
.stButton>button[kind="primary"], .stDownloadButton>button[kind="primary"] {
  background: var(--primary-bg);
  border-color: var(--primary-bg);
  color: var(--primary-fg);
}
.stButton>button:hover, .stDownloadButton>button:hover {
  border-color: var(--muted);
  background: var(--button-hover);
}
.stButton>button[kind="primary"]:hover { opacity: .84; color: var(--primary-fg); }
.block-container { padding-top: 1.6rem; padding-bottom: 2.5rem; max-width: 1180px; }
h1, h2, h3 { letter-spacing: -0.035em; color: var(--ink); }
h1 { font-weight: 650; }
[data-testid="stDataFrame"] { border: 1px solid var(--line); border-radius: 8px; }
[data-testid="stAlert"] {
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--subtle);
  color: var(--ink);
}
[data-testid="stAlert"] svg { filter: grayscale(1); }
[data-baseweb="select"] > div, input, textarea {
  background-color: var(--surface);
  color: var(--ink);
  border-color: var(--line);
}
.js-plotly-plot .plotly text { fill: var(--ink) !important; }
.js-plotly-plot .plotly .gridlayer path,
.js-plotly-plot .plotly .zerolinelayer path { stroke: var(--line) !important; }
hr { border-color: var(--line); }
</style>
""", unsafe_allow_html=True)

if theme_mode == "Black":
    st.markdown("""
    <style>
    :root {
      --ink: #f5f5f5; --muted: #a3a3a3; --line: #333333;
      --surface: #111111; --subtle: #1b1b1b; --sidebar: #0a0a0a;
      --button: #171717; --button-hover: #262626;
      --primary-bg: #f5f5f5; --primary-fg: #111111;
      color-scheme: dark;
    }
    </style>
    """, unsafe_allow_html=True)
elif theme_mode == "System":
    st.markdown("""
    <style>
    :root { color-scheme: light dark; }
    @media (prefers-color-scheme: dark) {
      :root {
        --ink: #f5f5f5; --muted: #a3a3a3; --line: #333333;
        --surface: #111111; --subtle: #1b1b1b; --sidebar: #0a0a0a;
        --button: #171717; --button-hover: #262626;
        --primary-bg: #f5f5f5; --primary-fg: #111111;
      }
    }
    </style>
    """, unsafe_allow_html=True)

render_sidebar()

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
