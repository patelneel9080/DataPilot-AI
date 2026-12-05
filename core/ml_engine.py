from typing import Callable, Optional

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold, KFold
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             confusion_matrix, roc_auc_score, mean_absolute_error,
                             mean_squared_error, r2_score)
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.svm import SVC
from sklearn.dummy import DummyClassifier, DummyRegressor


def suggest_problem_type(df, target):
    y = df[target].dropna()
    unique = y.nunique()
    if pd.api.types.is_numeric_dtype(y) and unique > 20:
        return "Regression"
    return "Classification"


def feature_importance(result, feature_count_limit=20):
    if not result or "pipeline" not in result:
        return pd.DataFrame()
    pipeline = result["pipeline"]
    model = pipeline.named_steps.get("model")
    if not hasattr(model, "feature_importances_"):
        if hasattr(model, "coef_"):
            values = np.asarray(model.coef_)
            if values.ndim > 1:
                values = np.abs(values).mean(axis=0)
            else:
                values = np.abs(values)
        else:
            return pd.DataFrame()
    else:
        values = np.asarray(model.feature_importances_)
    preprocessor = pipeline.named_steps.get("preprocessor")
    try:
        names = preprocessor.get_feature_names_out()
    except Exception:
        names = [f"feature_{i}" for i in range(len(values))]
    frame = pd.DataFrame({"feature": names, "importance": values})
    return frame.sort_values("importance", ascending=False).head(feature_count_limit)


def train_models(df, target, features, problem_type, test_size=.25, random_state=42,
                 algorithms=None, cv=5,
                 progress_callback: Optional[Callable[[float, str], None]] = None):
    if target not in df.columns:
        raise ValueError("The target column is invalid.")
    if not features:
        raise ValueError("Select at least one feature column.")
    if target in features:
        raise ValueError("The target column cannot also be used as a feature.")
    leakage = [c for c in features if c.lower() in {"id", "index", "row_id", "uuid"} or c.lower().endswith("_id")]
    data = df[features + [target]].copy().dropna(subset=[target])
    y = data[target]
    X = data[features]
    if len(data) < 10:
        raise ValueError("At least 10 usable rows are required after removing missing target values.")
    if problem_type == "Classification":
        counts = y.value_counts()
        if counts.size < 2:
            raise ValueError("Classification requires at least two target classes.")
        minimum = counts.min()
        stratify = y if minimum >= 2 and len(y) >= 20 else None
    else:
        stratify = None
        if not pd.api.types.is_numeric_dtype(y):
            raise ValueError("Regression targets must be numerical.")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state,
        stratify=stratify
    )
    numeric = X.select_dtypes(include=[np.number]).columns.tolist()
    categorical = [c for c in X.columns if c not in numeric]
    numeric_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    categorical_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore")),
    ])
    transformers = []
    if numeric:
        transformers.append(("numeric", numeric_pipe, numeric))
    if categorical:
        transformers.append(("categorical", categorical_pipe, categorical))
    preprocessor = ColumnTransformer(transformers)
    common = {"random_state": random_state}
    if problem_type == "Classification":
        models = {
            "Logistic Regression": LogisticRegression(max_iter=1000, **common),
            "Decision Tree": DecisionTreeClassifier(**common),
            "Random Forest": RandomForestClassifier(n_estimators=100, n_jobs=-1, **common),
            "K-Nearest Neighbors": KNeighborsClassifier(n_neighbors=min(5, max(1, len(X_train) - 1))),
            "Support Vector Machine": SVC(probability=True, **common),
            "Dummy baseline": DummyClassifier(strategy="most_frequent", **common),
        }
    else:
        models = {
            "Linear Regression": LinearRegression(),
            "Decision Tree Regressor": DecisionTreeRegressor(**common),
            "Random Forest Regressor": RandomForestRegressor(n_estimators=100, n_jobs=-1, **common),
            "K-Nearest Neighbors Regressor": KNeighborsRegressor(n_neighbors=min(5, max(1, len(X_train) - 1))),
            "Dummy baseline": DummyRegressor(strategy="mean"),
        }
    if algorithms:
        models = {name: models[name] for name in algorithms if name in models}
    results = {}
    cv_details = {}
    total_models = len(models)
    for model_index, (name, estimator) in enumerate(models.items(), start=1):
        if progress_callback is not None:
            progress_callback(
                (model_index - 1) / total_models,
                f"Training {name} ({model_index}/{total_models})",
            )
        try:
            pipe = Pipeline([("preprocessor", preprocessor), ("model", estimator)])
            pipe.fit(X_train, y_train)
            pred = pipe.predict(X_test)
            if problem_type == "Classification":
                metrics = {
                    "accuracy": accuracy_score(y_test, pred),
                    "precision": precision_score(y_test, pred, average="weighted", zero_division=0),
                    "recall": recall_score(y_test, pred, average="weighted", zero_division=0),
                    "f1": f1_score(y_test, pred, average="weighted", zero_division=0),
                }
                try:
                    if hasattr(pipe, "predict_proba") and y.nunique() == 2:
                        proba = pipe.predict_proba(X_test)[:, 1]
                        classes = pipe.classes_
                        positive = proba
                        metrics["roc_auc"] = roc_auc_score((y_test == classes[1]).astype(int), positive)
                    else:
                        metrics["roc_auc"] = np.nan
                except Exception:
                    metrics["roc_auc"] = np.nan
                cm = confusion_matrix(y_test, pred, labels=pipe.classes_)
            else:
                mse = mean_squared_error(y_test, pred)
                metrics = {
                    "mae": mean_absolute_error(y_test, pred),
                    "mse": mse,
                    "rmse": float(np.sqrt(mse)),
                    "r2": r2_score(y_test, pred),
                }
                cm = None
            cv_score = None
            if cv and cv >= 2:
                try:
                    if problem_type == "Classification":
                        if y_train.value_counts().min() >= cv:
                            cv_obj = StratifiedKFold(n_splits=cv, shuffle=True, random_state=random_state)
                            cv_score = float(cross_val_score(pipe, X_train, y_train, cv=cv_obj, scoring="f1_weighted").mean())
                    else:
                        cv_obj = KFold(n_splits=min(cv, len(X_train)), shuffle=True, random_state=random_state)
                        cv_score = float(cross_val_score(pipe, X_train, y_train, cv=cv_obj, scoring="r2").mean())
                except Exception:
                    cv_score = None
            results[name] = {"pipeline": pipe, "metrics": metrics, "predictions": pred,
                             "cv_score": cv_score, "confusion_matrix": cm}
            cv_details[name] = cv_score
        except Exception as exc:
            results[name] = {"error": str(exc)}
        if progress_callback is not None:
            progress_callback(
                model_index / total_models,
                f"Completed {name} ({model_index}/{total_models})",
            )
    comparison = []
    for name, result in results.items():
        row = {"model": name}
        if "metrics" in result:
            row.update(result["metrics"])
            row["cv_score"] = result["cv_score"]
        else:
            row["error"] = result["error"]
        comparison.append(row)
    return {
        "results": results,
        "comparison": pd.DataFrame(comparison),
        "X_train": X_train,
        "X_test": X_test,
        "y_train": y_train,
        "y_test": y_test,
        "leakage_columns": leakage,
        "problem_type": problem_type,
    }
