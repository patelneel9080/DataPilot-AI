import pandas as pd
import numpy as np
from core.data_profiler import outlier_mask


def quality_score(df):
    if df is None or df.empty:
        return 0.0
    rows = max(len(df), 1)
    missing_ratio = float(df.isna().sum().sum()) / (rows * max(len(df.columns), 1))
    duplicate_ratio = float(df.duplicated().sum()) / rows
    constant_ratio = sum(df[col].nunique(dropna=True) <= 1 for col in df.columns) / max(len(df.columns), 1)
    outlier_ratio = 0.0
    numeric = df.select_dtypes(include=[np.number])
    if len(numeric.columns):
        outlier_ratio = float(sum(outlier_mask(numeric[c]).sum() for c in numeric.columns)) / (rows * len(numeric.columns))
    score = 100 * (1 - (0.50 * missing_ratio + 0.25 * duplicate_ratio + 0.15 * constant_ratio + 0.10 * outlier_ratio))
    return round(max(0.0, min(100.0, score)), 1)


def health_issues(df, target=None):
    issues = []
    rows = len(df)
    for col in df.columns:
        missing = int(df[col].isna().sum())
        if missing:
            pct = missing / rows * 100
            severity = "High" if pct >= 20 else "Medium" if pct >= 5 else "Low"
            issues.append({
                "issue": "Missing values", "column": col, "severity": severity,
                "affected": missing, "explanation": f"{missing} records ({pct:.1f}%) are missing.",
                "recommendation": "Fill with mean/median/mode or remove the column if the missingness is too high.",
            })
        nunique = df[col].nunique(dropna=True)
        if nunique <= 1:
            issues.append({
                "issue": "Constant column", "column": col, "severity": "Medium",
                "affected": rows, "explanation": "The column has the same value in all records.",
                "recommendation": "Consider removing it because it provides no variation.",
            })
        if rows and nunique / rows >= 0.95 and rows >= 20:
            issues.append({
                "issue": "Suspicious identifier", "column": col, "severity": "Medium",
                "affected": nunique, "explanation": "Nearly every value is unique.",
                "recommendation": "Exclude identifier-like columns from machine learning features.",
            })
        elif rows and nunique / rows >= 0.8:
            issues.append({
                "issue": "High cardinality", "column": col, "severity": "Low",
                "affected": nunique, "explanation": f"{nunique} distinct values are present.",
                "recommendation": "Check whether grouping or encoding is needed.",
            })
        if pd.api.types.is_numeric_dtype(df[col]):
            outliers = int(outlier_mask(df[col]).sum())
            if outliers:
                issues.append({
                    "issue": "Numerical outliers (IQR)", "column": col, "severity": "Medium",
                    "affected": outliers, "explanation": "Values fall outside 1.5 times the IQR boundaries.",
                    "recommendation": "Review source validity, winsorize, transform, or remove only with justification.",
                })
            infinite = int(np.isinf(df[col].astype(float)).sum()) if pd.api.types.is_numeric_dtype(df[col]) else 0
            if infinite:
                issues.append({
                    "issue": "Infinite values", "column": col, "severity": "High",
                    "affected": infinite, "explanation": "Positive or negative infinity values were detected.",
                    "recommendation": "Replace infinite values before statistical analysis or modeling.",
                })
    duplicates = int(df.duplicated().sum())
    if duplicates:
        issues.append({
            "issue": "Duplicate records", "column": "All columns", "severity": "High",
            "affected": duplicates, "explanation": f"{duplicates} rows exactly duplicate another row.",
            "recommendation": "Verify whether duplicates represent valid repeated observations, then remove safely.",
        })
    numeric = df.select_dtypes(include=[np.number])
    if numeric.shape[1] >= 2:
        corr = numeric.corr().abs()
        for i, left in enumerate(corr.columns):
            for right in corr.columns[i+1:]:
                value = float(corr.loc[left, right])
                if value >= 0.9:
                    issues.append({
                        "issue": "Highly correlated features", "column": f"{left} + {right}",
                        "severity": "Medium", "affected": 2,
                        "explanation": f"Absolute correlation is {value:.3f}.",
                        "recommendation": "Consider removing redundant features or regularizing models.",
                    })
    if target and target in df.columns:
        vc = df[target].value_counts(dropna=True)
        if len(vc) >= 2:
            imbalance = float(vc.iloc[-1] / vc.sum())
            if imbalance < 0.20:
                issues.append({
                    "issue": "Target class imbalance", "column": target, "severity": "High",
                    "affected": int(vc.iloc[-1]),
                    "explanation": f"The smallest class is {imbalance:.1%} of non-missing target records.",
                    "recommendation": "Use stratified splits and appropriate class-aware metrics or resampling.",
                })
    return issues
