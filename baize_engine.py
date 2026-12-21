#!/usr/bin/env python3
"""BAIZE Global Buyer Engine — core logic (standard library only).

Input a product profile, output a complete buyer-development work pack:
market research framework + scoring, buyer personas, a verifiable buyer
list template, outreach drafts (human review required), a CRM follow-up
sheet and commission math.

Honesty rules baked in:
- Market scores are *starting assumptions* the user must verify with real
  sources; the engine emits the exact search queries to verify them and
  never invents import statistics.
- Buyers are never fabricated. The buyer list is a template plus scoring
  for real buyers the user researches and verifies.
- Outreach drafts are drafts. Nothing is sent; every draft carries an
  opt-out line and a human-approval gate.
- Commission math is illustrative, on actually-received payment only.
"""
from __future__ import annotations

import csv
import io
import re
from datetime import date, timedelta

CATEGORIES = {
    "industrial-parts": {
        "label": "工业设备及零部件",
        "buyer_types": ["工业品进口商", "MRO/工业耗材批发商", "设备经销商", "OEM/制造商采购部", "工程承包商采购部"],
        "persona_pain": "供货不稳定、规格对不上、交期不可控、售后配件难找",
        "proof_points": ["规格/材质/公差表", "检测报告", "交期承诺与产能", "配件与售后方案", "出口包装说明"],
        "search_terms": ["industrial distributor", "MRO supplier", "industrial components importer", "equipment dealer"],
    },
    "packaging": {
        "label": "包装材料及商业用品",
        "buyer_types": ["包装批发商", "进口商", "品牌方采购部", "电商履约/仓储服务商", "印刷与标签经销商"],
        "persona_pain": "起订量太高、打样慢、批次色差、旺季断供",
        "proof_points": ["起订量与打样周期", "材质与环保认证", "色差控制", "旺季产能", "定制流程"],
        "search_terms": ["packaging distributor", "packaging wholesaler", "custom packaging supplier", "label distributor"],
    },
    "agri-machinery": {
        "label": "农业机械及农用设备",
        "buyer_types": ["农机经销商", "区域代理商", "农场合作社采购", "农机维修与配件商"],
        "persona_pain": "配件供应、售后维修网络、适应本地作物与地形、融资与季节性",
        "proof_points": ["适用作物/地形", "配件清单与供应周期", "维修培训", "经销商政策", "整机认证"],
        "search_terms": ["agricultural machinery dealer", "farm equipment distributor", "tractor implements importer"],
    },
    "lighting-electrical": {
        "label": "商业照明及电气产品",
        "buyer_types": ["电气批发商", "工程承包商", "照明经销商", "地产/物业采购部"],
        "persona_pain": "认证不全、光衰与质保、项目交期、规格与当地标准不符",
        "proof_points": ["CE/UL 等认证清单", "质保年限", "光效与衰减数据", "项目供货能力", "样品政策"],
        "search_terms": ["electrical wholesaler", "lighting distributor", "electrical contractor supplier"],
    },
    "food-processing": {
        "label": "食品加工设备",
        "buyer_types": ["食品加工厂采购部", "食品设备经销商", "工程集成商", "中央厨房运营商"],
        "persona_pain": "卫生标准、产能匹配、清洗维护、安装调试与培训",
        "proof_points": ["食品接触材质与卫生设计", "产能参数", "安装调试方案", "培训与备件", "参考客户类型"],
        "search_terms": ["food processing equipment distributor", "food machinery importer", "commercial kitchen equipment dealer"],
    },
    "other": {
        "label": "其他出口产品",
        "buyer_types": ["进口商", "批发商", "经销商", "品牌方采购部"],
        "persona_pain": "供货稳定、价格与交期、认证与售后",
        "proof_points": ["规格表", "认证清单", "交期与产能", "样品政策"],
        "search_terms": ["importer", "distributor", "wholesaler"],
    },
}

# Starting assumptions only (0..1). The user MUST verify with the emitted
# search queries / customs data before committing budget. demand = likely
# import demand breadth, channel = how findable buyers are online,
# competition = how crowded the channel is (higher = harder).
MARKET_ASSUMPTIONS = {
    "UAE": {"demand": 0.80, "channel": 0.70, "competition": 0.50, "note": "转口贸易枢纽，先核实最终消费市场再定价"},
    "Saudi Arabia": {"demand": 0.80, "channel": 0.55, "competition": 0.50, "note": "项目型采购多，注意认证与代理要求"},
    "Germany": {"demand": 0.75, "channel": 0.65, "competition": 0.85, "note": "标准与认证门槛高，竞争激烈"},
    "USA": {"demand": 0.90, "channel": 0.75, "competition": 0.85, "note": "市场大但获客成本高，先选州/细分切入"},
    "Vietnam": {"demand": 0.65, "channel": 0.60, "competition": 0.45, "note": "制造业转移带动工业品需求，价格敏感"},
    "Indonesia": {"demand": 0.70, "channel": 0.55, "competition": 0.50, "note": "岛屿分散，区域经销商是关键"},
    "India": {"demand": 0.75, "channel": 0.60, "competition": 0.70, "note": "价格竞争强，本地制造替代需评估"},
    "Brazil": {"demand": 0.70, "channel": 0.50, "competition": 0.55, "note": "税制与清关复杂，算清落地成本"},
    "Mexico": {"demand": 0.75, "channel": 0.60, "competition": 0.60, "note": "近岸制造带动零部件需求"},
    "Poland": {"demand": 0.65, "channel": 0.65, "competition": 0.60, "note": "欧盟制造节点，适合工业品切入"},
    "Turkey": {"demand": 0.65, "channel": 0.55, "competition": 0.60, "note": "本地制造强，差异化定位重要"},
    "Nigeria": {"demand": 0.60, "channel": 0.40, "competition": 0.40, "note": "付款与物流风险先行评估"},
}

CRM_STAGES = ["researched", "verified", "contacted", "replied", "meeting",
              "inquiry", "quoted", "sample", "order", "paid", "repeat"]


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "product"


def score_market(country: str, overrides: dict | None = None) -> dict:
    base = MARKET_ASSUMPTIONS.get(country, {"demand": 0.6, "channel": 0.5,
                                            "competition": 0.6,
                                            "note": "无内置假设，全部数值需自行调研后填入"})
    m = {**base, **(overrides or {}), "country": country}
    m["score"] = round(0.45 * m["demand"] + 0.35 * m["channel"]
                       + 0.20 * (1 - m["competition"]), 4)
    m["assumption"] = True
    return m


def market_research(product: dict) -> dict:
    countries = product.get("countries") or list(MARKET_ASSUMPTIONS)[:5]
    ranked = sorted((score_market(c, (product.get("market_overrides") or {}).get(c))
                     for c in countries), key=lambda m: m["score"], reverse=True)
    cat = CATEGORIES.get(product.get("category", "other"), CATEGORIES["other"])
    name = product.get("name", "product")
    hs = product.get("hs_code", "<填HS编码>")
    for m in ranked:
        c = m["country"]
        m["verify_queries"] = [
            f"{c} imports HS {hs} statistics",
            f"{name} importer {c}",
            *[f"{t} {c}" for t in cat["search_terms"][:2]],
            f"site:linkedin.com/company {cat['search_terms'][0]} {c}",
        ]
        m["checklist"] = ["进口规模与趋势（海关/统计源，附链接）", "主要进口商与渠道结构",
                          "竞品与价格区间", "认证/准入要求", "关税与落地成本",
                          "付款习惯与风险"]
    return {"ranked": ranked,
            "recommendation": ranked[0]["country"] if ranked else None,
            "warning": "评分为起始假设，必须用 verify_queries 核实真实数据后再决策；禁止把假设当结论对客户汇报。"}


def buyer_personas(product: dict) -> list[dict]:
    cat = CATEGORIES.get(product.get("category", "other"), CATEGORIES["other"])
    countries = product.get("countries") or ["<目标国家>"]
    personas = []
    for i, bt in enumerate(cat["buyer_types"]):
        personas.append({
            "persona": f"{countries[0]} · {bt}",
            "decision_maker": "采购负责人 / 品类经理 / 老板（中小企业）",
            "pain_points": cat["persona_pain"],
            "proof_they_need": cat["proof_points"],
            "where_to_find": [f"{t} {countries[0]}" for t in cat["search_terms"]],
            "disqualify_if": "无真实经营主体 / 业务与产品无关 / 要求先付款买名单 / 无法核实来源",
            "priority": i + 1,
        })
    return personas


BUYER_FIELDS = ["company", "country", "buyer_type", "website", "contact_name",
                "contact_role", "email", "source_url", "business_summary",
                "fit_reason", "verified", "fit_score", "stage", "next_action",
                "next_action_date", "notes"]


def buyer_list_template(rows: int = 20) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=BUYER_FIELDS)
    w.writeheader()
    for i in range(1, rows + 1):
        w.writerow({"company": f"<待调研买家{i}>", "verified": "no",
                    "stage": "researched",
                    "next_action": "核实官网/经营主体/业务相关性后改 verified=yes",
                    "notes": "禁止编造公司与邮箱；每行必须有 source_url"})
    return buf.getvalue()


def score_buyers(product: dict, buyers: list[dict]) -> list[dict]:
    keywords = [k.lower() for k in product.get("keywords", []) if k]
    scored = []
    for b in buyers:
        text = " ".join(str(b.get(f, "")) for f in
                        ("business_summary", "buyer_type", "notes", "fit_reason")).lower()
        hits = [k for k in keywords if k in text]
        fit = round(len(hits) / len(keywords), 3) if keywords else 0.0
        verified = str(b.get("verified", "")).strip().lower() in ("yes", "true", "1", "y")
        has_source = bool(str(b.get("source_url", "")).strip())
        ready = verified and has_source and fit > 0
        scored.append({**b, "fit_score": fit, "matched_keywords": hits,
                       "outreach_ready": ready,
                       "block_reason": "" if ready else
                       ("未核实" if not verified else
                        "缺来源链接" if not has_source else "关键词无匹配，需人工复核")})
    return sorted(scored, key=lambda x: x["fit_score"], reverse=True)


def outreach_drafts(product: dict, buyers: list[dict] | None = None) -> str:
    name = product.get("name", "our product")
    company = product.get("company", "<你的公司>")
    strengths = product.get("strengths") or "<核心优势：规格/交期/认证/价格带>"
    targets = [b for b in (buyers or []) if b.get("outreach_ready")] or \
              [{"company": "<目标买家公司>", "country": (product.get("countries") or ["<国家>"])[0],
                "fit_reason": "<与该买家业务的具体匹配点，逐家改写>"}]
    parts = ["# 开发信草稿（人工审核后定向发送，禁止群发）\n",
             "> 每封必须逐家改写匹配点；保留退订句；对方拒绝后立即停止联系。\n"]
    for b in targets:
        parts.append(f"""## 给 {b.get('company')}（{b.get('country', '')}）

### 第 1 封 · 首触（EN）
Subject: {name} supply for {b.get('company')} — specs & price range

Hello {b.get('company')} team,

I'm with {company}, a Chinese manufacturer of {name}. I noticed your business
in {b.get('business_summary') or '<对方业务>'} — the fit we see: {b.get('fit_reason') or '<匹配点>'}.
Our strengths: {strengths}.

Would a short product brief with specifications and a price range be useful?
Happy to share details first, no obligation.

If this isn't relevant, reply "unsubscribe" and we won't contact you again.

### 第 2 封 · 跟进（5–7 天后，EN）
Subject: Re: {name} — sample / catalogue?

Quick follow-up: we can send a catalogue and discuss samples for {name}.
What specifications does your market usually require?

If not relevant, reply "unsubscribe" and we'll close the loop.

### 第 3 封 · 收尾（再 7–10 天，EN）
Subject: Should I close this file?

I don't want to be a nuisance — if {name} sourcing isn't a priority this
quarter, just say so and I'll stop here. If timing is the issue, tell me
when to check back.

### 中文参考版（内部理解用，不直接发送）
您好，我们是{company}，生产{name}。看到贵司业务与我们的匹配点：{b.get('fit_reason') or '<匹配点>'}。
我们的优势：{strengths}。方便发一份产品简介和价格区间给您参考吗？如不相关，回复退订即可。
""")
    return "\n".join(parts)


def crm_sheet(buyers: list[dict] | None = None, start: date | None = None) -> str:
    start = start or date.today()
    buf = io.StringIO()
    fields = ["company", "country", "stage", "fit_score", "attribution",
              "last_touch", "next_action", "next_action_date", "inquiry_value",
              "quote_value", "order_value", "received_amount", "notes"]
    w = csv.DictWriter(buf, fieldnames=fields)
    w.writeheader()
    rows = buyers or [{"company": "<买家示例行，替换为真实核验买家>", "country": "",
                       "fit_score": ""}]
    for b in rows:
        ready = b.get("outreach_ready")
        w.writerow({
            "company": b.get("company", ""), "country": b.get("country", ""),
            "stage": "verified" if ready else "researched",
            "fit_score": b.get("fit_score", ""),
            "attribution": "baize_developed（须与客户存量名单核对后确认）",
            "last_touch": "", "next_action": "人工审核开发信后定向首触" if ready else "先核实买家真实性与匹配度",
            "next_action_date": (start + timedelta(days=2)).isoformat(),
            "notes": "阶段: " + "/".join(CRM_STAGES)})
    return buf.getvalue()


def commission(received: float, rate: float, base_fee: float = 4999,
               months: int = 3, tail_months: int = 6) -> dict:
    if not 0 <= rate <= 0.10:
        raise ValueError("佣金率超出合理区间（试点建议 1%–3%）")
    comm = round(received * rate, 2)
    return {"received_amount": received, "rate": rate, "commission": comm,
            "base_fee_total": round(base_fee * months, 2),
            "total_to_baize": round(base_fee * months + comm, 2),
            "tail_months": tail_months,
            "note": "示例测算：佣金只按合同约定、已实际回款的新增订单计算；"
                    "退款/折让/坏账须扣除。不构成订单或收入保证。"}


def report_markdown(product: dict, research: dict, personas: list[dict],
                    buyers: list[dict]) -> str:
    lines = [f"# BAIZE 全球买家开发工作包 · {product.get('name', '')}",
             f"\n生成日期：{date.today().isoformat()}｜公司：{product.get('company', '<填>')}"
             f"｜品类：{CATEGORIES.get(product.get('category','other'), {}).get('label','')}"
             f"｜HS：{product.get('hs_code', '<填>')}｜价格带：{product.get('price_range', '<填>')}"
             f"｜MOQ：{product.get('moq', '<填>')}｜认证：{product.get('certifications', '<填>')}",
             "\n## 1. 市场研究（起始假设，须核实）\n",
             "| 国家 | 评分 | 需求 | 渠道可达 | 竞争 | 备注 |",
             "|---|---|---|---|---|---|"]
    for m in research["ranked"]:
        lines.append(f"| {m['country']} | {m['score']} | {m['demand']} | {m['channel']} "
                     f"| {m['competition']} | {m['note']} |")
    lines += [f"\n建议首选（核实后定）：**{research['recommendation']}**",
              f"\n> {research['warning']}", "\n### 核实清单与检索式"]
    for m in research["ranked"]:
        lines.append(f"\n**{m['country']}**")
        lines += [f"- [ ] {c}" for c in m["checklist"]]
        lines += [f"- 检索：`{q}`" for q in m["verify_queries"]]
    lines.append("\n## 2. 买家画像\n")
    for p in personas:
        lines += [f"### P{p['priority']} {p['persona']}",
                  f"- 决策人：{p['decision_maker']}",
                  f"- 痛点：{p['pain_points']}",
                  f"- 他们要的证据：{'、'.join(p['proof_they_need'])}",
                  f"- 去哪找：{'；'.join(p['where_to_find'])}",
                  f"- 淘汰条件：{p['disqualify_if']}"]
    ready = [b for b in buyers if b.get("outreach_ready")]
    lines += ["\n## 3. 目标买家清单",
              f"\n已导入 {len(buyers)} 家，可开发（已核实+有来源+匹配）{len(ready)} 家。"
              "完整清单见 buyers.csv；无真实买家时用 buyers-template.csv 逐家调研填写，禁止编造。"]
    for b in buyers:
        lines.append(f"- {b.get('company')}（{b.get('country','')}）fit={b.get('fit_score')} "
                     f"{'可开发' if b.get('outreach_ready') else '拦截：' + b.get('block_reason','')}")
    lines += ["\n## 4. 开发信草稿\n见 outreach.md（人工审核、逐家改写、保留退订）。",
              "\n## 5. CRM 跟进\n见 crm.csv（阶段、归因、下一步动作与日期）。",
              "\n## 6. 收费与佣金示例\n见 commission.json（示例测算，非收入保证）。",
              "\n## 合规底线\n定向研究、个性化联系、人工审核；不群发、不编造买家、"
              "不承诺订单；联系信息保留来源与退订机制，拒绝后立即停止。"]
    return "\n".join(lines) + "\n"


def build_pack(product: dict, buyers: list[dict] | None = None) -> dict[str, str]:
    """Return {filename: content} for the full work pack."""
    research = market_research(product)
    personas = buyer_personas(product)
    scored = score_buyers(product, buyers or [])
    comm = commission(float(product.get("example_received", 1_000_000)),
                      float(product.get("commission_rate", 0.02)),
                      float(product.get("base_fee", 4999)),
                      int(product.get("pilot_months", 3)))
    import json
    buyers_csv = ""
    if scored:
        buf = io.StringIO()
        fields = BUYER_FIELDS + ["outreach_ready", "block_reason"]
        w = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for b in scored:
            w.writerow({**b, "verified": "yes" if str(b.get("verified", "")).lower()
                        in ("yes", "true", "1", "y") else "no"})
        buyers_csv = buf.getvalue()
    return {
        "report.md": report_markdown(product, research, personas, scored),
        "buyers-template.csv": buyer_list_template(),
        **({"buyers.csv": buyers_csv} if buyers_csv else {}),
        "outreach.md": outreach_drafts(product, scored),
        "crm.csv": crm_sheet(scored),
        "commission.json": json.dumps(comm, ensure_ascii=False, indent=2),
        "product.json": json.dumps(product, ensure_ascii=False, indent=2),
    }
