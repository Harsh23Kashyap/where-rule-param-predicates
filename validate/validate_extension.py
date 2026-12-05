"""Independent validator for the sealed extension run.

Reads only raw outputs (rows.json, progress.jsonl, gzip receipts), results/freeze.json and
results/extension-summary.json. Recomputes the primary endpoint and every reported count from
the definitions in PROTOCOL.md, without importing the runner, the analysis or the templates.

Usage: python3 validate/validate_extension.py [--out results/extension-validation.json]
       python3 validate/validate_extension.py --rows <dir> (validate another run directory, no write)
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATES = list(range(12))
VARIANTS = ("inline", "param")
ARMS = ("off", "on")
# PROTOCOL.md: 6 predicates x 2 branch pairs; ids enumerate predicate-major, so branch pair = id % 2.
PREDICATE_NAMES = ("sum", "mean", "max", "any", "norm", "min")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def gmresult(stdout):
    for line in reversed((stdout or "").strip().splitlines()):
        if line.startswith("GMRESULT "):
            return json.loads(line[len("GMRESULT "):])
    return None


def load(run_dir):
    rows = json.load(open(os.path.join(run_dir, "rows.json")))
    progress = [json.loads(line) for line in open(os.path.join(run_dir, "progress.jsonl")) if line.strip()]
    receipts = {}
    rdir = os.path.join(run_dir, "receipts")
    for name in sorted(os.listdir(rdir)):
        if name.endswith(".json.gz"):
            receipts[name[:-len(".json.gz")]] = json.load(gzip.open(os.path.join(rdir, name)))
    return rows, progress, receipts


def sign_test_p(k_pred, k_rev):
    n = k_pred + k_rev
    if n == 0:
        return 1.0
    k = min(k_pred, k_rev)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def recompute(rows):
    by = {(r["template"], r["variant"], r["arm"]): r for r in rows}
    res = {k: (v.get("result") if v.get("error") is None else None) for k, v in by.items()}
    missing = sum(1 for t in TEMPLATES for v in VARIANTS for a in ARMS if res.get((t, v, a)) is None)

    def fixed(t, v):
        off, on = res.get((t, v, "off")), res.get((t, v, "on"))
        return off is not None and on is not None and off["breaks"] >= 1 and on["breaks"] == 0

    outputs_changed = sum(1 for t in TEMPLATES for v in VARIANTS
                          if res.get((t, v, "off")) and res.get((t, v, "on"))
                          and res[(t, v, "off")]["out_hash"] != res[(t, v, "on")]["out_hash"])
    pred = sum(1 for t in TEMPLATES if fixed(t, "inline") and not fixed(t, "param"))
    rev = sum(1 for t in TEMPLATES if fixed(t, "param") and not fixed(t, "inline"))
    both = sum(1 for t in TEMPLATES if fixed(t, "param") and fixed(t, "inline"))
    inline_not_fixed = sum(1 for t in TEMPLATES if not fixed(t, "inline"))
    if missing or outputs_changed or inline_not_fixed > 2:
        verdict = "inconclusive"
    elif pred >= 10:
        verdict = "supported"
    elif both <= 2 and pred <= 2:
        verdict = "not supported"
    else:
        verdict = "inconclusive"
    # descriptive counts reported in the stage notes
    desc = {
        "param_off3_on3": sum(1 for t in TEMPLATES if res.get((t, "param", "off")) and res.get((t, "param", "on"))
                              and res[(t, "param", "off")]["breaks"] == 3 and res[(t, "param", "on")]["breaks"] == 3),
        "inline_branch0_fixed": sum(1 for t in TEMPLATES if t % 2 == 0 and fixed(t, "inline")),
        "inline_branch1_fixed": sum(1 for t in TEMPLATES if t % 2 == 1 and fixed(t, "inline")),
        "inline_branch0_unfixed_ids": [t for t in TEMPLATES if t % 2 == 0 and not fixed(t, "inline")],
    }
    summary = {"pairs": len(TEMPLATES), "missing": missing, "outputs_changed": outputs_changed,
               "inline_control_not_fixed": inline_not_fixed, "discordant_predicted": pred,
               "discordant_reverse": rev, "sign_test_p": round(sign_test_p(pred, rev), 4), "verdict": verdict}
    return summary, desc


def check(rows, progress, receipts, summary_file=None):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    keys = [(r.get("template"), r.get("variant"), r.get("arm")) for r in rows]
    expected = [(t, v, a) for t in TEMPLATES for v in VARIANTS for a in ARMS]
    add("membership: 48 rows, each (template, variant, arm) exactly once",
        sorted(keys, key=str) == sorted(expected, key=str) and len(keys) == len(set(keys)) == 48,
        f"{len(keys)} rows, {len(set(keys))} unique, expected 48")
    add("order: rows follow the protocol loop order (template, inline/param, off/on)", keys == expected)
    add("split: template ids are 0 to 11; the std dev template is absent",
        {k[0] for k in keys} == set(TEMPLATES), f"ids {sorted({k[0] for k in keys}, key=str)}")
    add("progress.jsonl equals rows.json row for row", progress == rows,
        f"{len(progress)} progress lines vs {len(rows)} rows")
    bad_receipt = []
    for r in rows:
        name = f"t{r['template']:02d}-{r['variant']}-{r['arm']}" if isinstance(r.get("template"), int) else "?"
        rec = receipts.get(name)
        if rec is None or gmresult(rec.get("stdout")) != r.get("result") or rec.get("returncode") != r.get("returncode") \
                or "jaclang" not in " ".join(rec.get("cmd", [])):
            bad_receipt.append(name)
    add("every row equals the GMRESULT line parsed from its own receipt", not bad_receipt and len(receipts) == 48,
        f"{len(receipts)} receipts; mismatched: {bad_receipt[:6]}")
    bad_id = [k for k, r in zip(keys, rows) if r.get("result") and r["result"]["breaks"] != r["result"]["graphs"] - 1]
    add("identity: breaks = graphs - 1 on every row", not bad_id, f"violations {bad_id[:6]}")
    bad_hash = [k for k, r in zip(keys, rows) if r.get("result") and not (
        isinstance(r["result"].get("out_hash"), str) and len(r["result"]["out_hash"]) == 16
        and all(c in "0123456789abcdef" for c in r["result"]["out_hash"]))]
    add("output fingerprints are 16 hex characters", not bad_hash, f"bad {bad_hash[:6]}")
    by = {k: r for k, r in zip(keys, rows)}
    cross = [t for t in TEMPLATES if len({by[(t, v, a)]["result"]["out_hash"] for v in VARIANTS for a in ARMS
                                         if by.get((t, v, a)) and by[(t, v, a)].get("result")}) > 1]
    add("same output fingerprint across all 4 calls of a template (same function, same input)", not cross,
        f"templates differing {cross}")
    summary, desc = recompute(rows)
    if summary_file is not None:
        add("recomputed summary equals results/extension-summary.json", summary == summary_file,
            json.dumps(summary, sort_keys=True))
    add("reported: param form 3 breaks off and 3 on in 12 of 12", desc["param_off3_on3"] == 12, str(desc["param_off3_on3"]))
    add("reported: inline (x*2, x-1) fixed in 5 of 6, template 8 (norm) not fixed",
        desc["inline_branch0_fixed"] == 5 and desc["inline_branch0_unfixed_ids"] == [8], json.dumps(desc))
    add("reported: inline (relu, tanh) fixed in 0 of 6", desc["inline_branch1_fixed"] == 0, str(desc["inline_branch1_fixed"]))
    return checks, summary, desc


def corruptions(rows, progress, receipts, summary_file):
    tests = []

    def rejected(mut_rows):
        c, _, _ = check(mut_rows, progress, receipts, summary_file)
        return not all(x["ok"] for x in c)

    r = copy.deepcopy(rows)
    r[0], r[1] = r[1], r[0]
    tests.append({"name": "reorder: swap rows 0 and 1", "rejected": rejected(r)})
    r = copy.deepcopy(rows)
    r[3]["result"]["breaks"] = 0
    tests.append({"name": "score change: t00 param on breaks 3 to 0", "rejected": rejected(r)})
    r = copy.deepcopy(rows)
    r[3]["result"]["breaks"], r[3]["result"]["graphs"] = 0, 1
    tests.append({"name": "score change keeping breaks = graphs - 1", "rejected": rejected(r)})
    r = copy.deepcopy(rows)
    r[5]["result"]["out_hash"] = "0" * 16
    tests.append({"name": "output fingerprint change on one row", "rejected": rejected(r)})
    r = copy.deepcopy(rows)[:-1]
    tests.append({"name": "membership: drop the last row", "rejected": rejected(r)})
    r = copy.deepcopy(rows)
    r[-1] = copy.deepcopy(r[0])
    tests.append({"name": "membership: replace last row with a duplicate of row 0", "rejected": rejected(r)})
    r = copy.deepcopy(rows)
    r[2]["arm"], r[3]["arm"] = "on", "off"
    tests.append({"name": "label flip: swap arm labels of t00 param", "rejected": rejected(r)})
    r = copy.deepcopy(rows)
    r[0]["variant"], r[2]["variant"] = "param", "inline"
    tests.append({"name": "label flip: swap variant labels of t00 off rows", "rejected": rejected(r)})
    return tests


def main():
    args = sys.argv[1:]
    run_dir = os.path.join(PKG, "results", "extension")
    out = os.path.join(PKG, "results", "extension-validation.json")
    if "--rows" in args:
        run_dir, out = os.path.abspath(args[args.index("--rows") + 1]), None
    if "--out" in args:
        out = os.path.join(PKG, args[args.index("--out") + 1])
    rows, progress, receipts = load(run_dir)
    summary_path = os.path.join(PKG, "results", "extension-summary.json")
    summary_file = json.load(open(summary_path)) if out else None
    checks, summary, desc = check(rows, progress, receipts, summary_file)
    if out is None:
        print(json.dumps({"checks_ok": all(c["ok"] for c in checks), "summary": summary, "descriptive": desc}, indent=1))
        return
    seal = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    broken = [p for p, h in seal["files"].items() if sha256(os.path.join(PKG, p)) != h]
    checks.append({"name": "seal: every file in results/freeze.json still matches its SHA-256",
                   "ok": not broken, "detail": f"{len(seal['files'])} files, broken {broken}"})
    tests = corruptions(rows, progress, receipts, summary_file)
    inputs = {os.path.relpath(p, PKG): sha256(p) for p in (
        os.path.join(run_dir, "rows.json"), os.path.join(run_dir, "progress.jsonl"), summary_path,
        os.path.join(PKG, "results", "freeze.json"), os.path.join(PKG, "PROTOCOL.md"))}
    rdir = os.path.join(run_dir, "receipts")
    inputs["results/extension/receipts/*"] = hashlib.sha256(
        "".join(sha256(os.path.join(rdir, n)) for n in sorted(os.listdir(rdir))).encode()).hexdigest()
    rec = {"validator": "validate/validate_extension.py", "inputs": inputs,
           "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
           "checks": checks, "corruption_tests": tests,
           "recomputed": {"primary_endpoint": summary["discordant_predicted"], **summary, "descriptive": desc}}
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"passed": rec["passed"], "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "not_rejected": [t["name"] for t in tests if not t["rejected"]]}, indent=1))


if __name__ == "__main__":
    main()
