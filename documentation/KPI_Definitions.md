# Proposed KPI definitions

## Measurement contract

Use qualified, deduplicated inquiries and completed orders with positive sale amount remaining after refunds. Exclude cancelled and fully refunded orders. Confirm tax, delivery fee, discount and refund treatment with finance. Restate the original sale period for refunds under this proposal.

Rank eligible orders across all 12 outlets before filtering, using ordered_at then order_id. Only the first eligible purchase is an acquisition. Each subsequent purchase is a repeat order, including purchases at a different outlet. With incomplete history, show Unknown and flag acquisition coverage.

Use lead date for leads, order date for sales and acquisitions, and spend date for expenses. CPL and CPA compare same-period flows. Conversion uses a separate lead cohort. Apply [baseline credit](Attribution_Strategy.md) once per event.

## KPI dictionary

Required fields below supplement common [schema](Dataset_Schema.md) fields. Lead metrics require lead_id, lead_at, is_qualified, customer_id and outlet_id. Order metrics require order_id, ordered_at, customer_id, outlet_id, status, sale_amount, refund_amount and currency. Expense metrics require spend_id, spend_date, amount, currency, channel_id, campaign_id, outlet_id and region. Channel and campaign slices of outcomes use credited channel_id and campaign_id. Region comes from outlets.region or reported expense geography.

**R** supports region, **T** supports event-time customer type. All rows support date, channel and campaign subject to coverage. Recompute ratios from filtered totals at every level. A zero or missing denominator returns blank with a reason. Counts and sums have no denominator and show zero only for confirmed empty activity. Missing coverage stays blank or explicitly partial.

| KPI | Definition and formula | Required inputs | Aggregation and segments | Business use |
|---|---|---|---|---|
| Total leads | Qualified inquiries L = distinct qualified lead IDs | Lead fields | Distinct count, R/T by lead | Measure demand |
| Total acquisitions | Customers making a first eligible purchase A = distinct customers on first orders | Order fields and full history | Distinct count, R/T by first order, Returning contributes zero | Track customer growth |
| Total orders | Eligible purchases O = distinct eligible order IDs | Order fields | Distinct count, R/T by order | Measure sales volume including repeats |
| Total revenue | Net sales V = sum of sale_amount less refund_amount on eligible orders | Order fields | Sum once per order, R/T | Quantify sales value |
| Marketing expenditure | Recorded marketing cost S = sum of unique expense lines | Expense fields | Sum by spend_id, R only where supported | Monitor budget use |
| Cost per lead | Period cost per qualified inquiry = S / L | Expense and lead fields | Ratio of totals, R | Compare demand generation cost |
| Cost per acquisition | Period cost per first buyer = S / A | Expense and order fields with history | Ratio of totals, R | Compare acquisition efficiency |
| Conversion rate | Share of mature qualified prospect leads matched to first purchases = 100 × converted cohort leads / eligible cohort leads | Lead and order fields, history, observation cutoff | Distinct lead IDs on both sides, R/T at lead, returning excluded | Assess prospect conversion |
| Return on advertising spend | Paid sales per ad currency unit = paid credited V / advertising S | Order and expense fields, is_paid and verified ad cost classification | Ratio of paid totals, R, display as multiple | Evaluate advertising yield before margin |
| Average order value | Net sales per order = V / O | Order fields | Ratio of totals, R/T | Compare basket value |
| Channel revenue contribution | Share of sales = 100 × channel V / all-channel V | Order fields and channel credit | Remove channel and campaign filters only from denominator, R/T | Identify dependence on channels |
| Campaign performance | Scorecard per campaign of L, A, O, V, S, CPL, CPA, conversion and ROAS | All component fields plus campaign_id, objective, start_date, end_date | Recalculate each component by ID, R and T for supported components. Inherit blank rules | Compare campaigns with similar objectives and exposure periods |

## Interpretation safeguards

- For the dashboard's unattributed revenue share, use the channel contribution formula with Unattributed as the numerator category and ignore channel and campaign selections throughout. Credited leads exclude unmatched leads. Total leads include them.
- Use the last confirmed complete order timestamp as the cohort observation cutoff. A lead matures when its timestamp plus 30 elapsed days is at or before that cutoff. Assign purchases against all eligible leads before restricting to mature cohorts.

- Match each first purchase to the most recent qualified, identifiable prospect lead for that customer within the preceding 30 days, breaking ties by highest lead_id. Match before filtering. Count only leads with 30 days of follow-up in both cohort terms. Exclude unknown histories and identities and disclose exclusions. Use the lead’s marketing credit and region for cohort conversion. Acquisition credit can differ.
- Include Unattributed in all-channel sales. Shares sum to 100% across the complete channel set when sales are positive. A campaign slice shows its contribution to all sales.
- Apply [expense coverage rules](Dataset_Schema.md#cost-geography-and-coverage) to every cost measure. Confirm paid channel expenses are exclusively advertising or request an expense category before reporting ROAS. Never treat missing spend as free activity.
