import streamlit as st

from core.data_loader import excel_sheet_names, load_dataset


def render_settings_menu():
    with st.popover(" ", icon=":material/more_vert:", help="Settings", key="settings_menu"):
        st.subheader("Settings")
        st.selectbox("Theme", ["System", "White", "Black"], key="theme_mode")
        st.caption("Uploaded data is session-only. Avoid confidential files.")


def render_sidebar_content(pages):
    with st.sidebar:
        st.markdown("## DataPilot AI")
        st.markdown(
            '<div class="sidebar-brand-details">'
            "<span>Made by Neel Patel</span>"
            '<span>From raw data to meaningful decisions.</span>'
            "</div>",
            unsafe_allow_html=True,
        )
        with st.container(key="sidebar_navigation"):
            for page in pages:
                st.page_link(page, use_container_width=True)
        with st.container(key="sidebar_upload_panel"):
            uploaded = st.file_uploader(
                "Upload dataset",
                type=["csv", "xlsx", "xls"],
            )
            st.caption("Maximum 500,000 rows per file.")
            if uploaded is not None:
                st.session_state["pending_upload"] = uploaded
            else:
                st.session_state.pop("pending_upload", None)

            pending = st.session_state.get("pending_upload")
            if pending is not None and st.session_state.get("df") is None:
                sheet_name = None
                if pending.name.lower().endswith((".xlsx", ".xls")):
                    try:
                        sheets = excel_sheet_names(pending)
                        sheet_name = st.selectbox("Excel sheet", sheets, key="upload_sheet")
                    except Exception as exc:
                        st.error(f"Could not inspect Excel workbook: {exc}")
                if st.button("Load dataset", type="primary", use_container_width=True):
                    try:
                        df = load_dataset(pending, sheet_name)
                        st.session_state["original_df"] = df.copy()
                        st.session_state["df"] = df
                        st.session_state["cleaned_df"] = None
                        st.session_state["pending_upload"] = None
                        st.rerun()
                    except Exception as exc:
                        st.error(str(exc))

            df = st.session_state.get("df")
            if df is not None:
                st.caption(f"{len(df):,} rows x {len(df.columns):,} columns")
                if st.button("Remove dataset"):
                    for key in ("df", "cleaned_df", "original_df", "ml_result", "target", "issues", "insights"):
                        st.session_state.pop(key, None)
                    st.rerun()
