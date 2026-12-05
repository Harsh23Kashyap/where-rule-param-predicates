"""Compare a clean rerun directory (argv[1], default results/rerun-2/) with the sealed run (results/extension/).

PROTOCOL.md rerun tolerance: every break count and every output fingerprint must match exactly.
Timings and receipt paths are excluded. Writes results/rerun.json once; never overwrites it.
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_extension as v  # noqa: E402


def main():
    out = os.path.join(PKG, "results", "rerun.json")
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    a_rows, _, _ = v.load(os.path.join(PKG, "results", "extension"))
    rdir = sys.argv[1] if len(sys.argv) > 1 else "results/rerun-2"
    b_rows, b_prog, b_rec = v.load(os.path.join(PKG, rdir))
    key = lambda r: (r["template"], r["variant"], r["arm"])  # noqa: E731
    a, b = {key(r): r for r in a_rows}, {key(r): r for r in b_rows}
    diffs = []
    for k in sorted(set(a) | set(b), key=str):
        if k not in a or k not in b:
            diffs.append({"row": list(k), "field": "presence", "sealed": k in a, "rerun": k in b})
            continue
        for f in ("returncode", "error"):
            if a[k].get(f) != b[k].get(f):
                diffs.append({"row": list(k), "field": f, "sealed": a[k].get(f), "rerun": b[k].get(f)})
        for f in ("graphs", "breaks", "out_hash"):
            av, bv = (a[k].get("result") or {}).get(f), (b[k].get("result") or {}).get(f)
            if av != bv:
                diffs.append({"row": list(k), "field": f"result.{f}", "sealed": av, "rerun": bv})
    checks, b_summary, _ = v.check(b_rows, b_prog, b_rec)
    a_summary, _ = v.recompute(a_rows)
    if a_summary != b_summary:
        diffs.append({"field": "recomputed summary", "sealed": a_summary, "rerun": b_summary})
    bad = [c["name"] for c in checks if not c["ok"] and not c["name"].startswith("reported")]
    if bad:
        diffs.append({"field": "rerun integrity checks", "failed": bad})
    rec = {"label": "clean rerun",
           "environment": ("same locked venv (environment/.venv from uv.lock, no rebuild) and same patched Jaseci "
                           "e2b6b9f; one fresh empty HOME for the whole rerun (jac JIR cache under ~/Library/Caches starts "
                           "empty and is filled only by this rerun's own first call), PYTHONDONTWRITEBYTECODE=1 and a fresh empty PYTHONPYCACHEPREFIX per call"),
           "commands": ["cd ../../toolkit && python3 -m prt heavy -- env "
                        "PYTHONDONTWRITEBYTECODE=1 ../../projects/"
                        "study-106/environment/.venv/bin/python ../../"
                        "projects/study-106/scripts/rerun_clean.py results/rerun-2 --shared-home",
                        "python3 validate/compare_rerun.py"],
           "rerun_dir": rdir,
           "aborted_attempt": ("results/rerun-1: per-call fresh HOME; the first call took 116.6 s cold, which "
                               "projects to about 90 min for 48 calls, so it was stopped by hand after 1 of 48 "
                               "rows to fit the 12 min time box; that 1 row is kept, not compared"),
           "compared": ["rows[].returncode", "rows[].error", "rows[].result.graphs", "rows[].result.breaks",
                        "rows[].result.out_hash", "recomputed summary (primary endpoint, controls, sign test, verdict)"],
           "excluded_fields": ["rows[].seconds", "receipt cwd and timing"],
           "tolerances": {"breaks": "exact", "graphs": "exact", "out_hash": "exact"},
           "rows_compared": f"{len(set(a) & set(b))} of 48",
           "rerun_summary": b_summary,
           "matched": not diffs, "differences": diffs}
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "n_diffs": len(diffs), "rows": rec["rows_compared"]}))


if __name__ == "__main__":
    main()
