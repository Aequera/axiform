import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
p, t = d["pilot"], d["targeted"]
assert len(p["rows"]) == 15
assert sum(r[3] for r in p["rows"]) == 8
assert sum(r[2] is not None for r in p["rows"]) == 3
assert len(p["approvals_or_dismissed"]) == 3
assert all(r[3] == "APPROVED" and r[4] == r[5] for r in p["approvals_or_dismissed"])
m = {(r[0],r[1],r[2]): r for r in t["approvals_or_dismissed"]}
assert len(t["events"]) == 7
assert all(m[tuple(e[:3])][3] == "DISMISSED" and e[3] == "review_dismissed" for e in t["events"])
approved = [e for e in t["events"] if e[4] == "approved"]
assert len(approved) == 6
assert sum(e[4] == "changes_requested" for e in t["events"]) == 1
assert all(e[5] and m[tuple(e[:3])][4] != e[5] for e in approved)
heads = {(r[0],r[1]):r[2] for r in t["sources"]}
assert sum(r[3] == "APPROVED" and heads[tuple(r[:2])] == r[4] for r in t["approvals_or_dismissed"]) == 3
assert len(p["conditional"]) == 3
assert all(r[4] == 304 and r[5] == 0 for r in p["conditional"])
assert sum(r[3]-r[5] for r in p["conditional"]) == 4179
print("Recorded aggregate assertions passed: 15 PRs, 8 reviews, 3 approvals, 6/6 targeted SHA differences, 4179 bytes avoided.")
