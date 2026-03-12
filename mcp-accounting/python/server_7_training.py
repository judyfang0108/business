#!/usr/bin/env python3
"""MCP Server 7: Training & Guidance"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from mcp.server.fastmcp import FastMCP
from shared.utils import fmt_currency, accrual_per_period, increment_version, respond

mcp = FastMCP("mcp-training-guidance")


@mcp.tool()
def build_training_example(
    scenario_type: str,
    total_amount: float,
    period_months: int,
    start_date: str,
    asset_label: str = "",
    expense_label: str = "",
) -> str:
    """Generate a complete training example using the standard template:
    Scenario / Question / Analysis / Conclusion / Journal Entries / Common Mistakes.
    All amounts are computed from your inputs.

    scenario_type: prepaid_expense | accrual | depreciation | cd_investment |
                   revenue_recognition | intercompany
    """
    monthly = accrual_per_period(total_amount, period_months)
    asset = asset_label or "Prepaid / Asset Account"
    expense = expense_label or "Expense Account"

    examples = {
        "prepaid_expense": {
            "scenario": f"On {start_date}, the company pays {fmt_currency(total_amount)} for a {period_months}-month {asset_label or 'insurance'} policy.",
            "question": "How should this be recorded at payment, and what is the correct monthly amortization?",
            "analysis": f"The payment is a prepaid asset — an economic benefit extending {period_months} months. Under the matching principle, cost must be allocated ratably. Monthly amortization = {fmt_currency(total_amount)} ÷ {period_months} = {fmt_currency(monthly)}/month.",
            "conclusion": f"Record {fmt_currency(total_amount)} as a prepaid asset at payment. Amortize {fmt_currency(monthly)} per month to {expense}.",
            "journal_entries": {
                "at_payment": [
                    {"account": asset, "debit": fmt_currency(total_amount), "credit": None},
                    {"account": "Cash", "debit": None, "credit": fmt_currency(total_amount)},
                ],
                "monthly_amortization": [
                    {"account": expense, "debit": fmt_currency(monthly), "credit": None},
                    {"account": asset, "debit": None, "credit": fmt_currency(monthly)},
                ],
            },
            "common_mistakes": [
                f"Expensing the full {fmt_currency(total_amount)} at payment — violates matching principle",
                "Failing to set up the monthly amortization as a recurring entry in the ERP",
                f"Not reconciling the prepaid balance each month-end (expected balance after month 1: {fmt_currency(round(total_amount - monthly, 2))})",
            ],
        },
        "accrual": {
            "scenario": f"At period end ({start_date}), the company has incurred {fmt_currency(total_amount)} in {expense_label or 'professional services'} but has not yet received the invoice.",
            "question": "Should this be accrued? If so, what is the journal entry?",
            "analysis": "Under accrual accounting, expenses are recognized when incurred — not when invoiced or paid. The service has been received; the obligation exists. An accrual is required.",
            "conclusion": f"Record an accrual of {fmt_currency(total_amount)}. Reverse in the following period when the invoice is processed.",
            "journal_entries": {
                "accrual_at_period_end": [
                    {"account": expense, "debit": fmt_currency(total_amount), "credit": None},
                    {"account": "Accrued Expenses Payable", "debit": None, "credit": fmt_currency(total_amount)},
                ],
                "reversal_next_period": [
                    {"account": "Accrued Expenses Payable", "debit": fmt_currency(total_amount), "credit": None},
                    {"account": expense, "debit": None, "credit": fmt_currency(total_amount)},
                ],
            },
            "common_mistakes": [
                "Waiting for the invoice before recording — understates expenses in the period incurred",
                "Not reversing the accrual next period — causes double-counting when the invoice is posted",
                "Accruing without documentation — auditors require support for all accruals",
            ],
        },
        "depreciation": {
            "scenario": f"On {start_date}, the company purchases {asset_label or 'equipment'} for {fmt_currency(total_amount)} with a {period_months}-month useful life and zero salvage value.",
            "question": "What is the monthly straight-line depreciation entry?",
            "analysis": f"Straight-line: Cost ÷ Useful Life = {fmt_currency(total_amount)} ÷ {period_months} = {fmt_currency(monthly)}/month. Use Accumulated Depreciation as the contra-asset — never credit the asset account directly.",
            "conclusion": f"Record {fmt_currency(monthly)}/month depreciation. Asset is fully depreciated after {period_months} months.",
            "journal_entries": {
                "asset_purchase": [
                    {"account": asset_label or "Equipment", "debit": fmt_currency(total_amount), "credit": None},
                    {"account": "Cash / Accounts Payable", "debit": None, "credit": fmt_currency(total_amount)},
                ],
                "monthly_depreciation": [
                    {"account": "Depreciation Expense", "debit": fmt_currency(monthly), "credit": None},
                    {"account": f"Accumulated Depreciation — {asset_label or 'Equipment'}", "debit": None, "credit": fmt_currency(monthly)},
                ],
            },
            "common_mistakes": [
                "Crediting the asset account instead of Accumulated Depreciation — removes cost history",
                f"Not stopping depreciation after month {period_months} — asset is fully depreciated at {fmt_currency(total_amount)}",
                "Forgetting to prorate in the month of acquisition if mid-month purchase",
            ],
        },
        "cd_investment": {
            "scenario": f"On {start_date}, the company purchases a {fmt_currency(total_amount)} CD maturing in {period_months} months at 4.5% annual rate.",
            "question": "How should the CD be classified, and what is the monthly interest accrual?",
            "analysis": f"Per ASC 230, classification is based on ORIGINAL maturity from purchase date. {period_months} months {'≤ 3 → Cash Equivalent' if period_months <= 3 else '> 3 → Short-Term Investment'}. Monthly interest = {fmt_currency(total_amount)} × 4.5% ÷ 12 = {fmt_currency(round(total_amount * 0.045 / 12, 2))}.",
            "conclusion": f"Classify as {'Cash and Cash Equivalents' if period_months <= 3 else 'Short-Term Investments'}. Accrue interest monthly.",
            "journal_entries": {
                "at_purchase": [
                    {"account": "Cash and Cash Equivalents" if period_months <= 3 else "Short-Term Investments", "debit": fmt_currency(total_amount), "credit": None},
                    {"account": "Cash — Operating", "debit": None, "credit": fmt_currency(total_amount)},
                ],
                "monthly_interest": [
                    {"account": "Accrued Interest Receivable", "debit": fmt_currency(round(total_amount * 0.045 / 12, 2)), "credit": None},
                    {"account": "Interest Income", "debit": None, "credit": fmt_currency(round(total_amount * 0.045 / 12, 2))},
                ],
            },
            "common_mistakes": [
                "Using current remaining maturity instead of original maturity at purchase for classification",
                "Forgetting to accrue interest monthly — understates interest income and receivables",
                f"{'⚠️ Balance EXCEEDS $250,000 FDIC limit.' if total_amount > 250000 else 'Balance is within FDIC limits — no FDIC issue.'}",
            ],
        },
        "revenue_recognition": {
            "scenario": f"On {start_date}, the company signs a {fmt_currency(total_amount)} contract to deliver services over {period_months} months. Payment received upfront.",
            "question": "When should revenue be recognized?",
            "analysis": f"Under ASC 606 Step 5, if the performance obligation is satisfied ratably over {period_months} months (over-time recognition), monthly revenue = {fmt_currency(monthly)}. The upfront cash creates a contract liability (deferred revenue).",
            "conclusion": f"Record deferred revenue at inception. Recognize {fmt_currency(monthly)}/month as services are delivered.",
            "journal_entries": {
                "at_contract_inception": [
                    {"account": "Cash", "debit": fmt_currency(total_amount), "credit": None},
                    {"account": "Deferred Revenue (Contract Liability)", "debit": None, "credit": fmt_currency(total_amount)},
                ],
                "monthly_recognition": [
                    {"account": "Deferred Revenue", "debit": fmt_currency(monthly), "credit": None},
                    {"account": "Revenue", "debit": None, "credit": fmt_currency(monthly)},
                ],
            },
            "common_mistakes": [
                f"Recognizing the full {fmt_currency(total_amount)} at contract signing — violates ASC 606 over-time recognition",
                "Not establishing a deferred revenue liability for the unearned portion",
                "Failing to track and reconcile the deferred revenue schedule each period",
            ],
        },
        "intercompany": {
            "scenario": f"Entity A sells {fmt_currency(total_amount)} of goods to its subsidiary Entity B on {start_date}.",
            "question": "How is this recorded in each entity, and what happens during consolidation?",
            "analysis": "Each entity records the transaction individually. At consolidation, the intercompany sale, AR, AP, and any unrealized profit must be eliminated to avoid double-counting.",
            "conclusion": "Individual entity books: record normally. Consolidation: eliminate intercompany revenue/expense and unrealized profit.",
            "journal_entries": {
                "entity_a_books": [
                    {"account": "Accounts Receivable — Entity B", "debit": fmt_currency(total_amount), "credit": None},
                    {"account": "Intercompany Revenue", "debit": None, "credit": fmt_currency(total_amount)},
                ],
                "entity_b_books": [
                    {"account": "Inventory / Intercompany Expense", "debit": fmt_currency(total_amount), "credit": None},
                    {"account": "Accounts Payable — Entity A", "debit": None, "credit": fmt_currency(total_amount)},
                ],
                "consolidation_elimination": [
                    {"account": "Intercompany Revenue (Entity A)", "debit": fmt_currency(total_amount), "credit": None},
                    {"account": "Intercompany Expense (Entity B)", "debit": None, "credit": fmt_currency(total_amount)},
                ],
            },
            "common_mistakes": [
                "Failing to match IC balances between entities before close — AR/AP must agree",
                "Not eliminating unrealized profit if goods remain in Entity B's inventory",
                "Leaving IC balances on the consolidated balance sheet — related entity AR/AP must net to zero",
            ],
        },
    }

    example = examples.get(scenario_type)
    if not example:
        return respond({"error": f"Unknown scenario_type: {scenario_type}. Options: {', '.join(examples)}"})
    return respond({"scenario_type": scenario_type, "total_amount": fmt_currency(total_amount), "period_months": period_months, **example})


@mcp.tool()
def generate_decision_tree(decision_topic: str) -> str:
    """Generate a text-based decision tree for a judgment-based accounting question,
    with ASC citations and an ASCII diagram at each node.

    decision_topic: capitalize_vs_expense | operating_vs_finance_lease |
                    cash_equiv_classification | revenue_recognition_timing |
                    hedge_accounting_eligibility
    """
    trees = {
        "capitalize_vs_expense": {
            "topic": "Capitalize vs. Expense",
            "standard": "ASC 360 / ASC 350",
            "ascii_tree": (
                "Is it a new asset or improvement extending useful life/capability?\n"
                "├── YES → Does it meet the capitalization threshold (typically $2,500–$5,000)?\n"
                "│          ├── YES → CAPITALIZE (ASC 360-10-25)\n"
                "│          └── NO  → EXPENSE (below threshold — immaterial)\n"
                "└── NO  → Is it ordinary repair/maintenance restoring prior condition?\n"
                "           ├── YES → EXPENSE (ASC 360-10-25-2)\n"
                "           └── NO  → EXPENSE"
            ),
            "escalation_note": "Escalate to controller for costs near the threshold or large expenditures that could be argued either way.",
        },
        "operating_vs_finance_lease": {
            "topic": "Operating vs. Finance Lease Classification",
            "standard": "ASC 842-20-25",
            "ascii_tree": (
                "Ownership transfers to lessee at end of term? → YES → FINANCE (a)\n"
                "      ↓ NO\n"
                "Purchase option reasonably certain? → YES → FINANCE (b)\n"
                "      ↓ NO\n"
                "Lease term ≥ major part of economic life (≥75%)? → YES → FINANCE (c)\n"
                "      ↓ NO\n"
                "PV of payments ≥ substantially all of fair value (≥90%)? → YES → FINANCE (d)\n"
                "      ↓ NO\n"
                "Specialized asset, no alternative use to lessor? → YES → FINANCE (e)\n"
                "      ↓ NO\n"
                "→ OPERATING LEASE (ASC 842-20-25-6)"
            ),
            "escalation_note": "If ANY criterion is met → Finance Lease. Escalate when 75%/90% tests are borderline.",
        },
        "cash_equiv_classification": {
            "topic": "Cash Equivalent vs. Short-Term Investment",
            "standard": "ASC 230-10-20",
            "ascii_tree": (
                "Original maturity FROM PURCHASE DATE (not today's remaining maturity):\n"
                "├── ≤ 3 months → Significant risk of change in value?\n"
                "│                ├── YES → Short-Term Investment\n"
                "│                └── NO  → CASH EQUIVALENT (ASC 230)\n"
                "├── 4–12 months → SHORT-TERM INVESTMENT (Current Asset)\n"
                "└── > 12 months → LONG-TERM INVESTMENT (Non-Current)"
            ),
            "key_rule": "The 3-month test is applied at the DATE OF PURCHASE, not the current date.",
            "escalation_note": "Escalate if instrument has unusual features (callable, structured) that may create value risk.",
        },
        "revenue_recognition_timing": {
            "topic": "Point-in-Time vs. Over-Time Revenue Recognition",
            "standard": "ASC 606-10-25-27",
            "ascii_tree": (
                "Does the customer simultaneously receive and consume benefits? → YES → OVER TIME\n"
                "      ↓ NO\n"
                "Does performance create an asset the customer controls as it is built? → YES → OVER TIME\n"
                "      ↓ NO\n"
                "No alternative use for the asset AND enforceable right to payment for performance to date?\n"
                "      → YES → OVER TIME\n"
                "      → NO  → POINT IN TIME (recognize when control transfers, ASC 606-10-25-30)"
            ),
            "escalation_note": "Escalate for long-term contracts, licensing, or contracts with multiple performance obligations.",
        },
        "hedge_accounting_eligibility": {
            "topic": "Hedge Accounting Eligibility",
            "standard": "ASC 815",
            "ascii_tree": (
                "Is the hedging instrument a qualifying derivative (or eligible non-derivative)?\n"
                "├── NO  → NOT ELIGIBLE — record at fair value through P&L\n"
                "└── YES → Formal hedge documentation at inception?\n"
                "           ├── NO  → NOT ELIGIBLE — cannot backdate designation\n"
                "           └── YES → Hedging relationship expected to be highly effective?\n"
                "                      ├── NO  → NOT ELIGIBLE\n"
                "                      └── YES → HEDGE ACCOUNTING ELIGIBLE (ASC 815-20-25)"
            ),
            "escalation_note": "ALWAYS escalate new hedge relationships at inception. Documentation errors cannot be corrected retroactively.",
        },
    }
    tree = trees.get(decision_topic)
    if not tree:
        return respond({"error": f"Unknown decision_topic: {decision_topic}. Options: {', '.join(trees)}"})
    return respond(tree)


@mcp.tool()
def escalation_trigger_checker(
    transaction_amount: float,
    materiality_threshold: float,
    is_transaction_type_covered: bool,
    has_business_partner_dispute: bool,
    is_prior_period_error: bool,
    has_related_party: bool,
    error_amount: float = 0.0,
) -> str:
    """Evaluate a situation against escalation triggers and return a go/escalate decision
    with severity, escalation path, and a documentation memo template."""
    trigger_defs = [
        (transaction_amount > materiality_threshold,
         f"Transaction amount ({fmt_currency(transaction_amount)}) exceeds materiality threshold ({fmt_currency(materiality_threshold)})",
         "Within 24 Hours", "Controller"),
        (not is_transaction_type_covered,
         "Transaction type is not covered in existing guidance",
         "Immediate", "Controller → Technical Accounting Team"),
        (has_business_partner_dispute,
         "Business partner dispute on accounting treatment",
         "Within 24 Hours", "Controller"),
        (is_prior_period_error and error_amount > materiality_threshold,
         f"Prior period error — material amount ({fmt_currency(error_amount)})",
         "Immediate", "CFO → Audit Committee → External Auditor"),
        (is_prior_period_error and error_amount <= materiality_threshold,
         f"Prior period error — immaterial amount ({fmt_currency(error_amount) if error_amount else 'TBD'})",
         "Within 24 Hours", "Controller"),
        (has_related_party,
         "Transaction involves a related party",
         "Within 24 Hours", "Controller → CFO → Audit Committee"),
    ]

    fired = [
        {"trigger": desc, "severity": sev, "escalation_path": path}
        for condition, desc, sev, path in trigger_defs
        if condition
    ]

    rank = {"Immediate": 3, "Within 24 Hours": 2, "Before Close": 1}
    if fired:
        top = max(fired, key=lambda t: rank.get(t["severity"], 0))
        verdict = "ESCALATE_IMMEDIATELY" if top["severity"] == "Immediate" else "ESCALATE"
        path = top["escalation_path"]
    else:
        verdict = "PROCEED"
        path = ""

    doc_template = None
    if fired:
        trigger_list = "\n".join(f"{i+1}. {t['trigger']}" for i, t in enumerate(fired))
        doc_template = (
            f"ESCALATION MEMO\n"
            f"Date: [DATE]\nPrepared by: [NAME]\n"
            f"Transaction: [DESCRIPTION]\nAmount: {fmt_currency(transaction_amount)}\n\n"
            f"Escalation triggers fired:\n{trigger_list}\n\n"
            f"Escalation path: {path}\n"
            f"Action requested: [Describe specific guidance or approval needed]\n"
            f"Supporting documentation attached: [Yes / No]\n\n"
            f"Preparer signature: ___________  Date: ___________\n"
            f"Controller review:  ___________  Date: ___________"
        )

    return respond({
        "verdict": verdict,
        "verdict_description": (
            "No escalation triggers fired. Proceed with normal processing."
            if verdict == "PROCEED"
            else f"Escalation required — {len(fired)} trigger(s) fired. Escalate to: {path}"
        ),
        "fired_triggers": fired,
        "required_timing": top["severity"] if fired else "N/A",
        "escalation_path": path,
        "documentation_template": doc_template,
    })


@mcp.tool()
def quiz_question_generator(
    topic: str,
    difficulty: str,
    amount: float,
    context: str = "",
) -> str:
    """Generate a scenario-based multiple-choice quiz question with computed amounts,
    correct answer, and explanation for each option.

    topic: variance_analysis | cd_classification | journal_entries | close_procedures |
           audit_trail | accruals | leases
    difficulty: basic | intermediate | advanced
    amount: dollar amount used in the question (makes each call unique)
    """
    budget = round(amount * 0.9, 2)
    over = round(amount - budget, 2)
    monthly_4_5 = round(amount * 0.045 / 12, 2)

    questions: dict[str, dict[str, dict]] = {
        "cd_classification": {
            "basic": {
                "question": f"On January 1, 2026, a company purchases a {fmt_currency(amount)} CD maturing on March 31, 2026 (90 days). How should it be classified?",
                "options": {"A": "Long-Term Investment", "B": "Cash and Cash Equivalents", "C": "Short-Term Investment", "D": "Restricted Cash"},
                "correct": "B",
                "explanation": "90 days from purchase = 3 months or less. Under ASC 230, this qualifies as a Cash Equivalent. The test is applied at the ORIGINAL MATURITY from the DATE OF PURCHASE.",
                "wrong_explanations": {"A": "Long-Term is for maturities beyond 12 months.", "C": "Short-Term applies when original maturity exceeds 3 months.", "D": "Restricted Cash applies when there are legal restrictions on use."},
            },
            "intermediate": {
                "question": f"A {fmt_currency(amount)} CD was purchased January 1 with a 6-month maturity. By March 31, it has 3 months remaining. Should it be reclassified as a Cash Equivalent?",
                "options": {"A": "Yes — it now has only 3 months to maturity", "B": "No — classification is based on original maturity at purchase", "C": "Yes — reclassify any time remaining maturity drops below 90 days", "D": "It depends on company accounting policy"},
                "correct": "B",
                "explanation": "ASC 230 applies the 3-month test at the ORIGINAL MATURITY from purchase. Original maturity was 6 months — this CD remains a Short-Term Investment regardless of remaining time.",
                "wrong_explanations": {"A": "ASC 230 does not allow reclassification based on remaining maturity.", "C": "Incorrect — the test is at original purchase, not current date.", "D": "Incorrect — ASC 230 is explicit on this point; there is no policy choice."},
            },
        },
        "variance_analysis": {
            "basic": {
                "question": f"Actual expenses are {fmt_currency(amount)} vs a budget of {fmt_currency(budget)}. What is the variance and is it favorable or unfavorable?",
                "options": {
                    "A": f"{fmt_currency(over)} over budget — Unfavorable",
                    "B": f"{fmt_currency(over)} under budget — Favorable",
                    "C": f"{fmt_currency(over)} under budget — Unfavorable",
                    "D": "Zero variance — on budget",
                },
                "correct": "A",
                "explanation": f"Actual {fmt_currency(amount)} minus budget {fmt_currency(budget)} = {fmt_currency(over)} over budget. For expense accounts, spending MORE than budgeted is Unfavorable.",
                "wrong_explanations": {"B": "Actual exceeds budget — variance is over, not under.", "C": "Direction is correct (unfavorable) but sign is wrong.", "D": "Actual and budget are different amounts."},
            },
        },
        "accruals": {
            "basic": {
                "question": f"A company receives a {fmt_currency(amount)} utility bill for December on January 5. December books are not yet closed. Correct December 31 treatment?",
                "options": {"A": "Record expense in January when bill was received", "B": f"Record a {fmt_currency(amount)} accrual in December", "C": "No entry needed until the bill is paid", "D": "Capitalize the utility cost as prepaid"},
                "correct": "B",
                "explanation": f"Utility was consumed in December — expense is incurred in December. DR Utility Expense {fmt_currency(amount)} / CR Accrued Expenses {fmt_currency(amount)} as of December 31.",
                "wrong_explanations": {"A": "Cash basis is not GAAP. Expenses must match the period incurred.", "C": "GAAP requires recognition when obligation is incurred, not when paid.", "D": "Prepaid is for advance payments. Here the benefit was already received."},
            },
        },
        "journal_entries": {
            "basic": {
                "question": f"A company purchases a {fmt_currency(amount)} CD with original maturity of 60 days. Which journal entry is correct at purchase?",
                "options": {
                    "A": f"DR Short-Term Investments {fmt_currency(amount)} / CR Cash {fmt_currency(amount)}",
                    "B": f"DR Cash and Cash Equivalents {fmt_currency(amount)} / CR Cash — Operating {fmt_currency(amount)}",
                    "C": f"DR Long-Term Investments {fmt_currency(amount)} / CR Cash {fmt_currency(amount)}",
                    "D": f"DR Interest Income {fmt_currency(monthly_4_5)} / CR Cash {fmt_currency(monthly_4_5)}",
                },
                "correct": "B",
                "explanation": "60-day original maturity qualifies as a Cash Equivalent (≤90 days per ASC 230). The entry reclassifies within the cash category.",
                "wrong_explanations": {"A": "Incorrect — Short-Term Investment applies when original maturity exceeds 90 days.", "C": "Incorrect — Long-Term is for maturities beyond 12 months.", "D": "Incorrect — Interest income is only recognized as it accrues over time, not at purchase."},
            },
        },
    }

    topic_q = questions.get(topic)
    if not topic_q:
        return respond({"error": f"No questions for topic: {topic}. Available: {', '.join(questions)}"})
    q = topic_q.get(difficulty) or topic_q.get("basic")
    return respond({"topic": topic, "difficulty": difficulty, "amount": fmt_currency(amount), "context": context, **q})


@mcp.tool()
def guidance_version_tracker(
    policy_name: str,
    version_from: str,
    change_summary: str,
    changed_by: str,
    effective_date: str,
    standard_trigger: str = "",
    is_breaking_change: bool = False,
) -> str:
    """Generate a policy change log entry and versioning metadata.
    Auto-increments minor version (or major version if breaking change).
    Produces a team notification template.
    """
    from datetime import date
    new_version = increment_version(version_from, is_breaking_change)

    eff = date.fromisoformat(effective_date)
    next_review = eff.replace(year=eff.year + 1).isoformat()

    trigger_note = f" (Triggered by: {standard_trigger})" if standard_trigger else ""
    change_log_entry = f"| {new_version} | {effective_date} | {changed_by} | {change_summary}{trigger_note} |"

    breaking_note = (
        "\n⚠️ BREAKING CHANGE: This update reverses or significantly modifies prior guidance. "
        "Re-read the full policy before your next close.\n"
        if is_breaking_change else ""
    )
    action = (
        "• Re-read the complete updated policy\n"
        "• Update any workpapers or templates that referenced the prior guidance\n"
        "• Confirm understanding with your manager before next period close"
        if is_breaking_change
        else f"• Review the change summary above\n• Update your bookmarked copy to Version {new_version}"
    )

    notification = (
        f"POLICY UPDATE NOTIFICATION\n\n"
        f"To: Accounting & Finance Team\n"
        f"From: {changed_by}\n"
        f"Date: {effective_date}\n"
        f"Re: Update to \"{policy_name}\" — Version {version_from} → {new_version}\n\n"
        f"WHAT CHANGED:\n{change_summary}\n"
        f"{f'WHY IT CHANGED:\\n{standard_trigger}\\n' if standard_trigger else ''}"
        f"\nEFFECTIVE DATE: {effective_date}\n"
        f"{breaking_note}"
        f"\nACTION REQUIRED:\n{action}\n\n"
        f"Next scheduled policy review: {next_review}\n\n"
        f"Questions? Contact {changed_by}."
    )

    return respond({
        "policy_name": policy_name,
        "version_from": version_from,
        "version_to": new_version,
        "change_type": "Major (breaking)" if is_breaking_change else "Minor (clarification)",
        "effective_date": effective_date,
        "changed_by": changed_by,
        "standard_trigger": standard_trigger or "Internal — no external standard trigger",
        "next_review_date": next_review,
        "change_log_entry": change_log_entry,
        "team_notification": notification,
    })


if __name__ == "__main__":
    mcp.run()
