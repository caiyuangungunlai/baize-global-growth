"""Market Agent — rank candidate markets for a product.

Skeleton scoring: weighted sum of demand signal, channel fit and
competition (inverted). Real version: feed verified import/channel
data with source links; never emit unsourced market claims.
"""


def score_market(market: dict) -> dict:
    demand = float(market.get("demand_signal", 0))       # 0..1
    channel = float(market.get("channel_fit", 0))        # 0..1
    competition = float(market.get("competition", 0))    # 0..1, higher = harder
    score = round(0.45 * demand + 0.35 * channel + 0.20 * (1 - competition), 4)
    return {**market, "score": score}


def rank_markets(product: dict, markets: list[dict]) -> list[dict]:
    ranked = sorted((score_market(m) for m in markets),
                    key=lambda m: m["score"], reverse=True)
    for m in ranked:
        m["product"] = product.get("name", "")
        m.setdefault("sources", [])  # real runs must attach source links
    return ranked
