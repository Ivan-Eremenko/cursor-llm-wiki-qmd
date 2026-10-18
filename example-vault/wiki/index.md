---
type: index
title: Wiki index
description: Card catalog for the PharmacyCategories sample vault.
updated: 2026-10-16
---

# Wiki index

Structured catalog of all wiki cards. Rebuilt automatically after `ingest`, saved `query` analyses, and `lint` updates.

## Sources

* [[2026-10-15--sales-scenarios-source-audit-and-forecasting-boundaries|Audit: DWH Pipeline Boundaries and Methodological Validation]] — Critical review of responsibility boundaries between the Oracle pricing source and the DWH ETL layer, separating retrospective What-If simulation from predictive forecasting.
* [[2026-10-16--powerbi-prototype-audit-against-customer-mockup|Analytical Audit of the Power BI Prototype Against the Customer Mockup]] — Traceability audit of KPIs, dimensions, and interactive controls in the 6-page HTML dashboard prototype against the customer mockup (>85% coverage and four UI gaps).

## Entities

* [[olap-cube|Reporting OLAP Cube]] — Multi-dimensional SSAS Tabular analytical cube powering pharmacy network sales marts, margin reporting, and category scenario analysis.
* [[oracle-dwh|Oracle DWH]] — Core relational data warehouse and compute engine for batch-level repricing procedures and scenario ETL pipelines.
* [[pharmacy-category|Pharmacy Category]] — Store classification grade governing markup matrices, retail pricing rules, and category transition scenarios.
* [[power-bi-category-modeling-prototype|Category Modeling Prototype (Power BI HTML)]] — Interactive 6-page HTML/Chart.js dashboard prototype for pharmacy category scenario analysis; UX and metric reference for the target PBIX report.

## Concepts

* [[counterfactual-category-simulation|Counterfactual Category Simulation]] — What-If simulation methodology for retrospectively evaluating revenue and gross profit changes under an alternative pharmacy category.
* [[demand-price-elasticity|Price Elasticity of Demand]] — Sensitivity coefficient measuring demand volume response to retail price changes during category transitions; modeled via the What-If parameter ε ∈ [0; 1.5] in the prototype.
* [[monthly-category-recalculation|Monthly Category Recalculation]] — Scheduled month-end batch procedure calculating category performance and scenario repricing across closed monthly sales.
* [[like-for-like-comparison|Like-for-Like (LFL) Comparison]] — Comparable store sales analysis filtering out the revenue distortion of newly opened or closed pharmacy locations.

## Analyses

* [[scenarios-open-questions-and-limitations|Open Questions and Methodological Limitations of Category Scenario Analysis]] — Systematic breakdown of product, mathematical, economic, and infrastructure uncertainties in pharmacy category scenario modeling.

## Statistics

- Total pages: 11
- Total sources: 2
- Last updated: 2026-10-16
