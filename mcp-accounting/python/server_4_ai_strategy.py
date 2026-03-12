#!/usr/bin/env python3
"""MCP Server 4: AI & Technology Strategy"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from mcp.server.fastmcp import FastMCP
from shared.utils import fmt_currency, respond

mcp = FastMCP("mcp-ai-strategy")


@mcp.tool()
def score_ai_tool_fit(
    use_case_description: str,
    requires_real_time_data: bool,
    requires_erp_integration: bool,
    requires_audit_trail: bool,
    data_sensitivity: str,
    frequency: str,
) -> str:
    """Score whether a general-purpose AI or a specialized accounting AI is the better fit.
    Returns weighted scores, recommendation, and governance checklist.

    data_sensitivity: low | medium | high
    frequency: adhoc | recurring_monthly | continuous
    """
    general_ai = {
        "real_time_data":   1 if requires_real_time_data else 5,
        "erp_integration":  1 if requires_erp_integration else 4,
        "audit_trail":      1 if requires_audit_trail else 4,
        "data_sensitivity": {"low": 5, "medium": 3, "high": 1}.get(data_sensitivity, 3),
        "frequency":        {"adhoc": 5, "recurring_monthly": 3, "continuous": 1}.get(frequency, 3),
    }
    specialized = {
        "real_time_data":   5 if requires_real_time_data else 3,
        "erp_integration":  5 if requires_erp_integration else 3,
        "audit_trail":      5 if requires_audit_trail else 3,
        "data_sensitivity": {"low": 3, "medium": 4, "high": 5}.get(data_sensitivity, 3),
        "frequency":        {"adhoc": 3, "recurring_monthly": 4, "continuous": 5}.get(frequency, 3),
    }
    weights = {"real_time_data": 0.25, "erp_integration": 0.20, "audit_trail": 0.25, "data_sensitivity": 0.20, "frequency": 0.10}
    general_ai_score = sum(general_ai[k] * w for k, w in weights.items())
    specialized_score = sum(specialized[k] * w for k, w in weights.items())

    if general_ai_score >= specialized_score + 0.5:
        recommendation = "Use General-Purpose AI"
        rationale = "Knowledge-work oriented, adhoc, and/or low-sensitivity — a general-purpose AI's flexibility and low cost make it the better fit."
        governance = [
            "Establish a data masking policy — never paste live financial data with company name or account numbers",
            "Add a human review step for all AI-generated outputs before use",
            "Document which tasks AI is used for in your internal control documentation",
            "Maintain a log of significant AI-generated outputs used in financial reporting",
        ]
    elif specialized_score >= general_ai_score + 0.5:
        recommendation = "Use Specialized Accounting AI"
        rationale = "Requires real-time data, ERP integration, audit trail, or involves high-sensitivity data."
        governance = [
            "Obtain IT security review and SOC 2 Type II report from vendor",
            "Configure role-based access controls matching your segregation of duties policy",
            "Enable full audit logging — all AI actions must be traceable to a user and timestamp",
            "Test AI outputs against known correct results before going live",
            "Document the AI control in your internal controls matrix (ITGC + application controls)",
            "Schedule periodic reviews of AI accuracy — retrain as needed",
        ]
    else:
        recommendation = "Hybrid approach"
        rationale = "Use general-purpose AI for drafting/ideation; specialized AI for production processing, audit trail, and system integration."
        governance = [
            "Define clear boundaries: which tasks go to general-purpose AI vs. specialized AI",
            "Apply general AI governance (data masking, human review) to all general-purpose AI use",
            "Apply specialized AI governance (SOC 2, access controls, audit logging) to production tasks",
        ]

    return respond({
        "use_case": use_case_description,
        "general_ai_score": f"{round(general_ai_score * 20)}/100",
        "specialized_ai_score": f"{round(specialized_score * 20)}/100",
        "recommendation": recommendation,
        "rationale": rationale,
        "score_breakdown": {"general_ai": general_ai, "specialized": specialized},
        "governance_checklist": governance,
    })


@mcp.tool()
def gle_anomaly_rules(
    materiality_threshold: float,
    company_size: str,
    industry: str,
    has_multi_entity: bool = False,
) -> str:
    """Generate a prioritized set of anomaly detection rules for GL entry review,
    tailored to company size and industry.

    company_size: small | mid | large
    industry: manufacturing | financial_services | technology | healthcare | retail
    """
    rules = [
        {
            "id": "ANOM-001", "name": "Round Number Entry",
            "description": f"Amount is exactly round (divisible by 1,000) and exceeds {fmt_currency(materiality_threshold)}",
            "severity": "Medium",
            "detection_logic": f"amount % 1000 = 0 AND ABS(amount) >= {materiality_threshold}",
            "response": "Request supporting documentation. Round numbers may indicate estimated/unsupported entries.",
        },
        {
            "id": "ANOM-002", "name": "Off-Hours Posting",
            "description": "Entry posted on weekends, holidays, or outside 7am–9pm",
            "severity": "High",
            "detection_logic": "DAYOFWEEK(timestamp) IN (1,7) OR HOUR(timestamp) < 7 OR HOUR(timestamp) > 21",
            "response": "Obtain business justification. Flag in audit workpapers. Consider requiring secondary approval.",
        },
        {
            "id": "ANOM-003", "name": "Unusual Account Pair",
            "description": "Debit/credit account combination has no historical precedent (fewer than 3 prior occurrences)",
            "severity": "Medium",
            "detection_logic": "account_pair NOT IN (historical pairs with COUNT >= 3)",
            "response": "Review entry purpose. New combinations may indicate misclassification.",
        },
        {
            "id": "ANOM-004", "name": "Missing Source Document",
            "description": "Entry has no source document reference number",
            "severity": "High",
            "detection_logic": "source_document_ref IS NULL OR TRIM(source_document_ref) = ''",
            "response": "Require preparer to attach supporting document. Entries without support fail audit trail completeness.",
        },
        {
            "id": "ANOM-005", "name": "Split Entry Below Approval Threshold",
            "description": f"Multiple entries from same preparer on same day, each just below {fmt_currency(materiality_threshold)}",
            "severity": "High",
            "detection_logic": f"COUNT > 1 WHERE preparer=X AND date=Y AND ABS(amount) BETWEEN {round(materiality_threshold * 0.8)} AND {materiality_threshold - 1}",
            "response": "Investigate for structuring (intentional splitting to avoid controls). Escalate to controller if confirmed.",
        },
        {
            "id": "ANOM-006", "name": "Same Preparer and Approver",
            "description": "Entry was approved by the same person who prepared it — SOD violation",
            "severity": "High",
            "detection_logic": "preparer_id = approver_id",
            "response": "Immediate escalation. SOD breach. Require independent re-approval and update access controls.",
        },
    ]

    if company_size in ("large",) or industry == "financial_services":
        rules.append({
            "id": "ANOM-007", "name": "Sequential Invoice Numbers",
            "description": "Multiple vendor invoices with sequential numbers — potential fictitious vendor",
            "severity": "Medium",
            "detection_logic": "Sequential invoice gap < 5 AND vendor posted > 3 invoices in period",
            "response": "Verify vendor legitimacy and confirm goods/services received.",
        })

    if has_multi_entity:
        rules.append({
            "id": "ANOM-008", "name": "Unmatched Intercompany Entry",
            "description": "IC entry in one entity with no matching offset in counterparty within 5 business days",
            "severity": "High",
            "detection_logic": "ic_flag = TRUE AND no matching ic_entry in counterparty within 5 business days",
            "response": "Identify missing counterparty entry before period close. Unmatched IC entries cause elimination errors.",
        })

    if industry in ("healthcare", "financial_services"):
        rules.append({
            "id": "ANOM-009", "name": "Regulatory Account Near Period End",
            "description": "Entry to allowance/reserve/deferred revenue account within 3 days of period end",
            "severity": "Medium",
            "detection_logic": "account_type IN ('allowance','reserve','deferred_revenue') AND entry_date >= period_end - 3",
            "response": "Enhanced documentation required. Verify estimate methodology and obtain second-level review.",
        })

    rules.sort(key=lambda r: 0 if r["severity"] == "High" else 1)
    return respond({
        "company_size": company_size,
        "industry": industry,
        "materiality_threshold": fmt_currency(materiality_threshold),
        "total_rules": len(rules),
        "high_severity_count": sum(1 for r in rules if r["severity"] == "High"),
        "rules": rules,
    })


@mcp.tool()
def ai_use_case_roadmap(
    current_maturity: str,
    team_size: int,
    priority: str = "all",
) -> str:
    """Build a phased AI implementation roadmap for a finance function.

    current_maturity: manual | spreadsheet | erp_basic | erp_advanced
    priority: efficiency | accuracy | compliance | all
    """
    start_phase = {"manual": 1, "spreadsheet": 1, "erp_basic": 2, "erp_advanced": 3}.get(current_maturity, 1)
    team_mult = 1.5 if team_size <= 3 else (1.0 if team_size <= 10 else 0.7)
    effort_map = {"Low": 1, "Medium": 3, "High": 6, "Very High": 12}

    all_cases = [
        {"phase": 1, "use_case": "AI-assisted variance commentary drafting", "tool_type": "General-Purpose AI", "benefit": "Save 2-4 hrs/month on management report narrative", "risk": "Hallucination — always review outputs", "complexity": "Low", "requires_it": False, "focus": ["efficiency"]},
        {"phase": 1, "use_case": "GL account code suggestion for new transactions", "tool_type": "Specialized AI (ERP add-on)", "benefit": "Reduce miscoding errors by ~60%", "risk": "Model requires training on historical data", "complexity": "Medium", "requires_it": True, "focus": ["accuracy"]},
        {"phase": 2, "use_case": "Automated anomaly detection on journal entries", "tool_type": "Specialized AI", "benefit": "Catch SOD violations and unusual entries pre-close", "risk": "False positive fatigue — tune thresholds carefully", "complexity": "Medium", "requires_it": True, "focus": ["compliance", "accuracy"]},
        {"phase": 2, "use_case": "Accrual amount estimation from historical patterns", "tool_type": "Specialized AI or Excel + ML", "benefit": "Reduce manual estimation time by 50%", "risk": "Model may not reflect one-time business changes", "complexity": "Medium", "requires_it": False, "focus": ["efficiency", "accuracy"]},
        {"phase": 2, "use_case": "Month-end close checklist automation", "tool_type": "Workflow AI (e.g. BlackLine)", "benefit": "Real-time close visibility, reduce cycle by 1-2 days", "risk": "Requires process standardization first", "complexity": "High", "requires_it": True, "focus": ["efficiency", "compliance"]},
        {"phase": 3, "use_case": "Intercompany reconciliation automation", "tool_type": "Specialized AI", "benefit": "Eliminate manual IC matching — saves 8-16 hrs/month", "risk": "Complex in multi-currency environments", "complexity": "High", "requires_it": True, "focus": ["efficiency", "accuracy"]},
        {"phase": 3, "use_case": "AI-generated board/investor reporting narratives", "tool_type": "General-Purpose AI + human review", "benefit": "First-draft narrative in minutes vs hours", "risk": "Requires strict review protocol and approval chain", "complexity": "Low", "requires_it": False, "focus": ["efficiency"]},
        {"phase": 4, "use_case": "Real-time financial anomaly monitoring (continuous audit)", "tool_type": "Specialized AI platform", "benefit": "Detect fraud and errors in near real-time", "risk": "High cost, requires mature data infrastructure", "complexity": "Very High", "requires_it": True, "focus": ["compliance", "accuracy"]},
    ]

    filtered = [
        {**uc, "estimated_effort_weeks": round(effort_map[uc["complexity"]] * team_mult)}
        for uc in all_cases
        if uc["phase"] >= start_phase and (priority == "all" or priority in uc["focus"])
    ]

    return respond({
        "current_maturity": current_maturity,
        "starting_phase": start_phase,
        "team_size": team_size,
        "priority": priority,
        "total_use_cases": len(filtered),
        "roadmap": filtered,
        "governance_principles": [
            "AI should suggest, not approve — maintain human sign-off on all material entries",
            "Document all AI tools in your internal controls matrix",
            "Obtain SOC 2 Type II reports from all specialized AI vendors",
            "Define a model monitoring cadence — review AI accuracy quarterly",
            "Establish a data governance policy before sharing financial data with any AI tool",
        ],
    })


@mcp.tool()
def gl_control_framework(
    ai_role: str,
    threshold: float,
    segregation_roles: list[str],
) -> str:
    """Generate a controls matrix for AI-assisted GL processes including
    SOD checks and required audit trail fields.

    ai_role: suggest_only | auto_post_below_threshold | full_automation
    """
    unique_roles = list(dict.fromkeys(segregation_roles))
    sod_ok = len(unique_roles) >= 3

    controls = [
        {"id": "CTRL-001", "objective": "Prevent unauthorized AI postings", "type": "Preventive", "responsible": "IT / System Admin", "frequency": "Continuous", "evidence": "System access control log showing AI account permissions", "roles": ["auto_post_below_threshold", "full_automation"]},
        {"id": "CTRL-002", "objective": f"Human review of AI entries above {fmt_currency(threshold)}", "type": "Preventive", "responsible": unique_roles[1] if len(unique_roles) > 1 else "Reviewer", "frequency": "Per entry", "evidence": f"Approval timestamp in GL for all entries ≥ {fmt_currency(threshold)}", "roles": ["suggest_only", "auto_post_below_threshold"]},
        {"id": "CTRL-003", "objective": "Completeness of AI audit trail", "type": "Detective", "responsible": unique_roles[0] if unique_roles else "Preparer", "frequency": "Monthly", "evidence": "AI action log reconciled to GL entries — all AI actions have: timestamp, user context, entry ID, rationale", "roles": ["suggest_only", "auto_post_below_threshold", "full_automation"]},
        {"id": "CTRL-004", "objective": "AI accuracy / model drift monitoring", "type": "Detective", "responsible": unique_roles[2] if len(unique_roles) > 2 else "Approver", "frequency": "Quarterly", "evidence": "Sample of 50 AI-suggested entries reviewed. Error rate documented. Retrain if > 5%.", "roles": ["suggest_only", "auto_post_below_threshold", "full_automation"]},
        {"id": "CTRL-005", "objective": "SOD — AI cannot approve its own suggestions", "type": "Preventive", "responsible": "IT / System Admin", "frequency": "Continuous", "evidence": "System config docs showing AI role cannot trigger final posting approval", "roles": ["auto_post_below_threshold", "full_automation"]},
        {"id": "CTRL-006", "objective": "Anomaly detection on AI-generated entry patterns", "type": "Detective", "responsible": unique_roles[1] if len(unique_roles) > 1 else "Internal Audit", "frequency": "Monthly", "evidence": "Anomaly report reviewed and signed off. Unusual patterns investigated.", "roles": ["auto_post_below_threshold", "full_automation"]},
    ]

    applicable = [
        {k: v for k, v in c.items() if k != "roles"}
        for c in controls if ai_role in c["roles"]
    ]

    risk_note = {
        "full_automation": "FULL AUTOMATION carries the highest risk. Limit to highly routine, low-dollar, low-risk entries only. Exclude all regulatory and audit-sensitive accounts.",
        "auto_post_below_threshold": f"Auto-posting below {fmt_currency(threshold)} is acceptable with strong monitoring. Review the threshold annually.",
        "suggest_only": "Suggest-only is the lowest risk AI role. Recommended starting point for all new AI implementations.",
    }.get(ai_role, "")

    return respond({
        "ai_role": ai_role,
        "approval_threshold": fmt_currency(threshold),
        "segregation_roles": unique_roles,
        "sod_warning": (
            f"⚠️ SOD RISK: Only {len(unique_roles)} distinct role(s) defined. Minimum 3 required (Preparer, Reviewer, Approver)."
            if not sod_ok
            else "✓ SOD: Adequate — 3+ distinct roles defined."
        ),
        "controls_matrix": applicable,
        "required_audit_trail_fields": [
            "ai_suggestion_id — unique ID for each AI recommendation",
            "timestamp — when AI generated the suggestion",
            "human_reviewer_id — who reviewed/approved",
            "human_approval_timestamp",
            "ai_confidence_score — if available from the model",
            "override_reason — if human changed the AI suggestion",
            "gl_entry_id — links to the resulting GL posting",
        ],
        "risk_note": risk_note,
    })


if __name__ == "__main__":
    mcp.run()
