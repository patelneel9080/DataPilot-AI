def apply_plotly_theme(fig, mode="System"):
    is_dark = mode == "Black"
    text_color = "#f5f5f5" if is_dark else "#171717"
    fig.update_layout(
        template="plotly_dark" if is_dark else "plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=text_color),
        colorway=["#8a8a8a", "#b5b5b5", "#dedede", "#696969"],
        xaxis=dict(gridcolor="rgba(128,128,128,.25)", zerolinecolor="rgba(128,128,128,.4)"),
        yaxis=dict(gridcolor="rgba(128,128,128,.25)", zerolinecolor="rgba(128,128,128,.4)"),
        margin=dict(l=20, r=20, t=40, b=20),
    )
    return fig
