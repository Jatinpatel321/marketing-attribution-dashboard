# Requirement analysis

## Executive summary

The cloud-kitchen network operates 12 outlets. The planned Power BI report will connect marketing activity to leads, first purchases and subsequent sales. The first decision for reviewers is whether the available identifiers and cost records support fair channel comparisons.

## Business problem

A repeat order generates sales but does not add a customer. Multiple marketing contacts can also make several campaigns appear responsible for the same sale. Management needs a consistent way to count outcomes once and compare them with spend at a matching level of detail.

## Project objectives

- Identify channels and campaigns associated with lead generation, acquisition and revenue.
- Compare cost efficiency alongside scale and data coverage.
- Show regional differences and distinguish new customer sales from returning customer sales.

## Project scope

The brief requires attribution, CPL, CPA, campaign comparison, segmentation, an interactive Power BI dashboard, screenshots and a short guide. Day 1 covers design and documentation only. Proposed exclusions are forecasting, automated budget changes, causal lift estimation and production deployment.

## Proposed stakeholders and their requirements

| Role | Decision | Information needed |
|---|---|---|
| Executive sponsor | Review growth and budget priorities | Sales, acquisitions, expenditure and coverage gaps |
| Marketing lead | Review channel mix | Lead volume, CPL, CPA, ROAS and unattributed share |
| Campaign manager | Decide which campaigns to investigate | Comparable dates, objectives, conversion and spend |
| Regional operations lead | Identify outlets needing attention | Region and outlet trends by customer type |
| Finance reviewer | Validate reported returns | Revenue basis, refunds, currency and cost reconciliation |
| Data owner | Approve reporting coverage | Source lineage, exceptions and identity match quality |

## Business questions

1. Which channels generate leads and which receive credit for first purchases?
2. Do campaigns with low CPL also acquire customers efficiently?
3. Where do returning customers account for most sales?
4. How much revenue lacks traceable marketing contact, and where is cost coverage incomplete?

## Functional requirements

| ID | Proposed behavior |
|---|---|
| F1 | Use stable network-wide customer IDs and classify each eligible order before report filtering. |
| F2 | Assign lead and order credit separately under the [attribution rules](Attribution_Strategy.md). Preserve unmatched outcomes. |
| F3 | Calculate all [defined KPIs](KPI_Definitions.md) and compare campaigns over consistent periods. |
| F4 | Support region or customer segmentation for every metric, using actual regional spend for cost metrics. Flag unsupported slices. |
| F5 | Deliver four linked [report pages](Dashboard_Blueprint.md) with drill-down, filter reset and metric guidance. |

## Proposed non-functional requirements

- Use pseudonymous identifiers, restrict extract access and review screenshots and exports for sensitive fields before sharing.
- Document source versions, refresh time, transformations and exceptions so another analyst can reproduce totals.
- Target common filter responses within three seconds on an agreed test machine. Confirm volume and hardware before acceptance.
- Use readable labels, keyboard navigation, descriptive visual titles and text cues alongside color.

## Project deliverables

Day 1 provides the repository layout and six planning documents. Later handoffs include cleaned data in controlled storage, Python and SQL work, attribution checks, a Power BI Desktop report with DAX measures, validation evidence, screenshots and a short user guide.

## Proposed acceptance criteria

| Coverage | Verification for final review |
|---|---|
| F1 | Verify all 12 outlets against the approved roster. A customer buying at two outlets contributes one network acquisition and a subsequent repeat order. |
| F2 | Confirm one baseline credit per eligible event. Reconcile attributed plus unattributed orders and revenue to source totals at currency precision. |
| F3 | Independently recompute the KPI set for a selected period and campaign. Test zero, missing and partial denominators. |
| F4 | Reconcile regional sums including unknowns. Verify spend appears once and unsupported cost ratios are blank. Missing regional cost evidence leaves regional cost acceptance pending. |
| F5 | Exercise all four pages, drill paths and reset. Verify screenshots and guide cover each page and explain exclusions. |
| Quality | Record timing, accessibility, privacy and repeat-refresh checks with outstanding issues and reviewer decisions. |

## Assumptions and limitations

Stakeholder roles and all measurement conventions are proposals. Confirm identity resolution, qualifying leads, eligible sales, reporting calendar, historical coverage and geographic cost detail with source owners. Anonymous contacts may reduce match coverage. Attribution describes observed journeys and cannot establish incremental impact.
