#!/bin/bash
for k in "$@"; do
 curl -s -A "Mozilla/5.0" -m 60 -H 'Content-Type: application/json' -X POST https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList -d "{\"keyword\":\"$k\",\"currentPage\":1,\"pageSize\":8}" | /usr/bin/python3 -I -c '
import sys,json
k=sys.argv[1]
try: d=json.load(sys.stdin)["data"]["componentPageInfo"]["list"] or []
except Exception as e: print(k,"ERR",e); sys.exit()
if not d: print(k,": none")
for c in d: print(k,"|",c.get("componentCode"),c.get("componentModelEn"),c.get("componentSpecificationEn"),"stock",c.get("stockCount"),c.get("componentLibraryType"))' "$k"
done
