"""Sealed runner for the inter-procedural predicate test.

Refuses to start if the seal is broken or if results/extension/ already exists.
Each template, variant and arm runs as its own `jac run` call with a gzip receipt.
"""
import json
import os
import shutil
import sys
import tempfile

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
sys.path.insert(0, PKG)
from prt import integrity  # noqa: E402
from src import templates  # noqa: E402

JAC = os.path.join(PKG, "work", "CGO_AE_GraphMend", "jaseci", "jac")
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
OUT = os.path.join(PKG, "results", "extension")
TOML = '[dev]\njaclang_source = "{src}"\n\n[run]\ngraphmend = {on}\ngraphmend_claim_imports = {on}\n'


def preflight(pkg=PKG, out=OUT):
    problems = []
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        problems.append("no seal at results/freeze.json")
    else:
        problems += integrity.check_seal(pkg)
    if os.path.exists(out):
        problems.append(f"refusing to overwrite existing {out}")
    return problems


def parse(stdout):
    for line in reversed(stdout.strip().splitlines()):
        if line.startswith("GMRESULT "):
            return json.loads(line[len("GMRESULT "):])
    return None


def run_one(tid, variant, arm, src, receipts):
    tail = open(os.path.join(PKG, "src", "harness_tail.py")).read()
    work = tempfile.mkdtemp(prefix=f"gmx_{tid}_{variant}_{arm}_")
    try:
        with open(os.path.join(work, "jac.toml"), "w") as f:
            f.write(TOML.format(src=JAC, on="true" if arm == "on" else "false"))
        with open(os.path.join(work, "entry.py"), "w") as f:
            f.write(src + "\n\n" + tail)
        env = {"PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", ""), "PYTHONPATH": JAC,
               "PYTHONUNBUFFERED": "1", "HF_HUB_OFFLINE": "1"}
        rec = integrity.run_with_receipt([PY, "-m", "jaclang", "run", "entry.py"],
                                         os.path.join(receipts, f"t{tid:02d}-{variant}-{arm}.json.gz"),
                                         cwd=work, timeout=900, env=env)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    res = parse(rec["stdout"])
    return {"template": tid, "variant": variant, "arm": arm, "returncode": rec["returncode"],
            "seconds": rec["seconds"], "result": res,
            "error": None if res else (rec["stderr"][-400:] or "no GMRESULT")}


def main():
    problems = preflight()
    if problems:
        sys.exit("preflight failed:\n  " + "\n  ".join(problems))
    receipts = os.path.join(OUT, "receipts")
    os.makedirs(receipts)
    progress = os.path.join(OUT, "progress.jsonl")
    rows = []
    for tid, pred, br in templates.evaluation_cohort():
        for variant in templates.VARIANTS:
            src = templates.program(variant, pred, br)
            for arm in ("off", "on"):
                row = run_one(tid, variant, arm, src, receipts)
                integrity.append_progress(progress, row)
                rows.append(row)
    with integrity.open_new(os.path.join(OUT, "rows.json")) as f:
        json.dump(rows, f, indent=1)
    with integrity.open_new(os.path.join(PKG, "results", "extension-run.json")) as f:
        json.dump({"ran": True, "exit_code": 0, "outputs": ["results/extension/rows.json",
                                                            "results/extension/progress.jsonl"]}, f, indent=1)


if __name__ == "__main__":
    main()
