#!/usr/bin/env python3
"""Replay selected published Axiform results against their frozen fixtures.

No package installation, network requests, credentials, or external system
changes. This intentionally does not replay live-provider or platform-specific
tests. The allowlist is reviewed, not discovered or supplied by untrusted input.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Replay:
    studies: str
    script: str
    expected: str
    ignore_runtime_fields: tuple[str, ...] = ()


REPLAYS = (
    Replay("019-020", "cancellation-artifacts/analyze.py", "cancellation-artifacts/analysis.json"),
    Replay("022", "publication-metadata/analyze.py", "publication-metadata/analysis.json"),
    Replay("026", "effect-attribution/trial026.py", "effect-attribution/results.json"),
    Replay("027", "receipt-absence/trial027.py", "receipt-absence/results.json", ("sqlite",)),
)


def first_difference(expected, actual, path="$"):
    """Return the first precise path with a different JSON value or type."""
    if type(expected) is not type(actual):
        return f"{path}: type {type(actual).__name__} != {type(expected).__name__}"
    if isinstance(expected, dict):
        if expected.keys() != actual.keys():
            return f"{path}: keys differ (missing {sorted(expected.keys() - actual.keys())}, extra {sorted(actual.keys() - expected.keys())})"
        for k in sorted(expected):
            difference = first_difference(expected[k], actual[k], f"{path}.{k}")
            if difference:
                return difference
    elif isinstance(expected, list):
        if len(expected) != len(actual):
            return f"{path}: length {len(actual)} != {len(expected)}"
        for i, (x, y) in enumerate(zip(expected, actual)):
            difference = first_difference(x, y, f"{path}[{i}]")
            if difference:
                return difference
    elif expected != actual:
        return f"{path}: value differs"
    return None


def replay(case: Replay):
    expected = json.loads((ROOT / case.expected).read_text(encoding="utf-8"))
    proc = subprocess.run(
        [sys.executable, "-I", str(ROOT / case.script)],
        cwd=ROOT, capture_output=True, text=True, check=True,
        timeout=30,
    )
    actual = json.loads(proc.stdout)
    metadata = {}
    for key in case.ignore_runtime_fields:
        # Only explicit runtime metadata may differ; never drop outcome rows.
        recorded, observed = expected.pop(key), actual.pop(key)
        metadata[key] = {"recorded": recorded, "observed": observed}
    difference = first_difference(expected, actual)
    return difference, metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", choices=[case.studies for case in REPLAYS],
                        help="Replay one allowlisted study group.")
    args = parser.parse_args()
    selected = [case for case in REPLAYS if not args.study or args.study == case.studies]
    failed = 0
    for case in selected:
        try:
            difference, metadata = replay(case)
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
            difference, metadata = f"{type(exc).__name__}: replay could not complete", {}
        if difference:
            failed += 1
            print(f"FAIL {case.studies}: {difference}", file=sys.stderr)
        else:
            print(f"PASS {case.studies}: exact outcome match")
        for key, values in metadata.items():
            print(f"  {key}: recorded={values['recorded']} observed={values['observed']}")
    print(f"{len(selected) - failed}/{len(selected)} replay groups passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
