"""Evaluate a user-supplied continuity scenario without connecting to services.

The output is a planning aid. It does not grant access or execute actions.
"""

import argparse
import json
import sys


def evaluate(scenario):
    if not isinstance(scenario, dict):
        raise ValueError("Scenario must be a JSON object")
    services = scenario.get("services")
    tasks = scenario.get("tasks")
    if not isinstance(services, dict) or not isinstance(tasks, list):
        raise ValueError("Scenario requires a services object and tasks array")
    if any(not isinstance(k, str) or v not in ("available", "unavailable", "unknown") for k, v in services.items()):
        raise ValueError("Service states must be available, unavailable, or unknown")

    result = []
    seen = set()
    for task in tasks:
        if not isinstance(task, dict):
            raise ValueError("Each task must be an object")
        name = task.get("name")
        dependencies = task.get("dependencies")
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError("Task names must be unique, nonempty strings")
        seen.add(name)
        if not isinstance(dependencies, list) or not dependencies or any(not isinstance(d, str) or not d for d in dependencies):
            raise ValueError(f"Task {name!r} needs a nonempty list of dependencies")
        blocked = [d for d in dependencies if services.get(d) != "available"]
        result.append({"name": name, "status": "pending" if blocked else "ready", "blocked_by": blocked})
    return {"kind": "simulation", "tasks": result}


def main():
    parser = argparse.ArgumentParser(description="Evaluate a synthetic continuity scenario")
    parser.add_argument("scenario", help="Path to a JSON scenario")
    args = parser.parse_args()
    try:
        with open(args.scenario, encoding="utf-8") as handle:
            scenario = json.load(handle)
        print(json.dumps(evaluate(scenario), indent=2))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"Scenario error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
