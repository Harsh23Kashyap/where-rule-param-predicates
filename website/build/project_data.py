"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
sys.path.insert(0, os.path.join(PKG, "src"))
import templates  # noqa: E402  sealed template definitions, read to show each program's source


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def input_digest(rel):
    if rel.endswith("/*"):
        d = os.path.join(PKG, rel[:-2])
        return hashlib.sha256("".join(sha256(os.path.join(d, n)) for n in sorted(os.listdir(d))).encode()).hexdigest()
    return sha256(os.path.join(PKG, rel))


def programs(rows):
    out = []
    for tid, pred, (a, b) in templates.evaluation_cohort():
        forms = {}
        for variant in templates.VARIANTS:
            arms = {r["arm"]: r["result"] for r in rows if r["template"] == tid and r["variant"] == variant}
            forms[variant] = {"source": templates.program(variant, pred, (a, b)),
                              "off": {k: arms["off"][k] for k in ("graphs", "breaks", "out_hash")},
                              "on": {k: arms["on"][k] for k in ("graphs", "breaks", "out_hash")}}
        out.append({"id": tid, "predicate": pred, "branches": [a, b], "forms": forms})
    return out


def build():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert input_digest(rel) == digest, f"{rel} changed after {name}"
    rerun = json.load(open(os.path.join(PKG, "results", "rerun.json")))
    assert rerun["matched"] is True, "clean rerun did not match"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    rows = json.load(open(os.path.join(PKG, "results", "extension", "rows.json")))
    summary = json.load(open(os.path.join(PKG, "results", "extension-summary.json")))
    data = {"schema": 1, "package_version": "1.0.0",
            "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
            "summary": summary, "programs": programs(rows),
            "sources": {"rows": "results/extension/rows.json", "rows_sha256": sha256(os.path.join(PKG, "results", "extension", "rows.json")),
                        "templates": "src/templates.py"}}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
