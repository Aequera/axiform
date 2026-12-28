# Agentic publication metadata — trial 022

Read-only public GitHub metadata audit, December 27, 2026. The [GitHub Agentic Workflows Publication Metadata Specification v1 draft](https://github.github.com/gh-aw/specs/github-publication-metadata-specification/) describes the currently publishing job, not necessarily the job that originally created the object or produced the original agent output. The marker is unsigned and may be copied or edited; the specification requires separate publisher/authentication/permission checks.

## Method

The fixed pilot sampled the 20 newest issues and 20 newest pull requests created December 1–26, 2026 (UTC), from github/gh-aw. Sources: REST search with queries in the snapshot, sorted created descending, first 20 rows each, retrieved current body. Extract HTML comment markers only; do not inspect or retain body contents or actor names. Public Bot/User category retained, not trusted signer identity.

For the 24 records containing exactly one v1 execution marker with valid selected positive-decimal identifiers and expected repository/run URL, list the full set of public jobs in that exact run attempt; compare provider job check_run_url to the marker check_run_id and run/attempt fields. Repository ID checked against public repository metadata. Compare creation/update times to the matched job interval and re-read the direct issue or PR endpoint to confirm the selected marker fields. No workflow actions, repository changes or individual human data.

- 34/40 legacy-marked; 24/40 execution-marked (9 issues, 15 PRs); 10 legacy-only; 6 neither. All 34 marked objects had public Bot type, which is not proof of identity or authority.
- 24/24 execution marker claims had one matching job in complete listings (194 job rows); direct object GET confirmed the same selected marker fields in all 24; each selected job reported success.
- 5/24 issues existed before the claimed publisher job began and had an updated_at inside that job interval. This is consistent with the specification's body-update semantics; it is not proof of a precise mutation, author or malicious change.
- 19/24 had creation timestamp within the cited job; 13/24 had latest update timestamp inside it. Timestamps can indicate temporal compatibility but do not authenticate a cause or content version.

Native documented attempt-specific job lookup resolved all 24 claims; no Axiform-specific algorithm or advantage was demonstrated. The marker is not a signed effect receipt. The sample is from one project selected for known use of the framework, not an estimate of adoption or risk.

## Reproduce

`python3 analyze.py` recomputes aggregate numbers from the frozen normalized JSON; two executions produced identical bytes. The snapshot records both source query strings, object numbers, marker identifiers, matching public job IDs/timestamps, direct-object rechecks, and summary fields. It does not include raw Markdown bodies or actor names. To collect anew, follow the same [search](https://docs.github.com/en/rest/search/search#search-issues-and-pull-requests) and [attempt job listing](https://docs.github.com/en/rest/actions/workflow-jobs#list-jobs-for-a-workflow-run-attempt) endpoints, parse the single HTML comment with label gh-aw-execution as JSON, and compare exact full check-run URL to the job response. Results can change after body updates or retention.

See the specification's PUB-EXE-1/2/3 and Appendices B/C for publication, validation and trust boundary. The [AW Admission Service Specification](https://github.github.com/gh-aw/specs/admission-service-specification/) separately addresses activation admission, not a general mid-execution cancellation or effect-finality mechanism.
