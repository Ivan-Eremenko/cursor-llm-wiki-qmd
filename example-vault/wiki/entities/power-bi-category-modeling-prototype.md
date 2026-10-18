---
type: entity
title: Category Modeling Prototype (Power BI HTML)
description: Interactive 6-page HTML/Chart.js dashboard prototype for pharmacy category scenario analysis; UX and metric reference for the target PBIX report.
tags:
  - category
  - classification
created: 2026-10-16
updated: 2026-10-16
aliases:
  - Power BI Category Prototype
  - HTML Prototype
source_count: 1
confidence: high
---

# Category Modeling Prototype (Power BI HTML)

Interactive HTML5/Chart.js prototype of the pharmacy category scenario modeling system that expands the customer's single-screen wireframe into a 6-page analytical application covering network candidate discovery, multi-scenario comparison, and pipeline health monitoring.

## Identity

- **Type:** UI prototype / analytical dashboard specification (`product`; HTML + Chart.js targeting Power BI on top of the [[olap-cube|Reporting OLAP Cube]]).
- **Purpose:** Validate UX workflows and metric completeness prior to building the production Power BI (`.pbix`) report over `M400` and `M900` measures.

## Key Facts

- **6-Page Screen Architecture:** Page 1 Network Overview with $\Delta$ Gross Profit heatmap and candidate registry; Page 2 Store Card with simultaneous multi-scenario comparison; Page 3 18-Month History & [[like-for-like-comparison|LFL]]; Page 4 Product Segment Decomposition (VED, Rx, OTC); Page 5 Store Passport with SCD2 [[pharmacy-category|category]] transition timeline; Page 6 Nightly ETL/OLAP Health & `M400` vs. `M900 Movements` reconciliation.
- **Customer Mockup Coverage:** The initial traceability audit confirmed **>85%** coverage of baseline metrics and dimensions, while identifying four specific UI gaps in `#ftab`, `#htab`, and the 9-row LFL matrix.
- **Reactive Interaction Model:** Instant scenario switching (`onchange`) without a manual "Calculate" button, backed by the precomputed Cartesian product of scenarios in `tf`/`M400` ([[oracle-dwh|Oracle DWH]]).
- **What-If Elasticity Control:** Interactive slider $\varepsilon \in [0; 1.5]$ for evaluating the break-even elasticity threshold of a category transition ([[demand-price-elasticity|price elasticity of demand]]).

## Citations

1. [[2026-10-16--powerbi-prototype-audit-against-customer-mockup|Analytical Audit of the Power BI Prototype Against the Customer Mockup]] — requirement traceability matrix, >85% coverage, and four UI discrepancies to resolve before production PBIX rollout.

## Related

- [[olap-cube|Reporting OLAP Cube]]
- [[oracle-dwh|Oracle DWH]]
- [[pharmacy-category|Pharmacy Category]]
- [[counterfactual-category-simulation|Counterfactual Category Simulation]]
- [[demand-price-elasticity|Price Elasticity of Demand]]
- [[like-for-like-comparison|Like-for-Like (LFL) Comparison]]
- [[scenarios-open-questions-and-limitations|Open Questions and Methodological Limitations of Category Scenario Analysis]]

## Open Questions

- How should the 6-page layout and `#ftab` / `#htab` / `#ltab` table structures be mapped to native Power BI visuals and DAX measures over `M400`?
- Should the 6-month horizon block on Page 2 remain a retrospective scenario comparison view or incorporate a dedicated predictive model?
