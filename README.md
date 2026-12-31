# GraphMend's [Where] rule and predicates passed as parameters

[Study website](https://harsh23kashyap.github.io/where-rule-param-predicates/)

A small study of GraphMend (arXiv 2509.16248v5, accepted at CGO 2027), a source transformation in the Jac compiler that removes PyTorch 2 FX graph breaks before `torch.compile` runs. We reproduced one row of the authors' break analysis, then ran one registered test of our own.

## The question

GraphMend's [Where] rule rewrites a data-dependent `if` into a `torch.where` so that Dynamo does not break the graph. Does the rule still fire when the predicate is computed by the caller and passed in as a function parameter, instead of written inline?

## The finding

Inconclusive. The registered prediction needed at least 10 of 12 matched pairs where the inline form reaches 0 breaks and the parameter form keeps at least 1. We got 5 of 12, with 0 of 12 in the reverse direction (sign test p = 0.0625 on 5 discordant pairs).

The control beside it: the inline form of each template is the positive control, and 7 of 12 inline controls were not fixed, where the protocol allowed at most 2. With the (x * 2, x - 1) branches the inline form went from 1 break to 0 in 5 of 6 templates; with the (torch.relu(x), torch.tanh(x)) branches it reached 0 in 0 of 6. The parameter form had 3 breaks with GraphMend off and 3 with it on, in 12 of 12 templates. Output fingerprints changed between arms in 0 of 24 pairs.

Main limit: the test programs are 12 small generated templates (6 predicates times 2 branch pairs), not the paper's 27 models, so the inline failures describe our templates, not the paper's benchmark.

## What was reproduced, extended and built

- Reproduced: the authors' C1 harness on t5-small read 3 breaks before GraphMend and 0 after, with identical output (1 row; biogpt and whisper-base were not run).
- Extended and measured: 48 calls (12 templates, inline and parameter forms, GraphMend off and on), run once under a sealed protocol (PROTOCOL.md, hashes in results/freeze.json).
- Checked: a separate validator passed 13 of 13 checks and rejected 8 of 8 planted corruptions; a clean rerun matched 48 of 48 rows with 0 differences.
- Built: a static site (website/) that shows each of the 12 programs, its two forms and their break counts, with an export of any comparison.

## How to run

All commands run from this folder. Needs uv, git, Node.js with npm, and network access for the first setup. CPU only, no Docker.

- Environment: `cd environment && uv sync --frozen`, then follow environment/README.md to fetch the artifact at 8ac2d52 and its Jaseci submodule at e2b6b9f into environment/CGO_AE_GraphMend, and link it: `ln -s ../environment/CGO_AE_GraphMend work/CGO_AE_GraphMend`.
- Tests: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests`
- Validator on the saved run: `python3 -B validate/validate_extension.py --out "$(mktemp -d)/extension-validation.json"`
- Clean rerun: `env PYTHONDONTWRITEBYTECODE=1 environment/.venv/bin/python scripts/rerun_clean.py results/rerun-new --shared-home`, then `python3 validate/compare_rerun.py results/rerun-new` (it refuses to overwrite an existing results/rerun.json; move that file aside first).
- Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (binds 127.0.0.1).

## Evidence labels

Results are `actual local execution` on an Apple silicon laptop with CPU torch 2.12.1. The validator is `separately implemented local validation`; the rerun is `clean rerun`; the site is `locally QA checked` (41 of 41 checks); hosting is `awaiting deployment`.

## Limits

- 12 generated templates, not the paper's 27 models.
- Small random-initialised model configs and CPU torch 2.12.1, not the CUDA build the paper used.
- The baseline slice is 1 row, not the 3 planned.
- Why [Where] skips the relu and tanh branches and the norm predicate was not investigated.
- The novelty of the question was not searched.

## Licenses and credits

Our code is MIT (LICENSE). The GraphMend artifact (savini98/CGO_AE_GraphMend) and the Jaseci compiler (jaseci-labs/jaseci) are MIT; see THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

This study was done independently with AI assistance and is not affiliated with or endorsed by the paper's authors or the University of Michigan.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
