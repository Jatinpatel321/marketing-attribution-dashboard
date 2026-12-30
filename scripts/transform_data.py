"""Verify the synthetic Day 2 snapshot without changing it, then type it."""
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import shutil
import pandas as pd
import clean_data as day2

ROOT = day2.ROOT


def verify():
    with TemporaryDirectory() as folder:
        base = Path(folder)
        raw, out = base / "raw", base / "processed"
        raw.mkdir()
        report = base / "report.md"
        names = [f"synthetic_{name}.csv" for name in day2.SCHEMA]
        for file in names:
            shutil.copyfile(day2.RAW / file, raw / file)
        with patch.multiple(day2, RAW=raw, OUT=out, REPORT=report, ROOT=base):
            totals = day2.run()
        for actual, expected in [(day2.REPORT, report)] + [
            (day2.OUT / file, out / file) for file in names
        ]:
            if actual.read_text("utf-8-sig") != expected.read_text("utf-8-sig"):
                raise ValueError(f"Day 2 reconciliation failed for {actual}")
        print(totals[["Retained", "Saved gaps", "Saved errors"]])


def transform():
    verify()
    tables = {}
    for name in day2.SCHEMA:
        df = day2.read(day2.OUT, name)
        for col in df:
            if col.endswith("_id"):
                df[col] = df[col].astype("Int64")
            elif col.endswith("_at"):
                df[col] = pd.to_datetime(df[col], utc=True).dt.tz_convert("Asia/Kolkata")
            elif col.endswith("_date"):
                df[col] = pd.to_datetime(df[col], format="%Y-%m-%d").dt.date
            elif col in ("sale_amount", "refund_amount", "amount"):
                df[col] = df[col].map(Decimal)
            elif col in ("is_paid", "active", "is_qualified"):
                df[col] = df[col].map({"True": True, "False": False})
            elif col in day2.CATEGORIES or col == "customer_type":
                df[col] = df[col].str.strip().astype("category")
        tables[name] = df
    orders = tables["orders"]
    orders["order_date"] = orders.ordered_at.dt.date
    orders["net_sales"] = (orders.sale_amount - orders.refund_amount).where(
        orders.status.eq("Completed"), Decimal(0)
    )
    return tables


if __name__ == "__main__":
    transform()
