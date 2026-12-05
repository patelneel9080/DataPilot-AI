import pandas as pd
from core.ml_engine import train_models, suggest_problem_type


def test_classification_training():
    df = pd.DataFrame({
        "feature": list(range(30)) + [None],
        "category": ["a", "b"] * 15 + ["a"],
        "target": [0, 1] * 15 + [0],
    })
    result = train_models(df, "target", ["feature", "category"], "Classification",
                          test_size=.25, random_state=42, algorithms=["Dummy baseline"],
                          cv=0)
    assert "Dummy baseline" in result["comparison"]["model"].values


def test_regression_training():
    df = pd.DataFrame({"feature": range(30), "target": [x * 2 + 1 for x in range(30)]})
    result = train_models(df, "target", ["feature"], "Regression",
                          test_size=.25, random_state=42, algorithms=["Linear Regression"],
                          cv=0)
    assert "Linear Regression" in result["comparison"]["model"].values


def test_training_progress_callback_reports_completed_models():
    df = pd.DataFrame({"feature": range(30), "target": [0, 1] * 15})
    updates = []

    train_models(
        df, "target", ["feature"], "Classification",
        algorithms=["Dummy baseline"], cv=0,
        progress_callback=lambda fraction, message: updates.append((fraction, message)),
    )

    assert updates[0][0] == 0
    assert updates[-1][0] == 1
    assert all(0 <= fraction <= 1 for fraction, _ in updates)
    assert "Completed Dummy baseline" in updates[-1][1]


def test_target_leakage_rejected():
    df = pd.DataFrame({"x": range(20), "y": [0, 1] * 10})
    try:
        train_models(df, "y", ["y"], "Classification")
        assert False
    except ValueError:
        assert True


def test_problem_suggestion():
    df = pd.DataFrame({"y": [i for i in range(30)]})
    assert suggest_problem_type(df, "y") == "Regression"
