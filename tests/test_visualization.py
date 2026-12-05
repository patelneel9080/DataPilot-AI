import pandas as pd
import plotly.graph_objects as go
from core.visualization import make_chart
from core.theme import apply_plotly_theme


def test_histogram_with_numeric_column():
    df = pd.DataFrame({"value": [1, 2, 3], "name": ["a", "b", "c"]})
    fig, sampled = make_chart(df, "Histogram", x="value")
    assert fig is not None
    assert sampled is False


def test_chart_handles_no_axis_selection():
    df = pd.DataFrame({"value": [1, 2, 3], "name": ["a", "b", "c"]})
    fig, sampled = make_chart(df, "Histogram")
    assert fig is not None
    assert sampled is False


def test_chart_theme_modes():
    df = pd.DataFrame({"value": [1, 2, 3]})
    light, _ = make_chart(df, "Histogram", x="value", theme_mode="White")
    dark, _ = make_chart(df, "Histogram", x="value", theme_mode="Black")
    system, _ = make_chart(df, "Histogram", x="value", theme_mode="System")
    assert light.layout.font.color == "#171717"
    assert dark.layout.font.color == "#f5f5f5"
    assert system.layout.font.color == "#171717"


def test_plotly_hover_label_colors_follow_explicit_theme():
    light = apply_plotly_theme(go.Figure(), "White")
    dark = apply_plotly_theme(go.Figure(), "Black")

    assert light.layout.hoverlabel.bgcolor == "#ffffff"
    assert light.layout.hoverlabel.font.color == "#171717"
    assert light.layout.hoverlabel.bordercolor == "#e5e5e5"
    assert dark.layout.hoverlabel.bgcolor == "#111111"
    assert dark.layout.hoverlabel.font.color == "#f5f5f5"
    assert dark.layout.hoverlabel.bordercolor == "#333333"
