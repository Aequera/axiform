# Study 030 – GitHub review-evidence freshness (negative pilot)

## Protocol and boundaries

Before fetching pilot review data, fixed three repositories (cli/cli, sigstore/cosign, astral-sh/uv) and selected five most recently updated closed PRs per repository using public REST, no substitutions. For each PR, inspected the first page of reviews at per_page=100, checking pagination. No review page had a next page. The three PR list pages intentionally had more pages. Saved only review counts and normalized APPROVED/DISMISSED metadata; other review states not retained. No write, merge, reviewer impersonation or live eligibility check performed.

Predicate: a recorded review is tied to a particular review commit. Our conservative illustrative rule requires APPROVED and exact matching head SHA, but it is not native merge eligibility. A changed SHA invalidates a revision-pinned certificate, not necessarily an approval under GitHub policy. We do not know historical branch-protection configuration or identities/permissions.

Second, separately selected four examples surfaced by web search for public PR pages containing dismissed stale reviews (outcome-enriched, not representative; no prevalence inference). Fetched PR detail, reviews, first timeline page (100), and joined review_dismissed event's review_id to the review object. Adoptium's timeline had more pages; observed events are not necessarily exhaustive. A former changes-request is not an approval. Current snapshot review state cannot reconstruct all intermediate authorization.

Third, issued conditional GET with If-None-Match on three previously observed review collection representations, one per pilot repository. Measured response status and bytes, not billing, header sizes, or effect-time freshness. We used unauthenticated public requests; GitHub's documented primary rate-limit exemption is for correctly authenticated 304 responses. We do not claim exemption here. Initial full-request latencies were not measured; conditional elapsed seconds recorded descriptively.

## Results

15 PRs, 8 review objects, 3 approvals on final head, 0 dismissed reviews, 3 merged PRs. No naturally occurring approval invalidation found in this small predeclared sample.

Targeted: seven matched dismissal events: six former approvals and one former changes-request. All six approval dismissal commit SHAs differ from the approved review commit SHA: an exact revision-bound rule detects six of six observed changes. Three later approvals on final heads in the three affected PRs. No evidence that Axiform outperforms native revision guards. No independent-authority fault was observed. This is an actual historical event audit, not a replayed merge or simulation of policy enforcement.

Native conditional GET returned 304 with zero body bytes 3/3, avoiding 4,179 body bytes compared to three original full responses, not reducing request count. No latency comparison or rate-limit claim.

Strong baselines for future work: full typed refresh, per-entity ETag conditional refresh, explicit revision pins, native server-side guard (merge sha parameter rejects mismatch), and dependency-aware invalidation. Require zero additional incorrect permits against a verified reference and >=20% reduction in separately measured relevant observation cost against strongest conventional baseline on held-out workflows. No data yet for the critical separate-authority case. Stop investigating generic single-provider GitHub approval freshness unless evidence of cross-authority transitions arises.

## Primary documentation
- https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api
- https://docs.github.com/en/rest/using-the-rest-api/issue-event-types
- https://docs.github.com/en/rest/pulls/reviews?apiVersion=2026-03-10
- https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets
- https://docs.github.com/en/rest/pulls/pulls?apiVersion=2026-03-10
- Actual source endpoint templates and exact raw-response SHA256 hashes in sibling normalized JSON. Source URLs are mutable; hashes identify the observed body, not independently authenticated archives. Raw responses intentionally not retained or distributed because they include personal names and untrusted review bodies. Rerunning URLs may return different results; snapshot reproduces numerical claims only.

## Replay
Save the sibling normalized JSON as snapshot.json; save the following as replay.py and run python replay.py snapshot.json. No network accesses. Assertions reproduce the recorded aggregate comparisons, not a claim of operational validity.

```python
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
```

Data extraction used Python urllib.request with Accept: application/vnd.github+json and User-Agent: Axiform-public-research-audit; hashes computed as hashlib.sha256(raw_body).hexdigest(). Source dates reported Mon, 28 Dec 2026 20:11 GMT for pilot. Targeted cases collected later in the same session. No personal names, emails, body text, dismissal messages or user metadata retained in normalized snapshot.
