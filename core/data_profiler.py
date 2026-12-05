import pandas as pd
import numpy as np
from scipy import stats


def profile_dataframe(df):
    numeric = df.select_dtypes(include=[np.number])
    categorical = df.select_dtypes(exclude=[np.number])
    missing = df.isna().sum()
    return {
        "rows": len(df),
        "columns": len(df.columns),
        "missing_cells": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "numeric_columns": len(numeric.columns),
        "categorical_columns": len(categorical.columns),
        "memory_bytes": int(df.memory_usage(deep=True).sum()),
        "missing_by_column": missing[missing > 0].sort_values(ascending=False),
        "dtypes": df.dtypes.astype(str).value_counts(),
    }


def outlier_mask(series):
    if not pd.api.types.is_numeric_dtype(series):
        return pd.Series(False, index=series.index)
    q1, q3 = series.quantile([0.25, 0.75])
    iqr = q3 - q1
    if pd.isna(iqr):
        return pd.Series(False, index=series.index)
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return series.notna() & ((series < lower) | (series > upper))


def descriptive_stats(series):
    if pd.api.types.is_numeric_dtype(series):
        return pd.Series({
            "count": series.count(),
            "mean": series.mean(),
            "median": series.median(),
            "mode": series.mode().iloc[0] if not series.mode().empty else np.nan,
            "std": series.std(),
            "min": series.min(),
            "25%": series.quantile(.25),
            "50%": series.quantile(.50),
            "75%": series.quantile(.75),
            "max": series.max(),
        })
    vc = series.value_counts(dropna=False)
    return pd.Series({
        "count": series.count(),
        "unique": series.nunique(dropna=False),
        "top": vc.index[0] if not vc.empty else None,
        "frequency": int(vc.iloc[0]) if not vc.empty else 0,
        "missing": int(series.isna().sum()),
    })
