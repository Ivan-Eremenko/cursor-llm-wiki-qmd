# Analytical Audit: Scenario Analysis Data Source, DWH Pipeline Boundaries, and Methodological Validation of Wiki Contradictions

**Date:** 2026-10-15  
**Context:** Verification of open questions and documented contradictions in `example-vault/wiki` (specifically `scenarios-open-questions-and-limitations.md`) following a detailed code review of the DWH SQL stored procedures (`pu te`, `pu tf`, view `ast.vf`), the upstream Oracle table `[ORGANIZ].[T_BI_CAT_MODELING]`, kickoff meeting notes, and the customer's dashboard mockup.  
**Session Scope:** Last 2 assistant responses in the Cursor chat session.

---

## 1. Executive Summary & Key Takeaways

1. **Precalculated scenario metrics arrive 100% ready from the upstream source:**
   - Neither the Data Warehouse (DWH) nor the analytical OLAP layer **calculates simulated revenue or category markups**.
   - The `analytical_category_amount` field is computed directly by batch-level repricing procedures inside the upstream Oracle system and delivered via `[ORGANIZ].[T_BI_CAT_MODELING]`.
   - The DWH stored procedures (`pu te` and `pu tf`) perform strictly ETL engineering tasks: staging cleanup, category name denormalization, mapping natural pharmacy and marketing category keys to DWH surrogate keys (`tr Counterparty`, `tr Marketing Category`), filtering out soft-deleted rows (`is_del_flag = 0`), and performing sliding date-window replacement.
   - In the OLAP cube layer (`M400`), only the gross profit delta against actual receipt cost of goods sold is computed:
     $$\text{[Simulated Gross Profit]} = \text{[Simulated Revenue]} - \text{[Sales at Supplier Cost incl. VAT (M900)]}$$
   - **Conclusion:** The DWH team does not need to query the upstream pricing module owner regarding internal markup formulas — batch repricing is encapsulated within the upstream Oracle pricing engine, while DWH reliably transports and maps the resulting aggregates.

2. **Root cause of the methodological contradiction — conflating two distinct concepts:**
   - **Concept A: Retrospective What-If Simulation of a Closed Period.** Evaluating what a pharmacy's revenue *would have been* during a *closed historical month* had an alternative category's pricing rules been applied to the actual receipt volumes sold. This is fully implemented across Oracle, DWH, and OLAP.
   - **Concept B: Forward-Looking 6-Month Dynamic Forecast.** Extrapolating revenue and markup percentages 6 months into the future starting from a planned transition date. This block exists **exclusively on the customer's conceptual UI mockup** as a rough wireframe sketch. Neither Oracle nor DWH contains (or was ever designed to contain) predictive time-series extrapolation.

---

## 2. Detailed Data Pipeline Breakdown

### 2.1. Upstream Source Layer (Oracle)
- **Table:** `[$(sa_server)]..[ORGANIZ].[T_BI_CAT_MODELING]`
- **Generation Process:** On the 2nd–3rd of each month, a scheduled Oracle batch job runs a 20-hour batch-level repricing calculation. It takes the closed prior month's receipts and virtually reprices every transaction across each candidate pharmacy category grade (scale 0, 7–10), respecting regulated essential drug (VED) price caps, online order exclusions, and high-margin product (HMP) rules.
- **Output Grain:**  
  `calc_date` + `partner_id` + `current_category_id` + `analytical_category_id` + `marketing_cat_id` $\rightarrow$ `analytical_category_amount`.

### 2.2. DWH Staging Layer (`te`)
- **Stored Procedure:** `[dbo].[pu te Sales scenarios by pharmacy category]`
- **Operations:**
  - `TRUNCATE TABLE [dbo].[te Sales scenarios by pharmacy category]`
  - Bulk `INSERT WITH (TABLOCKX)` from `[ORGANIZ].[T_BI_CAT_MODELING]`
  - Category name enrichment via lookup tables `[ORGANIZ].[T_FP_RP_CAT_LINK]` and `[ORGANIZ].[T_FP_RP_CAT]`
  - **No revenue calculations or forecasting formulas are executed.**

### 2.3. DWH Fact Layer (`tf`)
- **Stored Procedure:** `[dbo].[pu tf Sales scenarios by pharmacy category]`
- **Operations:**
  - Determines the batch date window: `@StartDate = MIN(calc_date)`, `@EndDate = MAX(calc_date)`.
  - Deletes existing fact slice: `DELETE FROM [dbo].[tf...] WHERE calc_date BETWEEN @StartDate AND @EndDate`.
  - Maps natural keys (`NID`) to DWH surrogate keys (`ID`):
    - `partner_id` $\rightarrow$ `[dbo].[tr Counterparty].[ID]` (`SID = 1`)
    - `marketing_cat_id` $\rightarrow$ `[dbo].[tr Marketing Category].[ID]`
  - Filters out logically deleted records: `is_del_flag = 0`.
  - Inserts `analytical_category_amount` as-is.

### 2.4. Analytical View & OLAP Cube Layer (`ast.vf` $\rightarrow$ `M400`)
- **View:** `[ast].[vf Sales scenarios by pharmacy category]` exposes clean business field names to the SSAS Tabular model.
- **DAX Measures in `OLAP.bim`:**
  - `[Simulated Revenue] = SUM('M400'[Analyzed Category Amount])`
  - `[Simulated Gross Profit] = [Simulated Revenue] - [Sales at Supplier Cost incl. VAT]`
  - `[Gross Profit Delta] = [Simulated Gross Profit] - [Gross Profit]`

---

## 3. Recommendations for the Wiki and Project Team

1. **Clearly separate upstream Oracle and DWH responsibilities:**
   The Oracle pricing module delivers precalculated scenario revenue totals. The DWH pipeline is responsible for reliable transport, dimensional mapping, and reconciliation.

2. **Refine the focus in `scenarios-open-questions-and-limitations.md`:**
   - Reframe the 6-month forecast question: the immediate step is business validation with stakeholders (whether predictive extrapolation is needed at all, or whether the dashboard should focus on retrospective What-If comparisons over closed periods).
   - Remove critiques of the upstream pricing engine as an "opaque black box" and document the architectural boundary: *Oracle executes specialized batch repricing; DWH handles ETL delivery, dimensional alignment, and comparative OLAP analytics*.

3. **Standardize terminology across project documentation:**
   - **"Counterfactual (What-If) Repricing"** — retrospective simulation over closed historical months using actual receipt volumes (implemented in production).
   - **"Predictive Dynamic Forecast"** — hypothetical forward extrapolation of revenue into future periods (UI wireframe concept only).
