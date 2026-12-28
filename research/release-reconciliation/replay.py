import argparse
import base64
import hashlib
import json
import pathlib
import urllib.parse
import urllib.request
import urllib.error

p = argparse.ArgumentParser()
p.add_argument("--live", action="store_true")
args = p.parse_args()
s = json.loads(pathlib.Path(__file__).with_name("snapshot.json").read_text())
assert len(s["stable"]) == 6
r = [x for row in s["stable_registry_presence"] for x in row]
assert len(r) == 18 and all(r)
assert sum(s["stable_leaf_signature_and_subject_match"]) == 6
x = s["supplemental"]
a = x["aru_0_0_10"]
b = x["aru_0_0_12"]
n = x["near_success_rerun"]
assert a["run_conclusion"] == a["pypi_job_conclusion"] == "failure"
assert a["pypi_status"] == 200 and a["attested_attempt"] == a["attempt"] == 2
assert a["leaf_signature_and_subject_match"]
assert b["pypi_status"] == 404 and b["crate_status"] == 200
assert b["pypi_job_conclusion"] == "skipped"
assert b["attached_assets"] == 0 and b["generated_source_assets"] == 2
assert n["attested_attempt"] == 3 and n["latest_attempt"] == 4
assert sum(row[6] != row[7] for row in s["stable"]) == 1
assert x["near_failed"]["dispatch_version"] is None
summary = dict(
    stable_releases=6,
    stable_registry_checks=18,
    stable_registry_present=sum(r),
    selected_leaf_signature_metadata_matches=7,
    stable_attempt_mismatch=1,
    failed_pypi_job_with_current_publication=1,
    failed_run_partial_registry_state=1,
    unresolved_failed_dispatch_version=1,
    full_cryptographic_provenance_verified=0,
    authority_revocation_verified=False,
)

if args.live:
    from cryptography import x509
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives import hashes
    from cryptography.x509.oid import ObjectIdentifier

    def get(url):
        req = urllib.request.Request(
            url, headers={"User-Agent": "Axiform read-only metadata research"}
        )
        with urllib.request.urlopen(req, timeout=20) as f:
            return json.load(f)

    def check_py(repo, v, sha, run, attempt, name, digest, cert_sha):
        project = "arust" if repo.endswith("/aru") else "nearai-inference-sdk"
        files = get(f"https://pypi.org/pypi/{project}/{v}/json")["urls"]
        assert len(files) == 2 and not any(f["yanked"] for f in files)
        f = sorted(files, key=lambda x: x["filename"])[0]
        assert f["filename"] == name and f["digests"]["sha256"] == digest
        d = get(f"https://pypi.org/integrity/{project}/{v}/{urllib.parse.quote(name)}/provenance")
        b = d["attestation_bundles"][0]
        att = b["attestations"][0]
        assert b["publisher"]["repository"] == repo
        raw = base64.b64decode(att["envelope"]["statement"])
        sig = base64.b64decode(att["envelope"]["signature"])
        der = base64.b64decode(att["verification_material"]["certificate"])
        assert hashlib.sha256(der).hexdigest() == cert_sha
        cert = x509.load_der_x509_certificate(der)
        typ = b"application/vnd.in-toto+json"
        pae = b"DSSEv1 " + str(len(typ)).encode() + b" " + typ + b" " + str(len(raw)).encode() + b" " + raw
        cert.public_key().verify(sig, pae, ec.ECDSA(hashes.SHA256()))
        sub = json.loads(raw)["subject"]
        assert len(sub) == 1 and sub[0]["name"] == name and sub[0]["digest"]["sha256"] == digest

        def ext(oid):
            return cert.extensions.get_extension_for_oid(ObjectIdentifier(oid)).value.value

        assert sha.encode() in ext("1.3.6.1.4.1.57264.1.13")
        assert f"https://github.com/{repo}/actions/runs/{run}/attempts/{attempt}".encode() in ext(
            "1.3.6.1.4.1.57264.1.21"
        )

    def crate_check(crate, v, digest):
        d = get(f"https://crates.io/api/v1/crates/{crate}/{v}")["version"]
        assert d["num"] == v and not d["yanked"] and d["checksum"] == digest

    count = 0
    matches = 0
    for repo, v, _, sha, _, run, latest, attempt, name, digest, cert_sha, crate_digest, _ in s["stable"]:
        check_py(repo, v, sha, run, attempt, name, digest, cert_sha)
        matches += 1
        crate_check("aru" if repo.endswith("/aru") else "nearai-inference-sdk", v, crate_digest)
        count += 2
        if repo.startswith("nearai/"):
            npm = get("https://registry.npmjs.org/@nearai%2finference-sdk")["versions"][v]
            assert npm["gitHead"] == sha
            go = get(f"https://proxy.golang.org/github.com/nearai/inference-sdk/go/@v/v{v}.info")
            assert go["Origin"]["Hash"] == sha
            count += 2
    check_py("narumiruna/aru", "0.0.10", a["head_sha"], a["run"], a["attempt"],
             a["pypi_filename"], a["pypi_sha256"], a["leaf_cert_sha256"])
    matches += 1
    crate_check("aru", "0.0.10", a["crate_sha256"])
    crate_check("aru", "0.0.12", b["crate_sha256"])
    try:
        get("https://pypi.org/pypi/arust/0.0.12/json")
    except urllib.error.HTTPError as exc:
        assert exc.code == 404
    else:
        raise AssertionError("PyPI .12 status changed; do not claim same snapshot")
    assert count == 18 and matches == 7
    summary.update(live_stable_registry_present=count, live_leaf_key_signature_subject_matches=matches)

print(json.dumps(summary, sort_keys=True, indent=2))
