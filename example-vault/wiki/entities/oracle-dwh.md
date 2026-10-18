---
type: entity
title: Oracle DWH
description: Core relational data warehouse and compute engine for batch-level repricing procedures and scenario ETL pipelines.
tags:
  - assortment
  - category
created: 2026-10-14
updated: 2026-10-16
aliases:
  - Oracle
  - DWH
source_count: 2
confidence: high
---

# Oracle DWH

Central relational database and data warehouse compute platform that executes heavy batch-level repricing jobs and hosts the end-to-end ETL pipeline feeding category scenario data marts.

## Identity

- **Type:** Relational DBMS / Data Warehouse (`system`).
- **Purpose:** Storing primary receipt transactions, executing batch repricing procedures, maintaining historical fact tables, and exposing analytical views.
- **Owners:** Pricing Module Team & DWH/ETL Engineers.

## Key Facts

- Executes the scheduled monthly batch job ([[monthly-category-recalculation|monthly category recalculation]]) that reprices every receipt batch across candidate categories (~20 hours of runtime).
- Stores precalculated category modeling results in `[$(sa_server)]..[ORGANIZ].[T_BI_CAT_MODELING]`.
- **Production Scenario ETL Pipeline:**
  - **Staging (`te`):** `[dbo].[te Sales scenarios by pharmacy category]` is populated by `[dbo].[pu te Sales scenarios by pharmacy category]` (`TRUNCATE` + `INSERT WITH (TABLOCKX)` from `T_BI_CAT_MODELING` with category name denormalization via `T_FP_RP_CAT_LINK` and `T_FP_RP_CAT`).
  - **Fact (`tf`):** `[dbo].[tf Sales scenarios by pharmacy category]` (indexed on `calc_date`) is populated by `[dbo].[pu tf Sales scenarios by pharmacy category]`. It performs sliding date-window replacement (`@StartDate`..`@EndDate`), maps natural keys to surrogate IDs for pharmacies (`[dbo].[tr Counterparty]`, `SID = 1`) and categories (`[dbo].[tr Marketing Category]`), and filters `is_del_flag = 0`.
  - **Analytical Mart (`ast.vf`):** view `[ast].[vf Sales scenarios by pharmacy category]` exposes clean denormalized records to the [[olap-cube|Reporting OLAP Cube]] (`M400`).
- Precomputing the Cartesian product of category scenarios in `tf`/`M400` allows the [[power-bi-category-modeling-prototype|HTML prototype]] to switch candidate categories reactively without on-the-fly recalculation; nightly ETL health is surfaced on a dedicated monitoring tab.

## Citations

1. [[2026-10-15--sales-scenarios-source-audit-and-forecasting-boundaries|Audit: DWH Pipeline Boundaries and Methodological Validation]] — verification of responsibility boundaries: Oracle supplies precalculated `analytical_category_amount` totals, while DWH performs strictly ETL mapping without recalculating simulated revenue.
2. [[2026-10-16--powerbi-prototype-audit-against-customer-mockup|Analytical Audit of the Power BI Prototype Against the Customer Mockup]] — reactive UI powered by precomputed `tf`/`M400` scenarios and nightly ETL status monitoring.

## Related

- [[olap-cube|Reporting OLAP Cube]]
- [[monthly-category-recalculation|Monthly Category Recalculation]]
- [[counterfactual-category-simulation|Counterfactual Category Simulation]]
- [[pharmacy-category|Pharmacy Category]]
- [[power-bi-category-modeling-prototype|Category Modeling Prototype (Power BI HTML)]]

## Open Questions

- Can the 20-hour batch repricing job be parallelized or partitioned at the SQL/PL-SQL level?
- Will the relational DWH layer need to store predictive forecast series if stakeholders confirm the requirement for a forward-looking forecasting block?
