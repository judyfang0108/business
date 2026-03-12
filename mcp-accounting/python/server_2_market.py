#!/usr/bin/env python3
"""MCP Server 2: Market & Economic Context"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from mcp.server.fastmcp import FastMCP
from shared.utils import fmt_currency, fmt_pct, respond

mcp = FastMCP("mcp-market-context")

# ISDA SOFR spread adjustments replacing LIBOR tenors
SOFR_SPREADS = {
    "overnight": 0.000526,
    "1_month":   0.001161,
    "3_month":   0.002616,
    "6_month":   0.004283,
    "12_month":  0.007152,
}


@mcp.tool()
def compute_rate_impact(
    instrument_type: str,
    notional: float,
    current_rate_pct: float,
    new_rate_pct: float,
    remaining_months: float,
) -> str:
    """Quantify the dollar impact of a rate change on a financial instrument
    and explain accounting implications.

    instrument_type: variable_debt | fixed_rate_investment | cd | swap
    """
    years = remaining_months / 12
    current_annual = round(notional * (current_rate_pct / 100), 2)
    new_annual = round(notional * (new_rate_pct / 100), 2)
    annual_impact = round(new_annual - current_annual, 2)
    total_impact = round(annual_impact * years, 2)
    bp_change = round((new_rate_pct - current_rate_pct) * 100, 1)

    implications = {
        "variable_debt": [
            "Interest expense changes immediately on next reset date",
            "Re-forecast interest expense in annual operating plan",
            "Consider whether an interest rate swap hedge is warranted (ASC 815)",
            f"New annual interest expense: {fmt_currency(new_annual)}",
        ],
        "fixed_rate_investment": [
            "No cash flow impact — coupon is fixed",
            "Fair value changes inversely with rates (higher rates → lower fair value)",
            "Held-to-maturity: no P&L impact unless impaired",
            "Available-for-sale: mark fair value change through OCI (ASC 320)",
            "Trading: mark fair value change through P&L",
        ],
        "cd": [
            "Existing CD: rate is fixed until maturity — no immediate impact",
            "On renewal, new CD will reflect current market rate",
            f"At new rate, annual income: {fmt_currency(new_annual)} vs prior {fmt_currency(current_annual)}",
            "Monitor FDIC coverage if concentrating deposits to maximize yield",
        ],
        "swap": [
            "Pay-fixed / receive-floating: rising rates are favorable (receive more)",
            "Receive-fixed / pay-floating: rising rates are unfavorable (pay more)",
            "Mark-to-market the swap at each reporting date (ASC 815)",
            "Hedge accounting designation determines whether changes go through P&L or OCI",
        ],
    }
    direction = "increase" if bp_change > 0 else "decrease"
    label = "expense" if instrument_type == "variable_debt" else "income"
    return respond({
        "instrument_type": instrument_type,
        "notional": fmt_currency(notional),
        "rate_change": f"{current_rate_pct}% → {new_rate_pct}% ({'+' if bp_change > 0 else ''}{bp_change} bps)",
        "current_annual": fmt_currency(current_annual),
        "new_annual": fmt_currency(new_annual),
        "annual_impact": fmt_currency(annual_impact),
        "total_impact_over_remaining_term": fmt_currency(total_impact),
        "remaining_term": f"{remaining_months} months",
        "accounting_implications": implications.get(instrument_type, ["No specific implications mapped."]),
        "narrative": (
            f"A {abs(bp_change)} bps {direction} on {fmt_currency(notional)} "
            f"{instrument_type.replace('_', ' ')} changes annual interest {label} "
            f"by {fmt_currency(abs(annual_impact))} per year."
        ),
    })


@mcp.tool()
def sofr_transition_analysis(
    contract_type: str,
    libor_tenor: str,
    sofr_rate_pct: float,
    spread_pct: float,
    notional: float,
    transition_date: str = "",
) -> str:
    """Analyze SOFR transition for a LIBOR-based contract. Applies ISDA spread adjustment,
    computes adjusted effective rate, and returns accounting implications.

    contract_type: loan | bond | swap | lease
    libor_tenor: overnight | 1_month | 3_month | 6_month | 12_month
    """
    adjustment = SOFR_SPREADS.get(libor_tenor, 0.0)
    adjusted_sofr = round(sofr_rate_pct + adjustment * 100, 4)
    effective_rate = round(adjusted_sofr + spread_pct, 4)
    annual_cost = round(notional * (effective_rate / 100), 2)

    transition_status = "No transition date provided."
    if transition_date:
        from datetime import date
        today = date(2026, 3, 11)
        t = date.fromisoformat(transition_date)
        transition_status = (
            f"Transition date {transition_date} has passed — contract should already reference SOFR."
            if t <= today
            else f"Transition date {transition_date} is upcoming — review contract fallback language now."
        )

    return respond({
        "contract_type": contract_type,
        "original_benchmark": f"LIBOR ({libor_tenor.replace('_', '-')})",
        "sofr_rate": f"{sofr_rate_pct}%",
        "isda_spread_adjustment": f"{round(adjustment * 10000, 2)} bps ({fmt_pct(adjustment)})",
        "adjusted_sofr": f"{adjusted_sofr}%",
        "credit_spread": f"{spread_pct}%",
        "effective_rate": f"{effective_rate}%",
        "annual_interest": fmt_currency(annual_cost),
        "transition_status": transition_status,
        "accounting_implications": [
            "ASC 848 provides optional expedients to ease accounting during LIBOR transition",
            "If hedge accounting in place: ASC 848 allows continuation without de-designation",
            "Update all interest rate models, budgets, and forecasts to SOFR-based rates",
            "Disclose transition status and remaining LIBOR exposure in financial statement notes",
            "Confirm all counterparties have executed ISDA fallback protocols or bilateral amendments",
        ],
        "key_references": ["ASC 848 (Reference Rate Reform)", "ISDA 2020 IBOR Fallbacks Protocol"],
    })


@mcp.tool()
def peer_accounting_comparison(
    policy_area: str,
    your_method: str,
    peer_method: str,
    your_metric: float | None = None,
    peer_metric: float | None = None,
) -> str:
    """Compare your accounting policy to a peer's and determine normalization needed
    before ratio benchmarking.

    policy_area: revenue_recognition | inventory | depreciation | lease | goodwill
    """
    directly_comparable = your_method.lower() == peer_method.lower()
    bias_notes = {
        "inventory": (
            "In inflationary environments, FIFO yields lower COGS and higher net income vs LIFO. "
            "Normalize using the disclosed LIFO reserve: add to LIFO company's inventory balance."
        ),
        "depreciation": (
            "Accelerated depreciation front-loads expense vs straight-line, reducing early-period income. "
            "Normalize by recalculating depreciation on straight-line basis using disclosed asset lives."
        ),
        "revenue_recognition": (
            "Point-in-time vs over-time recognition affects revenue timing and contract asset/liability balances. "
            "Not directly comparable without understanding the nature of performance obligations."
        ),
        "lease": (
            "Finance leases show depreciation + interest; operating leases show a single rent line. "
            "Normalize EBITDA by adding back all lease costs before comparison."
        ),
        "goodwill": (
            "Qualitative vs quantitative assessment affects disclosure detail, not the goodwill balance. "
            "Generally comparable unless impairments have been recorded."
        ),
    }
    confidence = "High" if directly_comparable else ("Medium" if policy_area == "goodwill" else "Low")
    result: dict = {
        "policy_area": policy_area,
        "your_method": your_method,
        "peer_method": peer_method,
        "directly_comparable": directly_comparable,
        "comparability_confidence": confidence,
        "normalization_note": "Methods match — ratios can be compared directly." if directly_comparable else bias_notes.get(policy_area, "Review method differences to assess comparability."),
        "peer_analysis_steps": [
            "1. Pull peer financial statements from SEC EDGAR (10-K/10-Q)",
            "2. Locate accounting policies note — compare each policy to yours",
            f"3. {'Methods match — compare directly' if directly_comparable else 'Methods differ — normalize before comparing ratios'}",
            "4. Flag any recent policy changes (may signal industry trend or regulatory pressure)",
            "5. Document methodology differences in your peer analysis workpaper",
        ],
    }
    if your_metric is not None and peer_metric is not None:
        diff = round(your_metric - peer_metric, 4)
        result["metric_comparison"] = {
            "your_value": your_metric,
            "peer_value": peer_metric,
            "raw_difference": diff,
            "interpretation": (
                f"Direct comparison valid. You are {'higher' if diff > 0 else 'lower'} than peer by {abs(diff)}."
                if directly_comparable
                else f"Comparison NOT valid due to accounting method difference. Raw difference: {diff}. Normalize first."
            ),
        }
    return respond(result)


@mcp.tool()
def rate_environment_summary(
    fed_funds_rate_pct: float,
    sofr_rate_pct: float,
    treasury_10yr_pct: float,
) -> str:
    """Given current benchmark rates, derive Prime Rate and a full table of
    financing rates with accounting implications."""
    prime = round(fed_funds_rate_pct + 3.0, 2)
    return respond({
        "as_of": "2026-03-11",
        "benchmark_rates": {
            "federal_funds_rate": f"{fed_funds_rate_pct}%",
            "sofr": f"{sofr_rate_pct}%",
            "prime_rate": f"{prime}% (Fed Funds + 3.0%)",
            "treasury_10yr": f"{treasury_10yr_pct}%",
        },
        "derived_financing_rates": {
            "revolving_credit_facility": f"{round(prime + 1.5, 2)}% – {round(prime + 3.0, 2)}% (Prime + 1.5% to 3.0%)",
            "sofr_term_loan": f"{round(sofr_rate_pct + 2.0, 2)}% – {round(sofr_rate_pct + 3.5, 2)}% (SOFR + 2.0% to 3.5%)",
            "long_term_fixed_debt": f"{round(treasury_10yr_pct + 1.5, 2)}% – {round(treasury_10yr_pct + 3.0, 2)}% (10yr Treasury + 1.5% to 3.0%)",
        },
        "accounting_implications": [
            f"Variable-rate debt: re-forecast interest expense using current SOFR of {sofr_rate_pct}%",
            "Fixed-rate debt: fair value changes inversely with rates — disclose under ASC 820 if material",
            "CDs and money markets: income should increase in higher rate environment",
            f"New lease discount rate (ASC 842): use incremental borrowing rate ~{round(sofr_rate_pct + 2.0, 2)}%–{round(sofr_rate_pct + 3.5, 2)}%",
            "Pension/OPEB obligation discount rate: use high-quality corporate bond yields",
        ],
        "monitoring_sources": [
            "Federal Reserve: federalreserve.gov/releases/h15/ (daily rates)",
            "SOFR: newyorkfed.org/markets/reference-rates/sofr",
            "Treasury yields: fiscaldata.treasury.gov",
            "CME FedWatch: probability of future Fed rate moves",
        ],
    })


if __name__ == "__main__":
    mcp.run()
