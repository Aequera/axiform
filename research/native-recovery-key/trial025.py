"""Run actual OpenTofu + local SQLite effects in isolated disposable directories."""
import argparse
import hashlib
import json
import os
import pathlib
import shutil
import sqlite3
import subprocess
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
def state(path):
    obj = json.loads((path / "terraform.tfstate").read_text())
    inst = obj["resources"][0]["instances"][0]
    return inst["attributes"]["id"], inst.get("status", "ready")

def observe(path):
    with sqlite3.connect(path / "effects.sqlite") as db:
        return (db.execute("SELECT payload FROM effects ORDER BY id").fetchall(),
                db.execute("SELECT native,result FROM calls ORDER BY id").fetchall(),
                db.execute("SELECT COUNT(*) FROM receipts").fetchone()[0])

def experiment(tofu, mode, changed):
    with tempfile.TemporaryDirectory(prefix="axiform-recovery-") as tmp:
        path = pathlib.Path(tmp)
        for name in ("main.tf", "effect.py"):
            shutil.copyfile(HERE / name, path / name)
        home = path / "home"
        home.mkdir()
        env = {"HOME": str(home), "PATH": os.environ["PATH"], "LANG": "C", "TF_IN_AUTOMATION": "1", "CHECKPOINT_DISABLE": "1"}
        def run(*args):
            return subprocess.run([str(tofu), *args], cwd=path, env=env, text=True, capture_output=True, timeout=45)
        def check(result):
            if result.returncode:
                raise RuntimeError(result.stdout + result.stderr)
        def plan(payload, name):
            res = run("plan", "-no-color", "-input=false", "-out="+name, "-var=mode="+mode, "-var=payload="+payload, "-var=key=logical-operation-1")
            check(res)
            shown = run("show", "-json", name)
            check(shown)
            return json.loads(shown.stdout)["resource_changes"][0]["change"]["actions"]
        check(run("init", "-no-color", "-input=false"))
        actions1 = plan("approved", "initial.plan")
        first = run("apply", "-no-color", "-input=false", "initial.plan")
        if first.returncode == 0 or not (path / "effects.sqlite").exists():
            raise RuntimeError("Expected committed effect and failed apply: " + first.stdout + first.stderr)
        first_id, first_status = state(path)
        first_effects, first_calls, first_receipts = observe(path)
        actions2 = plan("changed" if changed else "approved", "retry.plan")
        second = run("apply", "-no-color", "-input=false", "retry.plan")
        second_id, second_status = state(path)
        effects, calls, receipts = observe(path)
        return {
            "initial_actions": actions1, "initial_apply_exit": first.returncode,
            "initial_error_17": "exit status 17" in first.stderr,
            "initial_state": first_status, "first_effects": [x[0] for x in first_effects],
            "first_receipts": first_receipts, "first_call_matches_state": first_calls[0][0]==first_id,
            "retry_actions": actions2, "retry_apply_exit": second.returncode,
            "retry_error_18": "exit status 18" in second.stderr,
            "retry_state": second_status, "native_id_changed": first_id != second_id,
            "retry_call_matches_state": calls[-1][0]==second_id,
            "effects": [x[0] for x in effects], "call_results": [x[1] for x in calls], "receipts": receipts,
        }
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tofu", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--repeats", type=int, default=5)
    args = ap.parse_args()
    tofu = pathlib.Path(args.tofu).resolve()
    v = subprocess.check_output([str(tofu), "version", "-json"], text=True)
    result = {"native_version": json.loads(v), "native_sha256": hashlib.sha256(tofu.read_bytes()).hexdigest(), "sqlite_version": sqlite3.sqlite_version, "repeats": args.repeats, "scenarios": {}}
    for name, mode, changed in (("append", "append", False), ("native_id", "native", False), ("stable_same", "stable", False), ("stable_changed", "stable", True)):
        rows = [experiment(tofu, mode, changed) for _ in range(args.repeats)]
        assert all(row == rows[0] for row in rows)
        row = rows[0]
        assert row["initial_actions"] == ["create"] and row["initial_apply_exit"] != 0 and row["initial_error_17"] and row["initial_state"] == "tainted"
        assert row["first_effects"] == ["approved"] and row["first_call_matches_state"]
        assert row["retry_actions"] == ["delete", "create"] and row["native_id_changed"] and row["retry_call_matches_state"]
        assert row["effects"] == (["approved", "approved"] if name in ("append", "native_id") else ["approved"])
        assert row["call_results"] == ["created", {"append":"created","native_id":"created","stable_same":"replay","stable_changed":"conflict"}[name]]
        assert (row["retry_apply_exit"] != 0) == changed and row["retry_error_18"] == changed
        assert row["retry_state"] == ("tainted" if changed else "ready")
        assert row["receipts"] == {"append":0,"native_id":2,"stable_same":1,"stable_changed":1}[name]
        result["scenarios"][name] = row
    pathlib.Path(args.output).write_text(json.dumps(result, indent=2, sort_keys=True)+"\n")
if __name__ == "__main__":
    main()
