"""Run the authors' C1 harness on the development slice and keep a gzip receipt."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

WORK = os.path.join(PKG, "work", "CGO_AE_GraphMend")
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")


def main(rows, tag):
    receipt = os.path.join(PKG, "results", "baseline", f"{tag}.json.gz")
    env = {"PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", ""), "PYTHON": PY,
           "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"}
    rec = integrity.run_with_receipt(["bash", "artifact/run_break_analysis.sh", "--c1", *rows],
                                     receipt, cwd=WORK, timeout=1800, env=env)
    with integrity.open_new(os.path.join(PKG, "results", "baseline", f"{tag}.log")) as f:
        f.write(rec["stdout"] + "\n--- stderr ---\n" + rec["stderr"])
    print(rec["stdout"][-3000:])
    print("returncode", rec["returncode"], "seconds", rec["seconds"])


if __name__ == "__main__":
    main(sys.argv[2:], sys.argv[1])
