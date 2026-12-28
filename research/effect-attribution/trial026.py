"""Ten-history finite model; no network or provider actions."""
import json
from collections import defaultdict

worlds = [[], ["A:Y"], ["B:Y"], ["B:Z"], ["A:Y", "B:Y"], ["A:Y", "B:Z"],
          ["B:Y", "B:Y"], ["B:Y", "B:Z"], ["B:Z", "B:Y"], ["B:Z", "B:Z"]]
value = lambda s: s.split(":")[1]
projections = {
    "current": lambda w: value(w[-1]) if w else "X",
    "value_history": lambda w: tuple(["X"] + [value(x) for x in w]),
    "correlated_log": lambda w: tuple(w),
    "omitted_A": lambda w: tuple(x for x in w if x != "A:Y"),
}
results = {}
for name, project in projections.items():
    groups = defaultdict(list)
    for history in worlds:
        groups[project(history)].append("A:Y" in history)
    ambiguous = [labels for labels in groups.values() if len(set(labels)) > 1]
    held = sum(map(len, ambiguous))
    results[name] = {"groups": len(groups), "mixed_groups": len(ambiguous), "held": held, "resolved": len(worlds)-held}
assert [results[k]["held"] for k in projections] == [9, 6, 0, 6]
print(json.dumps(results, indent=2, sort_keys=True))
