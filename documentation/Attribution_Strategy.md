# Proposed attribution strategy

## Model choice

| Model | Credit within the eligible journey | Advantage | Limitation |
|---|---|---|---|
| First touch | Earliest eligible contact receives 100% | Highlights discovery sources | Ignores later persuasion and depends on historical coverage |
| Last touch | Latest eligible contact receives 100% | Easy to audit against event timestamps and reconcile by campaign | Favors closing interactions and can understate discovery |
| Linear | Each of n unique eligible events receives 1/n | Recognizes assistance throughout a journey | Assumes equal influence and can overweight frequent contacts |

Recommend last touch for the first release. A single winning event keeps lead counts and order values traceable to source records. First touch and linear are potential sensitivity comparisons. None measures causal lift.

## Eligibility and windows

1. Deduplicate contacts by stable event identity. Confirm eligible event types with marketing. Provisionally include verified clicks and tracked visits, including recorded direct visits. Exclude impressions and automated traffic.
2. For a qualified lead, look back 30 elapsed days from lead_at. Match by explicit lead_id or verified customer_id. For a purchase, look back 30 elapsed days from ordered_at using verified customer identity, including unambiguous identity via a linked lead. Reject conflicting links.
3. Include the lower time boundary and the outcome timestamp. Exclude future contacts. For repeat orders also require contact after the previous eligible purchase. Sort by touch_at then touch_id, taking the greatest pair for last touch. Calculate before date or channel filters.
4. Use the winning contact’s channel and campaign. A known channel without a campaign stays in No campaign recorded. With no eligible match, retain the outcome in Unattributed and record the reason, such as missing identity, insufficient history or no qualifying contact. Never infer direct traffic from missing evidence.

## Reconciliation controls

One baseline row per lead_id or order_id carries the winning credit. An acquisition inherits its first order’s credit and adds no second revenue entry. A lead and purchase may use the same contact because they measure different outcomes. [Lead cohort conversion](KPI_Definitions.md#interpretation-safeguards) is measured separately.

For any future linear comparison, keep unique outcome and contact pairs per model. Weights including unmatched fallback must sum to one per outcome. Multiply net revenue and outcome units by weights before summing. Round only for display. Keep model results separate and never multiply spend by contact count.

Test ties, duplicate events, window boundaries, repeat purchases and absent matches. Reconcile credited plus unmatched lead counts, orders, acquisitions and net sales against eligible source totals overall and by region. Review missing history separately before publishing comparisons.
