# Protocol: does GraphMend fix a data-dependent conditional whose predicate arrives as a parameter?

## Status at registration

UNRUN; locally frozen. Registered 2026-12-02. Nothing in the evaluation cohort has been run. The seal in results/freeze.json covers this file, the runner, the analysis script, the program templates, the tests and the lockfile.

## Question

GraphMend's [Where] rule removes graph breaks caused by data-dependent conditionals. Does it still remove the break when the predicate is computed by the caller and passed into the branching method as an argument?

## Hypothesis

The analysis tags a predicate as data-dependent only through a Torch operation on tensor contents or a use-def chain back to one, and it does not assume function parameters are data-dependent (paper Section 4). A parameter has no in-function definition to trace, so [Where] should not fire. Prediction: in at least 10 of 12 matched pairs the inline form reaches 0 breaks with GraphMend on and the parameter form keeps at least 1.

## Data

Generated programs only; no datasets or weights. `src/templates.py` builds each program from a predicate and a pair of branch expressions. `src/harness_tail.py` appends a counting backend (breaks = FX graphs minus 1) and a SHA-256 output fingerprint. Input: `torch.randn(4, 8)` after `torch.manual_seed(0)`.

## Evaluation cohort

- Rule fixed now: the 12 templates from `evaluation_cohort()`, which are 6 predicates (sum, mean, max, any, norm, min) times 2 branch pairs, template ids 0 to 11.
- Development slice used before the seal: none of the extension programs were run. `DEV_TEMPLATE` (a std predicate) is set aside for debugging and is not part of the cohort. The baseline development slice was 1 model row of the authors' harness (t5-small), run to check the pipeline.
- Cohort size: 12 is the smallest size at which the supported threshold (n minus 2 discordant pairs) gives a 95% Clopper-Pearson lower bound above 0.5 for the predicted-direction rate: 10 of 12 gives 0.516, 9 of 11 gives 0.482.

## Methods

For each template, each form (inline, param) and each arm (GraphMend off, on), `scripts/run_extension.py` writes a fresh directory with `entry.py` and a `jac.toml` that differs between arms only in `graphmend` and `graphmend_claim_imports`. It then runs `python -m jaclang run entry.py` with the patched Jaseci toolchain. That gives 48 calls, each with a gzip receipt. Toolchain: Jaseci e2b6b9f4bdec510622410f046c8bd5427980c33f plus the artifact patch at 8ac2d5205751dbd4ed8f09890e8144ca05a2739e; torch 2.12.1, transformers 4.52.4, Python 3.13.14 (environment/uv.lock).

Mechanism check: the inline form of each pair is the positive control for [Where]. If GraphMend does not fix the inline form, the parameter-form result says nothing about parameters.

## Control

The inline form of the same template, run on the same toolchain with the same input. It differs from the parameter form only in where the predicate is computed, which is the most closely matched comparison available.

## Primary endpoint

Per pair, "fixed" means breaks with GraphMend off are at least 1 and with GraphMend on are 0. The endpoint is the count of pairs where the inline form is fixed and the parameter form is not, out of 12. Numerical target: at least 10 of 12.

## Analysis plan

- Independent unit: the template pair. No clustering beyond the shared predicate across 2 branch pairs, which is reported but not modelled at this size.
- Test: exact two-sided sign test on discordant pairs at p = 0.5. Minimum detectable effect: with 10 of 10 discordant pairs in one direction, p = 0.002.
- Discordant-pair floor: at least 10 discordant pairs for "supported".
- Tie: at most 2 discordant pairs with both forms fixed, read as "not supported". This is the equivalence margin.
- Inconclusive: any missing row, any output fingerprint that differs between arms, more than 2 inline controls not fixed, or any count between the two thresholds.
- Seeds: one fixed seed (0); the counts are structural and do not depend on the seed.
- Script: `scripts/analyze_extension.py`.
- Discriminating-power check, done before the seal: the baseline showed the paper's ordering (3 breaks before, 0 after) on 1 of 1 development rows, so the counting backend can separate a fixed from an unfixed program. Each pair outcome is binary and exact, so the resolution limit is the cohort size: at 12 pairs the supported threshold of 10 gives a 95% Clopper-Pearson lower bound of 0.516 and a sign-test p of 0.002. The design was not changed.

## Secondary measures

- Per-row output equality between arms.
- Wall-clock seconds per call, from the receipts.
- Per predicate, whether both branch pairs agree.

## Costs

48 CPU calls of `jac run`. The cost per call is not measured. The baseline t5-small row took 248 s for its two arms on a cold compile cache, and these programs are far smaller. Estimate, not measured: under 60 minutes in total, through `prt heavy`.

## Rerun tolerance

A clean rerun must reproduce every break count exactly and every output fingerprint exactly. Counts come from code structure, so any difference is a failure to investigate, not noise.

## Failure handling

- A call that times out (900 s) or prints no GMRESULT is kept in progress.jsonl and its receipt, and makes the pair missing, so the run is inconclusive.
- Fixes go in AMENDMENT-1.md and a new results directory. results/extension/ is never overwritten; the runner refuses to start if it exists or if the seal is broken.

## Validation scope

- Covers: 12 synthetic single-conditional modules on CPU with this toolchain commit.
- Does not cover: real model code, GPU runs, other Jaseci commits, predicates passed through more than one call level, or how often the pattern occurs in the 27 paper models.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- Analysis: `./environment/.venv/bin/python ./scripts/analyze_extension.py`
- A novelty search for later work on inter-procedural graph-break repair.
