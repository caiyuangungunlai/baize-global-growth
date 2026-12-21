"""Growth Intelligence Agent — funnel summary and commission math.

Commission is calculated only on actually received payment for
attributed orders, per contract. Example math is illustrative,
never a revenue promise.
"""

from .sales_agent import STAGES


def funnel_summary(pipeline: list[dict]) -> dict:
    counts = {s: 0 for s in STAGES}
    for entry in pipeline:
        counts[entry["stage"]] = counts.get(entry["stage"], 0) + 1
    return {"total_buyers": len(pipeline), "by_stage": counts}


def commission_example(received_amount: float, rate: float) -> dict:
    """Illustrative only: e.g. 1,000,000 received x 2% = 20,000."""
    if not 0 <= rate <= 0.03:
        raise ValueError("pilot commission rate is 1%-3% per contract")
    return {"received": received_amount, "rate": rate,
            "commission": round(received_amount * rate, 2),
            "note": "Example calculation only; not a guarantee of orders or income."}
