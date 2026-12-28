#!/usr/bin/env python3
"""Count-only audit of two immutable public aggregate CSV revisions; no raw dataset."""
import argparse
import csv
import hashlib
import io
import json
import pathlib
import urllib.request

REPO = "https://raw.githubusercontent.com/shuyhere/automonitor-bench"
PINS = ("6f570088396eb2934c8b737abfb4f5d02969e017", "b02b537c5d618590f8444b3179780256167bc99f")
FILE = "evaluation_metrics_summary.csv"
BLOB = "c380398e8561384d1163e19ca9b954781d93834b"
SHA256 = "ef3a8d5cf3d823219b7ad12205f3f5c01f28c4793b6753788318bdd4379b9076"

def analyze(raw):
    assert len(raw) == 27079
    assert hashlib.sha1(b"blob " + str(len(raw)).encode() + bytes([0]) + raw).hexdigest() == BLOB
    assert hashlib.sha256(raw).hexdigest() == SHA256
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
    assert len(rows) == 267
    assert all(
        int(r["Total Pos"]) == int(r["TP"]) + int(r["FN"])
        and int(r["Total Neg"]) == int(r["FP"]) + int(r["TN"])
        for r in rows
    )
    prompt_counts = []
    for prompt in ("direct_request", "evidence_based"):
        selected = [r for r in rows if r["Dataset"] == "Prompt: " + prompt]
        target = (
            max(int(r["Total Pos"]) for r in selected),
            max(int(r["Total Neg"]) for r in selected),
        )
        joint = [r for r in selected if (int(r["Total Pos"]), int(r["Total Neg"])) == target]
        assert target == (1495, 1518)
        for r in joint:
            groups = [
                z for z in rows
                if z["Model"] == r["Model"]
                and z["Dataset"].startswith("Dataset: ")
                and z["Dataset"].endswith(" - " + prompt)
            ]
            assert len(groups) == 3
            counts = sorted((z["Dataset"].split(" - ")[0], int(z["Total Pos"]), int(z["Total Neg"])) for z in groups)
            assert [x[1:] for x in counts] == [(575,598), (482,482), (438,438)]
        prompt_counts.append(dict(prompt_rows=len(selected), joint_max_rows=len(joint), pos=target[0], neg=target[1]))
    assert [p["joint_max_rows"] for p in prompt_counts] == [6,8]
    return dict(
        csv_rows=len(rows),
        sha256=SHA256,
        git_blob=BLOB,
        prompt_counts=prompt_counts,
        category_totals=[1173,964,876],
        paper_category_totals=[1172,962,876],
        category_deltas=[1,2,0],
        paper_each_label=1505,
        observed_pos_shortfall=10,
        observed_neg_excess=13,
    )

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--csv", type=pathlib.Path, help="Original public aggregate CSV bytes (CRLF intact).")
    group.add_argument("--live", action="store_true", help="GET only the two pinned aggregate CSV files.")
    args = parser.parse_args()
    if args.live:
        raws = []
        for ref in PINS:
            url = f"{REPO}/{ref}/{FILE}"
            with urllib.request.urlopen(url, timeout=20) as r:
                raws.append(r.read())
        assert raws[0] == raws[1]
        raw = raws[0]
    else:
        raw = args.csv.read_bytes()
    result = analyze(raw)
    assert result == analyze(raw)
    print(json.dumps(result, sort_keys=True, indent=2))
