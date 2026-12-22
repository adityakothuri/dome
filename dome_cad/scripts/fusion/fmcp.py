import json, sys, urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2].as_posix()   # the scripts sent to Fusion name dome_cad by its path on the Mac
URL="http://127.0.0.1:27182/mcp"
H={"Content-Type":"application/json","Accept":"application/json, text/event-stream"}
def post(body, sid=None, timeout=300):
    h=dict(H)
    if sid: h["Mcp-Session-Id"]=sid
    r=urllib.request.urlopen(urllib.request.Request(URL,json.dumps(body).encode(),h),timeout=timeout)
    t=r.read().decode()
    sid2=r.headers.get("MCP-Session-Id")
    if t.startswith("event:") or "\ndata:" in t or t.startswith("data:"):
        t=[l[5:].strip() for l in t.splitlines() if l.startswith("data:")][-1]
    return (json.loads(t) if t.strip() else {}), sid2
def session():
    r,sid=post({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"claude-code","version":"1"}}})
    try: post({"jsonrpc":"2.0","method":"notifications/initialized"},sid)
    except Exception: pass
    return sid
def call(name,args,sid=None,timeout=600):
    args=json.loads(json.dumps(args).replace("/Users/sandhyakothuri/dome/dome_cad",ROOT))
    sid=sid or session()
    r,_=post({"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":name,"arguments":args}},sid,timeout)
    return r
if __name__=="__main__":
    sid=session()
    if sys.argv[1]=="list":
        r,_=post({"jsonrpc":"2.0","id":2,"method":"tools/list"},sid)
        for t in r["result"]["tools"]:
            print("-",t["name"],":",(t.get("description") or "")[:300].replace("\n"," "))
            print("   ",json.dumps(t.get("inputSchema",{}).get("properties",{}))[:400])
    else:
        print(json.dumps(call(sys.argv[1],json.loads(sys.argv[2]) if len(sys.argv)>2 else {},sid),indent=1)[:6000])
