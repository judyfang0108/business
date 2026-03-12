# Skill 5: Audit & Data Management

## Overview
Audit readiness and strong data management practices are foundational to a well-controlled finance function. This includes both internal audit support and external audit facilitation.

## Entire Audit: Review Criteria

**Preparation checklist for audit readiness:**
- [ ] Reconcile all balance sheet accounts to supporting schedules
- [ ] Document and resolve all reconciling items older than 30 days
- [ ] Ensure all journal entries have proper support, approval, and descriptions
- [ ] Review and update accounting policy documentation
- [ ] Confirm completeness of the accounts payable and accounts receivable subledgers
- [ ] Verify that fixed asset additions/disposals are properly recorded and supported
- [ ] Confirm accruals are reasonable and supportable
- [ ] Review revenue recognition schedules for ASC 606 compliance
- [ ] Confirm lease schedules are current under ASC 842
- [ ] Ensure management representation letter items are accurate

**High-risk areas to pre-review:**
- Revenue cut-off (transactions near period end)
- Related party transactions
- Non-routine journal entries
- Estimates with significant judgment (allowances, impairments, contingencies)

## Data Strategy: Key Data Points for Audit Trails

**What to capture in every transaction record:**
| Data Point | Purpose |
|---|---|
| Transaction ID | Unique identifier for traceability |
| Timestamp (date + time) | Sequence and cut-off verification |
| User ID / Preparer | Accountability and segregation of duties |
| Approver ID | Control evidence |
| GL Account Code | Ensures proper classification |
| Cost Center / Department | Management reporting alignment |
| Source Document Reference | Tie-back to originating document (invoice #, PO #, contract) |
| Amount (functional currency) | Core financial data |
| Amount (local currency, if applicable) | FX compliance |
| Description / Memo | Context for reviewers and auditors |
| System of origin | Data lineage |
| Change log / modification history | Detection of unauthorized alterations |

**Data governance principles:**
- Data should be immutable once approved — any corrections should be made via reversing entries, not deletions
- Access logs should be retained for a minimum of 7 years (or per applicable retention policy)
- Automated controls should be documented in a controls matrix cross-referenced to audit objectives
