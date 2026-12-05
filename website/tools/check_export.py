"""Check a downloaded evidence file against the shipped data.json and results/extension/rows.json. Exit 1 on any mismatch.

Run from the package folder: python3 website/tools/check_export.py <export.json>
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, "..", ".."))


def main(path):
    exp = json.load(open(path))
    data_path = os.path.join(PKG, "website", "dist", "data.json")
    if not os.path.exists(data_path):
        data_path = os.path.join(PKG, "website", "public", "data.json")
    data = json.load(open(data_path))
    rows_rel = data["sources"]["rows"]
    rows_bytes = open(os.path.join(PKG, rows_rel), "rb").read()
    rows = json.loads(rows_bytes)
    problems = []
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "selected", "compare", "programs"):
        if key not in exp:
            problems.append(f"missing {key}")
    if problems:
        return problems
    if exp["data_sha256"] != data["data_sha256"]:
        problems.append("data_sha256 does not match the shipped data.json")
    if exp["package_version"] != data["package_version"]:
        problems.append("package_version differs")
    if exp.get("source_rows") != rows_rel or exp.get("rows_sha256") != hashlib.sha256(rows_bytes).hexdigest():
        problems.append("rows file or its sha256 differs")
    known = {c["id"] for c in data["claims"]}
    problems += [f"unknown claim id {c}" for c in exp["claim_ids"] if c not in known]
    ids = [p["id"] for p in exp["programs"]]
    if ids != [exp["selected"], exp["compare"]]:
        problems.append("programs do not match selected and compare")
    for p in exp["programs"]:
        for variant in ("inline", "param"):
            for arm in ("off", "on"):
                match = [r for r in rows if r["template"] == p["id"] and r["variant"] == variant and r["arm"] == arm]
                if len(match) != 1:
                    problems.append(f"program {p['id']} {variant} {arm}: no unique row")
                    continue
                want = {k: match[0]["result"][k] for k in ("graphs", "breaks", "out_hash")}
                if p[variant][arm] != want:
                    problems.append(f"program {p['id']} {variant} {arm}: {p[variant][arm]} differs from rows.json {want}")
    return problems


if __name__ == "__main__":
    found = main(sys.argv[1])
    for f in found:
        print("FAIL", f)
    print("export check", "FAIL" if found else "PASS")
    sys.exit(1 if found else 0)
