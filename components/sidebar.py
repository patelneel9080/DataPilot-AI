import streamlit as st


def render_sidebar():
    with st.sidebar:
        st.markdown("### DataPilot AI")
        st.caption("From raw data to meaningful decisions.")
        st.selectbox("Theme", ["System", "White", "Black"], key="theme_mode")
        st.divider()
        uploaded = st.file_uploader("Upload dataset", type=["csv", "xlsx", "xls"],
                                     help="CSV or Excel. Maximum 200 MB.")
        if uploaded is not None:
            st.session_state["pending_upload"] = uploaded
        if st.session_state.get("df") is not None:
            df = st.session_state["df"]
            st.success(f"{len(df):,} rows x {len(df.columns):,} columns")
            if st.button("Remove dataset", use_container_width=True):
                for key in ("df", "cleaned_df", "original_df", "ml_result", "target", "issues", "insights"):
                    st.session_state.pop(key, None)
                st.rerun()
        st.divider()
        st.caption("User data stays in this session and is not permanently stored.")
