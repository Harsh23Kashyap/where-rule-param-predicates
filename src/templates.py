"""Matched program pairs for the inter-procedural predicate test.

Each template has one data-dependent conditional. The inline form computes the
predicate in the branching method; the param form computes it in the caller and
passes it to a helper as an argument.
"""

PREDICATES = (
    "x.sum() > 0",
    "x.mean() > 0.1",
    "x.max() > 1.0",
    "(x > 0).any()",
    "x.norm() > 2.0",
    "x.min() < -1.0",
)

BRANCHES = (
    ("x * 2", "x - 1"),
    ("torch.relu(x)", "torch.tanh(x)"),
)

DEV_TEMPLATE = ("x.std() > 0.5", ("x * 3", "x + 2"))

INLINE = """\
import torch


class M(torch.nn.Module):
    def forward(self, x):
        if {pred}:
            y = {a}
        else:
            y = {b}
        return y + 1
"""

PARAM = """\
import torch


class M(torch.nn.Module):
    def _select(self, x, c):
        if c:
            y = {a}
        else:
            y = {b}
        return y

    def forward(self, x):
        c = {pred}
        return self._select(x, c) + 1
"""

VARIANTS = ("inline", "param")


def evaluation_cohort():
    """The 12 sealed templates as (template_id, predicate, (a, b))."""
    out = []
    for i, (pred, br) in enumerate((p, b) for p in PREDICATES for b in BRANCHES):
        out.append((i, pred, br))
    return out


def program(variant, pred, branches):
    a, b = branches
    body = INLINE if variant == "inline" else PARAM
    return body.format(pred=pred, a=a, b=b)
