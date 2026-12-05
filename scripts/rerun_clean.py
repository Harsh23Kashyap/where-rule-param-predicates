"""Clean rerun of the sealed extension into results/rerun-1/.

Same locked venv and toolchain as the sealed run. Each call gets a fresh empty HOME
(so the jac JIR cache under ~/Library/Caches starts empty), PYTHONDONTWRITEBYTECODE=1
and a fresh empty PYTHONPYCACHEPREFIX (so no stored bytecode is read or written).
Refuses to start if the output directory exists.

Usage: rerun_clean.py [OUT_DIR] [--shared-home]
--shared-home: one fresh empty HOME for the whole rerun instead of one per call. The JIR cache
then starts empty and is written only by this rerun (a cold call costs about 117 s, so the
per-call mode needs about 90 minutes for 48 calls).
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
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
SHARED = "--shared-home" in sys.argv
OUT = os.path.join(PKG, ARGS[0]) if ARGS else os.path.join(PKG, "results", "rerun-1")
SHARED_HOME = tempfile.mkdtemp(prefix="gmr_sharedhome_") if SHARED else None
TOML = '[dev]\njaclang_source = "{src}"\n\n[run]\ngraphmend = {on}\ngraphmend_claim_imports = {on}\n'


def parse(stdout):
    for line in reversed(stdout.strip().splitlines()):
        if line.startswith("GMRESULT "):
            return json.loads(line[len("GMRESULT "):])
    return None


def run_one(tid, variant, arm, src, receipts):
    tail = open(os.path.join(PKG, "src", "harness_tail.py")).read()
    work = tempfile.mkdtemp(prefix=f"gmr_{tid}_{variant}_{arm}_")
    home = SHARED_HOME or tempfile.mkdtemp(prefix="gmr_home_")
    pyc = tempfile.mkdtemp(prefix="gmr_pyc_")
    try:
        with open(os.path.join(work, "jac.toml"), "w") as f:
            f.write(TOML.format(src=JAC, on="true" if arm == "on" else "false"))
        with open(os.path.join(work, "entry.py"), "w") as f:
            f.write(src + "\n\n" + tail)
        env = {"PATH": "/usr/bin:/bin", "HOME": home, "PYTHONPATH": JAC,
               "PYTHONUNBUFFERED": "1", "HF_HUB_OFFLINE": "1",
               "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPYCACHEPREFIX": pyc}
        rec = integrity.run_with_receipt([PY, "-m", "jaclang", "run", "entry.py"],
                                         os.path.join(receipts, f"t{tid:02d}-{variant}-{arm}.json.gz"),
                                         cwd=work, timeout=900, env=env)
    finally:
        for d in (work, pyc) if SHARED_HOME else (work, home, pyc):
            shutil.rmtree(d, ignore_errors=True)
    res = parse(rec["stdout"])
    return {"template": tid, "variant": variant, "arm": arm, "returncode": rec["returncode"],
            "seconds": rec["seconds"], "result": res,
            "error": None if res else (rec["stderr"][-400:] or "no GMRESULT")}


def main():
    if os.path.exists(OUT):
        sys.exit(f"refusing to overwrite existing {OUT}")
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit("seal broken:\n  " + "\n  ".join(problems))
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


if __name__ == "__main__":
    main()
