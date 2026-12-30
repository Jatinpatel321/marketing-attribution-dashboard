"""Refresh only the Day 3 synthetic schema in one transaction."""
from contextlib import closing
from io import StringIO
import os
from dotenv import load_dotenv
import psycopg2
from transform_data import ROOT, transform
from clean_data import SCHEMA, SPEND

DB = "marketing_analytics"


def connect(database=DB):
    load_dotenv(ROOT / ".env")
    settings = {key: os.environ["PG" + key.upper()] for key in ("host", "port", "user", "password")}
    return psycopg2.connect(dbname=database, connect_timeout=8, **settings)


def ensure_database():
    try:
        connect().close()
    except psycopg2.OperationalError:
        with closing(connect("postgres")) as admin:
            admin.autocommit = True
            with admin.cursor() as cur:
                cur.execute("SELECT 1 FROM pg_database WHERE datname=%s", (DB,))
                if not cur.fetchone():
                    cur.execute("CREATE DATABASE marketing_analytics")
                else:
                    raise


def load():
    tables = transform()
    ensure_database()
    with closing(connect()) as conn, conn, conn.cursor() as cur:
        cur.execute((ROOT / "sql/01_create_schema.sql").read_text("utf-8-sig"))
        cur.execute("TRUNCATE " + ", ".join(SCHEMA))
        for name, df in tables.items():
            # Names come from the fixed fixture schema, never external parameters.
            cols = ",".join(df.columns)
            buf = StringIO()
            df.to_csv(buf, index=False, header=False)
            buf.seek(0)
            cur.copy_expert(f"COPY {name} ({cols}) FROM STDIN CSV", buf)
            pk = SCHEMA[name].split()[0]
            cur.execute(f"SELECT count(*), count(distinct {pk}) FROM {name}")
            if cur.fetchone() != (len(df), len(df)):
                raise ValueError(name)
            cur.execute(f"SELECT {cols} FROM {name} ORDER BY {pk}")
            expected = df.sort_values(pk).astype(object)
            rows = expected.where(expected.notna(), None).values.tolist()
            if [list(row) for row in cur.fetchall()] != rows:
                raise ValueError(f"Round-trip mismatch in {name}")
        cur.execute("""
            SELECT count(distinct outlet_id), sum(net_sales),
                   (SELECT count(distinct outlet_id) FROM leads),
                   (SELECT sum(amount) FROM marketing_expenditure),
                   (SELECT count(distinct source_line_ref) FROM marketing_expenditure)
            FROM orders WHERE net_sales>0
        """)
        check = cur.fetchone()
        if check != (12, tables["orders"].net_sales.sum(), 12,
                     tables[SPEND].amount.sum(), len(tables[SPEND])):
            raise ValueError(check)
        print("Sales outlets, net INR, lead outlets, spend INR, unique cost lines", check)
    print("Committed. All rows matched, including segments. PK, unique and FK checks passed.")


if __name__ == "__main__":
    load()
