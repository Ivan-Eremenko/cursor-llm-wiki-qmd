---
type: overview
title: Wiki overview
description: High-level synthesis of the PharmacyCategories knowledge base.
updated: 2026-10-16
---

# Wiki overview

Local LLM Wiki for the pharmacy assortment category modeling domain. Only the `wiki/` directory is indexed under the `pharmacy-categories` QMD collection. Raw source snapshots reside in `raw/` and are excluded from QMD search.

The knowledge base synthesizes rules for retail store classification, batch repricing algorithms, the end-to-end DWH/OLAP scenario modeling pipeline, and decision-support interfaces — from the customer's initial mockup to the interactive 6-page HTML prototype.

## Domain Clusters

- **System Landscape & Data Pipeline:**
  - [[oracle-dwh|Oracle DWH]]: stores primary receipt transactions, executes heavy 20-hour batch repricing jobs, and feeds the scenario ETL pipeline (`te` $\rightarrow$ `tf` $\rightarrow$ `ast.vf`).
  - [[olap-cube|Reporting OLAP Cube]]: multi-dimensional SSAS Tabular model (`OLAP.bim`) hosting the `M400 Sales Scenarios by Pharmacy Category` fact table and DAX measures comparing simulated outcomes against actual receipt margins in `M900 Movements`.
  - [[power-bi-category-modeling-prototype|Category Modeling Prototype (Power BI HTML)]]: 6-page interactive HTML/Chart.js system featuring a network transition heatmap, multi-scenario comparison, SCD2 category history, and ETL health monitoring.
- **Category Classification Model:**
  - [[pharmacy-category|Pharmacy Category]]: discrete store grading scale (0, 7–10) and pairwise comparison model (`Current Category` $\rightarrow$ `Analyzed Category`) used to evaluate average markup shifts (in percentage points) and gross profit deltas; includes a read-only current category lock and SCD2 transition history in the prototype.
- **Calculation & Simulation Methodology:**
  - [[counterfactual-category-simulation|Counterfactual Category Simulation]]: production What-If simulation methodology over **closed historical periods** grounded in actual receipt cost of goods sold; extended in the UI to simultaneous multi-scenario comparison.
  - [[demand-price-elasticity|Price Elasticity of Demand]]: interactive What-If parameter $\varepsilon \in [0; 1.5]$ in the prototype; the production DWH/OLAP pipeline continues to evaluate scenarios at baseline $\varepsilon = 0$.
  - [[monthly-category-recalculation|Monthly Category Recalculation]]: scheduled month-start batch job in Oracle (20-hour runtime) over closed prior-month sales.
  - [[like-for-like-comparison|Like-for-Like (LFL) Comparison]]: comparable store sales methodology restricted to mature pharmacies ($\ge 13$ months of operation).

## Gaps & Open Questions

A comprehensive breakdown of methodological, UI, and architectural uncertainties is maintained in [[scenarios-open-questions-and-limitations|Open Questions and Methodological Limitations of Category Scenario Analysis]].

Key focus areas:
- **Visualization & UI Alignment:** Following the [[2026-10-16--powerbi-prototype-audit-against-customer-mockup|Power BI prototype traceability audit]], four UI discrepancies in `#ftab`, `#htab`, the 9-row LFL matrix, and the chart/table view toggle must be resolved before building the production PBIX report on top of `M400`.
- **Forecasting Scope:** The primary product question for stakeholders is whether a predictive 6-month forecasting block is needed at all, or whether the dashboard should focus strictly on retrospective What-If simulation across closed periods.
- **Source vs. DWH Responsibility Boundaries:** The [[2026-10-15--sales-scenarios-source-audit-and-forecasting-boundaries|DWH pipeline boundary audit]] confirms that the upstream Oracle pricing engine supplies precalculated scenario amounts (`analytical_category_amount`), while the DWH layer performs strictly ETL mapping and surrogate key resolution.
- **Demand Elasticity Calibration:** While the UI prototype introduces a manual $\varepsilon$ slider, calibrated elasticity estimates by economic product group are not yet integrated into DWH/DAX, leaving a risk of overstating gross profit gains under the $\varepsilon = 0$ baseline assumption.

## Navigation

1. Card Catalog: [[index]]
2. Operation Log: [[log]]
3. Editorial Conventions: [[conventions]]
