"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import project_data  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    shipped = json.load(open(DIST))
    fresh = project_data.build()
    problems = [f"field {k} differs from what results/ and claims.json give" for k in sorted(set(shipped) | set(fresh)) if shipped.get(k) != fresh.get(k)]
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(fresh['programs'])} programs, {len(fresh['claims'])} claims)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
