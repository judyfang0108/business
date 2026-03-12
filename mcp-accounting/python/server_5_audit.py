#!/usr/bin/env python3
"""MCP Server 5: Audit & Data Management"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from mcp.server.fastmcp import FastMCP
from shared.utils import fmt_currency, respond

mcp = FastMCP("mcp-audit-data")


@mcp.tool()
def generate_audit_checklist(
    audit_type: str,
    period: str,
    focus_areas: list[str] | None = None,
    high_risk_flags: list[str] | None = None,
) -> str:
    """Generate a tailored audit readiness checklist with priorities, due date offsets,
    and owner placeholders.

    audit_type: internal | external | sox | interim
    period: Q1 | Q2 | Q3 | Q4 | annual
    focus_areas: balance_sheet | revenue | payroll | fixed_assets | intercompany | leases
    high_risk_flags: related_party | revenue_cutoff | estimates | non_routine_je
    """
    focus_areas = focus_areas or []
    high_risk_flags = high_risk_flags or []

    items = [
        {"category": "Balance Sheet", "task": "Reconcile all balance sheet accounts to supporting schedules", "due": "D+2", "owner": "TBD", "status": "Open", "priority": "Standard"},
        {"category": "Balance Sheet", "task": "Document and resolve all reconciling items older than 30 days", "due": "D+3", "owner": "TBD", "status": "Open", "priority": "Standard"},
        {"category": "Journal Entries", "task": "Ensure all journal entries have proper support, approval, and descriptions", "due": "D+1", "owner": "TBD", "status": "Open", "priority": "Standard"},
        {"category": "Policy", "task": "Review and update accounting policy documentation", "due": "D+5", "owner": "TBD", "status": "Open", "priority": "Standard"},
        {"category": "Subledgers", "task": "Confirm completeness of AP and AR subledgers vs. GL control accounts", "due": "D+2", "owner": "TBD", "status": "Open", "priority": "Standard"},
        {"category": "Accruals", "task": "Confirm accruals are reasonable and supportable with estimates documentation", "due": "D+3", "owner": "TBD", "status": "Open", "priority": "Standard"},
    ]

    if "revenue" in focus_areas:
        items += [
            {"category": "Revenue", "task": "Review revenue recognition schedules for ASC 606 compliance — verify performance obligation satisfaction dates", "due": "D+2", "owner": "TBD", "status": "Open", "priority": "Standard"},
            {"category": "Revenue", "task": "Test revenue cut-off: sample transactions 5 days before and after period end", "due": "D+3", "owner": "TBD", "status": "Open", "priority": "Standard"},
        ]
    if "fixed_assets" in focus_areas:
        items += [
            {"category": "Fixed Assets", "task": "Verify fixed asset additions/disposals are properly recorded and supported by capital authorization forms", "due": "D+3", "owner": "TBD", "status": "Open", "priority": "Standard"},
            {"category": "Fixed Assets", "task": "Reconcile fixed asset subledger to GL — confirm accumulated depreciation matches schedule", "due": "D+2", "owner": "TBD", "status": "Open", "priority": "Standard"},
        ]
    if "leases" in focus_areas:
        items.append({"category": "Leases", "task": "Update ASC 842 lease schedules — verify any new, modified, or terminated leases are reflected", "due": "D+2", "owner": "TBD", "status": "Open", "priority": "Standard"})
    if "payroll" in focus_areas:
        items.append({"category": "Payroll", "task": "Reconcile payroll expense to payroll register — verify headcount vs. prior period", "due": "D+2", "owner": "TBD", "status": "Open", "priority": "Standard"})
    if "intercompany" in focus_areas:
        items.append({"category": "Intercompany", "task": "Confirm all intercompany balances are eliminated and agree between entities", "due": "D+2", "owner": "TBD", "status": "Open", "priority": "Standard"})

    if "related_party" in high_risk_flags:
        items.append({"category": "Related Party", "task": "Identify and document all related party transactions — confirm arm's length pricing and disclosure", "due": "D+3", "owner": "TBD", "status": "Open", "priority": "Elevated"})
    if "revenue_cutoff" in high_risk_flags:
        items.append({"category": "Revenue Cut-off", "task": "ELEVATED: Test cut-off for all transactions within 10 days of period end — obtain signed delivery confirmations", "due": "D+2", "owner": "TBD", "status": "Open", "priority": "Elevated"})
    if "estimates" in high_risk_flags:
        items.append({"category": "Estimates", "task": "ELEVATED: Document estimation methodology for all significant judgment areas — allowances, impairments, contingencies — with sensitivity analysis", "due": "D+4", "owner": "TBD", "status": "Open", "priority": "Elevated"})
    if "non_routine_je" in high_risk_flags:
        items.append({"category": "Journal Entries", "task": "ELEVATED: Pull all non-recurring/non-standard entries — obtain secondary approval and enhanced documentation", "due": "D+1", "owner": "TBD", "status": "Open", "priority": "Critical"})

    if period == "annual" or audit_type in ("external", "sox"):
        items += [
            {"category": "Year-End", "task": "Prepare equity rollforward schedule (beginning balance → net income → dividends → ending balance)", "due": "D+5", "owner": "TBD", "status": "Open", "priority": "Standard"},
            {"category": "Year-End", "task": "Update disclosure checklists: ASC 820 fair value, ASC 842 lease, segment reporting, EPS", "due": "D+6", "owner": "TBD", "status": "Open", "priority": "Standard"},
            {"category": "Year-End", "task": "Confirm management representation letter items are accurate and complete before signing", "due": "D+7", "owner": "TBD", "status": "Open", "priority": "Critical"},
            {"category": "Year-End", "task": "File applicable tax workpapers with external tax advisors", "due": "D+7", "owner": "TBD", "status": "Open", "priority": "Standard"},
        ]
    if audit_type == "sox":
        items += [
            {"category": "SOX", "task": "Confirm all key controls tested — update RCSA for the period", "due": "D+5", "owner": "TBD", "status": "Open", "priority": "Critical"},
            {"category": "SOX", "task": "Review IT General Controls (ITGC): access reviews, change management, backup/recovery", "due": "D+5", "owner": "TBD", "status": "Open", "priority": "Critical"},
        ]

    elevated = sum(1 for i in items if i["priority"] == "Elevated")
    critical = sum(1 for i in items if i["priority"] == "Critical")
    return respond({
        "audit_type": audit_type,
        "period": period,
        "total_items": len(items),
        "standard_items": len(items) - elevated - critical,
        "elevated_items": elevated,
        "critical_items": critical,
        "checklist": items,
        "note": "Replace 'TBD' with actual team member names. DueDate offsets are relative to period end (D = period end date).",
    })


@mcp.tool()
def audit_trail_field_validator(record: dict) -> str:
    """Validate a transaction record against the 12 required audit trail fields.
    Returns completeness score, missing field analysis by severity, and SOD check.

    record keys: transaction_id, timestamp, user_id, approver_id, gl_account,
                 cost_center, source_document_ref, amount, currency,
                 description, system_of_origin, change_log
    """
    field_defs = [
        ("transaction_id",       "Transaction ID",              "Critical",  "Unique identifier for traceability"),
        ("timestamp",            "Timestamp",                   "Critical",  "Sequence and cut-off verification"),
        ("user_id",              "User ID / Preparer",          "Critical",  "Accountability and SOD"),
        ("approver_id",          "Approver ID",                 "Critical",  "Control evidence"),
        ("gl_account",           "GL Account Code",             "Critical",  "Ensures proper classification"),
        ("cost_center",          "Cost Center / Department",    "Important", "Management reporting alignment"),
        ("source_document_ref",  "Source Document Reference",   "Critical",  "Tie-back to originating document"),
        ("amount",               "Amount (functional currency)", "Critical", "Core financial data"),
        ("currency",             "Currency Code",               "Important", "FX compliance"),
        ("description",          "Description / Memo",          "Important", "Context for reviewers and auditors"),
        ("system_of_origin",     "System of Origin",            "Advisory",  "Data lineage"),
        ("change_log",           "Change Log / History",        "Advisory",  "Detection of unauthorized alterations"),
    ]

    results = []
    for key, label, severity, purpose in field_defs:
        val = record.get(key)
        present = val is not None and str(val).strip() != ""
        results.append({"field": label, "key": key, "severity": severity, "purpose": purpose, "present": present})

    present_count = sum(1 for r in results if r["present"])
    score = round(present_count / len(results) * 100)
    missing = [r for r in results if not r["present"]]
    sod_violation = (
        record.get("user_id") and record.get("approver_id") and
        str(record["user_id"]) == str(record["approver_id"])
    )
    critical_missing = [r for r in missing if r["severity"] == "Critical"]
    verdict = "PASS" if not critical_missing and not sod_violation else "FAIL"

    return respond({
        "verdict": verdict,
        "completeness_score": f"{score}%",
        "fields_present": present_count,
        "total_fields": len(results),
        "sod_check": (
            "⚠️ VIOLATION: Preparer and Approver are the same person. SOD breach."
            if sod_violation
            else "✓ SOD: Preparer and Approver are different."
        ),
        "missing_fields": [{"field": r["field"], "severity": r["severity"], "purpose": r["purpose"]} for r in missing],
        "remediation_priority": [f"CRITICAL: Add {r['field']} — {r['purpose']}" for r in critical_missing],
        "full_field_analysis": [{k: v for k, v in r.items() if k != "key"} for r in results],
    })


@mcp.tool()
def reconciling_items_analyzer(
    items: list[dict],
    materiality_threshold: float,
) -> str:
    """Analyze open reconciling items by age and materiality. Flags items
    requiring resolution and suggests remediation approaches.

    items format: [{"item_id": str, "description": str, "amount": float,
                    "age_days": int, "account": str, "assigned_to": str}]
    """
    enriched = []
    for item in items:
        age = item["age_days"]
        is_material = abs(item["amount"]) >= materiality_threshold
        if age <= 30:
            flag = "Current"
            resolution = "Monitor — within normal resolution window."
        elif age <= 90:
            flag = "Requires Resolution"
            resolution = "Escalate to account owner. Determine if timing item or error requiring correction."
        else:
            flag = "Audit Risk — Escalate"
            resolution = "Immediate escalation to controller. Items >90 days are a significant audit finding. Consider write-off or reclassification."
        priority = "Critical" if flag == "Audit Risk — Escalate" and is_material else ("High" if flag == "Audit Risk — Escalate" or is_material else "Standard")
        enriched.append({**item, "is_material": is_material, "age_flag": flag, "resolution": resolution, "priority": priority})

    enriched.sort(key=lambda r: r["age_days"], reverse=True)
    total_value = sum(abs(i["amount"]) for i in items)
    audit_risk = [i for i in enriched if i["age_flag"] == "Audit Risk — Escalate"]
    needs_res = [i for i in enriched if i["age_flag"] == "Requires Resolution"]
    critical = [i for i in enriched if i["priority"] == "Critical"]

    return respond({
        "summary": {
            "total_items": len(items),
            "total_value": fmt_currency(total_value),
            "current_items": sum(1 for i in enriched if i["age_flag"] == "Current"),
            "requires_resolution": len(needs_res),
            "audit_risk_items": len(audit_risk),
            "critical_items": len(critical),
            "material_items": sum(1 for i in enriched if i["is_material"]),
        },
        "critical_action_required": [
            {"item_id": i["item_id"], "account": i["account"], "amount": fmt_currency(i["amount"]), "age_days": i["age_days"], "description": i["description"], "action": i["resolution"]}
            for i in critical
        ],
        "full_analysis": enriched,
        "close_readiness": (
            f"⚠️ PERIOD LOCK BLOCKED: {len(audit_risk)} item(s) exceed 90 days — resolve before locking."
            if audit_risk else
            f"⚠️ ACTION NEEDED: {len(needs_res)} item(s) require resolution before close."
            if needs_res else
            "✓ No items in elevated age buckets. Period lock may proceed."
        ),
    })


@mcp.tool()
def data_retention_policy(
    record_type: str,
    jurisdiction: str,
    has_litigation_hold: bool,
) -> str:
    """Return data retention requirements for a given record type and jurisdiction,
    adjusted for litigation holds.

    record_type: gl_entry | audit_workpaper | contract | tax_return | bank_statement | payroll
    jurisdiction: US_federal | SEC_registrant | SOX | state_specific
    """
    base = {
        "gl_entry":       {"US_federal": (7, "IRS SOL is 3-6 years; 7 years is the standard safe harbor."), "SEC_registrant": (7, "SEC Rule 17a-4 requires 6 years; 7 is recommended."), "SOX": (7, "SOX Section 802: 7 years for audit-related records."), "state_specific": (7, "Match most restrictive state; 7 years is common.")},
        "audit_workpaper":{"US_federal": (7, "PCAOB Rule 4003: 7 years from report date."), "SEC_registrant": (7, "PCAOB and SEC both require 7 years."), "SOX": (7, "SOX Section 802 requires 7 years."), "state_specific": (7, "7 years is the common standard.")},
        "tax_return":     {"US_federal": (7, "IRS: 3 years normal, 6 years substantial understatement, 7 covers all non-fraud scenarios."), "SEC_registrant": (7, "Same as US federal."), "SOX": (7, "Same as US federal."), "state_specific": (7, "Retain as long as federal + 1 year minimum.")},
        "bank_statement": {"US_federal": (7, "Supporting documentation for GL entries — retain same period as GL."), "SEC_registrant": (7, "Same as US federal."), "SOX": (7, "Required as supporting evidence for cash account controls."), "state_specific": (7, "Align to GL retention period.")},
        "contract":       {"US_federal": (10, "Duration of contract plus 7 years; use longer of contract term+7 or 10 years."), "SEC_registrant": (10, "Material contracts filed as exhibits: retain for SEC filing retention period."), "SOX": (7, "SOX 7 years minimum; contract term + 7 is best practice."), "state_specific": (10, "Some states have 10-year SOL on written contracts.")},
        "payroll":        {"US_federal": (4, "FLSA requires 3 years; IRS payroll tax records require 4 years."), "SEC_registrant": (7, "If payroll is material and audited, retain with audit evidence (7 years)."), "SOX": (7, "If subject to SOX, retain with audit trail."), "state_specific": (4, "Some states require up to 6 years for wage records — check state labor law.")},
    }
    rec = base.get(record_type, {}).get(jurisdiction)
    if not rec:
        return respond({"error": f"No policy for {record_type} + {jurisdiction}"})

    years, notes = rec
    return respond({
        "record_type": record_type,
        "jurisdiction": jurisdiction,
        "base_retention_years": years,
        "effective_retention": "INDEFINITE — litigation hold overrides standard policy" if has_litigation_hold else f"{years} years",
        "notes": notes,
        "litigation_hold_status": (
            "⚠️ LITIGATION HOLD ACTIVE: Do not destroy any records in this category until legal counsel confirms the hold is lifted."
            if has_litigation_hold
            else "No litigation hold — standard policy applies."
        ),
        "format_requirements": [
            "Electronic records are acceptable for all categories listed",
            "Paper originals may be scanned after 1 year if scan is authenticated and audit-quality",
            "SOX companies: electronic storage must meet PCAOB Rule 4003 (write-once, tamper-evident)",
        ],
        "destruction_authorization": [
            "Destruction requires written authorization from Controller and Legal",
            "Document destruction in a log: record type, date range, destruction date, method, authorizing signatures",
            "Never destroy records if a litigation hold or regulatory inquiry is pending or reasonably anticipated",
        ],
    })


if __name__ == "__main__":
    mcp.run()
