---
type: concept
title: Counterfactual Category Simulation
description: What-If simulation methodology for retrospectively evaluating revenue and gross profit changes under an alternative pharmacy category.
tags:
  - source-method
  - category
created: 2026-10-14
updated: 2026-10-16
aliases:
  - What-If Analysis
  - Counterfactual simulation
source_count: 2
confidence: high
---

# Counterfactual Category Simulation

A counterfactual ("What-If") simulation methodology in which alternative category pricing rules are virtually applied to a pharmacy's actual historical receipt transactions to estimate the revenue and gross profit impact of transitioning the store to a new category grade.

## Definition

Counterfactual category simulation answers the question: *"What would this pharmacy's revenue and gross profit have been during a closed historical period if Category X had been active instead of its current category?"* The method replays batch-level repricing subject to regulatory markup caps and compares the simulated metrics against actual receipt margins.

## Scope

- Used to support store reclassification decisions across [[pharmacy-category|pharmacy categories]].
- Enforces domain-specific pricing exclusions and segment rules:
  - excludes online orders (which follow a separate pricing model);
  - isolates High-Margin Products (HMP);
  - respects statutory markup caps on regulated essential drugs (VED).
- **Production Implementation in DWH and OLAP:**
  - Scenario amounts are computed in [[oracle-dwh|Oracle DWH]] and loaded via the `te` $\rightarrow$ `tf` $\rightarrow$ `ast.vf` pipeline into the `M400 Sales Scenarios by Pharmacy Category` fact table in the [[olap-cube|Reporting OLAP Cube]].
  - **Gross Profit Calculation Assumption:** Simulated gross profit is derived as the difference between `[Simulated Revenue]` (`M400`) and actual supplier cost of goods sold `[Sales at Supplier Cost incl. VAT]` from `M900 Movements`.
- **User Interface & Modeling Horizon:**
  - The [[power-bi-category-modeling-prototype|HTML prototype]] expands the single-store concept into a 6-page workflow: network candidate discovery (heatmap of $\Delta$ Gross Profit), simultaneous multi-scenario comparison (grades 0, 8, 9, 10) on the store card, What-If sensitivity analysis over [[demand-price-elasticity|price elasticity of demand]] $\varepsilon \in [0; 1.5]$, and [[like-for-like-comparison|Like-for-Like (LFL)]] benchmarking.

## Examples

- Pharmacy #123 currently operates in Category 3 with an average markup of 26.0%. Under a simulated transition to Category 5 starting `2026-09-01`, the simulated markup rises to 29.0% (+3.0 pp), yielding an estimated 6-month gross profit gain of +5,200k currency units at baseline volume.

## Citations

1. [[2026-10-15--sales-scenarios-source-audit-and-forecasting-boundaries|Audit: DWH Pipeline Boundaries and Methodological Validation]] — separation of retrospective What-If simulation (implemented in production) from forward-looking 6-month forecasting (UI wireframe sketch).
2. [[2026-10-16--powerbi-prototype-audit-against-customer-mockup|Analytical Audit of the Power BI Prototype Against the Customer Mockup]] — >85% mockup coverage, multi-scenario comparison, $\varepsilon$ sensitivity parameter, and four UI gaps in `#ftab`/`#htab`/LFL.

## Related

- [[pharmacy-category|Pharmacy Category]]
- [[monthly-category-recalculation|Monthly Category Recalculation]]
- [[oracle-dwh|Oracle DWH]]
- [[olap-cube|Reporting OLAP Cube]]
- [[like-for-like-comparison|Like-for-Like (LFL) Comparison]]
- [[demand-price-elasticity|Price Elasticity of Demand]]
- [[power-bi-category-modeling-prototype|Category Modeling Prototype (Power BI HTML)]]

## Open Questions

- Do business stakeholders require a separate predictive 6-month forecasting engine, or should the production report focus strictly on retrospective What-If comparisons across closed periods?
- Should $\varepsilon$ be empirically calibrated by product segment instead of relying solely on a manual slider for [[demand-price-elasticity|price elasticity of demand]]?
