#!/usr/bin/env python3
"""Ad-hoc live JLC assembly stock lookup: stock_q.py QUERY [QUERY ...]. Prints one row per hit."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from copper_call import Copper

c = Copper()
try:
    for q in sys.argv[1:]:
        res = c.call("parts_search", {"query": q, "limit": 8})
        data = {}
        for item in res.get("content", []):
            for line in item.get("text", "").splitlines():
                if line.startswith("{"):
                    data = json.loads(line)
        hits = data.get("results", [])
        if not hits:
            print(f"{q}: NOT FOUND")
        for h in hits:
            print(f"{q}: {h.get('lcsc')} | {h.get('mfr_part')} | {h.get('manufacturer','')} | {h.get('package')} | {h.get('class')} | stock {h.get('stock')} | {(h.get('price_usd') or '').split(' · ')[0]}")
finally:
    c.close()
