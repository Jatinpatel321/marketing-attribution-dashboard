"""Day 2 cleaning and validation for the labelled synthetic fixture only."""

from pathlib import Path
import pandas as pd
import numpy as np
from generate_synthetic import ROOT, RAW, REGIONS, CHANNELS, SEED

OUT = ROOT / "data/processed"
REPORT = ROOT / "reports/Data_Quality_Report.md"
TOUCH = "marketing_touchpoints"
SPEND = "marketing_expenditure"
SCHEMA = {
    "outlets": "outlet_id outlet_name region active",
    "marketing_channels": "channel_id channel_name is_paid",
    "customers": "customer_id created_at",
    "campaigns": "campaign_id channel_id campaign_name objective start_date end_date",
    "leads": "lead_id customer_id outlet_id lead_at is_qualified",
    TOUCH: "touch_id customer_id lead_id channel_id campaign_id touch_at event_type",
    "orders": "order_id customer_id outlet_id ordered_at status sale_amount refund_amount currency",
    SPEND: "spend_id source_line_ref spend_date channel_id campaign_id outlet_id region amount currency",
}
PARENTS = {cols.split()[0]: name for name, cols in SCHEMA.items()}
OPTIONAL = {
    TOUCH: ["campaign_id", "customer_id", "lead_id"],
    SPEND: ["outlet_id", "region", "campaign_id"],
    "campaigns": ["end_date"],
    "leads": ["customer_id", "outlet_id"],
}
CATEGORIES = {
    "region": REGIONS,
    "channel_name": CHANNELS,
    "status": ["Completed", "Cancelled"],
    "currency": ["INR"],
    "event_type": ["Click", "Visit"],
    "objective": ["Sales", "Acquisition"],
    **{k: ["True", "False"] for k in ("active", "is_paid", "is_qualified")},
}


def read(folder, name):
    df = pd.read_csv(
        folder / f"synthetic_{name}.csv", dtype="string", keep_default_na=False
    )
    if df.empty or not df.data_origin.eq("SYNTHETIC").all():
        raise ValueError(f"Expected synthetic rows in {name}")
    return df.replace(r"^\s*$", pd.NA, regex=True)


def inspect(name, raw, parents):
    columns = SCHEMA[name].split()
    pk = columns[0]
    df = raw[["data_origin", *columns]].copy()
    required = [c for c in columns if c not in OPTIONAL.get(name, [])]
    issues = pd.DataFrame(
        False,
        index=df.index,
        columns=[
            "Required gap",
            "Invalid date",
            "Invalid category",
            "Numeric",
            "Key format",
            "Foreign key",
            "Conflict",
            "Mismatch",
        ],
    )
    issues["Required gap"] = df[required].isna().any(axis=1)
    changed = pd.Series(False, index=df.index)
    for col in columns:
        x = df[col]
        if col in CATEGORIES:
            canon = (
                x.str.strip()
                .str.lower()
                .map({v.lower(): v for v in CATEGORIES[col]})
                .astype("string")
            )
            issues["Invalid category"] |= x.notna() & canon.isna()
            changed |= (canon != x).fillna(False)
            df[col] = canon
        elif col.endswith("_id"):
            issues["Key format"] |= x.notna() & ~x.str.fullmatch(
                "[1-9][0-9]*", na=False
            )
            if col != pk:
                issues["Foreign key"] |= x.notna() & ~x.isin(parents[PARENTS[col]][col])
        elif col.endswith(("_date", "_at")):
            parsed = pd.to_datetime(x, format="ISO8601", errors="coerce", utc=True)
            issues["Invalid date"] |= x.notna() & parsed.isna()
            if col.endswith("_at"):
                issues["Invalid date"] |= x.notna() & ~x.str.contains(
                    r"(?:Z|[+-]\d\d:\d\d)$", na=False
                )
                df[col] = parsed.dt.tz_convert("Asia/Kolkata").astype("string")
            else:
                df[col] = parsed.dt.strftime("%Y-%m-%d").astype("string")
        elif col.endswith("amount"):
            value = pd.to_numeric(x, errors="coerce")
            issues["Numeric"] |= x.notna() & (
                ~x.str.fullmatch(r"\d{1,14}(?:\.\d{1,2})?", na=False)
                | ~np.isfinite(value)
            )
            df[col] = value
        else:
            df[col] = x.str.strip()
    if name == "orders":
        issues["Numeric"] |= df.refund_amount.gt(df.sale_amount).fillna(False)
    if name == "campaigns":
        issues["Invalid date"] |= df.end_date.lt(df.start_date).fillna(False)
    if name in ("orders", "leads", TOUCH):
        time = df[{"orders": "ordered_at", "leads": "lead_at", TOUCH: "touch_at"}[name]]
        created = df.customer_id.map(
            parents["customers"].set_index("customer_id").created_at
        )
        issues["Invalid date"] |= time.lt(created).fillna(False)
    if name in (TOUCH, SPEND):
        camp = parents["campaigns"].set_index("campaign_id")
        day = df.touch_at.str[:10] if name == TOUCH else df.spend_date
        issues["Mismatch"] |= df.channel_id.ne(
            df.campaign_id.map(camp.channel_id)
        ).fillna(False)
        issues["Invalid date"] |= day.lt(df.campaign_id.map(camp.start_date)).fillna(
            False
        ) | day.gt(df.campaign_id.map(camp.end_date)).fillna(False)
    if name == TOUCH:
        linked = df.lead_id.map(parents["leads"].set_index("lead_id").customer_id)
        issues["Mismatch"] |= df.customer_id.ne(linked).fillna(False)
    if name == SPEND:
        issues["Mismatch"] |= df.region.notna() & df.outlet_id.notna()
    # Remove exact repeats. Quarantine every version of a conflicting key.
    duplicate = raw.duplicated()
    for key in [pk] + (
        {"marketing_channels": ["channel_name"], SPEND: ["source_line_ref"]}.get(
            name, []
        )
    ):
        keys = df.loc[~duplicate, key].dropna()
        issues["Conflict"] |= df[key].isin(keys[keys.duplicated(False)])
    rejected = issues.any(axis=1) & ~duplicate
    keep = ~(duplicate | rejected)
    clean = df.loc[keep].copy()
    audit = raw.loc[~keep].copy()
    audit["reason"] = [
        "Duplicate" if duplicate[i] else ", ".join(issues.columns[issues.loc[i]])
        for i in audit.index
    ]
    stats = {
        "Rows": len(raw),
        "Missing cells": raw[columns].isna().sum().sum(),
        "Duplicates": duplicate.sum(),
        "Normalized": changed.sum(),
        **issues.sum().to_dict(),
        "Rejected": rejected.sum(),
        "Retained": len(clean),
    }
    return clean, stats, audit


def segment(tables):
    outlets = tables["outlets"].set_index("outlet_id").region
    orders = tables["orders"]
    eligible = (orders.status == "Completed") & (
        orders.sale_amount > orders.refund_amount
    )
    valid = orders.loc[eligible].copy()
    valid["tie"] = valid.order_id.astype("int64")
    first = valid.sort_values(["ordered_at", "tie"]).drop_duplicates("customer_id")
    orders["customer_type"] = "Ineligible"
    orders.loc[eligible, "customer_type"] = "Returning"
    orders.loc[first.index, "customer_type"] = "New"
    leads = tables["leads"]
    prior = leads.customer_id.map(first.set_index("customer_id").ordered_at)
    leads["customer_type"] = "New"
    leads.loc[prior.lt(leads.lead_at).fillna(False), "customer_type"] = "Returning"
    leads.loc[leads.customer_id.isna(), "customer_type"] = "Unknown"
    for frame in [leads, orders]:
        frame["region"] = frame.outlet_id.map(outlets).fillna("Unknown")
    if len(outlets) != 12 or set(outlets) != set(REGIONS):
        raise ValueError("Incomplete synthetic geography")
    if not {"New", "Returning"}.issubset(orders.customer_type) or not {
        "New",
        "Returning",
    }.issubset(leads.customer_type):
        raise ValueError("Missing customer segments")


def run():
    tables, stats, exceptions = {}, {}, {}
    for name in SCHEMA:
        raw = read(RAW, name)
        tables[name], stats[name], exceptions[name] = inspect(name, raw, tables)
    segment(tables)
    OUT.mkdir(parents=True, exist_ok=True)
    (ROOT / "reports").mkdir(exist_ok=True)
    checked = {}
    gaps = []
    for name, df in tables.items():
        df.to_csv(OUT / f"synthetic_{name}.csv", index=False)
        saved = read(OUT, name)
        checked[name], after, bad = inspect(name, saved, checked)
        if len(saved) != len(df) or len(bad) or after["Normalized"]:
            raise ValueError(f"Failed saved CSV validation for {name}")
        stats[name]["Saved gaps"] = after["Missing cells"]
        stats[name]["Saved errors"] = len(bad)
        for col, count in saved.isna().sum().items():
            if count:
                gaps.append(f"- {name}.{col} has {count} optional blanks.")
    segment(checked)
    for name in ["leads", "orders"]:
        saved = read(OUT, name)
        for col in ["region", "customer_type"]:
            if not saved[col].equals(checked[name][col].astype("string")):
                raise ValueError(f"Segment mismatch in {name}.{col}")
    summary = pd.DataFrame(stats).T
    summary.loc["Total"] = summary.sum()
    for name, excluded in exceptions.items():
        folder = RAW / "audit"
        folder.mkdir(exist_ok=True)
        excluded.to_csv(folder / f"synthetic_{name}_excluded.csv", index=False)
    lines = [
        "# Day 2 data quality report — SYNTHETIC ONLY",
        "",
        f"No client data was available. Fictional test records use seed {SEED}, INR and Asia/Kolkata time. "
        "The simulation covers 1 September through 28 December 2026. Defects were inserted for testing.",
        "",
        "## Row reconciliation",
        "",
    ]

    def grid(cols):
        lines.extend(
            ["| Dataset | " + " | ".join(cols) + " |", "|---|" + "---:|" * len(cols)]
        )
        for name, row in summary[cols].iterrows():
            lines.append(f"| {name} | " + " | ".join(map(str, row)) + " |")
        lines.append("")

    grid(
        [
            "Rows",
            "Duplicates",
            "Rejected",
            "Retained",
            "Missing cells",
            "Saved gaps",
            "Saved errors",
        ]
    )
    lines += [
        "Rows and missing cells describe raw inputs. Retained counts were checked after CSV reload. "
        "Duplicates are extra exact copies. Rejected excludes those copies. Saved errors count rows failing any validation.",
        "",
        "## Input issues by affected row",
        "",
    ]
    grid(
        [
            "Required gap",
            "Normalized",
            "Invalid category",
            "Invalid date",
            "Numeric",
            "Key format",
            "Foreign key",
            "Conflict",
            "Mismatch",
        ]
    )
    lines += [
        "Normalized counts valid category labels corrected for case or whitespace. Other flags can overlap. "
        "Numeric checks cover negative, malformed and nonfinite money, scale and refunds exceeding sales. "
        "Date checks include parse failures, customer creation and campaign bounds. Mismatch covers linked identities, campaign channels and overlapping cost geography.",
        "",
        "## Saved data checks",
        "",
        *gaps,
        "- Campaign blanks on organic or direct contacts are intentional. Costs are regional and have no outlet or customer assignment.",
        "- All eight CSVs passed required fields, category, amount, date, unique primary key, cost reference and foreign key checks on reload.",
        "- The 12 outlets span four regions. Leads and orders passed region and customer-type recomputation.",
        "",
        "## Treatment and limits",
        "",
        "Exact duplicates are removed. Conflicting keys and invalid rows are excluded without imputation. "
        "See data/raw/audit for labelled exception rows and reasons. Raw inputs remain unchanged.",
        "",
        "New means the earliest completed positive-net order per network customer, with numeric order ID breaking ties. "
        "Later eligible orders are Returning. Cancelled and fully refunded orders are Ineligible. "
        "Lead type depends on earlier eligible purchases. History is complete only within this simulation. "
        "Late leads lack full follow-up. No attribution or business performance was calculated.",
    ]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    print(run().to_string())
