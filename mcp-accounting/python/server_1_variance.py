#!/usr/bin/env python3
"""MCP Server 1: Variance Analysis & Reporting"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from mcp.server.fastmcp import FastMCP
from shared.utils import fmt_currency, fmt_pct, abs_variance, pct_variance, respond

mcp = FastMCP("mcp-variance-analysis")


def _compute_row(account: str, actual: float, budget: float,
                 account_type: str = "expense", threshold_pct: float = 5.0) -> dict:
    av = abs_variance(actual, budget)
    pv = pct_variance(actual, budget)
    is_material = abs(pv) * 100 > threshold_pct
    if av == 0:
        direction = "Neutral"
    elif account_type == "revenue":
        direction = "Favorable" if av > 0 else "Unfavorable"
    else:
        direction = "Favorable" if av < 0 else "Unfavorable"
    narrative = (
        f"{account}: Actual {fmt_currency(actual)} vs Budget {fmt_currency(budget)} — "
        f"{direction} by {fmt_currency(abs(av))} ({fmt_pct(abs(pv))})"
        f"{' — MATERIAL' if is_material else ''}"
    )
    return {
        "account": account, "actual": actual, "budget": budget,
        "absolute_variance": av, "percent_variance": pv,
        "direction": direction, "is_material": is_material, "narrative": narrative,
    }


@mcp.tool()
def calculate_variance(
    account: str,
    actual: float,
    budget: float,
    account_type: str = "expense",
    threshold_pct: float = 5.0,
) -> str:
    """Compute absolute and percentage variance for a single GL account.
    Flags favorability (expense vs revenue logic) and materiality threshold."""
    row = _compute_row(account, actual, budget, account_type, threshold_pct)
    return respond({
        "account": row["account"],
        "actual": fmt_currency(row["actual"]),
        "budget": fmt_currency(row["budget"]),
        "absolute_variance": fmt_currency(row["absolute_variance"]),
        "percent_variance": fmt_pct(abs(row["percent_variance"])),
        "direction": row["direction"],
        "is_material": row["is_material"],
        "materiality_threshold": f"{threshold_pct}%",
        "narrative": row["narrative"],
    })


@mcp.tool()
def batch_variance_report(
    rows: list[dict],
    threshold_pct: float = 5.0,
    sort_by: str = "variance_abs",
    report_period: str = "Current Period",
) -> str:
    """Process a table of accounts and return a sorted, flagged variance report
    with top drivers and executive summary narrative.

    rows format: [{"account": str, "actual": float, "budget": float, "account_type": str}]
    sort_by options: variance_abs | variance_pct | account
    """
    computed = [
        _compute_row(r["account"], r["actual"], r["budget"],
                     r.get("account_type", "expense"), threshold_pct)
        for r in rows
    ]
    if sort_by == "variance_pct":
        computed.sort(key=lambda r: abs(r["percent_variance"]), reverse=True)
    elif sort_by == "account":
        computed.sort(key=lambda r: r["account"])
    else:
        computed.sort(key=lambda r: abs(r["absolute_variance"]), reverse=True)

    total_actual = sum(r["actual"] for r in rows)
    total_budget = sum(r["budget"] for r in rows)
    total_av = abs_variance(total_actual, total_budget)
    total_pv = pct_variance(total_actual, total_budget)
    material_items = [r for r in computed if r["is_material"]]
    top3 = computed[:3]

    summary = (
        f"{report_period} Variance Summary: Total actual {fmt_currency(total_actual)} vs "
        f"budget {fmt_currency(total_budget)} — net variance {fmt_currency(total_av)} "
        f"({fmt_pct(abs(total_pv))}). {len(material_items)} of {len(rows)} line items "
        f"exceed the {threshold_pct}% materiality threshold. "
        f"Top driver: {top3[0]['narrative'] if top3 else 'N/A'}."
    )
    return respond({
        "report_period": report_period,
        "total_actual": fmt_currency(total_actual),
        "total_budget": fmt_currency(total_budget),
        "total_variance": fmt_currency(total_av),
        "total_variance_pct": fmt_pct(abs(total_pv)),
        "material_item_count": len(material_items),
        "top_3_drivers": [r["narrative"] for r in top3],
        "detail": [
            {
                "account": r["account"],
                "actual": fmt_currency(r["actual"]),
                "budget": fmt_currency(r["budget"]),
                "variance": fmt_currency(r["absolute_variance"]),
                "variance_pct": fmt_pct(abs(r["percent_variance"])),
                "direction": r["direction"],
                "material": r["is_material"],
            }
            for r in computed
        ],
        "executive_summary": summary,
    })


@mcp.tool()
def generate_excel_formula(
    use_case: str,
) -> str:
    """Return the exact Excel formula, explanation, and cell reference convention
    for a variance analysis use case.

    use_case options: absolute_variance | pct_variance | flag_direction |
                      conditional_format_rule | sumifs_template | xlookup_template
    """
    formulas = {
        "absolute_variance": {
            "formula": "=IFERROR(C2-B2, 0)",
            "explanation": "Subtracts budget (B) from actual (C). Positive = over budget for expenses. IFERROR handles blank cells.",
            "convention": "Col A: Account | Col B: Budget | Col C: Actual | Col D: Absolute Variance (this formula)",
            "best_practice": "Always use IFERROR. For expense accounts, positive = unfavorable. For revenue, positive = favorable.",
        },
        "pct_variance": {
            "formula": "=IFERROR((C2-B2)/ABS(B2), 0)",
            "explanation": "Pct variance = (Actual - Budget) / |Budget|. ABS() on denominator prevents sign-flip when budget is negative.",
            "convention": "Format as Percentage with 1 decimal. Col B: Budget | Col C: Actual.",
            "best_practice": "Always use ABS() on denominator. Add conditional format to highlight values above your materiality threshold.",
        },
        "flag_direction": {
            "formula": '=IF(D2=0,"Neutral",IF(D2<0,"Favorable","Unfavorable"))',
            "explanation": "Flags direction in column D (absolute variance). Assumes expense accounts where lower actual = favorable.",
            "convention": 'Col D must contain absolute variance formula. For revenue: =IF(D2=0,"Neutral",IF(D2>0,"Favorable","Unfavorable"))',
            "best_practice": 'Add account type column and use: =IF(F2="Revenue",IF(D2>0,"Favorable","Unfavorable"),IF(D2<0,"Favorable","Unfavorable"))',
        },
        "conditional_format_rule": {
            "formula": "=ABS(E2)>0.05  (highlights |% variance| > 5%)",
            "explanation": "Applied to % variance column. Two rules: Green fill for favorable, Red fill for unfavorable. Adjust 0.05 to your threshold.",
            "convention": "Select % variance column. Rule 1: =AND(ABS(E2)>0.05,D2<0) → Green. Rule 2: =AND(ABS(E2)>0.05,D2>0) → Red.",
            "best_practice": "Use icon sets (traffic lights) for quick executive scanning. Thresholds at 0%, 5%, 10% for green/yellow/red.",
        },
        "sumifs_template": {
            "formula": "=SUMIFS(Actuals[Amount],Actuals[Department],A2,Actuals[Period],$B$1,Actuals[AccountCode],C2)",
            "explanation": "Pulls actuals filtered by department (A2), period (locked $B$1), and account code (C2). Assumes 'Actuals' named Table.",
            "convention": "Name your actuals data as an Excel Table (Insert > Table). Lock period cell with F4.",
            "best_practice": "Add a Mapping tab to translate GL codes to report lines. SUMIFS against the mapping so report structure is independent of chart of accounts.",
        },
        "xlookup_template": {
            "formula": "=XLOOKUP(A2,BudgetTable[AccountCode],BudgetTable[Amount],0)",
            "explanation": "Looks up budget for account code (A2) in BudgetTable. Returns 0 if not found — avoids #N/A errors.",
            "convention": "Col A: Account codes from actuals | BudgetTable: named Table with AccountCode and Amount columns.",
            "best_practice": 'Use 4th arg (if_not_found=0) for new accounts. Flag unbudgeted: =IF(XLOOKUP(A2,BudgetTable[AccountCode],BudgetTable[Amount],"X")="X","⚠ Not budgeted","")',
        },
    }
    entry = formulas.get(use_case)
    if not entry:
        return respond({"error": f"Unknown use_case: {use_case}. Options: {', '.join(formulas)}"})
    return respond({"use_case": use_case, **entry})


@mcp.tool()
def alteryx_workflow_plan(
    erp_source: str,
    output_target: str,
    schedule: str = "monthly",
) -> str:
    """Generate a structured Alteryx workflow design for variance reporting.

    erp_source: SAP | Oracle | NetSuite | Excel
    output_target: Excel | Tableau | PowerBI | Database
    schedule: monthly | weekly | adhoc
    """
    output_config = (
        "Write to Excel with Detail and Summary sheets. Use Dynamic Output to name file with period parameter."
        if output_target == "Excel"
        else f"Push to {output_target} data source. Use Replace option so each run overwrites prior period data."
    )
    return respond({
        "workflow_name": f"Variance_Report_{erp_source}_to_{output_target}",
        "schedule": schedule,
        "nodes": [
            {"step": 1, "tool": "Input Data", "config": f"Connect to {erp_source} via ODBC/API. Query: SELECT AccountCode, CostCenter, Period, Amount FROM ActualsTable WHERE Period = [param:period]"},
            {"step": 2, "tool": "Input Data (Budget)", "config": "Connect to budget source. Same schema: AccountCode, CostCenter, Period, BudgetAmount"},
            {"step": 3, "tool": "Join", "config": "Full Outer Join on AccountCode + CostCenter + Period. Prefix fields A_ and B_ to surface unmatched rows."},
            {"step": 4, "tool": "Formula", "config": "AbsVariance = [A_Amount]-[B_BudgetAmount] | PctVariance = IIF([B_BudgetAmount]=0,0,([A_Amount]-[B_BudgetAmount])/ABS([B_BudgetAmount])) | IsMaterial = ABS([PctVariance])>0.05"},
            {"step": 5, "tool": "Summarize", "config": "Group by CostCenter, Period. Sum AbsVariance, A_Amount, B_BudgetAmount. Count IsMaterial."},
            {"step": 6, "tool": "Sort", "config": "Sort by ABS(AbsVariance) descending to surface largest variances first."},
            {"step": 7, "tool": f"Output Data ({output_target})", "config": output_config},
        ],
        "macro_parameterization": {
            "parameter_name": "period",
            "format": "YYYY-MM",
            "usage": "Used in Step 1 SQL WHERE clause and Step 7 file naming. Change once per month — no other modifications needed.",
            "scheduling": f"Schedule via Alteryx Server: run Day 2 of each month at 6:00 AM." if schedule == "monthly" else f"Schedule: {schedule} cadence.",
        },
        "best_practices": [
            "Save as a macro for reuse across multiple entities",
            "Add an Email tool at the end to notify team when report refreshes",
            "Use the Test tool to validate record counts between input and output",
            "Store credentials in Alteryx Gallery data connections — never hardcode in workflow",
        ],
    })


@mcp.tool()
def analyze_variance_data(
    rows: list[dict],
    report_period: str = "Current Period",
    threshold_pct: float = 5.0,
    audience: str = "controller",
) -> str:
    """Full variance analysis from Excel data. Feed your Excel rows directly and get
    a complete management-ready report: line-by-line breakdown, department rollup,
    material item flags, trend indicators, forecast actions, and narrative commentary
    tailored to your audience.

    rows format (paste directly from Excel):
      [{"account": str, "actual": float, "budget": float,
        "account_type": str,        # "expense" or "revenue" — default expense
        "department": str,          # optional, enables dept rollup
        "prior_period_actual": float  # optional, enables trend analysis
      }]

    audience: executive | controller | board
    threshold_pct: materiality threshold % (default 5.0)
    """
    if not rows:
        return respond({"error": "No rows provided. Pass at least one row with account, actual, and budget."})

    # ── 1. Compute row-level variance ──────────────────────────────────────────
    computed = []
    for r in rows:
        row = _compute_row(
            r["account"], float(r["actual"]), float(r["budget"]),
            r.get("account_type", "expense"), threshold_pct
        )
        row["department"] = r.get("department", "Unassigned")
        row["prior_actual"] = r.get("prior_period_actual")
        # trend vs prior period
        if row["prior_actual"] is not None:
            prior = float(row["prior_actual"])
            trend_change = round(row["actual"] - prior, 2)
            trend_pct = round((row["actual"] - prior) / abs(prior) * 100, 1) if prior != 0 else 0
            row["trend_vs_prior"] = f"{'↑' if trend_change > 0 else '↓'} {fmt_currency(abs(trend_change))} ({abs(trend_pct)}%) vs prior period"
        else:
            row["trend_vs_prior"] = "N/A — no prior period data provided"
        computed.append(row)

    # ── 2. Totals ──────────────────────────────────────────────────────────────
    total_actual = sum(r["actual"] for r in computed)
    total_budget = sum(r["budget"] for r in computed)
    total_av = abs_variance(total_actual, total_budget)
    total_pv = pct_variance(total_actual, total_budget)
    material_items = [r for r in computed if r["is_material"]]
    unfavorable = [r for r in computed if r["direction"] == "Unfavorable"]
    favorable   = [r for r in computed if r["direction"] == "Favorable"]

    # ── 3. Department rollup ───────────────────────────────────────────────────
    dept_map: dict[str, dict] = {}
    for r in computed:
        d = r["department"]
        if d not in dept_map:
            dept_map[d] = {"actual": 0.0, "budget": 0.0, "material_count": 0}
        dept_map[d]["actual"] += r["actual"]
        dept_map[d]["budget"] += r["budget"]
        if r["is_material"]:
            dept_map[d]["material_count"] += 1
    dept_rollup = []
    for dept, vals in dept_map.items():
        dav = abs_variance(vals["actual"], vals["budget"])
        dpv = pct_variance(vals["actual"], vals["budget"])
        dept_rollup.append({
            "department": dept,
            "actual": fmt_currency(vals["actual"]),
            "budget": fmt_currency(vals["budget"]),
            "variance": fmt_currency(dav),
            "variance_pct": fmt_pct(abs(dpv)),
            "direction": "Favorable" if dav < 0 else ("Unfavorable" if dav > 0 else "Neutral"),
            "material_line_items": vals["material_count"],
        })
    dept_rollup.sort(key=lambda d: abs(abs_variance(
        sum(r["actual"] for r in computed if r["department"] == d["department"]),
        sum(r["budget"] for r in computed if r["department"] == d["department"])
    )), reverse=True)

    # ── 4. Top drivers ─────────────────────────────────────────────────────────
    sorted_by_abs = sorted(computed, key=lambda r: abs(r["absolute_variance"]), reverse=True)
    top_unfav = [r for r in sorted_by_abs if r["direction"] == "Unfavorable"][:3]
    top_fav   = [r for r in sorted_by_abs if r["direction"] == "Favorable"][:3]

    # ── 5. Forecast action flags ────────────────────────────────────────────────
    action_flags = []
    for r in material_items:
        action_flags.append({
            "account": r["account"],
            "variance": fmt_currency(r["absolute_variance"]),
            "direction": r["direction"],
            "recommended_action": (
                "Investigate and obtain business partner explanation. If permanent, revise forecast."
                if r["direction"] == "Unfavorable"
                else "Confirm whether savings are sustainable. Update forecast if structural."
            ),
        })

    # ── 6. Narrative commentary ─────────────────────────────────────────────────
    overall_dir = "over budget" if total_av > 0 else ("under budget" if total_av < 0 else "on budget")
    top_driver_name = sorted_by_abs[0]["account"] if sorted_by_abs else "N/A"
    top_driver_narrative = sorted_by_abs[0]["narrative"] if sorted_by_abs else ""

    narratives = {
        "executive": (
            f"{report_period} Results Summary\n"
            f"• Total spend: {fmt_currency(total_actual)} vs budget {fmt_currency(total_budget)} — "
            f"{fmt_currency(abs(total_av))} ({fmt_pct(abs(total_pv))}) {overall_dir}\n"
            f"• {len(material_items)} of {len(computed)} line items exceed the {threshold_pct}% materiality threshold\n"
            f"• Largest driver: {top_driver_name} — {top_driver_narrative}\n"
            f"• {len(unfavorable)} unfavorable and {len(favorable)} favorable line items\n"
            f"• Action required: Review {len(action_flags)} flagged item(s) for forecast revision"
        ),
        "controller": (
            f"{report_period} Controller Commentary\n\n"
            f"OVERALL: {fmt_currency(total_actual)} actual vs {fmt_currency(total_budget)} budget — "
            f"net {fmt_currency(total_av)} ({fmt_pct(abs(total_pv))}) {overall_dir}.\n\n"
            f"MATERIAL ITEMS ({len(material_items)} exceeding {threshold_pct}% threshold):\n"
            + "\n".join(f"  • {r['narrative']}" for r in material_items) +
            f"\n\nTOP UNFAVORABLE DRIVERS:\n"
            + "\n".join(f"  {i+1}. {r['narrative']}" for i, r in enumerate(top_unfav)) +
            f"\n\nTOP FAVORABLE ITEMS:\n"
            + "\n".join(f"  {i+1}. {r['narrative']}" for i, r in enumerate(top_fav)) +
            f"\n\nFORECAST ACTIONS: {len(action_flags)} item(s) require follow-up. "
            f"Obtain business partner explanations for all material unfavorable variances."
        ),
        "board": (
            f"{report_period} Board Financial Summary\n\n"
            f"The company recorded {fmt_currency(total_actual)} in total spend against a budget of "
            f"{fmt_currency(total_budget)}, resulting in a net {fmt_currency(abs(total_av))} "
            f"({fmt_pct(abs(total_pv))}) {'overage' if total_av > 0 else 'savings'}. "
            f"Key variance drivers were concentrated in "
            f"{dept_rollup[0]['department'] if dept_rollup else 'operations'}. "
            f"Management is reviewing {len(material_items)} material item(s) and will update "
            f"the forecast accordingly."
        ),
    }

    return respond({
        "report_period": report_period,
        "audience": audience,
        "threshold_pct": f"{threshold_pct}%",
        "totals": {
            "total_actual": fmt_currency(total_actual),
            "total_budget": fmt_currency(total_budget),
            "total_variance": fmt_currency(total_av),
            "total_variance_pct": fmt_pct(abs(total_pv)),
            "overall_direction": overall_dir,
        },
        "summary_counts": {
            "total_line_items": len(computed),
            "material_items": len(material_items),
            "unfavorable_items": len(unfavorable),
            "favorable_items": len(favorable),
            "neutral_items": len(computed) - len(unfavorable) - len(favorable),
        },
        "top_unfavorable_drivers": [r["narrative"] for r in top_unfav],
        "top_favorable_items":     [r["narrative"] for r in top_fav],
        "department_rollup": dept_rollup,
        "forecast_action_flags": action_flags,
        "line_item_detail": [
            {
                "account": r["account"],
                "department": r["department"],
                "actual": fmt_currency(r["actual"]),
                "budget": fmt_currency(r["budget"]),
                "variance": fmt_currency(r["absolute_variance"]),
                "variance_pct": fmt_pct(abs(r["percent_variance"])),
                "direction": r["direction"],
                "material": r["is_material"],
                "trend_vs_prior": r["trend_vs_prior"],
            }
            for r in sorted_by_abs
        ],
        "narrative_commentary": narratives.get(audience, narratives["controller"]),
    })


if __name__ == "__main__":
    mcp.run()
