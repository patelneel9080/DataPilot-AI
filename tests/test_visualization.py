import pandas as pd
from core.visualization import make_chart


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
