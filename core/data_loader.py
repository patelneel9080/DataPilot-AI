from io import BytesIO
import pandas as pd


MAX_UPLOAD_MB = 200
MAX_ROWS = 500_000


def validate_upload(uploaded_file):
    if uploaded_file is None:
        raise ValueError("Please upload a CSV or Excel file.")
    name = uploaded_file.name.lower()
    if not name.endswith((".csv", ".xlsx", ".xls")):
        raise ValueError("Unsupported file type. Upload a CSV or XLSX file.")
    size_mb = uploaded_file.size / (1024 * 1024)
    if size_mb > MAX_UPLOAD_MB:
        raise ValueError(f"File is {size_mb:.1f} MB. The limit is {MAX_UPLOAD_MB} MB.")
    return name


def excel_sheet_names(uploaded_file):
    uploaded_file.seek(0)
    return pd.ExcelFile(BytesIO(uploaded_file.getvalue())).sheet_names


def load_dataset(uploaded_file, sheet_name=None):
    name = validate_upload(uploaded_file)
    uploaded_file.seek(0)
    if name.endswith(".csv"):
        content = uploaded_file.getvalue()
        last_error = None
        for encoding in ("utf-8-sig", "utf-8", "cp1252", "latin1"):
            try:
                text = content.decode(encoding)
                df = pd.read_csv(BytesIO(content), encoding=encoding)
                last_error = None
                break
            except (UnicodeDecodeError, pd.errors.ParserError, pd.errors.EmptyDataError) as exc:
                last_error = exc
        else:
            raise ValueError(f"Could not read the CSV safely. {last_error}")
    else:
        try:
            df = pd.read_excel(BytesIO(uploaded_file.getvalue()), sheet_name=sheet_name)
        except Exception as exc:
            raise ValueError(f"Could not read the Excel file: {exc}") from exc
    if df is None or df.empty:
        raise ValueError("The selected dataset is empty.")
    if len(df) > MAX_ROWS:
        raise ValueError(f"Dataset has more than {MAX_ROWS:,} rows. Please upload a smaller dataset.")
    names = []
    seen = {}
    for i, col in enumerate(df.columns):
        base = str(col).strip() or f"Unnamed_{i+1}"
        count = seen.get(base, 0)
        name = base if count == 0 else f"{base}.{count}"
        seen[base] = count + 1
        names.append(name)
    df.columns = names
    df.replace([float("inf"), float("-inf")], pd.NA, inplace=True)
    return df
