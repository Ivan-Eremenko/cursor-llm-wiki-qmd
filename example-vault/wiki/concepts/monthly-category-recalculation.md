---
type: concept
title: Monthly Category Recalculation
description: Scheduled month-end batch procedure calculating category performance and scenario repricing across closed monthly sales.
tags:
  - source-method
  - assortment
created: 2026-10-14
updated: 2026-10-15
aliases:
  - Monthly Category Repricing Job
source_count: 1
confidence: high
---

# Monthly Category Recalculation

Scheduled monthly batch procedure that recalculates store-level economic indicators and counterfactual category pricing scenarios at the beginning of each month over the closed prior month's sales.

## Definition

An operational batch workflow in which actual receipt transactions from the preceding closed calendar month are re-evaluated through the pricing engine's markup algorithms to record baseline performance and populate the [[counterfactual-category-simulation|counterfactual category simulation]] dataset.

## Scope

- **Schedule:** Runs once a month on the 2nd–3rd (after all POS and inventory postings for the prior month are finalized across the network).
- **Execution Environment:** Scheduled batch job inside [[oracle-dwh|Oracle DWH]].
- **Runtime:** Approximately 20 hours of continuous batch computation across the entire pharmacy network.
- **Calculation Granularity:** Batch-level receipt repricing subsequently aggregated to the pharmacy and category level in `T_BI_CAT_MODELING`.
- **Output:** Monthly historical snapshots (`2026-07-01`, `2026-08-01`, `2026-09-01`, etc.) propagated into the [[olap-cube|Reporting OLAP Cube]] and management dashboards.

## Examples

- The scheduled run on September 3 computes actual August performance across all active pharmacies and generates counterfactual revenue totals across the full [[pharmacy-category|pharmacy category]] scale.

## Citations

1. [[2026-10-15--sales-scenarios-source-audit-and-forecasting-boundaries|Audit: DWH Pipeline Boundaries and Methodological Validation]] — batch execution parameters (2nd–3rd of the month, 20-hour runtime, population of `T_BI_CAT_MODELING`).

## Related

- [[oracle-dwh|Oracle DWH]]
- [[counterfactual-category-simulation|Counterfactual Category Simulation]]
- [[pharmacy-category|Pharmacy Category]]

## Open Questions

- What database lock or contention risks does the 20-hour batch run create during business hours at the start of the month?
- Does the procedure support checkpointing and automatic restart if an intermediate step fails?
