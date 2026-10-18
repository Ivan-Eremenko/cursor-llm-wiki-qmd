---
type: concept
title: Like-for-Like (LFL) Comparison
description: Comparable store sales analysis filtering out the revenue distortion of newly opened or closed pharmacy locations.
tags:
  - boundary
  - category
created: 2026-10-14
updated: 2026-10-16
aliases:
  - LFL
  - Comparable store sales
source_count: 2
confidence: high
---

# Like-for-Like (LFL) Comparison

A retail sales comparison methodology in which revenue and margin dynamics are evaluated strictly across mature pharmacy locations that operated continuously throughout both the current and prior-year comparison periods.

## Definition

An analytical benchmarking approach that isolates organic store-level performance from network-wide revenue growth driven by new store openings, closures, or M&A activity.

## Scope

- Measures true operational trend on a comparable store base ("are the same stores growing or declining under comparable conditions?").
- Excludes pharmacies opened for less than the full comparison horizon as well as permanently closed stores.
- Serves as a primary validation slice when evaluating [[pharmacy-category|pharmacy category]] assignments and pricing policy changes.
- **Representation in the Dashboard Mockup & Prototype:**
  - Compares the 6 months preceding a category transition against the same 6 calendar months of the prior year across Revenue incl. VAT, Gross Profit incl. VAT, and Average Markup %, segmented by Total, High-Margin Products (HMP), and Regular Assortment.
  - In the [[power-bi-category-modeling-prototype|HTML prototype]], LFL analysis is placed on Page 3, and an LFL store maturity filter ($\ge 13$ months) is available in the network-level slicers.

## Examples

- If a new pharmacy opened in April 2025, its sales are excluded from the LFL base when comparing Q1 2026 performance against Q1 2025.
- For a transition date of `2026-09-01`, the preceding 6 closed months (March–August 2026) are compared month-over-month against March–August 2025.

## Citations

1. [[2026-10-15--sales-scenarios-source-audit-and-forecasting-boundaries|Audit: DWH Pipeline Boundaries and Methodological Validation]] — role of comparable historical slices in category scenario analytics.
2. [[2026-10-16--powerbi-prototype-audit-against-customer-mockup|Analytical Audit of the Power BI Prototype Against the Customer Mockup]] — Page 3 LFL view, $\ge 13$-month store filter, and requirement for the full 9-row tabular LFL matrix.

## Related

- [[pharmacy-category|Pharmacy Category]]
- [[olap-cube|Reporting OLAP Cube]]
- [[counterfactual-category-simulation|Counterfactual Category Simulation]]
- [[power-bi-category-modeling-prototype|Category Modeling Prototype (Power BI HTML)]]

## Open Questions

- Which standard maturity threshold (12 months, 13 months, or 24 months) is canonical for network-wide LFL reporting?
- Will LFL YoY growth measures be implemented via DAX Time Intelligence in the cube or precomputed in the DWH layer?
