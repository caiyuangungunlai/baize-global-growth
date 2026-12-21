#!/usr/bin/env python3
"""Run the five-agent skeleton end to end on sample/input JSON.

Usage: python3 agents/run_pipeline.py --input examples/sample_input.json
Offline, standard library only. Human gates are reported, not bypassed:
market choice, buyer verification, outreach approval.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agents.market_agent import rank_markets
from agents.buyer_agent import rank_buyers
from agents.outreach_agent import draft_outreach
from agents.sales_agent import register_pipeline
from agents.growth_agent import funnel_summary, commission_example


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="input JSON path")
    args = parser.parse_args()

    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    product = data["product"]

    markets = rank_markets(product, data.get("markets", []))
    buyers = rank_buyers(product, data.get("buyers", []))
    drafts = [draft_outreach(product, b) for b in buyers]
    pipeline = register_pipeline(buyers)

    print(json.dumps({
        "human_gates": ["choose_market", "verify_buyers", "approve_outreach_drafts"],
        "markets_ranked": markets,
        "buyers_ranked": buyers,
        "outreach_drafts": drafts,
        "pipeline": pipeline,
        "funnel": funnel_summary(pipeline),
        "commission_example": commission_example(1_000_000, 0.02),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
