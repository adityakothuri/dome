#!/usr/bin/env python3
"""LCSC / JLCPCB assembly stock check for the Phase 1 IC list.

Searches each manufacturer part family through Copper's parts provider (live
JLC assembly stock) and writes state/stock/ic_stock_<date>.json + .md.
Rule (mega prompt 16.1): >= 500 in stock, not NRND. This script only reports
stock; choosing a variant is done from the datasheet files.
"""
import datetime
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from copper_call import Copper

ROOT = pathlib.Path(__file__).resolve().parent.parent
PARTS = [  # (block, search query)
    ("B1", "BQ25756"), ("B2", "LM74700"), ("B4/B12", "TPS1HB08"), ("B5", "INA228"),
    ("B6", "LM74502"), ("B7", "TPS62933"), ("B8", "RP2350A"), ("B8", "W25Q128JV"),
    ("B9", "RV-3028-C7"), ("B10", "TPS56637"), ("B10", "TPS25947"), ("B11", "CAT24C32"),
    ("B11", "M24C32"), ("B11", "AT24C32"), ("B12", "LM5123"), ("B13", "TPS2HB16"),
    ("B14", "TPS2553"), ("B15", "SHT40"), ("B16", "TPS22916"),
]


def main():
    c = Copper()
    rows = []
    try:
        for block, q in PARTS:
            res = c.call("parts_search", {"query": q, "limit": 12})
            data = None
            for item in res.get("content", []):
                for line in item.get("text", "").splitlines():
                    if line.startswith("{"):
                        data = json.loads(line)
            hits = (data or {}).get("results", [])
            if not hits:
                rows.append({"block": block, "query": q, "lcsc": None})
            for h in hits:
                rows.append({"block": block, "query": q, "lcsc": h.get("lcsc"),
                             "mpn": h.get("mfr_part"), "package": h.get("package"),
                             "class": h.get("class"), "stock": h.get("stock"),
                             "price": (h.get("price_usd") or "").split(" · ")[0],
                             "match": h.get("match", "exact")})
    finally:
        c.close()
    day = datetime.date.today().isoformat()
    out = ROOT / "state" / "stock"
    out.mkdir(exist_ok=True)
    (out / f"ic_stock_{day}.json").write_text(json.dumps(rows, indent=1))
    md = [f"# IC stock at JLCPCB assembly, {day}", "",
          "Source: Copper `parts_search` (live JLC assembly stock). Rule: >= 500 units.", "",
          "| Block | Query | LCSC | MPN | Package | Class | Stock | Price | >=500 |", "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if not r["lcsc"]:
            md.append(f"| {r['block']} | {r['query']} | NOT FOUND | | | | | | NO |")
            continue
        ok = "yes" if (r["stock"] or 0) >= 500 else "NO"
        md.append(f"| {r['block']} | {r['query']} | {r['lcsc']} | {r['mpn']} | {r['package']} | {r['class']} | {r['stock']} | {r['price']} | {ok} |")
    (out / f"ic_stock_{day}.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
