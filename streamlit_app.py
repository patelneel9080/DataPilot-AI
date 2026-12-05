import streamlit as st

st.set_page_config(
    page_title="DataPilot AI",
    page_icon="DP",
    layout="wide",
    initial_sidebar_state="expanded",
)

from components.sidebar import render_settings_menu, render_sidebar_content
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
  --dataframe-filter: none;
  color-scheme: light;
}
[data-testid="stAppViewContainer"], .stApp {
  background: var(--surface) !important;
  color: var(--ink) !important;
}
header[data-testid="stHeader"] { background: var(--surface) !important; }
[data-testid="stSidebar"] {
  background: var(--sidebar) !important;
  border-right: 1px solid var(--line) !important;
  color: var(--ink) !important;
  height: 100vh !important;
  max-height: 100vh !important;
  overflow: hidden !important;
}
[data-testid="stSidebarContent"] {
  height: 100vh !important;
  max-height: 100vh !important;
  overflow: hidden !important;
}
[data-testid="stSidebarUserContent"] {
  height: calc(100vh - 3.5rem) !important;
  max-height: calc(100vh - 3.5rem) !important;
  overflow: hidden !important;
}
[data-testid="stSidebarUserContent"] > div > [data-testid="stVerticalBlock"] {
  display: flex !important;
  flex-direction: column !important;
  height: 100% !important;
  min-height: 0 !important;
  gap: .35rem !important;
}
[data-testid="stSidebarUserContent"] .st-key-sidebar_upload_panel {
  margin-top: 1rem !important;
  background: var(--sidebar);
  padding-top: .75rem;
  border-top: 1px solid var(--line);
}
[data-testid="stSidebarUserContent"] .st-key-sidebar_navigation {
  margin-top: 1rem !important;
}
.sidebar-brand-details {
  display: flex;
  flex-direction: column;
  gap: .15rem;
  margin-bottom: .75rem;
  font-size: .875rem;
  line-height: 1.35;
}
.sidebar-brand-details span { color: var(--muted) !important; }
[data-testid="stSidebarNav"] { overflow: visible !important; }
[data-testid="stSidebar"] a {
  color: var(--ink) !important;
}
[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"] {
  margin-bottom: .5rem !important;
}
[data-testid="stSidebar"] [data-testid="stIconMaterial"] {
  color: var(--muted) !important;
  -webkit-text-fill-color: var(--muted) !important;
}
[data-testid="stSidebar"] a[aria-current="page"] [data-testid="stIconMaterial"] {
  color: var(--ink) !important;
  -webkit-text-fill-color: var(--ink) !important;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {
  color: var(--ink) !important;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2 {
  font-size: 1.5rem !important;
  line-height: 1.2 !important;
  margin: 0 !important;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
  color: var(--muted) !important;
}
[data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] h1,
[data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] h2,
[data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] h3,
[data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] h4,
[data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] p,
[data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] li,
[data-testid="stWidgetLabel"] p {
  color: var(--ink) !important;
}
[data-testid="stCaptionContainer"] { color: var(--muted) !important; }
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: .75rem; }
[data-testid="stMetric"] {
  background: var(--surface) !important;
  border: 1px solid var(--line) !important;
  border-radius: 8px;
  padding: 14px 16px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, .025);
}
[data-testid="stMetricLabel"] { color: var(--muted); }
[data-testid="stMetricValue"] { color: var(--ink) !important; font-size: 1.55rem; }
[data-testid="stVerticalBlock"][class*="st-key-insight_card_"] {
  background-color: var(--surface) !important;
  border: 1px solid var(--line) !important;
  border-radius: 8px !important;
}
.stButton>button, .stDownloadButton>button {
  border-radius: 7px;
  border: 1px solid var(--line);
  background: var(--button) !important;
  color: var(--ink) !important;
  transition: background .15s ease, border-color .15s ease;
}
.stButton>button[kind="primary"],
.stDownloadButton>button[kind="primary"],
[data-testid="stBaseButton-primary"] {
  background: var(--primary-bg) !important;
  border-color: var(--primary-bg) !important;
  color: var(--primary-fg) !important;
}
.stButton>button:hover, .stDownloadButton>button:hover {
  border-color: var(--muted);
  background: var(--button-hover);
}
[data-testid="stBaseButton-primary"]:hover {
  background: var(--primary-bg) !important;
  filter: brightness(.9);
}
[data-testid="stBaseButton-primary"],
[data-testid="stBaseButton-primary"] * {
  color: var(--primary-fg) !important;
  -webkit-text-fill-color: var(--primary-fg) !important;
}
.block-container { padding-top: .2rem; padding-bottom: 2rem; max-width: 1180px; }
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3 {
  letter-spacing: -0.035em;
  color: var(--ink) !important;
}
h1 { font-weight: 650; }
[data-testid="stDataFrame"] { border: 1px solid var(--line); border-radius: 8px; }
[data-testid="stDataFrame"] .stDataFrameGlideDataEditor:not(.dvn-scroller) {
  filter: var(--dataframe-filter, none) !important;
}
[data-testid="stAlert"],
[data-testid="stAlertContainer"] {
  border: 1px solid var(--line);
  border-radius: 8px;
  background: var(--subtle) !important;
  color: var(--ink) !important;
}
[data-testid="stAlert"] svg { filter: grayscale(1); }
[data-testid="stAlertContainer"] [data-testid="stMarkdownContainer"] p {
  color: var(--ink) !important;
}
[data-testid="stSelectbox"] [role="group"],
[data-testid="stMultiSelect"] [role="group"] {
  background: var(--surface) !important;
  border-color: var(--line) !important;
  color: var(--ink) !important;
}
[data-testid="stSelectbox"] input[role="combobox"],
[data-testid="stMultiSelect"] input[role="combobox"] {
  background: transparent !important;
  color: var(--ink) !important;
}
[data-testid="stSelectbox"] [role="group"] button,
[data-testid="stMultiSelect"] [role="group"] button {
  background: transparent !important;
  color: var(--ink) !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div,
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
  background-color: var(--surface) !important;
  color: var(--ink) !important;
  border-color: var(--line) !important;
}
[data-testid="stNumberInput"] [data-baseweb="input"],
[data-testid="stNumberInput"] input {
  background-color: var(--surface) !important;
  color: var(--ink) !important;
  border-color: var(--line) !important;
}
[data-testid="stNumberInput"] [data-baseweb="input"] {
  border: 1px solid var(--line) !important;
  border-radius: 7px !important;
}
[data-testid="stNumberInput"] button {
  background-color: var(--button) !important;
  color: var(--ink) !important;
  border-color: var(--line) !important;
}
[data-testid="stRadio"],
[data-testid="stRadio"] label,
[data-testid="stCheckbox"] label {
  color: var(--ink) !important;
}
[data-testid="stRadio"] input,
[data-testid="stCheckbox"] input {
  accent-color: var(--primary-bg);
}
[data-testid="stSelectbox"] [data-baseweb="select"] span,
[data-testid="stMultiSelect"] [data-baseweb="select"] span {
  color: var(--ink) !important;
}
[data-baseweb="popover"], [data-baseweb="menu"], [role="listbox"] {
  background-color: var(--surface) !important;
  color: var(--ink) !important;
}
[role="option"] {
  background-color: var(--surface) !important;
  color: var(--ink) !important;
}
[data-testid="stFileUploaderDropzone"] {
  background-color: var(--subtle) !important;
  border-color: var(--line) !important;
  border-style: dashed !important;
  border-radius: 10px !important;
  min-height: 80px;
  padding: 10px !important;
}
[data-testid="stFileUploaderDropzoneInstructions"],
[data-testid="stFileUploaderDropzoneInstructions"] * {
  color: var(--muted) !important;
}
[data-testid="stFileUploader"] button {
  background-color: var(--primary-bg) !important;
  color: var(--primary-fg) !important;
  border-color: var(--primary-bg) !important;
  border-radius: 7px !important;
  font-weight: 600 !important;
  min-height: 36px;
  padding: 0 14px !important;
}
[data-testid="stFileUploader"] button *,
[data-testid="stFileUploader"] button [data-testid="stIconMaterial"] {
  color: var(--primary-fg) !important;
  -webkit-text-fill-color: var(--primary-fg) !important;
}
[data-testid="stFileChip"] {
  background-color: var(--subtle) !important;
  border: 1px solid var(--line) !important;
  border-radius: 8px !important;
}
[data-testid="stFileChipName"],
[data-testid="stFileChipName"] + div {
  color: var(--ink) !important;
  -webkit-text-fill-color: var(--ink) !important;
}
[data-testid="stFileUploader"] button[aria-label="Add files"] {
  display: none !important;
}
[data-testid="stSidebarUserContent"] .st-key-sidebar_upload_panel [data-testid="stBaseButton-primary"] {
  margin-top: .35rem !important;
}
[data-testid="stPopover"],
[role="dialog"] {
  background-color: var(--surface) !important;
  color: var(--ink) !important;
  border-color: var(--line) !important;
}
[data-testid="stMainMenuButton"],
[data-testid="stAppDeployButton"] {
  display: none !important;
}
[data-testid="stPopoverButton"] {
  min-width: 40px;
  min-height: 40px;
  border: 1px solid var(--line) !important;
  border-radius: 8px !important;
  background: var(--button) !important;
  color: var(--ink) !important;
}
[data-testid="stAppViewContainer"] .st-key-fixed_settings_menu {
  position: fixed !important;
  top: .5rem !important;
  right: 1.25rem !important;
  z-index: 1000000 !important;
  width: auto !important;
  height: auto !important;
  display: inline-flex !important;
  overflow: visible !important;
}
[data-testid="stPopoverButton"] [data-testid="stIconMaterial"] {
  color: var(--ink) !important;
  -webkit-text-fill-color: var(--ink) !important;
}
[data-testid="stSidebarHeader"] {
  min-height: 2.25rem !important;
  height: 2.25rem !important;
  margin-bottom: .25rem !important;
  position: relative !important;
}
[data-testid="stSidebarHeader"] [data-testid="stBaseButton-headerNoPadding"] {
  position: absolute !important;
  top: 4px !important;
  right: 0 !important;
  margin: 0 !important;
  visibility: visible !important;
  opacity: 1 !important;
  width: 28px !important;
  height: 28px !important;
  border: 1px solid var(--line) !important;
  border-radius: 6px !important;
  background: var(--subtle) !important;
  color: var(--muted) !important;
}
[data-testid="stSidebarHeader"] [data-testid="stIconMaterial"] {
  visibility: visible !important;
  opacity: 1 !important;
  color: var(--muted) !important;
  -webkit-text-fill-color: var(--muted) !important;
}
[data-testid="stExpandSidebarButton"] {
  width: 32px !important;
  height: 32px !important;
  border: 1px solid var(--line) !important;
  border-radius: 6px !important;
  background: var(--subtle) !important;
  color: var(--muted) !important;
}
[data-testid="stExpandSidebarButton"] [data-testid="stIconMaterial"] {
  color: var(--muted) !important;
  -webkit-text-fill-color: var(--muted) !important;
}
.js-plotly-plot .plotly text { fill: var(--ink) !important; }
.js-plotly-plot .plotly .hoverlayer .hovertext path {
  fill: var(--surface) !important;
  stroke: var(--line) !important;
}
.js-plotly-plot .plotly .hoverlayer .hovertext text,
.js-plotly-plot .plotly .hoverlayer .hovertext tspan {
  fill: var(--ink) !important;
}
.js-plotly-plot .plotly .gridlayer path,
.js-plotly-plot .plotly .zerolinelayer path { stroke: var(--line) !important; }
[data-testid="stProgress"] [role="progressbar"] {
  background-color: var(--subtle) !important;
  border: 1px solid var(--line) !important;
  border-radius: 999px;
  overflow: hidden;
}
[data-testid="stProgress"] [role="progressbar"] > div {
  background-color: var(--primary-bg) !important;
  border-radius: 999px;
}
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
      --dataframe-filter: invert(1) hue-rotate(180deg);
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
        --dataframe-filter: invert(1) hue-rotate(180deg);
      }
    }
    </style>
    """, unsafe_allow_html=True)

pages = [
    st.Page(st.fragment(overview.render), title="Overview", icon=":material/dashboard:", url_path="overview", default=True),
    st.Page(st.fragment(data_health.render), title="Data Health", icon=":material/health_and_safety:", url_path="data-health"),
    st.Page(st.fragment(explore.render), title="Explore", icon=":material/analytics:", url_path="explore"),
    st.Page(st.fragment(ml_lab.render), title="ML Lab", icon=":material/model_training:", url_path="ml-lab"),
    st.Page(st.fragment(insights.render), title="Insights", icon=":material/lightbulb:", url_path="insights"),
    st.Page(st.fragment(reports.render), title="Reports", icon=":material/description:", url_path="reports"),
]

navigation = st.navigation(pages, position="hidden")
render_sidebar_content(pages)

with st.container(key="fixed_settings_menu"):
    render_settings_menu()

navigation.run()
