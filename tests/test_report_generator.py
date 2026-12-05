from io import BytesIO
import pandas as pd
from core.report_generator import generate_pdf_report


def test_pdf_generation():
    df = pd.DataFrame({"x": [1, 2, 3], "y": [2, 4, 6]})
    pdf = generate_pdf_report(df, [], [], profile={
        "rows": 3, "columns": 2, "missing_cells": 0,
        "duplicate_rows": 0, "memory_bytes": 132
    })
    assert isinstance(pdf, BytesIO)
    assert pdf.getvalue().startswith(b"%PDF")
