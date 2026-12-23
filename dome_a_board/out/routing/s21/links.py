import json,sys
d=json.load(open(sys.argv[1])); f=sys.argv[2] if len(sys.argv)>2 else ''
for u in d['unconnected_items']:
    a,b=u['items'][0],u['items'][1]
    s='%-55s (%.2f,%.2f) | %-45s (%.2f,%.2f)'%(a['description'][:55],a['pos']['x'],a['pos']['y'],b['description'][:45],b['pos']['x'],b['pos']['y'])
    if f in s: print(s)
