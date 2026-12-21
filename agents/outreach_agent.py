"""Outreach Agent — personalized drafts only, human approval required.

This module never sends anything. It produces a draft that a human
must review; sending must be targeted, low-frequency and include an
opt-out, per docs/COMPLIANCE.md.
"""


def draft_outreach(product: dict, buyer: dict) -> dict:
    if not buyer.get("outreach_ready"):
        return {"buyer": buyer.get("company", ""), "status": "blocked",
                "reason": "Buyer not verified or no fit — do not contact."}
    draft = (
        f"Hello {buyer.get('company', 'team')},\n\n"
        f"We work with a Chinese manufacturer of {product.get('name', 'industrial products')} "
        f"and noticed your business in {buyer.get('business', 'your market')}. "
        f"The fit we see: {buyer.get('fit_reason', '')}.\n\n"
        "Would a short product brief and price range be useful? "
        "Happy to share specifications first — no obligation.\n\n"
        "If this is not relevant, reply 'unsubscribe' and we will not contact you again."
    )
    return {"buyer": buyer.get("company", ""), "status": "draft_pending_human_review",
            "draft": draft}
