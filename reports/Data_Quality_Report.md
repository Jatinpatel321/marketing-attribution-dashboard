# Day 2 data quality report — SYNTHETIC ONLY

No client data was available. Fictional test records use seed 291226, INR and Asia/Kolkata time. The simulation covers 1 September through 28 December 2026. Defects were inserted for testing.

## Row reconciliation

| Dataset | Rows | Duplicates | Rejected | Retained | Missing cells | Saved gaps | Saved errors |
|---|---:|---:|---:|---:|---:|---:|---:|
| outlets | 15 | 3 | 0 | 12 | 0 | 0 | 0 |
| marketing_channels | 6 | 0 | 0 | 6 | 0 | 0 | 0 |
| customers | 2500 | 0 | 0 | 2500 | 0 | 0 | 0 |
| campaigns | 8 | 0 | 0 | 8 | 0 | 0 | 0 |
| leads | 3319 | 0 | 0 | 3319 | 0 | 0 | 0 |
| marketing_touchpoints | 4752 | 3 | 2 | 4747 | 1438 | 1437 | 0 |
| orders | 1658 | 3 | 5 | 1650 | 1 | 0 | 0 |
| marketing_expenditure | 2861 | 3 | 2 | 2856 | 2861 | 2856 | 0 |
| Total | 15119 | 12 | 9 | 15098 | 4300 | 4293 | 0 |

Rows and missing cells describe raw inputs. Retained counts were checked after CSV reload. Duplicates are extra exact copies. Rejected excludes those copies. Saved errors count rows failing any validation.

## Input issues by affected row

| Dataset | Required gap | Normalized | Invalid category | Invalid date | Numeric | Key format | Foreign key | Conflict | Mismatch |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| outlets | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| marketing_channels | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| customers | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| campaigns | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| leads | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| marketing_touchpoints | 0 | 5 | 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| orders | 1 | 5 | 0 | 1 | 2 | 0 | 1 | 0 | 0 |
| marketing_expenditure | 0 | 5 | 0 | 1 | 1 | 0 | 0 | 0 | 0 |
| Total | 1 | 20 | 1 | 2 | 3 | 0 | 2 | 0 | 0 |

Normalized counts valid category labels corrected for case or whitespace. Other flags can overlap. Numeric checks cover negative, malformed and nonfinite money, scale and refunds exceeding sales. Date checks include parse failures, customer creation and campaign bounds. Mismatch covers linked identities, campaign channels and overlapping cost geography.

## Saved data checks

- marketing_touchpoints.campaign_id has 1437 optional blanks.
- marketing_expenditure.outlet_id has 2856 optional blanks.
- Campaign blanks on organic or direct contacts are intentional. Costs are regional and have no outlet or customer assignment.
- All eight CSVs passed required fields, category, amount, date, unique primary key, cost reference and foreign key checks on reload.
- The 12 outlets span four regions. Leads and orders passed region and customer-type recomputation.

## Treatment and limits

Exact duplicates are removed. Conflicting keys and invalid rows are excluded without imputation. See data/raw/audit for labelled exception rows and reasons. Raw inputs remain unchanged.

New means the earliest completed positive-net order per network customer, with numeric order ID breaking ties. Later eligible orders are Returning. Cancelled and fully refunded orders are Ineligible. Lead type depends on earlier eligible purchases. History is complete only within this simulation. Late leads lack full follow-up. No attribution or business performance was calculated.
