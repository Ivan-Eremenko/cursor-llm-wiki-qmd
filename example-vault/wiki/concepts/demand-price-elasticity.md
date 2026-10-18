---
type: concept
title: Price Elasticity of Demand
description: Sensitivity coefficient measuring demand volume response to retail price changes during category transitions; modeled via the What-If parameter ε ∈ [0; 1.5] in the prototype.
tags:
  - source-method
  - boundary
  - category
created: 2026-10-16
updated: 2026-10-16
aliases:
  - Demand elasticity
  - ε
source_count: 1
confidence: high
---

# Price Elasticity of Demand

The sensitivity coefficient $\varepsilon$ measuring the relative change in unit sales volume in response to a relative change in retail price; used in the category modeling workflow to adjust simulated gross profit for potential customer traffic loss after a markup increase.

## Definition

In baseline [[counterfactual-category-simulation|counterfactual category simulation]], the assumption $\varepsilon = 0$ implies that unit sales volumes remain constant when a store's [[pharmacy-category|pharmacy category]] is changed. A non-zero elasticity $\varepsilon > 0$ reduces the expected gross profit gain proportionally to the relative price increase $\frac{\Delta p}{p_1}$.

## Scope

- **Baseline Model ($\varepsilon = 0$):** $\text{Simulated Gross Profit} = \text{Simulated Revenue} - \text{Sales at Supplier Cost incl. VAT}$ (cost of goods sold from `M900`).
- **Prototype Elasticity Adjustment:**  
  $\Delta\text{GP}(\varepsilon) = \text{GP}_2 \cdot \left(1 - \varepsilon \cdot \frac{\Delta p}{p_1}\right) - \text{GP}_1$.
- **Break-Even Elasticity Threshold:**  
  $\varepsilon^* = \frac{\Delta\text{GP}_0}{\text{GP}_2 \cdot \frac{\Delta p}{p_1}}$.
- In the [[power-bi-category-modeling-prototype|HTML prototype]], analysts adjust a What-If slider $\varepsilon \in [0; 1.5]$ to identify the break-even threshold $\varepsilon^*$ above which moving to a higher-markup category becomes unprofitable.
- Production calculations in [[oracle-dwh|Oracle DWH]] and the [[olap-cube|Reporting OLAP Cube]] remain anchored at $\varepsilon = 0$; as of the prototype audit, elasticity is a client-side What-If overlay on top of precomputed scenario aggregates rather than a stored DWH column.

## Examples

- At $\varepsilon = 0$, moving a store to a higher category yields the full baseline gross profit gain $\Delta\text{GP}_0$ reported by `M400` measures.
- With a 10% average price increase and $\varepsilon = 1.0$, unit volume drops by 10%, compressing the net gross profit gain down to zero at the break-even point $\varepsilon^*$.

## Citations

1. [[2026-10-16--powerbi-prototype-audit-against-customer-mockup|Analytical Audit of the Power BI Prototype Against the Customer Mockup]] — introduction of the What-If $\varepsilon$ parameter, gross profit adjustment formula, and break-even threshold $\varepsilon^*$ in the prototype.

## Related

- [[counterfactual-category-simulation|Counterfactual Category Simulation]]
- [[pharmacy-category|Pharmacy Category]]
- [[power-bi-category-modeling-prototype|Category Modeling Prototype (Power BI HTML)]]
- [[olap-cube|Reporting OLAP Cube]]
- [[scenarios-open-questions-and-limitations|Open Questions and Methodological Limitations of Category Scenario Analysis]]

## Open Questions

- Are empirical $\varepsilon$ estimates available by economic group or High-Margin Product (HMP) segment to replace manual slider assumptions?
- Should elasticity adjustments be implemented as DAX What-If parameters in Power BI or precalculated in DWH?
