---
type: source
title: Analytical Audit of the Power BI Prototype Against the Customer Mockup
description: Traceability audit of KPIs, dimensions, and interactive controls in the 6-page HTML dashboard prototype against the customer mockup (>85% coverage and four UI gaps).
resource: raw/2026-10-16--powerbi-prototype-audit-against-customer-mockup.md
tags:
  - source-method
  - category
  - boundary
created: 2026-10-16
updated: 2026-10-16
date: 2026-10-16
confidence: high
---

# Analytical Audit of the Power BI Prototype Against the Customer Mockup

Requirement traceability audit of the interactive HTML prototype (`Pharmacy Category Modeling — Power BI Prototype.html`) evaluating coverage of KPIs, dimensions, slicers, and UX controls against the customer's graphical mockup.

## Key Points

- **>85% coverage of the customer mockup:** Core metrics and dimensions are implemented; the single-screen wireframe ("one-pager" for a single store) is expanded into a **6-page analytical application** (Network Overview → Store Card → History/LFL → Product Decomposition → Store Passport/SCD2 → ETL Health).
- **Mockup limitations resolved:** Network-wide candidate discovery via a transition heatmap; simultaneous multi-scenario category comparison (0, 8, 9, 10); interactive What-If demand elasticity slider $\varepsilon \in [0; 1.5]$; SCD2 category transition timeline; nightly ETL status and `M400` vs. `M900 Movements` reconciliation.
- **Critical UI gaps vs. mockup:** The `#ftab` scenario table omits Average Markup (%) and $\Delta$ pp rows; the 9-row LFL matrix was replaced by a summary bar chart `h2` without HMP / Regular Assortment breakdown; `#htab` omits "Regular Assortment" rows for Gross Profit and Markup %.

## Details

### Traceability: KPIs & Measures

| Metric Group | Coverage | Discrepancy |
|---|:---:|---|
| KPI Scenario 1 / Scenario 2 (+ currency, %, pp deltas) | 100% | — |
| Transition Direction Banner | 100% | — |
| 6-Month Horizon: Charts | 100% | Chart.js `f1`–`f3` |
| 6-Month Horizon: Table `#ftab` | 75% | Missing Average Markup (%) and $\Delta$ pp rows |
| 18-Month History: Volume & Profit `#htab` | 80% | Missing "Gross Profit: Regular Assortment" |
| 18-Month History: Markup % | 65% | Missing "Regular Assortment Markup %" |
| LFL 6-Month YoY Comparison | 50% | Summary bar chart `h2` instead of 9-row matrix |

### Dimensions & Slicers

- Pharmacy — dropdown selector on Page 2 plus drill-through from the Page 1 network matrix.
- Current Category — synchronized with DWH (`Category 7`), locked (`readonly`).
- Target Category — selector across grades 0, 8, 9, 10.
- Transition Date; product segments HMP / Regular Assortment; Page 4 decomposition into VED, Rx, and OTC.
- Network filters: economic group, regional cluster, LFL store flag ($\ge 13$ months), online order exclusion.

### Prototype Formulas

Baseline ($\varepsilon = 0$): $\text{GP} = \text{Simulated Revenue} - \text{Sales at Supplier Cost incl. VAT}$.

With elasticity adjustment: $\Delta\text{GP}(\varepsilon) = \text{GP}_2 \cdot (1 - \varepsilon \cdot \frac{\Delta p}{p_1}) - \text{GP}_1$; break-even threshold $\varepsilon^* = \frac{\Delta\text{GP}_0}{\text{GP}_2 \cdot \frac{\Delta p}{p_1}}$.

## Entities Mentioned

- [[power-bi-category-modeling-prototype|Category Modeling Prototype (Power BI HTML)]]
- [[olap-cube|Reporting OLAP Cube]]
- [[oracle-dwh|Oracle DWH]]
- [[pharmacy-category|Pharmacy Category]]

## Concepts Mentioned

- [[counterfactual-category-simulation|Counterfactual Category Simulation]]
- [[demand-price-elasticity|Price Elasticity of Demand]]
- [[like-for-like-comparison|Like-for-Like (LFL) Comparison]]

## Follow-ups

- Close the four identified UI gaps prior to building the production Power BI report.
- Confirm with business stakeholders whether the 6-month horizon block remains a visualization of retrospective scenarios or requires a separate predictive forecasting model (see [[scenarios-open-questions-and-limitations|open questions]]).
