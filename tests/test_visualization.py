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
