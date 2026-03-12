#!/usr/bin/env python3
"""MCP Server 3: Technical Accounting Queries"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from mcp.server.fastmcp import FastMCP
from shared.utils import fmt_currency, days_between, respond

mcp = FastMCP("mcp-technical-accounting")


@mcp.tool()
def classify_cd(
    purchase_date: str,
    maturity_date: str,
    principal: float,
    annual_rate_pct: float,
) -> str:
    """Classify a Certificate of Deposit for balance sheet purposes under ASC 230.
    Determines cash equivalent vs short-term investment, computes interest earned,
    and checks FDIC coverage.

    purchase_date / maturity_date: YYYY-MM-DD format
    """
    days = days_between(purchase_date, maturity_date)
    if days <= 90:
        classification = "Cash Equivalent"
        basis = "ASC 230-10-20: original maturity of 3 months or less from date of purchase."
    elif days <= 365:
        classification = "Short-Term Investment"
        basis = "ASC 230: original maturity exceeds 3 months — not a cash equivalent. Classify as short-term investment (current asset)."
    else:
        classification = "Long-Term Investment"
        basis = "ASC 230: original maturity exceeds 12 months — classify as long-term investment (non-current asset)."

    interest = round(principal * (annual_rate_pct / 100) * (days / 365), 2)
    total = principal + interest
    uninsured = max(0.0, principal - 250_000)

    return respond({
        "purchase_date": purchase_date,
        "maturity_date": maturity_date,
        "days_to_maturity": days,
        "classification": classification,
        "gaap_basis": basis,
        "principal": fmt_currency(principal),
        "annual_rate": f"{annual_rate_pct}%",
        "interest_earned_at_maturity": fmt_currency(interest),
        "total_proceeds_at_maturity": fmt_currency(total),
        "fdic_coverage": {
            "status": "Fully covered" if uninsured == 0 else "Partially covered",
            "insured_amount": fmt_currency(min(principal, 250_000)),
            "uninsured_amount": fmt_currency(uninsured),
            "risk_note": (
                f"{fmt_currency(uninsured)} exceeds the $250,000 FDIC limit. "
                "Document in risk register and consider diversifying across institutions."
                if uninsured > 0
                else "Balance is within FDIC insurance limits."
            ),
        },
    })


@mcp.tool()
def generate_journal_entries(
    transaction_type: str,
    amount: float,
    rate_pct: float = 0.0,
    period_months: int = 0,
    asset_label: str = "Asset Account",
    expense_label: str = "Expense Account",
) -> str:
    """Generate GAAP-compliant journal entries for common transaction types
    with amounts computed from inputs.

    transaction_type: cd_purchase_cash_equiv | cd_purchase_short_term | cd_maturity |
                      interest_accrual | prepaid_expense | prepaid_amortization | depreciation
    """
    entries = []
    description = ""

    if transaction_type == "cd_purchase_cash_equiv":
        entries = [
            {"account": "Cash and Cash Equivalents", "debit": fmt_currency(amount), "credit": None, "memo": "CD purchase — original maturity ≤90 days"},
            {"account": "Cash — Operating Account",  "debit": None, "credit": fmt_currency(amount), "memo": ""},
        ]
        description = "CD classified as cash equivalent (original maturity ≤ 90 days from purchase)."

    elif transaction_type == "cd_purchase_short_term":
        entries = [
            {"account": "Short-Term Investments", "debit": fmt_currency(amount), "credit": None, "memo": "CD purchase — original maturity >90 days"},
            {"account": "Cash",                   "debit": None, "credit": fmt_currency(amount), "memo": ""},
        ]
        description = "CD classified as short-term investment (original maturity > 90 days from purchase)."

    elif transaction_type == "cd_maturity":
        interest = round(amount * (rate_pct / 100) * (period_months / 12), 2) if rate_pct and period_months else 0.0
        entries = [
            {"account": "Cash",                       "debit": fmt_currency(amount + interest), "credit": None, "memo": "CD maturity proceeds"},
            {"account": "Short-Term Investments",     "debit": None, "credit": fmt_currency(amount), "memo": "Remove CD from investments"},
            {"account": "Accrued Interest Receivable","debit": None, "credit": fmt_currency(interest), "memo": "Release previously accrued interest"},
        ]
        description = f"CD matured. Principal {fmt_currency(amount)}, interest {fmt_currency(interest)}."

    elif transaction_type == "interest_accrual":
        monthly = round(amount * (rate_pct / 100) / 12, 2) if rate_pct else 0.0
        entries = [
            {"account": "Accrued Interest Receivable", "debit": fmt_currency(monthly), "credit": None, "memo": "Monthly interest accrual"},
            {"account": "Interest Income",             "debit": None, "credit": fmt_currency(monthly), "memo": ""},
        ]
        description = f"Monthly accrual at {rate_pct}% annual on {fmt_currency(amount)} principal = {fmt_currency(monthly)}/month."

    elif transaction_type == "prepaid_expense":
        entries = [
            {"account": asset_label, "debit": fmt_currency(amount), "credit": None, "memo": "Record prepaid at payment"},
            {"account": "Cash",      "debit": None, "credit": fmt_currency(amount), "memo": ""},
        ]
        description = f"Full payment recorded as prepaid asset. Amortize over benefit period ({period_months} months)."

    elif transaction_type == "prepaid_amortization":
        monthly = round(amount / period_months, 2) if period_months else amount
        entries = [
            {"account": expense_label, "debit": fmt_currency(monthly), "credit": None, "memo": f"Monthly amortization ({fmt_currency(amount)} / {period_months} months)"},
            {"account": asset_label,   "debit": None, "credit": fmt_currency(monthly), "memo": ""},
        ]
        description = f"Monthly amortization = {fmt_currency(monthly)}."

    elif transaction_type == "depreciation":
        monthly = round(amount / period_months, 2) if period_months else amount
        entries = [
            {"account": "Depreciation Expense",                    "debit": fmt_currency(monthly), "credit": None, "memo": f"Monthly SL depreciation over {period_months} months"},
            {"account": f"Accumulated Depreciation — {asset_label}", "debit": None, "credit": fmt_currency(monthly), "memo": ""},
        ]
        description = f"Straight-line: {fmt_currency(amount)} over {period_months} months = {fmt_currency(monthly)}/month."

    else:
        return respond({"error": f"Unknown transaction_type: {transaction_type}"})

    return respond({"transaction_type": transaction_type, "description": description, "journal_entries": entries})


@mcp.tool()
def accounting_policy_lookup(topic: str) -> str:
    """Return authoritative GAAP guidance, key criteria, common mistakes, and
    disclosure requirements for a technical accounting topic.

    topic: cash_equivalents | revenue_recognition | lease_classification |
           goodwill_impairment | hedge_accounting | inventory_valuation | fair_value
    """
    policies = {
        "cash_equivalents": {
            "standard": "ASC 230-10-20",
            "definition": "Short-term, highly liquid investments readily convertible to known amounts of cash, with insignificant risk of changes in value.",
            "key_criteria": [
                "Original maturity of 3 months or less FROM THE DATE OF PURCHASE (not current date)",
                "Highly liquid — convertible to cash on short notice",
                "Insignificant risk of change in value",
                "Examples: T-bills, commercial paper, money market funds, 90-day CDs purchased at ≤90 days",
            ],
            "common_mistakes": [
                "Using current remaining maturity instead of original maturity at purchase",
                "Classifying all short-term investments as cash equivalents",
                "Not disclosing the cash equivalent policy in the notes",
            ],
            "disclosure_requirements": [
                "Disclose policy for determining cash equivalents (ASC 230-10-50-1)",
                "Disclose restrictions on cash and cash equivalents",
            ],
            "escalation_triggers": ["Unusual instruments not clearly meeting the definition", "Restricted cash situations"],
        },
        "revenue_recognition": {
            "standard": "ASC 606",
            "five_step_model": [
                "Step 1: Identify the contract(s) with a customer",
                "Step 2: Identify the performance obligations",
                "Step 3: Determine the transaction price",
                "Step 4: Allocate the transaction price to performance obligations",
                "Step 5: Recognize revenue when (or as) each performance obligation is satisfied",
            ],
            "key_criteria": [
                "Point-in-time vs. over-time: determined by whether control transfers at a point or continuously",
                "Variable consideration: include only to the extent a significant reversal is not probable",
                "Contract modifications: account as new contract or modification of existing",
            ],
            "common_mistakes": [
                "Recognizing revenue at invoice date rather than when performance obligation is satisfied",
                "Failing to identify all performance obligations in bundled arrangements",
                "Not reassessing variable consideration estimates each period",
            ],
            "disclosure_requirements": [
                "Disaggregation of revenue by type, geography, or market",
                "Contract balances (receivables, contract assets, contract liabilities)",
                "Remaining performance obligations (backlog)",
                "Significant judgments and estimates",
            ],
            "escalation_triggers": ["Multiple-element arrangements", "Long-term contracts", "Licensing", "Single customer >10% of revenue"],
        },
        "lease_classification": {
            "standard": "ASC 842",
            "finance_lease_criteria_any_one": [
                "(a) Ownership transfers to lessee at end of lease term",
                "(b) Lessee has purchase option reasonably certain to exercise",
                "(c) Lease term ≥ major part of remaining economic life (generally ≥75%)",
                "(d) PV of payments ≥ substantially all of fair value (generally ≥90%)",
                "(e) Asset is specialized with no alternative use to lessor",
            ],
            "operating_lease": "Does not meet any of the above finance lease criteria",
            "common_mistakes": [
                "Not identifying embedded leases in service contracts",
                "Wrong discount rate (use implicit rate if determinable, else incremental borrowing rate)",
                "Failing to reassess lease term when a significant event occurs",
            ],
            "disclosure_requirements": [
                "Right-of-use assets and lease liabilities on balance sheet",
                "Weighted average remaining term and discount rate",
                "Maturity analysis of undiscounted future payments",
                "Short-term and variable lease costs",
            ],
            "escalation_triggers": ["Sale-leaseback transactions", "Significant variable payments", "Lease modifications"],
        },
        "goodwill_impairment": {
            "standard": "ASC 350-20",
            "annual_test": "Test goodwill for impairment at least annually, or more frequently if triggering events occur",
            "steps": [
                "Optional qualitative assessment (Step 0): if more likely than not FV > carrying value, stop",
                "Quantitative test: compare fair value of reporting unit to carrying value (including goodwill)",
                "Impairment = excess of carrying value over fair value, not to exceed goodwill balance",
            ],
            "triggering_events": ["Significant adverse change in business", "Market cap decline below book", "Reporting unit losses", "Regulatory action"],
            "common_mistakes": [
                "Incorrect identification of reporting units",
                "Overly optimistic DCF assumptions",
                "Overlooking triggering events requiring interim testing",
            ],
            "escalation_triggers": ["Any potential triggering event", "Market cap below book value", "Significant acquisition"],
        },
        "hedge_accounting": {
            "standard": "ASC 815",
            "types": {
                "fair_value_hedge": "Hedge of exposure to changes in fair value of a recognized asset/liability",
                "cash_flow_hedge": "Hedge of exposure to variability in cash flows",
                "net_investment_hedge": "Hedge of net investment in a foreign operation",
            },
            "eligibility_requirements": [
                "Formal designation and documentation at inception",
                "Hedging relationship expected to be highly effective (prospective)",
                "Effectiveness assessed on ongoing basis (retrospective)",
                "Hedging instrument must be a qualifying derivative",
            ],
            "common_mistakes": [
                "Failing to maintain contemporaneous documentation",
                "Not assessing effectiveness at each reporting date",
                "Designating after the hedge has already begun — not permitted",
            ],
            "escalation_triggers": ["Any new hedge relationship", "Modification of hedged item or instrument"],
        },
        "inventory_valuation": {
            "standard": "ASC 330",
            "permitted_methods_us_gaap": ["FIFO", "LIFO", "Weighted Average Cost", "Specific Identification"],
            "lower_of_cost_or_nrv": "Write down to NRV (selling price less cost to complete and sell) if NRV < cost",
            "lifo_note": "LIFO not permitted under IFRS. Companies using LIFO must maintain a LIFO reserve for comparability.",
            "common_mistakes": [
                "Inconsistent method application across inventory categories",
                "Failing to write down obsolete inventory timely",
                "Including abnormal production costs in inventory (must be expensed, ASC 330-10-30)",
            ],
            "escalation_triggers": ["Write-down > 5% of total inventory", "Change in cost method", "Significant aged inventory build-up"],
        },
        "fair_value": {
            "standard": "ASC 820",
            "definition": "Exit price: the price to sell an asset or transfer a liability in an orderly transaction between market participants at measurement date.",
            "hierarchy": {
                "level_1": "Quoted prices in active markets for identical assets/liabilities (most reliable)",
                "level_2": "Observable inputs other than Level 1 (quoted prices for similar items, market data)",
                "level_3": "Unobservable inputs based on entity's own assumptions (least reliable, most disclosure)",
            },
            "common_mistakes": [
                "Using entry price (what was paid) instead of exit price",
                "Incorrectly classifying inputs in the hierarchy",
                "Insufficient Level 3 disclosure of assumptions and sensitivity",
            ],
            "disclosure_requirements": [
                "Fair value hierarchy level for each class of assets/liabilities",
                "Transfers between Level 1 and Level 2",
                "Level 3 rollforward (beginning balance, gains/losses, purchases, sales, transfers)",
                "Valuation techniques and inputs for Level 2 and Level 3",
            ],
            "escalation_triggers": ["Significant Level 3 measurements", "Technique change", "Transfers between hierarchy levels"],
        },
    }
    policy = policies.get(topic)
    if not policy:
        return respond({"error": f"Unknown topic: {topic}. Options: {', '.join(policies)}"})
    return respond({"topic": topic, **policy})


@mcp.tool()
def fdic_coverage_analyzer(
    accounts: list[dict],
) -> str:
    """Assess FDIC deposit insurance coverage across multiple accounts and institutions.
    Returns covered vs uncovered amounts per institution and total uninsured exposure.

    accounts format: [{"institution": str, "account_type": str, "balance": float}]
    """
    LIMIT = 250_000.0
    by_institution: dict[str, float] = {}
    for acct in accounts:
        inst = acct["institution"]
        by_institution[inst] = by_institution.get(inst, 0.0) + acct["balance"]

    breakdown = []
    total_uninsured = 0.0
    for inst, total in by_institution.items():
        uninsured = max(0.0, total - LIMIT)
        total_uninsured += uninsured
        breakdown.append({
            "institution": inst,
            "total_balance": fmt_currency(total),
            "insured_amount": fmt_currency(min(total, LIMIT)),
            "uninsured_amount": fmt_currency(uninsured),
            "fully_covered": uninsured == 0,
        })

    total_balance = sum(acct["balance"] for acct in accounts)
    return respond({
        "fdic_limit_per_institution": fmt_currency(LIMIT),
        "total_balance": fmt_currency(total_balance),
        "total_insured": fmt_currency(total_balance - total_uninsured),
        "total_uninsured": fmt_currency(total_uninsured),
        "fully_covered": total_uninsured == 0,
        "institution_breakdown": breakdown,
        "recommendation": (
            f"Uninsured exposure of {fmt_currency(total_uninsured)} detected. "
            "Consider distributing balances across additional FDIC-insured institutions or using CDARS/ICS programs."
            if total_uninsured > 0
            else "All balances are within FDIC insurance limits. No diversification action needed."
        ),
        "risk_register_note": (
            f"RISK: Deposit concentration — {fmt_currency(total_uninsured)} exceeds FDIC coverage. "
            "Mitigation: Diversify across institutions."
            if total_uninsured > 0
            else "No deposit concentration risk above FDIC limits."
        ),
    })


if __name__ == "__main__":
    mcp.run()
