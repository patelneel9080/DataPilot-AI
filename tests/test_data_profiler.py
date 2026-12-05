import pandas as pd
from core.data_profiler import profile_dataframe, outlier_mask
from core.quality_scorer import health_issues


def test_profile_and_outliers():
    df = pd.DataFrame({"number": [1, 2, 2, 3, 100], "category": ["a", "a", "b", None, "b"]})
    profile = profile_dataframe(df)
    assert profile["rows"] == 5
    assert profile["numeric_columns"] == 1
    assert profile["categorical_columns"] == 1
    assert profile["missing_cells"] == 1
    assert outlier_mask(df["number"]).sum() == 1
    assert any(i["issue"] == "Missing values" for i in health_issues(df))
