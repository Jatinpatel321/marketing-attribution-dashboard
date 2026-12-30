"""Render Day 3 key relationships with Matplotlib."""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(figsize=(15, 10))
ax.set(xlim=(0, 15), ylim=(0, 10))
ax.axis("off")
navy, teal = "#153454", "#08776e"
ax.text(.45, 9.48, "Marketing analytics   /   Synthetic data model", size=22, weight="bold", color=navy)
ax.text(.45, 9.05, "PostgreSQL    •    Arrows run from one parent to many children    •    Dashed links allow a null key", size=12)


def box(x, y, name, fields, fact=False):
    color = teal if fact else navy
    ax.add_patch(FancyBboxPatch((x-2,y-1),4,2,boxstyle="round,pad=0.03,rounding_size=.1",
                                facecolor="#f2f7fa",edgecolor=color,lw=1.5))
    ax.text(x-1.84,y+.56,name,weight="bold",fontsize=13,color=color)
    ax.text(x-1.84,y+.31,fields,va="top",linespacing=1.45,fontsize=10.5,color=navy)


def link(*points, optional=False):
    style = "--" if optional else "-"
    for a,b in zip(points[:-2],points[1:-1]):
        ax.plot(*zip(a,b),color=navy,ls=style)
    ax.annotate("",xy=points[-1],xytext=points[-2],
                arrowprops=dict(arrowstyle="-|>",color=navy,lw=1.5,ls=style,mutation_scale=16))


box(2.5,7.5,"outlets","PK   outlet_id\noutlet_name, region, active")
box(7.5,7.5,"orders","PK   order_id\nFK   customer_id\nFK   outlet_id + region\norder_date, customer_type, net_sales",True)
box(12.5,7.5,"customers","PK   customer_id\ncreated_at")
box(2.5,4.6,"marketing_expenditure","PK   spend_id    •    UQ   source_line_ref\nFK   channel_id, campaign_id?, outlet_id?\nspend_date, region, amount",True)
box(7.5,4.6,"leads","PK   lead_id\nFK   customer_id\nFK   outlet_id + region\nlead_at, is_qualified, customer_type",True)
box(12.5,4.6,"marketing_touchpoints","PK   touch_id\nFK   lead_id + customer_id\nFK   channel_id, campaign_id?\ntouch_at, event_type",True)
box(2.5,1.6,"campaigns","PK   campaign_id\nFK   channel_id\nobjective, start_date, end_date")
box(7.5,1.6,"marketing_channels","PK   channel_id\nchannel_name, is_paid")
link((4.5,7.5),(5.5,7.5))
link((10.5,7.5),(9.5,7.5))
link((4,6.5),(4,6.05),(6.5,6.05),(6.5,5.6))
link((11,6.5),(11,6.05),(8.5,6.05),(8.5,5.6))
link((2,6.5),(2,5.6),optional=True)
link((13,6.5),(13,5.6))
link((9.5,4.6),(10.5,4.6))
link((2,2.6),(2,3.6),optional=True)
link((5.5,1.6),(4.5,1.6))
link((6.5,2.6),(6.5,3.1),(4,3.1),(4,3.6))
link((9.5,1.6),(11.5,1.6),(11.5,3.6))
link((3,.6),(3,.23),(13.5,.23),(13.5,3.6),optional=True)
fig.savefig(Path(__file__).resolve().parents[1]/"documentation/ER_Diagram.png",dpi=160,bbox_inches="tight")
