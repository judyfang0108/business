# Skill 1: Variance Analysis & Reporting

## Overview
Variance analysis is the process of identifying and explaining the difference between planned (budgeted) financial figures and actual results. It is a core management accounting skill used to drive business decisions and financial accountability.

## Tools & Methods

### Excel Formulas
Key formulas used in variance analysis:
- **`=IFERROR(ACTUAL-BUDGET, 0)`** — calculates absolute variance
- **`=IFERROR((ACTUAL-BUDGET)/ABS(BUDGET), 0)`** — calculates percentage variance
- **`=IF(VARIANCE<0, "Unfavorable", "Favorable")`** — flags direction of variance
- **Conditional Formatting** — highlight cells red/green based on threshold (e.g., >5% variance)
- **Pivot Tables** — summarize variances by department, cost center, account, or time period
- **SUMIFS / AVERAGEIFS** — pull actuals or budget figures by multi-criteria filters
- **INDEX/MATCH or XLOOKUP** — cross-reference budget codes with actuals from different data sources
- **Sparklines** — inline mini-charts for trend visualization within a variance report table

**Best Practice:** Maintain a structured workbook with separate tabs for: Raw Actuals | Budget | Variance Calc | Summary Dashboard.

### Alteryx (Data Automation)
Alteryx is used to automate the data preparation and variance calculation pipeline, reducing manual effort and errors.

Key workflows:
- **Input Tool** — pull actuals from ERP (e.g., SAP, Oracle, NetSuite) and budget from Excel/database
- **Join Tool** — match actual vs. budget rows by account code + cost center + period
- **Formula Tool** — compute variance, % variance, and flag thresholds automatically
- **Summarize Tool** — aggregate by entity, department, or GL account
- **Output Tool** — push results to Excel, database, or reporting tool (Tableau, Power BI)
- **Scheduled Workflows** — run variance reports automatically on month-end close date

**Best Practice:** Build a reusable Alteryx macro for month-end variance reporting. Parameterize the fiscal period so the same workflow runs every month without modification.

### AI-Assisted Analysis

**Descriptive Analysis:**
Paste variance data into an AI tool and prompt it to:
- Summarize the key drivers of variance in plain English
- Identify which accounts/departments are most over/under budget
- Generate narrative commentary for management reporting packages
- Draft executive summaries of financial results

Example prompt:
> "Here is a variance table for Q1. Summarize the top 3 drivers of the unfavorable budget variance and suggest likely business causes."

**Suggestions & Insights:**
Use an AI tool to:
- Suggest follow-up questions to ask business partners about unexplained variances
- Recommend whether a variance is likely timing-related, permanent, or one-time
- Propose corrective actions or forecast adjustments
- Identify patterns across multiple periods when given historical variance data

**Best Practice:** Always validate AI outputs against source data. Use it for drafting and ideation, not as a substitute for professional judgment.
