#!/usr/bin/env python3
"""MCP Server 6: Closing Procedures & Next Steps"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from datetime import date
from mcp.server.fastmcp import FastMCP
from shared.utils import fmt_currency, accrual_per_period, add_business_days, respond

mcp = FastMCP("mcp-closing-procedures")


@mcp.tool()
def generate_close_checklist(
    close_type: str,
    period_end_date: str,
    has_intercompany: bool = False,
    has_multi_currency: bool = False,
    has_leases_842: bool = False,
    team_members: list[str] | None = None,
) -> str:
    """Generate a complete month-end or year-end close checklist with computed
    due dates and owner assignments.

    close_type: month_end | year_end
    period_end_date: YYYY-MM-DD
    """
    team_members = team_members or []
    period_end = date.fromisoformat(period_end_date)
    owner_idx = 0

    def next_owner() -> str:
        nonlocal owner_idx
        o = team_members[owner_idx % len(team_members)] if team_members else "TBD"
        owner_idx += 1
        return o

    def bd(days: int) -> str:
        return add_business_days(period_end, days).isoformat()

    tasks = [
        # Phase 1
        {"phase": "Phase 1: Pre-Close", "task": "Confirm all transactions for the period are entered in the system", "due": bd(-2), "owner": next_owner(), "priority": "Standard"},
        {"phase": "Phase 1: Pre-Close", "task": "Run preliminary trial balance and review for obvious anomalies", "due": bd(-2), "owner": next_owner(), "priority": "Standard"},
        {"phase": "Phase 1: Pre-Close", "task": "Notify business partners of close deadlines for expense submissions and PO receipts", "due": bd(-3), "owner": next_owner(), "priority": "Standard"},
        {"phase": "Phase 1: Pre-Close", "task": "Confirm all bank feeds and credit card transactions are imported", "due": bd(-1), "owner": next_owner(), "priority": "Standard"},
        # Phase 2
        {"phase": "Phase 2: Close Execution", "task": "Post all accruals (prepaid amortization, depreciation, accrued expenses, revenue accruals)", "due": bd(1), "owner": next_owner(), "priority": "Standard"},
        {"phase": "Phase 2: Close Execution", "task": "Post all recurring journal entries", "due": bd(1), "owner": next_owner(), "priority": "Standard"},
        {"phase": "Phase 2: Close Execution", "task": "Reconcile cash accounts to bank statements", "due": bd(2), "owner": next_owner(), "priority": "Standard"},
        {"phase": "Phase 2: Close Execution", "task": "Reconcile subledgers (AR, AP, fixed assets) to GL control accounts", "due": bd(2), "owner": next_owner(), "priority": "Standard"},
        {"phase": "Phase 2: Close Execution", "task": "Review and clear all suspense accounts to zero", "due": bd(2), "owner": next_owner(), "priority": "Elevated"},
        {"phase": "Phase 2: Close Execution", "task": "Run variance analysis vs. prior period and budget — document explanations for material variances", "due": bd(2), "owner": next_owner(), "priority": "Standard"},
        # Phase 3
        {"phase": "Phase 3: Review & Approval", "task": "Controller/CFO review of preliminary financial statements", "due": bd(3), "owner": next_owner(), "priority": "Critical"},
        {"phase": "Phase 3: Review & Approval", "task": "Resolve all open items and post reclassification entries", "due": bd(4), "owner": next_owner(), "priority": "Standard"},
        {"phase": "Phase 3: Review & Approval", "task": "Obtain required approvals on all non-standard journal entries", "due": bd(3), "owner": next_owner(), "priority": "Elevated"},
        {"phase": "Phase 3: Review & Approval", "task": "Lock the accounting period in the ERP system", "due": bd(5), "owner": next_owner(), "priority": "Critical"},
        # Phase 4
        {"phase": "Phase 4: Reporting", "task": "Distribute internal management reports", "due": bd(5), "owner": next_owner(), "priority": "Standard"},
        {"phase": "Phase 4: Reporting", "task": "Archive all supporting schedules and workpapers", "due": bd(7), "owner": next_owner(), "priority": "Standard"},
        {"phase": "Phase 4: Reporting", "task": "Document issues or exceptions in the close log for continuous improvement", "due": bd(7), "owner": next_owner(), "priority": "Standard"},
    ]

    if has_intercompany:
        tasks.insert(6, {"phase": "Phase 2: Close Execution", "task": "Complete intercompany eliminations — confirm all IC balances agree between entities", "due": bd(1), "owner": next_owner(), "priority": "Elevated"})
    if has_multi_currency:
        tasks.insert(6, {"phase": "Phase 2: Close Execution", "task": "Run FX revaluation for all foreign currency monetary balances", "due": bd(1), "owner": next_owner(), "priority": "Standard"})
        tasks.insert(7, {"phase": "Phase 2: Close Execution", "task": "Run foreign currency translation for all foreign subsidiaries — confirm CTA balance", "due": bd(2), "owner": next_owner(), "priority": "Standard"})
    if has_leases_842:
        tasks.insert(5, {"phase": "Phase 2: Close Execution", "task": "Update ASC 842 lease schedules for any new, modified, or terminated leases", "due": bd(1), "owner": next_owner(), "priority": "Standard"})

    if close_type == "year_end":
        tasks += [
            {"phase": "Phase 5: Year-End", "task": "Confirm all year-end audit adjustments are posted and approved", "due": bd(10), "owner": next_owner(), "priority": "Critical"},
            {"phase": "Phase 5: Year-End", "task": "Prepare equity rollforward schedule (beginning → net income → dividends → ending)", "due": bd(8), "owner": next_owner(), "priority": "Standard"},
            {"phase": "Phase 5: Year-End", "task": "Prepare debt rollforward schedule — confirm outstanding balances to loan agreements", "due": bd(8), "owner": next_owner(), "priority": "Standard"},
            {"phase": "Phase 5: Year-End", "task": "Update disclosure checklists: ASC 820 fair value, ASC 842 lease, segment reporting, EPS", "due": bd(10), "owner": next_owner(), "priority": "Standard"},
            {"phase": "Phase 5: Year-End", "task": "File applicable tax workpapers with external tax advisors", "due": bd(10), "owner": next_owner(), "priority": "Standard"},
            {"phase": "Phase 5: Year-End", "task": "Archive full year GL and supporting documentation per retention policy (7 years minimum)", "due": bd(15), "owner": next_owner(), "priority": "Standard"},
        ]

    return respond({
        "close_type": close_type,
        "period_end_date": period_end_date,
        "total_tasks": len(tasks),
        "critical_tasks": sum(1 for t in tasks if t["priority"] == "Critical"),
        "checklist": tasks,
    })


@mcp.tool()
def close_day_calculator(
    period_end_date: str,
    close_target_days: int = 7,
    exclude_weekends: bool = True,
    company_holidays: list[str] | None = None,
) -> str:
    """Calculate close milestone dates given a period-end date,
    skipping weekends and company holidays.

    period_end_date: YYYY-MM-DD
    company_holidays: list of YYYY-MM-DD strings
    """
    company_holidays = company_holidays or []
    period_end = date.fromisoformat(period_end_date)

    def bd(days: int) -> str:
        if not exclude_weekends:
            from datetime import timedelta
            d = period_end + timedelta(days=days)
            return d.isoformat()
        return add_business_days(period_end, days, company_holidays).isoformat()

    return respond({
        "period_end_date": period_end_date,
        "close_target_business_days": close_target_days,
        "weekend_exclusion": exclude_weekends,
        "holidays_excluded": company_holidays,
        "timeline": [
            {"milestone": "Pre-Close Start",               "date": bd(-3), "offset": "D-3 business days"},
            {"milestone": "Deadline for Submissions",      "date": bd(-1), "offset": "D-1 business day"},
            {"milestone": "Period End",                    "date": period_end_date, "offset": "D (Period End)"},
            {"milestone": "All Accruals Posted",           "date": bd(1),  "offset": "D+1 business day"},
            {"milestone": "Subledger Reconciliation Done", "date": bd(2),  "offset": "D+2 business days"},
            {"milestone": "Controller Review",             "date": bd(3),  "offset": "D+3 business days"},
            {"milestone": "Open Items Resolved",           "date": bd(4),  "offset": "D+4 business days"},
            {"milestone": "Period Locked",                 "date": bd(5),  "offset": "D+5 business days"},
            {"milestone": "Reports Distributed",           "date": bd(close_target_days), "offset": f"D+{close_target_days} business days (close target)"},
        ],
    })


@mcp.tool()
def accrual_calculator(
    accrual_type: str,
    total_amount: float,
    total_months: int,
    periods_elapsed: int = 0,
    debit_account: str = "",
    credit_account: str = "",
) -> str:
    """Compute accrual amounts for common recurring entries and generate
    the current period journal entry.

    accrual_type: prepaid_amortization | depreciation | interest | bonus | rent | pto
    """
    monthly = accrual_per_period(total_amount, total_months)
    accumulated = round(monthly * periods_elapsed, 2)
    remaining = round(total_amount - accumulated, 2)
    fully_amortized = accumulated >= total_amount

    defaults = {
        "prepaid_amortization": ("Expense Account", "Prepaid Asset"),
        "depreciation":         ("Depreciation Expense", "Accumulated Depreciation"),
        "interest":             ("Interest Expense", "Accrued Interest Payable"),
        "bonus":                ("Compensation Expense", "Accrued Bonus Payable"),
        "rent":                 ("Rent Expense", "Prepaid Rent / Accrued Rent"),
        "pto":                  ("Compensation Expense", "Accrued PTO Liability"),
    }
    def_dr, def_cr = defaults.get(accrual_type, ("Expense Account", "Liability Account"))
    dr = debit_account or def_dr
    cr = credit_account or def_cr

    return respond({
        "accrual_type": accrual_type,
        "total_amount": fmt_currency(total_amount),
        "total_months": total_months,
        "monthly_amount": fmt_currency(monthly),
        "periods_elapsed": periods_elapsed,
        "accumulated_to_date": fmt_currency(accumulated),
        "remaining_balance": fmt_currency(remaining),
        "fully_amortized": fully_amortized,
        "warning": "⚠️ Asset/liability is fully amortized. Remove from recurring entries." if fully_amortized else None,
        "current_period_journal_entry": None if fully_amortized else {
            "debit":  {"account": dr, "amount": fmt_currency(monthly)},
            "credit": {"account": cr, "amount": fmt_currency(monthly)},
            "memo": f"{accrual_type.replace('_', ' ')} — period {periods_elapsed + 1} of {total_months}",
        },
    })


@mcp.tool()
def period_lock_readiness(
    open_reconciling_items: int,
    material_open_items: int,
    unapproved_entries: int,
    suspense_balance: float,
    variance_exceptions_open: int,
    controller_reviewed: bool,
) -> str:
    """Evaluate close readiness and return READY / BLOCKED / CONDITIONAL
    with hard blocks, warnings, and a prioritized action list."""
    hard_blocks = []
    warnings = []
    actions = []

    if material_open_items > 0:
        hard_blocks.append(f"{material_open_items} material reconciling item(s) remain open — must be resolved before lock")
        actions.append("Resolve or document each material reconciling item with remediation plan")
    if unapproved_entries > 0:
        hard_blocks.append(f"{unapproved_entries} journal entry(ies) pending approval — all entries must be approved before lock")
        actions.append("Route unapproved entries to designated approvers immediately")
    if not controller_reviewed:
        hard_blocks.append("Controller has not reviewed preliminary financial statements — required before lock")
        actions.append("Schedule controller review of preliminary financials")

    if open_reconciling_items > 3:
        warnings.append(f"{open_reconciling_items} total reconciling items remain open (threshold: 3)")
        actions.append("Document all open reconciling items with expected resolution date")
    if suspense_balance > 0:
        warnings.append(f"Suspense account balance of {fmt_currency(suspense_balance)} — should be cleared to zero")
        actions.append("Clear suspense account: reclassify to appropriate GL accounts")
    if variance_exceptions_open > 0:
        warnings.append(f"{variance_exceptions_open} variance exception(s) remain unexplained")
        actions.append("Obtain business partner explanations for all flagged variances")

    verdict = "BLOCKED" if hard_blocks else ("CONDITIONAL" if warnings else "READY")
    description = {
        "READY":       "✓ All hard block criteria met. Period may be locked.",
        "BLOCKED":     f"🚫 Period lock BLOCKED — {len(hard_blocks)} hard block(s) must be resolved.",
        "CONDITIONAL": f"⚠️ Period lock CONDITIONAL — no hard blocks, but {len(warnings)} warning(s) should be addressed.",
    }[verdict]

    return respond({
        "verdict": verdict,
        "verdict_description": description,
        "hard_blocks": hard_blocks,
        "warnings": warnings,
        "priority_actions": actions,
        "checklist": {
            "material_items_clear":  material_open_items == 0,
            "all_entries_approved":  unapproved_entries == 0,
            "controller_reviewed":   controller_reviewed,
            "suspense_clear":        suspense_balance == 0,
            "variances_explained":   variance_exceptions_open == 0,
            "reconciling_items_ok":  open_reconciling_items <= 3,
        },
    })


if __name__ == "__main__":
    mcp.run()
