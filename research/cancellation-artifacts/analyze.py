#!/usr/bin/env python3
"""Analyze frozen public GitHub Actions metadata; no artifacts are downloaded."""
from pathlib import Path
import json
import argparse
from collections import Counter
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import os

ROOT = Path(__file__).resolve().parent

def read(name):
    return json.loads((ROOT / name).read_text())

def artifact_rows(run):
    return run.get("artifacts") or []

def trial19(d):
    summary = {}
    for key in ("primary_cohort", "supplementary_cohort"):
        rows = d[key]["results"]
        known = [r for r in rows if r.get("artifacts") is not None]
        positive = [r for r in known if any(a["expired"] is False for a in artifact_rows(r))]
        active = [a for r in known for a in artifact_rows(r) if a["expired"] is False]
        summary[key] = {"observed_runs": len(rows), "known_list_results": len(known),
            "positive_runs": len(positive), "nonexpired_artifacts": len(active),
            "distinct_ids": len({a["id"] for a in active}),
            "reported_bytes": sum(a["size_in_bytes"] for a in active)}
    return summary

def trial20(d):
    out = []
    for r in d["rerun_results"]:
        artifacts = artifact_rows(r)
        prior = [a for a in artifacts if a["created_at"] < r["started"]]
        matched = Counter()
        unknown = ambiguous = 0
        for a in artifacts:
            hits = [
                t["attempt"] for t in r["attempts"]
                if not t.get("error") and t["run_started_at"] <= a["created_at"] <= t["updated_at"]
            ]
            if len(hits) == 1:
                matched[str(hits[0])] += 1
            elif len(hits) == 0:
                unknown += 1
            else:
                ambiguous += 1
        out.append({"repository": r["repo"], "run_id": r["id"],
            "latest_attempt": r["attempt"], "listed_artifacts": len(artifacts),
            "created_before_latest_attempt": len(prior),
            "prior_reported_bytes": sum(a["size"] for a in prior),
            "unique_reported_interval_counts": dict(matched),
            "unknown_interval": unknown, "ambiguous_interval": ambiguous,
            "explicit_attempt_field_count": sum(a["has_attempt_field"] for a in artifacts)})
    return {"cohort_A_rows": len(d["cohort_A"]["rows"]), "cohort_B_rows": len(d["cohort_B"]["rows"]),
        "eligible_reruns": len(out), "runs": out}

def get_json(path):
    # Only GET known public repository API paths. Optional token for rate limits.
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Axiform-public-metadata-research"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    req = Request("https://api.github.com" + path, headers=headers, method="GET")
    with urlopen(req, timeout=30) as resp:
        return json.load(resp)

def live_verify(d19, d20):
    """A fresh observation may differ because artifacts expire or are deleted."""
    positives = [r for r in d19["supplementary_cohort"]["results"]
                 if any(a["expired"] is False for a in artifact_rows(r))]
    out = []
    for r in positives + d20["rerun_results"]:
        repo, run = r["repo"], r["id"]
        path = f"/repos/{repo}/actions/runs/{run}"
        try:
            run_meta = get_json(path)
            listing = get_json(path + "/artifacts?per_page=100")
            returned = listing.get("artifacts", [])
            frozen_ids = {a["id"] for a in artifact_rows(r)}
            now_ids = {a["id"] for a in returned}
            out.append({"repo": repo, "run": run, "conclusion": run_meta.get("conclusion"),
                "run_attempt": run_meta.get("run_attempt"), "complete_page": listing.get("total_count")==len(returned),
                "listed": len(returned), "frozen_IDs_still_listed": len(frozen_ids & now_ids),
                "removed_or_unlisted": len(frozen_ids - now_ids), "newly_listed": len(now_ids - frozen_ids)})
        except (HTTPError, URLError, TimeoutError, ValueError) as exc:
            out.append({"repo": repo, "run": run, "unknown": type(exc).__name__})
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify-live", action="store_true",
                    help="Read public metadata for seven previously selected runs; no writes or downloads")
    args = ap.parse_args()
    d19 = read("trial019_snapshot.json")
    d20 = read("trial020_snapshot.json")
    out = {"trial_019": trial19(d19), "trial_020": trial20(d20)}
    if args.verify_live:
        out["live_verify"] = live_verify(d19, d20)
    print(json.dumps(out, indent=2, sort_keys=True))

