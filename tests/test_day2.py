"""Rebuild synthetic inputs and outputs in isolation and check saved relationships."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import clean_data as pipeline
import generate_synthetic as fixture


class DayTwo(unittest.TestCase):
    def test_rebuild(self):
        with TemporaryDirectory() as directory:
            base = Path(directory)
            raw = base / "raw"
            out = base / "processed"
            with patch.object(fixture, "RAW", raw), patch.multiple(
                pipeline, RAW=raw, OUT=out, REPORT=base / "report.md", ROOT=base
            ):
                fixture.generate()
                totals = pipeline.run().loc["Total"]
                self.assertEqual(totals["Saved errors"], 0)
                self.assertEqual(totals.Rows, totals.Retained + totals.Rejected + totals.Duplicates)
                for name in pipeline.SCHEMA:
                    file = f"synthetic_{name}.csv"
                    for folder, local in [(raw, "raw"), (out, "processed")]:
                        self.assertTrue((folder / file).read_bytes() ==
                                        (ROOT / "data" / local / file).read_bytes(), file)
                tables = {n: pipeline.read(out,n) for n in pipeline.SCHEMA}
                for name, df in tables.items():
                    pk = pipeline.SCHEMA[name].split()[0]
                    self.assertTrue(df[pk].is_unique and df[pk].notna().all())
                    for key, parent in pipeline.PARENTS.items():
                        if key in df and key != pk:
                            self.assertTrue(df[key].dropna().isin(tables[parent][key]).all())
                self.assertTrue(tables[pipeline.SPEND].source_line_ref.is_unique)
                orders = tables["orders"]
                first = orders[orders.customer_type == "New"].set_index("customer_id").ordered_at
                leads = tables["leads"]
                earlier = leads.customer_id.map(first).lt(leads.lead_at).fillna(False)
                self.assertTrue(earlier.eq(leads.customer_type.eq("Returning")).all())


if __name__ == "__main__":
    unittest.main()
