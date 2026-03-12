# Skill 4: AI & Technology Strategy

## Overview
Artificial intelligence tools are increasingly relevant to accounting and finance functions. Understanding how to evaluate, deploy, and govern these tools is a growing skill area for finance professionals.

## GLE (General Ledger Entry / Export)

**Definition:** GLE refers to the process of creating, reviewing, and posting journal entries to the General Ledger (GL), or exporting GL data for analysis and reporting.

**AI Applications in GLE:**
- **Auto-classification:** AI can suggest GL account codes for transactions based on historical patterns
- **Anomaly detection:** Flag unusual entries (e.g., round numbers, weekend postings, atypical account combinations)
- **Duplicate detection:** Identify potential duplicate entries before posting
- **Narrative generation:** Auto-draft journal entry descriptions/memos
- **Three-way matching:** Automate matching of PO → Receipt → Invoice before GL posting

**Key controls to maintain even with AI:**
- Human review and approval of all AI-suggested entries above a materiality threshold
- Segregation of duties — AI should suggest, not approve
- Audit trail of all AI actions in the GL system

## AI Tool Comparison: General-Purpose AI vs. Specialized Accounting AI

| Dimension | General-Purpose AI (e.g. general LLM) | Specialized Accounting AI |
|---|---|---|
| **Strengths** | Versatile, strong language/drafting, broad knowledge | Trained on accounting/finance data, integrated with ERP |
| **Weaknesses** | No real-time data, no direct system integration, hallucination risk | Narrower use cases, may require IT implementation |
| **Best for** | Drafting memos, explaining standards, brainstorming | Automated GL coding, reconciliation, compliance checks |
| **Data security** | Requires data governance policy before sharing financial data | Typically enterprise-grade with SOC 2 compliance |
| **Cost** | Low to moderate (API or subscription) | Higher, often per-seat enterprise pricing |
| **Audit trail** | None built-in | Built-in logging |

**Recommendation framework:** Use general-purpose AI for knowledge work and communication tasks. Use specialized tools for production accounting processes that require auditability and system integration.

## Potential AI Use Cases in GL Processes
1. **Month-end close acceleration** — AI drafts standard recurring entries, humans review and approve
2. **Intercompany reconciliation** — AI matches intercompany transactions across entities
3. **Accrual estimation** — AI suggests accrual amounts based on historical run rates and open POs
4. **Policy compliance checking** — AI reviews entries against chart of accounts rules and posting policies
5. **Management reporting narratives** — AI generates first-draft commentary from GL data
6. **Training and Q&A** — AI answers team questions about GL codes, policies, and procedures
