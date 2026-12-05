"""Primary endpoint from results/extension/rows.json (see PROTOCOL.md, Analysis plan)."""
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def fixed(rows, tid, variant):
    by = {r["arm"]: r for r in rows if r["template"] == tid and r["variant"] == variant}
    off, on = by.get("off"), by.get("on")
    if not off or not on or not off["result"] or not on["result"]:
        return None, None
    o, n = off["result"], on["result"]
    return (o["breaks"] >= 1 and n["breaks"] == 0), (o["out_hash"] == n["out_hash"])


def binom_two_sided(k, n):
    """Exact two-sided sign test p-value at p = 0.5."""
    tail = sum(math.comb(n, i) for i in range(0, min(k, n - k) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def summarize(rows):
    tids = sorted({r["template"] for r in rows})
    pairs, changed, missing = [], 0, 0
    for t in tids:
        fi, si = fixed(rows, t, "inline")
        fp, sp = fixed(rows, t, "param")
        if fi is None or fp is None:
            missing += 1
            continue
        changed += (not si) + (not sp)
        pairs.append((t, fi, fp))
    predicted = sum(1 for _, fi, fp in pairs if fi and not fp)
    reverse = sum(1 for _, fi, fp in pairs if fp and not fi)
    control_fail = sum(1 for _, fi, _ in pairs if not fi)
    n_disc = predicted + reverse
    if missing or changed or control_fail > 2:
        verdict = "inconclusive"
    elif predicted >= 10:
        verdict = "supported"
    elif n_disc <= 2:
        verdict = "not supported (tie)"
    else:
        verdict = "inconclusive"
    return {"pairs": len(pairs), "missing": missing, "outputs_changed": changed,
            "inline_control_not_fixed": control_fail, "discordant_predicted": predicted,
            "discordant_reverse": reverse,
            "sign_test_p": binom_two_sided(predicted, n_disc) if n_disc else None,
            "verdict": verdict}


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "extension", "rows.json")
    print(json.dumps(summarize(json.load(open(path))), indent=1))
