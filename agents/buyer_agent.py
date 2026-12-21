"""Buyer Agent — score buyer/product fit and gate unverified buyers.

Hard rule: a buyer that is not verified (real company, relevant
business, explainable fit) never enters the outreach queue.
"""


def score_buyer(product: dict, buyer: dict) -> dict:
    keywords = {k.lower() for k in product.get("keywords", [])}
    text = " ".join(str(buyer.get(f, "")) for f in
                    ("business", "categories", "notes")).lower()
    hits = sorted(k for k in keywords if k in text)
    fit = round(len(hits) / len(keywords), 4) if keywords else 0.0
    return {
        **buyer,
        "fit_score": fit,
        "matched_keywords": hits,
        "fit_reason": ("Matches product keywords: " + ", ".join(hits))
                      if hits else "No keyword match — needs manual review",
        "outreach_ready": bool(buyer.get("verified")) and fit > 0,
    }


def rank_buyers(product: dict, buyers: list[dict]) -> list[dict]:
    return sorted((score_buyer(product, b) for b in buyers),
                  key=lambda b: b["fit_score"], reverse=True)
