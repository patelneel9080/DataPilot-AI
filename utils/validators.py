def validate_target(df, target):
    if target is None or target not in df.columns:
        return "Select a valid target column."
    if df[target].dropna().nunique() < 1:
        return "The target column contains no usable values."
    return None
