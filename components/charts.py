import streamlit as st


def plotly_chart(fig, key=None):
    st.plotly_chart(fig, use_container_width=True, key=key)
