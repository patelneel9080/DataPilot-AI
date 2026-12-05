import pandas as pd
import numpy as np


def clean_dataframe(df, operations):
    cleaned = df.copy()
    if operations.get("remove_duplicates"):
        cleaned = cleaned.drop_duplicates()
    for col in operations.get("drop_columns", []):
        if col in cleaned.columns:
            cleaned = cleaned.drop(columns=[col])
    for col, method in operations.get("numeric_fills", {}).items():
        if col not in cleaned.columns:
            continue
        if method == "mean":
            cleaned[col] = cleaned[col].fillna(cleaned[col].mean())
        elif method == "median":
            cleaned[col] = cleaned[col].fillna(cleaned[col].median())
        elif method.startswith("custom:"):
            cleaned[col] = cleaned[col].fillna(float(method.split(":", 1)[1]))
    for col, method in operations.get("categorical_fills", {}).items():
        if col not in cleaned.columns:
            continue
        if method == "mode":
            mode = cleaned[col].mode(dropna=True)
            cleaned[col] = cleaned[col].fillna(mode.iloc[0] if not mode.empty else "")
        elif method.startswith("custom:"):
            cleaned[col] = cleaned[col].fillna(method.split(":", 1)[1])
    for col, dtype in operations.get("conversions", {}).items():
        if col not in cleaned.columns:
            continue
        try:
            if dtype == "numeric":
                cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")
            elif dtype == "categorical":
                cleaned[col] = cleaned[col].astype("category")
            elif dtype == "datetime":
                cleaned[col] = pd.to_datetime(cleaned[col], errors="coerce")
            elif dtype == "boolean":
                cleaned[col] = cleaned[col].astype("boolean")
        except (TypeError, ValueError):
            pass
    for col in operations.get("replace_infinite", []):
        if col in cleaned.columns:
            cleaned[col] = cleaned[col].replace([np.inf, -np.inf], np.nan)
    return cleaned
