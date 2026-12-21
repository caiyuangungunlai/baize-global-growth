"""Sales Agent — pipeline registration and stage tracking."""

STAGES = ["researched", "contacted", "replied", "meeting",
          "inquiry", "quoted", "sample", "order", "paid"]


def register_pipeline(buyers: list[dict]) -> list[dict]:
    """Create pipeline entries with attribution flags for commission audit."""
    return [{
        "buyer": b.get("company", ""),
        "country": b.get("country", ""),
        "stage": "researched",
        "fit_score": b.get("fit_score", 0),
        "attribution": "baize_developed",  # confirm against client records
        "next_action": "human_verify_then_outreach" if b.get("outreach_ready")
                       else "verify_buyer_first",
    } for b in buyers]


def advance(entry: dict, stage: str) -> dict:
    if stage not in STAGES:
        raise ValueError(f"unknown stage: {stage}")
    if STAGES.index(stage) < STAGES.index(entry["stage"]):
        raise ValueError("pipeline stages only move forward")
    return {**entry, "stage": stage}
