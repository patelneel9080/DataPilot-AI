from io import BytesIO
import pandas as pd
from core.data_loader import load_dataset


class Uploaded:
    def __init__(self, name, content):
        self.name = name
        self.content = content
        self.size = len(content)
    def getvalue(self):
        return self.content
    def seek(self, value):
        pass


def test_csv_loading_and_duplicate_names():
    content = b"a,b,b\n1,2,3\n4,5,6\n"
    df = load_dataset(Uploaded("data.csv", content))
    assert len(df) == 2
    assert list(df.columns) == ["a", "b", "b.1"]


def test_empty_csv_rejected():
    try:
        load_dataset(Uploaded("empty.csv", b""))
        assert False, "Expected empty-file error"
    except ValueError:
        assert True
