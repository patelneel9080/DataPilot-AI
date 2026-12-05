import pandas as pd
import numpy as np


def generate_insights(df, target=None, ml_result=None):
    insights = []
    missing = df.isna().sum()
    for col, count in missing.items():
        if count:
            pct = count / len(df)
            insights.append({
                "title": f"{col} contains {pct:.1%} missing values",
                "explanation": f"{int(count)} of {len(df)} records have no value in {col}.",
                "evidence": f"Missing count: {int(count)}; missing rate: {pct:.3f}",
                "next_step": "Use mean/median/mode filling or remove the column if missingness is excessive.",
                "severity": "High" if pct >= .2 else "Medium" if pct >= .05 else "Low",
            })
    dupes = int(df.duplicated().sum())
    if dupes:
        insights.append({
            "title": f"The dataset contains {dupes} duplicate records",
            "explanation": "At least one complete row is duplicated exactly.",
            "evidence": f"Duplicate rows: {dupes}",
            "next_step": "Verify source data and remove duplicates only when they are unintended.",
            "severity": "Medium",
        })
    numeric = df.select_dtypes(include=[np.number])
    corr = numeric.corr() if len(numeric.columns) >= 2 else pd.DataFrame()
    if not corr.empty:
        seen = set()
        for left in corr.columns:
            for right in corr.columns:
                if left == right or frozenset((left, right)) in seen:
                    continue
                seen.add(frozenset((left, right)))
                value = corr.loc[left, right]
                if pd.notna(value) and abs(value) >= .7:
                    direction = "positive" if value > 0 else "negative"
                    insights.append({
                        "title": f"{left} and {right} have a strong correlation",
                        "explanation": f"They show a {direction} relationship (correlation does not imply causation).",
                        "evidence": f"Pearson correlation: {value:.3f}",
                        "next_step": "Investigate the relationship; do not interpret it as proof of causation.",
                        "severity": "Low",
                    })
    if target and target in df.columns:
        vc = df[target].dropna().value_counts()
        if len(vc) >= 2 and vc.iloc[-1] / vc.sum() < .20:
            insights.append({
                "title": "The target variable is highly imbalanced",
                "explanation": f"The least represented class is {vc.iloc[-1]/vc.sum():.1%} of records.",
                "evidence": f"Class counts: {vc.to_dict()}",
                "next_step": "Use stratified splits and class-aware metrics.",
                "severity": "High",
            })
    for col in df.columns:
        nunique = df[col].nunique(dropna=True)
        if len(df) >= 20 and nunique / len(df) >= .95:
            insights.append({
                "title": f"{col} may be an identifier",
                "explanation": "Nearly every row has a unique value.",
                "evidence": f"Unique values: {nunique}; uniqueness rate: {nunique/len(df):.1%}",
                "next_step": "Exclude identifier-like fields from predictive features.",
                "severity": "Medium",
            })
    if ml_result:
        train_key = "r2" if ml_result["problem_type"] == "Regression" else "accuracy"
        # Training/test gap detection is framed without pretending guaranteed performance.
        insights.append({
            "title": "Machine learning result quality requires context",
            "explanation": "Test-set metrics estimate held-out performance on this dataset only.",
            "evidence": f"Test rows: {len(ml_result['X_test'])}; training rows: {len(ml_result['X_train'])}",
            "next_step": "Consider data drift, leakage, cross-validation, and external validation.",
            "severity": "Medium",
        })
    return insights
