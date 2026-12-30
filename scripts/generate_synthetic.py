"""Generate a fictional network. Never read or overwrite client files."""

from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
REGIONS = ["North", "South", "East", "West"]
CHANNELS = [
    "Paid Search",
    "Paid Social",
    "Display",
    "Organic Search",
    "Direct",
    "Email",
]
SEED = 291226


def generate():
    rng = np.random.default_rng(SEED)
    rows = {}

    def table(name, columns, values):
        rows[name] = pd.DataFrame(values, columns=columns.split())

    table(
        "outlets",
        "outlet_id outlet_name region active",
        [(i + 1, f"Kitchen {i + 1:02}", REGIONS[i // 3], True) for i in range(12)],
    )
    table(
        "marketing_channels",
        "channel_id channel_name is_paid",
        [(i, n, i <= 3) for i, n in enumerate(CHANNELS, 1)],
    )
    table(
        "campaigns",
        "campaign_id channel_id campaign_name objective start_date end_date",
        [
            (
                2 * c - 1 + j,
                c,
                CHANNELS[c - 1] + " " + theme,
                goal,
                "2026-09-01",
                "2026-12-28",
            )
            for c in (1, 2, 3, 6)
            for j, (theme, goal) in enumerate(
                [("Lunch Trial", "Acquisition"), ("Dinner Bundle", "Sales")]
            )
        ],
    )
    customers, leads, touches, orders, costs = [], [], [], [], []
    start = pd.Timestamp("2026-09-01", tz="Asia/Kolkata")
    for i in range(1, 2501):
        home = int(rng.integers(1, 13))
        created = start + pd.Timedelta(
            days=int(rng.integers(0, 91)), hours=int(rng.integers(8, 16))
        )
        customers.append((i, created))
        for k in range(1 + int(rng.random() < 0.32)):
            t = created + pd.Timedelta(days=15 * k, minutes=int(rng.integers(20, 90)))
            qualified = bool(rng.random() < 0.8)
            lid = len(leads) + 1
            leads.append((lid, i, home, t, qualified))
            for m in range(int(rng.choice([0, 1, 2, 3], p=[0.08, 0.52, 0.3, 0.1]))):
                c = int(
                    rng.choice(
                        [1, 2, 3, 4, 5, 6], p=[0.29, 0.26, 0.08, 0.19, 0.12, 0.06]
                    )
                )
                campaign = 2 * c - 1 + int(rng.integers(2)) if c not in (4, 5) else None
                touches.append(
                    (
                        len(touches) + 1,
                        i,
                        lid,
                        c,
                        campaign,
                        t - pd.Timedelta(minutes=5 * (m + 1)),
                        "Visit" if not campaign else "Click",
                    )
                )
            if rng.random() < (0.47 if qualified else 0.06):
                for j in range(1 + int(rng.random() < 0.28)):
                    when = t + pd.Timedelta(
                        days=int(rng.integers(4)) + 7 * j,
                        minutes=int(rng.integers(10, 180)),
                    )
                    outlet = home if rng.random() < 0.91 else int(rng.integers(1, 13))
                    price = int(np.clip(rng.lognormal(6, 0.45), 99, 2400))
                    status = rng.choice(["Completed", "Cancelled"], p=[0.94, 0.06])
                    refund = (
                        int(rng.choice([0, price // 2, price], p=[0.95, 0.035, 0.015]))
                        if status == "Completed"
                        else 0
                    )
                    orders.append(
                        (len(orders) + 1, i, outlet, when, status, price, refund, "INR")
                    )
    for day in pd.date_range("2026-09-01", "2026-12-28"):
        for c in range(1, 4):
            for campaign in (2 * c - 1, 2 * c):
                for region in REGIONS:
                    n = len(costs) + 1
                    costs.append(
                        (
                            n,
                            f"AD-{n}",
                            day.date(),
                            c,
                            campaign,
                            None,
                            region,
                            int(rng.integers(35, 131)),
                            "INR",
                        )
                    )
    table("customers", "customer_id created_at", customers)
    table("leads", "lead_id customer_id outlet_id lead_at is_qualified", leads)
    table(
        "marketing_touchpoints",
        "touch_id customer_id lead_id channel_id campaign_id touch_at event_type",
        touches,
    )
    table(
        "orders",
        "order_id customer_id outlet_id ordered_at status sale_amount refund_amount currency",
        orders,
    )
    table(
        "marketing_expenditure",
        "spend_id source_line_ref spend_date channel_id campaign_id outlet_id region amount currency",
        costs,
    )

    # Add test rows with new keys so the original valid transactions survive.
    for name, errors in {
        "orders": [
            ("customer_id", 99999),
            ("ordered_at", "2026-02-30"),
            ("sale_amount", -30),
            ("refund_amount", 9999),
            ("status", ""),
        ],
        "marketing_touchpoints": [("lead_id", 99999), ("event_type", "Unknown")],
        "marketing_expenditure": [("amount", -25), ("spend_date", "invalid")],
    }.items():
        df = rows[name].astype(object)
        for col, value in errors:
            record = df.iloc[0].copy()
            record.iloc[0] = len(df) + 1
            if name == "marketing_expenditure":
                record["source_line_ref"] = f"TEST-{len(df)}"
            record[col] = value
            df.loc[len(df)] = record
        rows[name] = df
    for name, col in [
        ("outlets", "region"),
        ("orders", "status"),
        ("marketing_touchpoints", "event_type"),
        ("marketing_expenditure", "region"),
    ]:
        df = rows[name]
        df.loc[:4, col] = " " + df.loc[:4, col].str.lower() + " "
        rows[name] = pd.concat([df, df.iloc[8:11]], ignore_index=True)
    RAW.mkdir(parents=True, exist_ok=True)
    for name, df in rows.items():
        for col in df.filter(regex="_id$"):
            df[col] = df[col].astype("Int64")
        df.insert(0, "data_origin", "SYNTHETIC")
        df.to_csv(RAW / f"synthetic_{name}.csv", index=False, mode="x")


if __name__ == "__main__":
    generate()
