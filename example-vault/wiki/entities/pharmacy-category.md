---
type: entity
title: Pharmacy Category
description: Store classification grade governing markup matrices, retail pricing rules, and category transition scenarios.
tags:
  - category
  - classification
created: 2026-10-14
updated: 2026-10-16
aliases:
  - Pharmacy Categories
  - Store Category
source_count: 2
confidence: high
---

# Pharmacy Category

Primary classification grade assigned to each retail pharmacy location in the network, governing pricing rules, target markup matrices, and store-level margin expectations.

## Identity

- **Type:** Store classification attribute / pricing grade (`category`).
- **Category Scale:** Discrete scale including grades 0, 7, 8, 9, 10, etc.
- **Scope of Application:** Retail pricing, gross profit modeling, store segmentation by profitability, and local competitive positioning.

## Key Facts

- Every pharmacy location holds exactly one active category grade at any given point in time.
- Category assignment directly determines shelf prices across unregulated assortment segments, excluding state-regulated essential drugs (VED).
- **Category Transition Modeling:**
  - Data marts in [[oracle-dwh|Oracle DWH]] and the [[olap-cube|Reporting OLAP Cube]] implement a pairwise What-If comparison model: `Current Category` $\rightarrow$ `Analyzed Category`.
  - Moving a store to a higher category grade models the expected average markup increase in percentage points (pp) and the resulting net gross profit delta under comparable demand volumes.
- Analysts use [[counterfactual-category-simulation|counterfactual category simulation]] to evaluate candidate category transitions before changing actual shelf prices.
- In the [[power-bi-category-modeling-prototype|HTML prototype]], the store's current category is synchronized with the DWH registry and locked (`readonly`), while candidate target categories are selected from network alternatives (0, 8, 9, 10). The prototype also introduces an SCD2 category transition timeline and historical transition reasons.

## Citations

1. [[2026-10-15--sales-scenarios-source-audit-and-forecasting-boundaries|Audit: DWH Pipeline Boundaries and Methodological Validation]] — mapping of current and analyzed category grades across DWH stored procedures and the `M400` fact table.
2. [[2026-10-16--powerbi-prototype-audit-against-customer-mockup|Analytical Audit of the Power BI Prototype Against the Customer Mockup]] — read-only current category lock, multi-category comparison selector, and SCD2 store passport with transition history.

## Related

- [[counterfactual-category-simulation|Counterfactual Category Simulation]]
- [[monthly-category-recalculation|Monthly Category Recalculation]]
- [[olap-cube|Reporting OLAP Cube]]
- [[oracle-dwh|Oracle DWH]]
- [[power-bi-category-modeling-prototype|Category Modeling Prototype (Power BI HTML)]]
- [[demand-price-elasticity|Price Elasticity of Demand]]

## Open Questions

- What are the formal quantitative thresholds (turnover, location tier, competitor density) used to assign initial pharmacy categories?
- Where is the master reference table of category transition reasons maintained, and does it match the SCD2 passport fields in the prototype?
