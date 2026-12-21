#!/usr/bin/env python3
"""BAIZE Global Buyer Engine — command line tool (zero config).

  python3 baize.py demo                 # 一键跑通示例，生成完整工作包
  python3 baize.py wizard               # 交互问答，填产品信息生成工作包
  python3 baize.py generate --name "industrial ball valves" --category industrial-parts \
      --countries UAE,Germany,Vietnam --keywords valve,pipeline,industrial \
      --company "Example Valve Co" --buyers examples/buyers.csv
  python3 baize.py commission --received 1000000 --rate 0.02
  python3 baize.py serve                # 打开网页界面 http://127.0.0.1:8765

Output pack (output/<product>-<date>/): report.md 市场研究+买家画像,
buyers-template.csv / buyers.csv 目标买家清单, outreach.md 开发信草稿,
crm.csv 跟进表, commission.json 佣金测算, product.json 输入存档.
Standard library only. Nothing is sent anywhere; drafts need human review.
"""
import argparse
import csv
import json
import sys
import webbrowser
from datetime import date
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baize_engine import CATEGORIES, build_pack, commission, slugify

ROOT = Path(__file__).resolve().parent


def write_pack(product: dict, buyers: list[dict] | None, out: str | None) -> Path:
    outdir = Path(out) if out else ROOT / "output" / \
        f"{slugify(product.get('name', 'product'))}-{date.today().isoformat()}"
    outdir.mkdir(parents=True, exist_ok=True)
    for name, content in build_pack(product, buyers).items():
        (outdir / name).write_text(content, encoding="utf-8")
    return outdir


def load_buyers(path: str | None) -> list[dict] | None:
    if not path:
        return None
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def print_pack(outdir: Path) -> None:
    print(f"\n✅ 工作包已生成：{outdir}")
    for p in sorted(outdir.iterdir()):
        print(f"   - {p.name}")
    print("\n下一步：1) 按 report.md 检索式核实市场数据  2) 用 buyers-template.csv "
          "逐家调研真实买家（禁止编造）\n        3) 人工审核 outreach.md 后定向发送  "
          "4) 用 crm.csv 跟进阶段与下一步动作")


def cmd_demo(args) -> None:
    product = json.loads((ROOT / "examples" / "product.json").read_text(encoding="utf-8"))
    buyers = load_buyers(str(ROOT / "examples" / "buyers.csv"))
    print_pack(write_pack(product, buyers, args.out))


def cmd_generate(args) -> None:
    if args.input:
        product = json.loads(Path(args.input).read_text(encoding="utf-8"))
    else:
        if not args.name:
            sys.exit("需要 --name 产品名，或 --input product.json")
        product = {"name": args.name, "company": args.company,
                   "category": args.category,
                   "countries": [c.strip() for c in args.countries.split(",") if c.strip()],
                   "keywords": [k.strip() for k in args.keywords.split(",") if k.strip()],
                   "hs_code": args.hs, "price_range": args.price, "moq": args.moq,
                   "certifications": args.certs, "strengths": args.strengths}
    print_pack(write_pack(product, load_buyers(args.buyers), args.out))


def cmd_wizard(args) -> None:
    print("BAIZE Global Buyer Engine — 填产品信息，生成买家开发工作包（回车跳过可选）\n")
    ask = lambda label, default="": input(f"{label} [{default}]: ").strip() or default
    cats = list(CATEGORIES)
    print("品类：" + " / ".join(f"{i+1}.{CATEGORIES[c]['label']}({c})" for i, c in enumerate(cats)))
    pick = ask("选品类编号", "1")
    category = cats[int(pick) - 1] if pick.isdigit() and 1 <= int(pick) <= len(cats) else "other"
    product = {
        "name": ask("产品英文名（开发信用）", "industrial ball valves"),
        "company": ask("你的公司英文名", "Example Co"),
        "category": category,
        "countries": [c.strip() for c in ask("目标国家（英文逗号分隔）", "UAE,Germany,Vietnam").split(",")],
        "keywords": [k.strip() for k in ask("产品关键词（英文逗号分隔）", "valve,pipeline,industrial").split(",")],
        "hs_code": ask("HS 编码"), "price_range": ask("价格带，如 USD 5-20/pc"),
        "moq": ask("MOQ"), "certifications": ask("认证，如 CE, ISO9001"),
        "strengths": ask("核心优势（英文一句）", "stable quality, 25-day lead time"),
    }
    print_pack(write_pack(product, None, args.out))


def cmd_commission(args) -> None:
    print(json.dumps(commission(args.received, args.rate, args.base_fee, args.months),
                     ensure_ascii=False, indent=2))


def cmd_serve(args) -> None:
    handler = lambda *a, **kw: SimpleHTTPRequestHandler(*a, directory=str(ROOT / "web"), **kw)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    url = f"http://127.0.0.1:{args.port}"
    print(f"BAIZE 网页界面：{url} （Ctrl+C 停止）")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止。")


def main() -> None:
    p = argparse.ArgumentParser(description="BAIZE Global Buyer Engine — 直接能用的全球买家开发工具")
    sub = p.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("demo", help="一键跑通示例"); d.add_argument("--out"); d.set_defaults(fn=cmd_demo)
    g = sub.add_parser("generate", help="输入产品信息生成工作包")
    g.add_argument("--input", help="product.json 路径"); g.add_argument("--name")
    g.add_argument("--company", default=""); g.add_argument("--category", default="industrial-parts",
                   choices=list(CATEGORIES))
    g.add_argument("--countries", default="UAE,Germany,Vietnam")
    g.add_argument("--keywords", default=""); g.add_argument("--hs", default="")
    g.add_argument("--price", default=""); g.add_argument("--moq", default="")
    g.add_argument("--certs", default=""); g.add_argument("--strengths", default="")
    g.add_argument("--buyers", help="真实买家 CSV（字段见 buyers-template.csv）")
    g.add_argument("--out"); g.set_defaults(fn=cmd_generate)
    w = sub.add_parser("wizard", help="交互问答生成"); w.add_argument("--out"); w.set_defaults(fn=cmd_wizard)
    c = sub.add_parser("commission", help="佣金测算")
    c.add_argument("--received", type=float, required=True, help="实际回款金额")
    c.add_argument("--rate", type=float, default=0.02); c.add_argument("--base-fee", type=float, default=4999)
    c.add_argument("--months", type=int, default=3); c.set_defaults(fn=cmd_commission)
    s = sub.add_parser("serve", help="网页界面"); s.add_argument("--port", type=int, default=8765)
    s.add_argument("--no-browser", action="store_true"); s.set_defaults(fn=cmd_serve)
    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
