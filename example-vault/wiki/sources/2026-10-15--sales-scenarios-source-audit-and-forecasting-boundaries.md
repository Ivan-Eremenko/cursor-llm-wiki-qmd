---
type: source
title: Audit: DWH Pipeline Boundaries and Methodological Validation
description: Critical review of responsibility boundaries between the Oracle pricing source and the DWH ETL layer, separating retrospective What-If simulation from predictive forecasting.
resource: raw/2026-10-15--sales-scenarios-source-audit-and-forecasting-boundaries.md
tags:
  - source-method
  - category
  - boundary
created: 2026-10-15
updated: 2026-10-15
author: DWH & BI Analytics Team
confidence: high
---

# Audit: DWH Pipeline Boundaries and Methodological Validation

Architectural audit of the category scenario modeling data pipeline, responsibility boundaries between the upstream `[ORGANIZ].[T_BI_CAT_MODELING]` table and the DWH `[dbo].[pu te]` / `[dbo].[pu tf]` stored procedures, and methodological validation of open questions documented in the [[scenarios-open-questions-and-limitations|scenario limitations analysis card]].

## Key Points

- **Precalculated scenario metrics arrive 100% ready from the upstream source:** [[oracle-dwh|Oracle DWH]] runs a 20-hour batch-level repricing job and publishes the resulting `analytical_category_amount` field via `T_BI_CAT_MODELING`. The DWH layer performs strictly ETL operations (staging cleanup, surrogate key mapping, soft-delete filtering) without recalculating simulated revenue.
- **Root cause of methodological contradictions — conflating two distinct concepts:** Concept A (retrospective [[counterfactual-category-simulation|What-If simulation]] over a closed historical period) is fully implemented in production. Concept B (forward-looking 6-month dynamic forecast) exists solely on the customer's conceptual UI mockup as a wireframe sketch.
- **Clear division of responsibilities:** The upstream pricing engine computes batch-level repricing, while DWH and the [[olap-cube|Reporting OLAP Cube]] provide dimensional alignment and comparative margin analytics.

## Details

### 1. Upstream Source Layer (Oracle)

- **Table:** `[ORGANIZ].[T_BI_CAT_MODELING]`
- **Generation Process:** On the 2nd–3rd of each month, the [[monthly-category-recalculation|scheduled monthly job]] executes a 20-hour batch-level repricing run. It takes all receipts from the prior closed month and virtually reprices them across every candidate [[pharmacy-category|pharmacy category]] (scale 0, 7–10), accounting for regulated essential drug (VED) caps, online order exclusions, and High-Margin Product (HMP) rules.
- **Output Grain:** `calc_date` + `partner_id` + `current_category_id` + `analytical_category_id` + `marketing_cat_id` → `analytical_category_amount`.

### 2. DWH Staging (`te`) and Fact (`tf`) Layers

- Stored procedure `[dbo].[pu te Sales scenarios by pharmacy category]` runs `TRUNCATE` + `INSERT WITH (TABLOCKX)` from `[ORGANIZ].[T_BI_CAT_MODELING]` and enriches category names.
- Stored procedure `[dbo].[pu tf Sales scenarios by pharmacy category]` replaces the `@StartDate`..`@EndDate` date slice, maps natural keys to surrogate IDs, and filters `is_del_flag = 0`. The `analytical_category_amount` column is passed through unchanged.

### 3. Analytical View & OLAP Cube Layer (`ast.vf` → `M400`)

- In `OLAP.bim`, the following DAX measures are evaluated:
  - `[Simulated Revenue] = SUM('M400'[Analyzed Category Amount])`
  - `[Simulated Gross Profit] = [Simulated Revenue] - [Sales at Supplier Cost incl. VAT (M900)]`
  - `[Gross Profit Delta] = [Simulated Gross Profit] - [Gross Profit]`

## Entities Mentioned

- [[oracle-dwh|Oracle DWH]]
- [[pharmacy-category|Pharmacy Category]]
- [[olap-cube|Reporting OLAP Cube]]

## Concepts Mentioned

- [[counterfactual-category-simulation|Counterfactual Category Simulation]]
- [[monthly-category-recalculation|Monthly Category Recalculation]]
- [[like-for-like-comparison|Like-for-Like (LFL) Comparison]]

## Follow-ups

- Confirm with business stakeholders whether a predictive 6-month forecasting block is required on the dashboard at all, or whether the UI should focus strictly on comparing retrospective scenarios across closed periods.
- Maintain a clear distinction in project documentation between "counterfactual (What-If) repricing" and "predictive dynamic forecasting".
