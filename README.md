# Marketing Attribution Dashboard — Food & Beverage

A planned Power BI report for a cloud-kitchen network operating 12 outlets. The project will show how channels and campaigns contribute to qualified leads, first purchases and sales across regions.

**Day 3 complete on synthetic data only.** No client extracts were available. Business definitions remain provisional. Attribution, final marketing KPIs and Power BI are pending. Submission is scheduled for 7 January 2027.

## Day 3 verification and reproduction

Two PostgreSQL loads matched all 15,098 rows across eight tables, with zero duplicate keys or orphan references. All 12 outlets have leads and eligible purchases. The 1,529 eligible orders total INR 659,812 net. Separately, 2,856 regional cost lines total INR 235,802. Channel lead counts overlap and must not be summed.

Read the [EDA report and seven charts](reports/EDA_Report.md), [executed notebook](notebooks/02_Exploratory_Data_Analysis.ipynb), [database model and local restart instructions](documentation/Database_Model.md) and [ER diagram](documentation/ER_Diagram.png). Review the [schema](sql/01_create_schema.sql) and [EDA queries](sql/02_exploratory_analysis.sql).

Prepare the Day 2 sample below if missing. Use Python 3.12 and a running PostgreSQL server. This machine has a dedicated loopback instance on port 55432. On another machine set PGHOST, PGPORT, PGUSER and PGPASSWORD in the environment or a private, ignored .env in the project root. Environment values take precedence. Use a role that can create marketing_analytics via the postgres database or pre-create marketing_analytics and grant schema creation rights.

Run from the project root. The loader calls the transformer and **replaces the eight tables? contents in day3_synthetic** in a single transaction. The standalone transformer verifies inputs without writing to PostgreSQL.

```powershell
py -3.12 -m pip install -r requirements.txt
py -3.12 scripts/transform_data.py
py -3.12 scripts/load_database.py
py -3.12 scripts/explore.py
$env:TEST_DAY3 = '1'
py -3.12 -m unittest discover -s tests -v
```

Run all notebook cells to refresh embedded outputs from the same SQL and plotting code. The database test uses rollback-only writes against the loaded synthetic schema. Without TEST_DAY3 it is skipped.

## Day 2 verification

The [quality report](reports/Data_Quality_Report.md) reconciles 15,119 synthetic input rows to 15,098 saved rows after removing 12 duplicate copies and isolating 9 invalid rows. The pipeline standardized 20 category labels. All eight cleaned files passed reload checks with zero invalid rows. The 4,293 remaining blank cells are optional campaign or outlet references.

The simulation uses seed 291226, INR and Asia/Kolkata time from 1 September through 28 December 2026. Four fictional regions contain three outlets each. Every CSV carries a SYNTHETIC origin label. Leads and orders include region and event-time customer type. Cancelled and fully refunded orders are marked Ineligible. Advertising expenditure stays at regional grain. No customer-level costs are inferred.

### Reproduce from the project root

Use Python 3.12. Install dependencies once. Run the generator only when synthetic inputs are absent. It refuses to overwrite existing files. The cleaner reads only the eight named synthetic inputs. Client extracts would require separate source mapping and validation.

```powershell
py -3.12 -m pip install -r requirements.txt
py -3.12 scripts/generate_synthetic.py
py -3.12 scripts/clean_data.py
py -3.12 -m unittest discover -s tests
```

For an existing sample, rerun just the cleaner and tests. The [executed notebook](notebooks/01_Data_Inspection_and_Cleaning.ipynb) also runs the shared pipeline and verifies the segments. The test rebuilds the sample in a temporary directory and compares raw and processed files byte for byte.

Find eight synthetic source CSVs in [data/raw](data/raw/), excluded records with reasons in [data/raw/audit](data/raw/audit/), and eight validated CSVs in [data/processed](data/processed/). CSVs are ignored by Git. A fresh checkout needs generation first.

## Objectives

- Separate customer acquisition from repeat business across outlets.
- Compare campaign volume, CPL, CPA and return on advertising spend.
- Explain regional and customer differences while disclosing gaps in marketing coverage.

## Proposed architecture and technology stack

1. Preserve approved extracts in restricted storage. Use Python, Pandas and NumPy for profiling, cleaning and validation.
2. Load validated entities into PostgreSQL through Psycopg. Prepare SQL reporting views with event-level credit and separate expenditure totals.
3. Import reporting facts and shared dimensions into Power BI Desktop. Use DAX for filter-aware counts, ratios and coverage indicators.
4. Reconcile totals before releasing four interactive pages, screenshots and a short user guide.

Use Git and GitHub for approved source files and documentation. Keep credentials, source data and embedded Power BI data out of version control. Review exports and screenshots before sharing. The dependency list is provisional.

## Directory structure

| Path | Intended contents |
|---|---|
| data/raw/ | Protected original extracts |
| data/processed/ | Cleaned working files |
| notebooks/ | Exploratory analysis |
| scripts/ | Python processing |
| sql/ | PostgreSQL definitions and reporting queries |
| dashboard/ | Power BI working files |
| documentation/ | Planning documents and user guide |
| reports/ | Reviewed summaries |
| screenshots/ | Sanitized report captures |
| tests/ | Validation and reconciliation checks |
| README.md | Project entry point |
| requirements.txt | Python dependencies for cleaning, notebook execution and database access |
| .gitignore | Local file exclusions |

## Planning documents

Start with the [requirements and acceptance criteria](documentation/Requirement_Analysis.md). Review the [KPI definitions](documentation/KPI_Definitions.md), [dataset schema](documentation/Dataset_Schema.md) and [attribution strategy](documentation/Attribution_Strategy.md) together before approving the [dashboard blueprint](documentation/Dashboard_Blueprint.md).

## Roadmap

| Dates | Planned work |
|---|---|
| 28 Dec 2026 | Requirements and KPI planning |
| 29–31 Dec 2026 | Collection and cleaning, modelling and EDA, then attribution |
| 1 Jan 2027 | KPI calculations and campaign comparison |
| 2–3 Jan | Weekend leave |
| 4–5 Jan | Power BI development, segmentation and filters |
| 6 Jan | Tests, screenshots and guide |
| 7 Jan | Final review and submission |

See the [daily roadmap and Day 2 checklist](documentation/Project_Roadmap.md) for handoffs and data requests.
