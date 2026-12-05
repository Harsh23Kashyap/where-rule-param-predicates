import os
import sys

import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "scripts"))

from src import templates  # noqa: E402
import analyze_extension as ax  # noqa: E402
import run_extension as rx  # noqa: E402


def _module(src):
    ns = {}
    exec(compile(src, "<gen>", "exec"), ns)
    return ns["M"]().eval()


def test_cohort_is_12_and_excludes_dev():
    cohort = templates.evaluation_cohort()
    assert len(cohort) == 12
    assert [c[0] for c in cohort] == list(range(12))
    assert templates.DEV_TEMPLATE[0] not in {c[1] for c in cohort}


def test_pair_forms_compute_the_same_function():
    for _, pred, br in templates.evaluation_cohort():
        for seed in range(3):
            torch.manual_seed(seed)
            x = torch.randn(4, 8)
            a = _module(templates.program("inline", pred, br))(x)
            b = _module(templates.program("param", pred, br))(x)
            assert torch.equal(a, b)


def test_preflight_refuses_without_seal_and_existing_output(tmp_path):
    out = tmp_path / "extension"
    out.mkdir()
    problems = rx.preflight(str(tmp_path), str(out))
    assert any("no seal" in p for p in problems)
    assert any("refusing to overwrite" in p for p in problems)


def _rows(pattern):
    rows = []
    for t, (bi_on, bp_on) in enumerate(pattern):
        for variant, on in (("inline", bi_on), ("param", bp_on)):
            rows.append({"template": t, "variant": variant, "arm": "off",
                         "result": {"breaks": 1, "out_hash": "h"}})
            rows.append({"template": t, "variant": variant, "arm": "on",
                         "result": {"breaks": on, "out_hash": "h"}})
    return rows


def test_analysis_verdicts():
    assert ax.summarize(_rows([(0, 1)] * 12))["verdict"] == "supported"
    assert ax.summarize(_rows([(0, 0)] * 12))["verdict"] == "not supported (tie)"
    assert ax.summarize(_rows([(1, 1)] * 12))["verdict"] == "inconclusive"
    assert ax.summarize(_rows([(0, 1)] * 6 + [(0, 0)] * 6))["verdict"] == "inconclusive"


def test_sign_test():
    assert abs(ax.binom_two_sided(12, 12) - 2 / 4096) < 1e-12
    assert ax.binom_two_sided(3, 6) == 1.0
