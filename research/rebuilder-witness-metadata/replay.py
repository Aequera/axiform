"""Verify fixed public metadata responses and reproduce aggregate observations.

No artifact bytes, build logs, package installation or signature verification.
Live responses may drift: fail closed on a nonmatching hash.
"""
import argparse
import hashlib
import json
from pathlib import Path
import urllib.request

def read_response(item):
    with urllib.request.urlopen(item["url"], timeout=15) as response:
        assert response.status == 200
        raw = response.read(1024 * 1024 + 1)
    if len(raw) != item["bytes"] or hashlib.sha256(raw).hexdigest() != item["sha256"]:
        raise RuntimeError("Live metadata changed; do not mix snapshots.")
    return json.loads(raw)

def compare(manifest, get):
    rows = {}
    qcount = returned = 0
    for entry in manifest["rows"]:
        operator, name = entry["operator"], entry["name"]
        j = get(entry["package"])
        qcount += 1
        returned += len(j["records"])
        eligible = [
            r for r in j["records"]
            if (r["name"],r["distribution"],r["release"],r["architecture"])
            == (name,"debian","trixie","amd64")
        ]
        if "build" not in entry:
            assert len(eligible) != 1
            continue
        assert len(eligible) == 1
        r = eligible[0]
        assert r["build_id"] == entry["build"]["id"]
        assert r["artifact_id"] == entry["attestation"]["id"]
        rows[(operator,name)] = (r,get(entry["build"]),get(entry["attestation"]))
    for entry in manifest["public_keys"]:
        get(entry)
    pairs = [
        name for op,name in rows if op == "D" and ("V",name) in rows
        and rows[("D",name)][0]["version"] == rows[("V",name)][0]["version"]
    ]
    good = materials = products = disjoint = different = 0
    for p in pairs:
        r0,b0,a0 = rows[("D",p)]
        r1,b1,a1 = rows[("V",p)]
        good += int(all(x["status"]=="GOOD" for x in (r0,b0,r1,b1)))
        materials += int(a0["signed"]["materials"] == a1["signed"]["materials"])
        products += int(a0["signed"]["products"] == a1["signed"]["products"])
        k0 = {s["keyid"] for s in a0["signatures"]}
        k1 = {s["keyid"] for s in a1["signatures"]}
        disjoint += int(bool(k0 and k1) and k0.isdisjoint(k1))
        different += int(bool(b0["built_at"] and b1["built_at"] and b0["built_at"] != b1["built_at"]))
    return dict(package_queries=qcount, returned_rows=returned,unique_records=len(rows),
        pairs=len(pairs), both_good=good, matching_input_digest_maps=materials,
        matching_output_digest_maps=products, disjoint_recorded_signers=disjoint,
        different_reported_completion_times=different,
        started=sum(bool(b["started_at"]) for r,b,a in rows.values()),
        built=sum(bool(b["built_at"]) for r,b,a in rows.values()),
        empty_environment=sum(not a["signed"].get("environment") for r,b,a in rows.values()))

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--live",action="store_true",required=True,help="Read 30 already observed metadata URLs; no retry or artifact download.")
    parser.parse_args()
    here=Path(__file__).parent
    manifest=json.loads((here/"manifest.json").read_text())
    expected=json.loads((here/"results.json").read_text())["primary_observed_comparison"]
    result=compare(manifest,read_response)
    assert result == expected
    print(json.dumps(result,sort_keys=True,indent=2))
