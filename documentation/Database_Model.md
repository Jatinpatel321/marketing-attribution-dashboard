# PostgreSQL model for Day 3

Database `marketing_analytics` contains schema `day3_synthetic`. Every row requires the SYNTHETIC marker. This implementation matches the supplied simulation. Revisit nullability, geography, currency, history and identity rules before adapting the [proposed schema](Dataset_Schema.md) to client extracts.

![Key relationships](ER_Diagram.png)

## Grain and keys

| Table | Rows | Primary key | Relationship and grain |
|---|---:|---|---|
| customers | 2,500 | customer_id | One network identity with creation time |
| outlets | 12 | outlet_id | One kitchen in one of four regions |
| marketing_channels | 6 | channel_id | One unique channel name with paid flag |
| campaigns | 8 | campaign_id | One campaign belongs to one channel |
| leads | 3,319 | lead_id | One inquiry per event, linked to a customer and outlet |
| marketing_touchpoints | 4,747 | touch_id | One contact linked to a lead, customer, channel and optional campaign |
| orders | 1,650 | order_id | One header linked to a customer and outlet |
| marketing_expenditure | 2,856 | spend_id | One regional daily cost line with unique source_line_ref |

Each parent can have many children. Composite foreign keys enforce the outlet region on leads and orders, lead identity on contacts, and campaign channel on contacts and expenses. Independent channel keys remain required when campaign IDs are null. All 1,437 blank contact campaign IDs remain null. The outlet FK on expenditure is reserved for future scope changes. A check enforces null for all regional lines. The eight tables deliberately have no order-to-contact or cost-to-order link.

## Transformation and controls

- The transformer rebuilds Day 2 in temporary storage and verifies the report and cleaned data, including category normalization, campaign dates, identity checks and segmentation. IDs become integers, flags become booleans and categorical values use the validated vocabulary.
- Timestamps retain their instant in TIMESTAMPTZ. Local order_date uses Asia/Kolkata even when the server timezone differs. Campaign bounds and expense days are dates. Monetary values use Decimal and NUMERIC(16,2) in INR.
- Completed sales less refunds must be positive for eligibility. Cancelled or fully refunded orders retain Ineligible and zero net sales. The earliest eligible network purchase by timestamp then numeric order ID is New. Later purchases are Returning. Only strictly earlier eligible purchases make a lead Returning.
- Indexes support customer chronology, outlet dates, contact lookups, channel and campaign grouping, and regional spend. See [DDL](../sql/01_create_schema.sql) for all keys and checks.
- A refresh truncates only the eight synthetic tables together without CASCADE. COPY, full row comparison and total checks run in one transaction. Failure rolls back the refresh. Database creation is separate. Existing table definitions are not migrated automatically.
- Group orders and costs independently. Count distinct lead IDs within each channel and keep unlinked leads in the coverage check. Never allocate regional expense to customers or outlets.

## Local instance

This run used a separate PostgreSQL 18 cluster at `%LOCALAPPDATA%\MarketingAnalyticsPG18` listening only on 127.0.0.1 port 55432. Password authentication uses SCRAM. The project-local ignored .env contains the generated login for this cluster. Keep it private. The instance runs manually and does not start automatically after a reboot.

If stopped, start it from PowerShell with

```powershell
$cluster = "$env:LOCALAPPDATA\MarketingAnalyticsPG18"
& 'C:\Program Files\PostgreSQL\18\bin\pg_ctl.exe' -D $cluster -l "$cluster\server.log" start
```

See the [README](../README.md) for reproduction on another server. Regenerate the diagram with `py -3.12 scripts/draw_model.py` after updating its key labels for any schema changes.
