# Proposed Power BI dashboard blueprint

Use synchronized date and region selectors, visible active filters, reset controls and a refresh timestamp. Tooltips show metric definition, date basis, coverage and exclusions. Calculate credit and customer history before applying report filters.

## 1. Executive Overview

- **Decision** — Are first purchases and net sales moving together, and how much marketing cost accompanies that growth?
- **Cards** — Leads, acquisitions, orders, revenue, expenditure, CPL, CPA and ROAS.
- **Visuals** — Aligned sales and acquisition trend charts, ranked revenue by channel and a spend coverage indicator.
- **Filters** — Date, region and channel.
- **Navigation** — Drill year → month → day. Select a channel to open its attribution breakdown.

## 2. Marketing Channel Attribution

- **Decision** — Which channels receive lead and first-order credit? How much revenue remains unattributed?
- **Cards** — Credited leads, acquisitions, channel revenue contribution and unattributed revenue share.
- **Visuals** — Ranked channel sales bars including Unattributed, side-by-side lead and acquisition counts, and an unmatched-reason matrix. Label the last-touch model and window.
- **Filters** — Date, region, channel and customer type. Keep the unmatched share based on all channels in the selected date, region and customer scope.
- **Navigation** — Drill channel → campaign → day. Open campaign details with the selected filters.

## 3. Campaign Performance

- **Decision** — Which comparable campaigns combine low lead costs with strong acquisition efficiency?
- **Cards** — Spend, CPL, CPA, mature cohort conversion and ROAS.
- **Visuals** — Sortable campaign scorecard using the [KPI dictionary](KPI_Definitions.md), CPA versus acquisitions scatter sized by spend and a daily trend. Show active dates, mature lead base and coverage alongside rankings.
- **Filters** — Date, region, channel, objective and campaign. Compare like objectives over common active dates. Exclude unsupported points from the scatter and retain flagged matrix rows.
- **Navigation** — Drill campaign → region → outlet for supported values. Open the segmentation page with campaign context.

## 4. Regional and Customer Segmentation

- **Decision** — Where are new buyers concentrated, and which outlets depend on repeat sales?
- **Cards** — Leads, acquisitions, orders, net revenue and average order value.
- **Visuals** — Region and outlet matrix with volume, sales and covered costs, stacked New/Returning/Unknown sales bars and order trends by customer type.
- **Filters** — Date, region, outlet, customer type, channel and campaign.
- **Navigation** — Drill region → outlet → customer type. Select an outlet to cross-filter the trend and inspect sales composition.

## Interaction checks

Regional costs require documented expense geography. Hide costs and dependent ratios on customer-type slices, including matrix rows. Explain unavailable detail in tooltips. Keep Unknown geography distinct from Unallocated spend. Show incomplete cohort follow-up separately. Verify reset clears carried filters and that returning orders never increase acquisitions.
