#!/usr/bin/env python3
"""Pull every finding block out of audit/reviews/*.md into audit/merged/findings_raw.json and a compact
text table for merging. Read-only on the reviews."""
import glob, json, os, re

os.makedirs("audit/merged", exist_ok=True)
out = []
for path in sorted(glob.glob("audit/reviews/*.md")):
    src = os.path.basename(path)[:-3]
    text = open(path).read()
    # finding blocks start at a line containing 'ID:' followed by an id
    starts = [m.start() for m in re.finditer(r"(?m)^(?:[`*\s>-]*\**ID:?\**\s*[:]?\s*\**[A-Za-z0-9_]+-\d+|\*\*[A-Za-z0-9_]+-\d+\*\*\s*$|### [A-Za-z0-9_]+-\d+(?: (?:BLOCKER|MAJOR|MINOR|NIT).*)?$)", text)]
    starts.append(len(text))
    for a, b in zip(starts, starts[1:]):
        blk = text[a:b]
        # cut at the next markdown heading
        blk = blk[:4] + re.split(r"(?m)^#{1,4} ", blk[4:])[0]
        def field(name):
            m = re.search(rf"(?mi)^[`*\s>-]*\**{name}\**\s*:\**\s*(.*(?:\n(?![`*\s>-]*\**(?:ID|Severity|Block|Fact|Conclusion|Unknown|Evidence|Fix|Bench test)[^:\n]*:).*)*)", blk)
            return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""
        fid = re.search(r"([A-Za-z0-9_]+-\d+)", blk).group(1)
        sev = re.search(r"(?i)Severity\**\s*:\**\s*\**\s*(BLOCKER|MAJOR|MINOR|NIT)", blk) or re.match(r"### \S+ (BLOCKER|MAJOR|MINOR|NIT)", blk)
        out.append({"src": src, "id": fid, "severity": sev.group(1).upper() if sev else "?",
                    "block": field("Block[^:]*"), "fact": field("Fact"), "conclusion": field("Conclusion"),
                    "unknown": field("Unknown"), "evidence": field("Evidence"), "fix": field("Fix"),
                    "bench": field("Bench test[^:]*")})
for path in glob.glob("audit/reviews/B9_*.md"):
    for m in re.finditer(r"(?m)^\| (B9-\d+) \| (BLOCKER|MAJOR|MINOR|NIT) \| ([^|]*)\| ([^|]*)\| ([^|]*)\| ([^|]*)\|", open(path).read()):
        out.append({"src": os.path.basename(path)[:-3], "id": m.group(1), "severity": m.group(2), "block": "sheet " + m.group(3).strip(),
                    "fact": m.group(4).strip(), "conclusion": "", "unknown": "", "evidence": "schematic.pdf " + m.group(5).strip(),
                    "fix": m.group(6).strip(), "bench": ""})
json.dump(out, open("audit/merged/findings_raw.json", "w"), indent=1)
with open("audit/merged/findings_compact.txt", "w") as f:
    for x in out:
        f.write(f"[{x['src']}] {x['id']} {x['severity']} | {x['block'][:90]}\n  FACT: {x['fact'][:420]}\n  FIX: {x['fix'][:260]}\n")
from collections import Counter
print(Counter((x["src"], x["severity"]) for x in out))
print(len(out), "findings")
