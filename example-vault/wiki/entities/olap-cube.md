---
type: entity
title: Reporting OLAP Cube
description: Multi-dimensional SSAS Tabular analytical cube powering pharmacy network sales marts, margin reporting, and category scenario analysis.
tags:
  - classification
  - category
created: 2026-10-14
updated: 2026-10-16
aliases:
  - OLAP Cube
  - SSAS Tabular Cube
source_count: 2
confidence: high
---

# Reporting OLAP Cube

Multi-dimensional analytical model (SSAS Tabular, `OLAP.bim`) powering management reporting, margin analysis, store and product slicing, and counterfactual What-If pharmacy category scenario modeling.

## Identity

- **Type:** Analytical system / multi-dimensional tabular model (`OLAP.bim`).
- **Purpose:** Slicing retail sales, gross profit, revenue dynamics, store KPI monitoring, and evaluating counterfactual pharmacy category transitions.
- **Owners:** BI Analytics & DWH Engineering Team.

## Key Facts

- Hosts the product dimension with current item attributes alongside historical transaction measures (`M900 Movements`).
- **Scenario Modeling Fact Table (`M400 Sales Scenarios by Pharmacy Category`):**
  - Built on top of the `[ast].[vf Sales scenarios by pharmacy category]` analytical view from [[oracle-dwh|Oracle DWH]].
  - Relationships: `000 Calendar[Date]`, `055 Pharmacies[ID]`, `110 Economic Groups[ID]`.
  - Provides DAX measures comparing simulated outcomes against actual receipt sales in `M900 Movements`: `[Simulated Revenue]`, `[Simulated Gross Profit]`, `[Simulated Markup, %]`, `[Revenue Delta]`, `[Gross Profit Delta]`, and `[Markup Delta]`.
- Serves as the primary semantic layer for the [[counterfactual-category-simulation|counterfactual category simulation]] dashboard.
- In the [[power-bi-category-modeling-prototype|HTML prototype]], nightly ETL/OLAP refresh status and reconciliation between `M400` measures and `M900 Movements` facts are surfaced on a dedicated data quality screen.

## Citations

1. [[2026-10-15--sales-scenarios-source-audit-and-forecasting-boundaries|Audit: DWH Pipeline Boundaries and Methodological Validation]] — specification of `M400` DAX measures and alignment with actual receipt cost in `M900`.
2. [[2026-10-16--powerbi-prototype-audit-against-customer-mockup|Analytical Audit of the Power BI Prototype Against the Customer Mockup]] — pipeline health monitoring and `M400` ↔ `M900` reconciliation in the dashboard prototype.

## Related

- [[oracle-dwh|Oracle DWH]]
- [[pharmacy-category|Pharmacy Category]]
- [[counterfactual-category-simulation|Counterfactual Category Simulation]]
- [[like-for-like-comparison|Like-for-Like (LFL) Comparison]]
- [[power-bi-category-modeling-prototype|Category Modeling Prototype (Power BI HTML)]]

## Open Questions

- Which specific cube measures require an explicit "Historical" suffix to avoid confusion with current economic product group attributes?
- Should baseline actual revenue be denormalized directly into `M400` to accelerate DAX evaluation over large store selections?
