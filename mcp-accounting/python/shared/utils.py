from datetime import date, timedelta
import json


def fmt_currency(n: float) -> str:
    return f"${n:,.2f}"


def fmt_pct(n: float) -> str:
    return f"{round(abs(n) * 100, 1)}%"


def abs_variance(actual: float, budget: float) -> float:
    return round(actual - budget, 2)


def pct_variance(actual: float, budget: float) -> float:
    if budget == 0:
        return 0.0
    return round((actual - budget) / abs(budget), 4)


def accrual_per_period(total: float, months: int) -> float:
    if months <= 0:
        return 0.0
    return round(total / months, 2)


def days_between(date_a: str, date_b: str) -> int:
    a = date.fromisoformat(date_a)
    b = date.fromisoformat(date_b)
    return (b - a).days


def add_business_days(start: date, days: int, holidays: list[str] | None = None) -> date:
    holidays = holidays or []
    result = start
    added = 0
    direction = 1 if days >= 0 else -1
    target = abs(days)
    while added < target:
        result += timedelta(days=direction)
        if result.weekday() < 5 and result.isoformat() not in holidays:
            added += 1
    return result


def increment_version(version: str, breaking: bool = False) -> str:
    parts = version.split(".")
    if breaking:
        return f"{int(parts[0]) + 1}.0"
    minor = int(parts[1]) if len(parts) > 1 else 0
    return f"{parts[0]}.{minor + 1}"


def respond(data: dict) -> str:
    return json.dumps(data, indent=2)
