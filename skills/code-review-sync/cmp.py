"""Compare two open-PR scans and print what changed and what still needs a review.

Usage: python3 -I cmp.py BASE.jsonl NEW.jsonl ME
Lines: NEW, UPD, GONE (context) and NEEDS (the work list).
"""
import json
import sys


def load(path):
    out = {}
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                obj = json.loads(line)
                out[(obj["repo"], obj["n"])] = obj
    return out


base, cur, me = load(sys.argv[1]), load(sys.argv[2]), sys.argv[3]
for key, o in sorted(cur.items()):
    if key not in base:
        print("NEW", key, o["a"], o["ci"], o["draft"], o["t"][:80])
    elif base[key]["head"] != o["head"] or base[key]["ci"] != o["ci"]:
        print("UPD", key, o["a"], o["ci"], o["t"][:80])
for key in base:
    if key not in cur:
        print("GONE", key, base[key]["a"])
for key, o in sorted(cur.items()):
    if o["a"] == me or o["draft"]:
        continue
    r = o["rev"]
    if not r or r["commit"]["oid"] != o["head"]:
        print("NEEDS", key, o["a"], o["ci"], (r or {}).get("state"), o["t"][:70])
