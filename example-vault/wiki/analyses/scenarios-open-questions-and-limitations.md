---
type: analysis
title: Open Questions and Methodological Limitations of Category Scenario Analysis
description: Systematic breakdown of product, mathematical, economic, and infrastructure uncertainties in pharmacy category scenario modeling.
tags:
  - boundary
  - category
  - source-method
created: 2026-10-14
updated: 2026-10-16
question: What are the key methodological, product, and technical open questions and limitations of the current pharmacy category scenario modeling architecture?
confidence: high
---

# Open Questions and Methodological Limitations of Category Scenario Analysis

Analytical synthesis of the open questions, implicit methodological assumptions, and engineering constraints across the pharmacy category scenario modeling solution ([[counterfactual-category-simulation|counterfactual category simulation]]), spanning UI prototyping, forecasting boundaries, price elasticity of demand, and the [[oracle-dwh|Oracle DWH]] / [[olap-cube|Reporting OLAP Cube]] pipeline.

## Question / Purpose

Deploying the scenario modeling data marts in DWH (`[dbo].[tf Sales scenarios by pharmacy category]`) and the SSAS Tabular model (`M400 Sales Scenarios by Pharmacy Category` in `OLAP.bim`) turned What-If category evaluation into a production analytical capability. The purpose of this analysis is to document architectural boundaries, surface implicit modeling assumptions, and maintain a prioritized backlog of open questions for business stakeholders and the engineering team.

## Analysis

### 1. Product Layer & UI Prototyping

- **Prototype Status:** The [[power-bi-category-modeling-prototype|HTML prototype]] expanded the customer's single-screen mockup into a 6-page application with **>85%** coverage of baseline metrics, while surfacing four specific UI gaps in `#ftab`, `#htab`, and the [[like-for-like-comparison|LFL]] comparison matrix.
- **Scenario Comparison:** Page 2 now supports simultaneous comparison across candidate categories (0, 8, 9, 10), but regional cluster-level batch transitions remain unformalized.

### 2. Separating Two Conceptual Layers: What-If Simulation vs. Predictive Forecasting

- **Layer A (Implemented): Retrospective What-If Simulation of Closed Periods.**
  Evaluating what a pharmacy's revenue *would have been* during a *closed historical month* had an alternative [[pharmacy-category|pharmacy category]]'s pricing rules been applied to actual receipt volumes. This is fully implemented across Oracle, DWH, and OLAP via `pu te` → `pu tf` and `M400` cube measures.
- **Layer B (Not Implemented): Forward-Looking 6-Month Dynamic Forecast.**
  Extrapolating revenue and markup percentages into future months exists solely on the customer's initial UI wireframe. The primary question for business stakeholders is whether a predictive 6-month forecasting block is needed on the dashboard at all, or whether the interface should focus strictly on comparing retrospective scenarios.

### 3. Economic & Architectural Responsibility Boundaries

- **Upstream Pricing Module (Oracle):** Executes batch-level receipt repricing ([[monthly-category-recalculation|monthly category recalculation]]), computing `analytical_category_amount` via encapsulated markup matrices and regulatory caps.
- **DWH ETL Pipeline:** Executes deterministic engineering tasks — staging cleanup, category name enrichment, surrogate key mapping, soft-delete filtering, and sliding date-window replacement without recomputing scenario revenue totals.

### 4. Key Modeling Assumption: Zero Baseline Price Elasticity of Demand

A core mathematical assumption of the production [[counterfactual-category-simulation|counterfactual category simulation]] in DWH/OLAP is fixed physical sales volume:

$$\Delta \text{Revenue} = \sum Q_{\text{actual}} \times (P_{\text{simulated}} - P_{\text{actual}})$$

- **Core Assumption:** Calculations in `M400` assume $Q_1 = Q_0$, implicitly setting [[demand-price-elasticity|price elasticity of demand]] to $\varepsilon = 0$.
- **Partial UI Mitigation:** The [[power-bi-category-modeling-prototype|HTML prototype]] introduces an interactive What-If slider $\varepsilon \in [0; 1.5]$ and the break-even elasticity formula $\varepsilon^*$, but empirically calibrated $\varepsilon$ coefficients by economic group are not yet stored in the DWH pipeline.

## Citations

1. [[2026-10-15--sales-scenarios-source-audit-and-forecasting-boundaries|Audit: DWH Pipeline Boundaries and Methodological Validation]] — resolution of false contradictions, separation of retrospective What-If simulation from predictive forecasting, and verification of Oracle vs. DWH boundaries.
2. [[2026-10-16--powerbi-prototype-audit-against-customer-mockup|Analytical Audit of the Power BI Prototype Against the Customer Mockup]] — >85% requirement coverage, multi-scenario comparison, $\varepsilon$ sensitivity slider, and four UI gaps (`#ftab`/`#htab`/LFL matrix/view toggle).

## Implications

1. **Risk of Overstating Gross Profit Gains:** Evaluating category upgrades in production without calibrated [[demand-price-elasticity|demand elasticity]] ($\varepsilon = 0$) can overstate expected gross profit gains when price increases trigger customer attrition.
2. **Batch Window Vulnerability:** The 20-hour monthly recalculation runtime in Oracle leaves a narrow recovery window if a job fails during month-end close.

## Follow-up Questions

1. Can the initial production Power BI release focus exclusively on retrospective What-If simulation over closed historical periods?
2. Are empirical [[demand-price-elasticity|price elasticity of demand]] estimates available across product economic groups to calibrate simulated revenue?
