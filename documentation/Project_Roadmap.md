# Project roadmap

Planned dates follow the brief. Day 1 planning and Day 2 cleaning of a synthetic sample are complete. The source checklist remains open for actual client data. See the [quality report](../reports/Data_Quality_Report.md).

| Date | Activity | Expected handoff |
|---|---|---|
| 28 Dec 2026 | Requirement analysis and KPI planning | Requirements, measurement rules, schema, attribution proposal and report blueprint |
| 29 Dec 2026 | Dataset collection and cleaning | Source inventory, protected originals, cleaned copies and exception log |
| 30 Dec 2026 | Data transformation, modelling and EDA | Validated PostgreSQL relationships and exploratory quality review |
| 31 Dec 2026 | Channel attribution model | Order and lead credit with reconciliation checks |
| 1 Jan 2027 | Marketing KPI calculations and campaign comparison | Reviewed measures and comparable campaign groups |
| 2–3 Jan 2027 | Weekend leave | No work scheduled |
| 4 Jan 2027 | Power BI dashboard development | Four report pages and DAX measures |
| 5 Jan 2027 | Segmentation and interactive filters | Region, outlet and customer filters with spend safeguards |
| 6 Jan 2027 | Testing, screenshots and user guide | Test evidence, sanitized captures and short guide |
| 7 Jan 2027 | Final review and submission | Approved submission package |

## Day 2 entry checklist

- Obtain authorized extracts for the eight [entities](Dataset_Schema.md), field dictionaries, source owners, reporting period, extraction timestamps and source control totals.
- Request full order history or certified first-order records, touch history extending 30 days before the reporting period and follow-up coverage for lead cohorts.
- Confirm the 12-outlet region map, campaign identifiers, source time zones, currency, refund rules, lead qualification and spend breakdowns.
- Keep raw files in approved restricted storage. Record provenance and row counts before cleaning copies. Log missing fields, duplicates and unmatched keys. Escalate missing sources before deriving affected metrics.
