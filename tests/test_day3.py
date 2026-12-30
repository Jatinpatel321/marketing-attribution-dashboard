"""Opt-in rollback-only checks against the loaded synthetic snapshot."""
import os
from pathlib import Path
import sys
import unittest
from contextlib import closing
import psycopg2

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from load_database import connect


@unittest.skipUnless(os.getenv("TEST_DAY3") == "1", "Requires the loaded synthetic database")
class DayThree(unittest.TestCase):
    def test_constraints(self):
        cases = [
            ("INSERT INTO orders SELECT * FROM orders LIMIT 1", "23505"),
            ("UPDATE marketing_expenditure SET source_line_ref='duplicate'", "23505"),
            ("UPDATE orders SET customer_id=-1 WHERE order_id=1", "23503"),
            ("UPDATE leads SET region='Invalid' WHERE lead_id=1", "23503"),
            ("UPDATE marketing_touchpoints SET channel_id=2 WHERE campaign_id=1", "23503"),
            ("UPDATE orders SET net_sales=net_sales+1 WHERE order_id=1", "23514"),
            ("UPDATE marketing_expenditure SET outlet_id=1", "23514"),
        ]
        with closing(connect()) as db, db.cursor() as cur:
            for sql, state in cases:
                with self.subTest(sql=sql):
                    try:
                        cur.execute("SET LOCAL search_path TO day3_synthetic")
                        with self.assertRaises(psycopg2.IntegrityError) as err:
                            cur.execute(sql)
                        self.assertEqual(err.exception.pgcode, state)
                    finally:
                        db.rollback()
