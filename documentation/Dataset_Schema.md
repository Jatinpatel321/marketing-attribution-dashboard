# Proposed dataset schema

PostgreSQL logical design for source review. Availability is unverified. PK means primary key, FK means foreign key and ? indicates nullable. IDs are stable across refreshes. Timestamps use TIMESTAMPTZ with reporting dates derived in the agreed local time zone. Monetary fields use a single approved currency per comparison.

## Entity dictionary

| Entity and grain | Columns and PostgreSQL types | Validation and relationships |
|---|---|---|
| customers, one network customer | customer_id BIGINT PK, created_at TIMESTAMPTZ | Pseudonymous ID unique across outlets. Check creation against event history. One customer may have many leads, contacts and orders. |
| outlets, one outlet | outlet_id INTEGER PK, outlet_name TEXT, region TEXT, active BOOLEAN | Confirm 12 operating outlets against roster. Require a controlled region and preserve historical mappings if boundaries change. |
| marketing_channels, one source channel | channel_id INTEGER PK, channel_name TEXT, is_paid BOOLEAN | Unique normalized name. Review paid classification. One channel has many campaigns and contacts. |
| campaigns, one channel-specific campaign | campaign_id BIGINT PK, channel_id INTEGER FK, campaign_name TEXT, objective TEXT, start_date DATE, end_date DATE? | FK to marketing_channels. End on or after start. Split cross-channel activity only with source identifiers. Names need not be unique. |
| leads, one recorded inquiry | lead_id BIGINT PK, customer_id BIGINT? FK, outlet_id INTEGER? FK, lead_at TIMESTAMPTZ, is_qualified BOOLEAN | FKs to customers and outlets. Require documented qualification and source deduplication. Preserve unresolved identities and unknown outlets. |
| marketing_touchpoints, one observed contact | touch_id BIGINT PK, customer_id BIGINT? FK, lead_id BIGINT? FK, channel_id INTEGER FK, campaign_id BIGINT? FK, touch_at TIMESTAMPTZ, event_type TEXT | FKs to customers, leads, marketing_channels and campaigns. Check campaign channel and dates, valid event types and consistent linked identities. Unlinked events remain in coverage review. |
| orders, one order header | order_id BIGINT PK, customer_id BIGINT FK, outlet_id INTEGER FK, ordered_at TIMESTAMPTZ, status TEXT, sale_amount NUMERIC(16,2), refund_amount NUMERIC(16,2), currency CHAR(3) | FKs to customers and outlets. Validate status, nonnegative amounts, refund at most sale amount and valid currency. Resolve missing customer keys before certifying acquisition counts. |
| marketing_expenditure, one unique source cost line per day at its reported scope | spend_id BIGINT PK, source_line_ref TEXT UNIQUE, spend_date DATE, channel_id INTEGER FK, campaign_id BIGINT? FK, outlet_id INTEGER? FK, region TEXT?, amount NUMERIC(16,2), currency CHAR(3) | FKs to marketing_channels, campaigns and outlets. Verify nonnegative expense, currency and campaign consistency. Use outlet or direct region or neither. Validate direct region against approved list. Review credits separately. |

## Relationship and model design

All FKs point to the corresponding PK. Enforce uniqueness and referential integrity before publishing. Use a composite campaign and channel check where both keys occur. Compare source counts and monetary totals before and after joins. Quarantine conflicting records and report their value.

Proposed reporting dimensions are date, geography, customer type, channel and campaign. Filter facts in one direction through unique dimension keys. Use a single channel-to-campaign filter path with explicit buckets for missing campaigns. Keep leads, order outcomes and expenses separate. Use the [attribution strategy](Attribution_Strategy.md) to attach baseline credit to each outcome before aggregating. Do not join raw contacts or expenses directly to order rows.

Derive order type by ranking eligible purchases across the entire network by ordered_at then order_id. The first is New and later purchases are Returning. For leads, prior eligible purchase history determines Returning, otherwise a known prospect is New. Use Unknown for insufficient evidence. A certified first order ID can replace unavailable prior history for orders. Derive outcome region from the event outlet, retaining Unknown separately.

## Cost geography and coverage

- For outlet expense, derive region from the outlet. For direct regional expense, retain the region and leave outlet empty. Network expense has neither and stays in an Unallocated bucket.
- Obtain mutually exclusive detail lines. Reconcile rollups separately and exclude overlapping summary rows. If only period totals exist, revise the grain to source periods and disable unsupported daily slices.
- Sum each line once. Never distribute spend by leads, orders, customer type or assumed equal weights. Campaign and outlet filters require actual detail at that level.
- Reconcile network expense to regional expense plus Unallocated. Display partial known amounts with a warning and suppress ratios where relevant costs are incomplete. Customer-type filters suppress spend and cost-based measures. Regional cost reporting requires regional or outlet records from the provider.
