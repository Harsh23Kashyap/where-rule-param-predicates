# Findings: GraphMend and predicates passed as parameters

Paper: GraphMend (arXiv 2509.16248v5). Artifact: savini98/CGO_AE_GraphMend at 8ac2d52, with Jaseci at e2b6b9f. All results below are actual local execution on an Apple silicon laptop, CPU only.

## Primary result

Inconclusive. The question was whether GraphMend's [Where] rule still removes a graph break when the data-dependent predicate is computed by the caller and passed in as a parameter. The registered prediction needed at least 10 of 12 matched pairs where the inline form reaches 0 breaks and the parameter form keeps at least 1. We got 5 of 12, with 0 of 12 in the reverse direction (sign test p = 0.0625 on 5 discordant pairs).

## Control beside it

The inline form of each template is the positive control: if GraphMend does not fix it, the parameter result says nothing about parameters. 7 of 12 inline controls were not fixed, and the protocol allowed at most 2. That is why the verdict is inconclusive and not a confirmation.

- With the (x * 2, x - 1) branches, the inline form went from 1 break to 0 in 5 of 6 templates. Template 8 (norm predicate) stayed at 1.
- With the (torch.relu(x), torch.tanh(x)) branches, the inline form reached 0 in 0 of 6 templates.
- The parameter form had 3 breaks with GraphMend off and 3 with it on, in 12 of 12 templates.
- Output fingerprints changed between arms in 0 of 24 template and form pairs. Missing rows: 0 of 48 calls.

## Baseline

The authors' C1 harness on t5-small read 3 breaks before GraphMend and 0 after, with identical output. That matches the artifact README and Table 2 for that row. biogpt and whisper-base were not run.

## Checks

- A separate validator (validate/validate_extension.py) recomputed every summary number from the raw rows and receipts, passed 13 of 13 checks and rejected 8 of 8 planted corruptions.
- A clean rerun (fresh HOME shared across the rerun, no bytecode cache) matched the original on 48 of 48 rows, with 0 differences in return code, graph count, break count or output hash.

## What failed

The mechanism check failed: [Where] did not fire on most of our generated inline programs. In the 5 pairs where it did fire, the parameter form kept its breaks, which fits the hypothesis, but 5 is below the registered bar of 10. We did not investigate why [Where] skips the relu and tanh branches or the norm predicate.

## Limits

- The test programs are 12 small generated templates (6 predicates times 2 branch pairs), not the paper's 27 models. The inline failures show how our templates differ from the patterns the paper's models contain; they are not a measurement on the paper's benchmark.
- Small random-initialised model configs, CPU torch 2.12.1 instead of the CUDA build.
- The baseline slice is 1 row, not the 3 planned.
- The novelty of the question was not searched.

## Unrun

- Baseline rows biogpt and whisper-base: `cd <workspace>/toolkit && python3 -m prt heavy -- python3 ../projects/study-106/scripts/run_baseline.py dev-biogpt-whisper biogpt whisper-base`
- The stricter rerun with a fresh HOME per call, about 90 min: `cd <workspace>/toolkit && python3 -m prt heavy -- env PYTHONDONTWRITEBYTECODE=1 ./environment/.venv/bin/python ./scripts/rerun_clean.py results/rerun-3`
- Why [Where] does not fire on the relu and tanh branches or the norm predicate. This would need a protocol amendment.
