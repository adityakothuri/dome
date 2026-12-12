import json,sys
d=json.load(open(sys.argv[1]))
for u in d["unconnected_items"]:
    print(" | ".join("%s @%.2f,%.2f"%(i["description"][:60],i["pos"]["x"],i["pos"]["y"]) for i in u["items"]))
