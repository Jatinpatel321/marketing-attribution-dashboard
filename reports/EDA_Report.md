# Day 3 exploratory analysis | Synthetic data only

**1 September – 28 December 2026 · Asia/Kolkata · INR**

The simulation contains 1,529 eligible purchases worth INR 659,812 across all 12 outlets. Of 2,500 simulated customers, 365 purchased more than once. These observations describe a generated sample and provide no evidence of marketing effectiveness.

## Lead coverage

Of 3,319 inquiries, 264 have no linked touchpoint, 1,928 have one distinct channel and 1,127 have several. The 4,747 contacts represent 4,329 distinct lead–channel pairs. Paid Search appears on 1,233 leads, including 992 qualified inquiries. Paid Social appears on 1,104, including 890 qualified inquiries. Each channel counts a lead once regardless of repeated contacts. Adding the bars would count shared leads repeatedly.

![Distinct linked leads](charts/channels.png)

## Outlet sales and geography

Kitchen 10 recorded 158 eligible orders and INR 67,443, followed by Kitchen 12 with 144 and INR 64,509. Kitchen 01 recorded 103 and INR 43,801. The West includes both highest-volume outlets. South and North recorded equal purchase counts but different sales totals.

| Region | Purchases | Net INR |
|---|---:|---:|
| West | 429 | 185,759 |
| South | 372 | 163,132 |
| North | 372 | 156,960 |
| East | 356 | 153,961 |

![Outlet sales](charts/outlets.png)
![Regional revenue](charts/regions.png)

## Customer history

| Event-time segment | Inquiries | Eligible orders | Net INR |
|---|---:|---:|---:|
| New | 3,021 | 1,112 | 472,653 |
| Returning | 298 | 417 | 187,159 |

A first purchase can follow a New inquiry and precede a Returning inquiry. The columns count separate events. Among 1,112 buyers, 747 purchased once, 319 twice, 40 three times and 6 four times. Another 1,388 customers had no eligible purchase. The 417 repeat orders came from 365 distinct repeat buyers. Purchase history covers the simulation only.

![Purchase segments](charts/segments.png)
![Purchase frequency](charts/frequency.png)

## Monthly sales

September recorded INR 164,409 from 376 purchases. October and November were close at INR 220,720 from 518 and INR 222,756 from 521 respectively. December recorded INR 51,927 from 114 purchases through the 28th. The [generator](../scripts/generate_synthetic.py) stops adding customers after November 30 and allows only limited subsequent events. The December drop reflects this design and shortened window. It cannot establish seasonality.

![Monthly sales](charts/months.png)

## Recorded expenditure

Six campaigns each have 476 lines across 119 days and four regions. Recorded costs range from INR 38,764 for Display Dinner Bundle to INR 40,262 for Paid Search Lunch Trial. Neither Email campaign has recorded expenditure. Treat missing costs as unknown. Regional lines support no outlet or customer splits.

![Campaign costs](charts/campaigns.png)

## Verification

- The [Day 2 report](Data_Quality_Report.md) and eight cleaned files matched a fresh cleaning run. Of 15,119 input rows, 12 extra copies and 9 rejected rows were excluded. All 4,293 optional blanks remained null.
- Two loads each matched all 15,098 transformed rows field by field. Zero duplicate primary keys, duplicate cost references or orphan references were found. All 12 outlets had leads and eligible orders.
- Of 1,650 orders, 103 cancellations and 18 fully refunded completions contributed zero. Outlet, region, month and customer breakdowns each reconcile independently to 1,529 purchases and INR 659,812.
- Campaign results reconcile to 2,856 unique source cost lines and INR 235,802. Revenue and cost facts were aggregated separately.
- Both automated tests passed, including seven invalid database writes rejected and rolled back.

See the [executed notebook](../notebooks/02_Exploratory_Data_Analysis.ipynb) and [queries](../sql/02_exploratory_analysis.sql). No attribution, final marketing KPIs or dashboard work is included.
