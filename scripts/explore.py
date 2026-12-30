"""Execute the named SQL blocks and render synthetic EDA figures."""
from contextlib import closing
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from load_database import connect, ROOT

OUTPUT = ROOT / "reports/charts"


def query():
    blocks = (ROOT / "sql/02_exploratory_analysis.sql").read_text("utf-8-sig").split("-- @")
    results = {}
    with closing(connect()) as db, db.cursor() as cur:
        cur.execute(blocks[0])
        for block in blocks[1:]:
            name, sql = block.split("\n", 1)
            cur.execute(sql)
            results[name] = pd.DataFrame(cur.fetchall(), columns=[c.name for c in cur.description])
        cur.execute("SELECT sum(net_sales), count(*) FILTER(WHERE net_sales>0) FROM orders")
        sales, count = cur.fetchone()
        for name in ("outlets", "regions", "segments", "months"):
            frame = results[name]
            if (frame.net_inr.sum(), frame.purchases.sum()) != (sales, count):
                raise ValueError(name)
        cur.execute("SELECT sum(amount), count(*) FROM marketing_expenditure")
        costs = results["campaigns"]
        if cur.fetchone() != (costs.spend_inr.sum(), costs.cost_lines.sum()):
            raise ValueError("Campaign reconciliation")
    return results


CHARTS = {
    "channels": ("linked_leads", "Distinct leads with a linked contact", "Channels overlap"),
    "outlets": ("net_inr", "Net sales by outlet", "INR"),
    "regions": ("net_inr", "Net sales by region", "INR"),
    "segments": ("purchases", "Eligible purchases by customer type", "At order time"),
    "months": ("net_inr", "Monthly net sales", "INR  /  December through 28 Dec"),
    "campaigns": ("spend_inr", "Recorded campaign expenditure", "INR  /  regional lines"),
    "frequency": ("customers", "Customers by purchase count", "Eligible orders per customer on left"),
}


def chart(name, df):
    field, title, unit = CHARTS[name]
    sns.set_theme(style="whitegrid", font_scale=0.95)
    fig, ax = plt.subplots(figsize=(9, 2.5 + len(df)*0.36), layout="constrained")
    sns.barplot(x=df[field].astype(float), y=df.iloc[:, 0].astype(str), orient="h",
                errorbar=None, color="#11796f", saturation=1, ax=ax)
    ax.bar_label(ax.containers[0], fmt=lambda v: f"{v:,.0f}", padding=5)
    ax.set_xlim(0, float(df[field].max())*1.23)
    ax.set(xlabel="", ylabel="")
    ax.set_title(title, loc="left", weight="bold", fontsize=15, color="#153454", pad=16)
    ax.tick_params(bottom=False, labelbottom=False)
    ax.grid(False)
    sns.despine(left=True, bottom=True)
    fig.supxlabel("SYNTHETIC    /    Sep–Dec 2026    /    " + unit, fontsize=10, color="#466078")
    OUTPUT.mkdir(exist_ok=True)
    fig.savefig(OUTPUT / f"{name}.png", dpi=155)
    plt.close(fig)
    return OUTPUT / f"{name}.png"


if __name__ == "__main__":
    for name, table in query().items():
        print(name, table.to_string(index=False))
        if name in CHARTS:
            chart(name, table)
