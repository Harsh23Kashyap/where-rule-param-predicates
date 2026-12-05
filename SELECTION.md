# Paper selection

Chosen paper: GraphMend: Code Transformations for Fixing Graph Breaks in PyTorch 2 (arXiv 2509.16248v5, accepted at CGO 2027).

Speed-first selection (1 Dec rule): I shortlisted 2 candidates and took the first that passed the feasibility gate. The bar was pip-installable code, public data, and a primary experiment that runs in under about 15 minutes on a CPU, so that the run plus a clean rerun fits in 30 minutes. Checked 2026-12-02.

## Candidate 1: MTP: A Meaning-Typed Language Abstraction for AI-Integrated Programming

- Venue and year: OOPSLA 2025. arXiv 2405.08965v6. Open access: https://arxiv.org/abs/2405.08965
- Authors: Jayanaka L. Dantanarayana, Yiping Kang, Kugesan Sivasothynathan, Christopher Clarke, Baichuan Li, Savini Kashmira, Krisztian Flautner, Lingjia Tang, Jason Mars. Jason Mars is the last author (9 of 9).
- Code: https://github.com/Jayanaka-98/mtllm-oopsla2025 at commit e9a638150a8832a92e2d954b012c814ce927d2b9. The repository has no LICENSE file. The runtime is on PyPI as mtllm 0.3.8, which is part of the Jaseci project.
- Data: 12 benchmark programs, stored inside the unlicensed repository.
- Feasibility gate:
  - authorship: pass
  - access: pass (arXiv)
  - artifact: fail for public reuse (no license)
  - data: part of the unlicensed artifact
  - compute fit: fail. The README lists an "OpenAI API Key" as required for the evaluation benchmarks, and the benchmark sources call GPT models. Paid APIs are not allowed. Running the suite on a small local model would change the measured quantity, which is accuracy on GPT models.
  - scale: not reached
  - Result: FAIL
- Substance scores: not scored (failed the gate).

## Candidate 2: GraphMend: Code Transformations for Fixing Graph Breaks in PyTorch 2

- Venue and year: accepted at CGO 2027. arXiv 2509.16248v5. Open access: https://arxiv.org/abs/2509.16248
- Authors and affiliations (from the arXiv source):
  - Savini Kashmira (University of Michigan)
  - Jayanaka L. Dantanarayana (University of Michigan)
  - Thamirawaran Sathiyalogeswaran (Jaseci Labs)
  - Krisztian Flautner (University of Michigan)
  - Lingjia Tang (University of Michigan)
  - Jason Mars (University of Michigan), last author (6 of 6)
- Code: https://github.com/savini98/CGO_AE_GraphMend at commit 8ac2d5205751dbd4ed8f09890e8144ca05a2739e. MIT License (LICENSE file read: "MIT License, Copyright (c) 2026 GraphMend Authors").
  - The compiler is a patch (patches/graphmend.patch) to the Jaseci submodule pinned at e2b6b9f4bdec510622410f046c8bd5427980c33f (https://github.com/jaseci-labs/jaseci).
  - The Jaseci license is not yet read. The next stage must read jaseci/LICENSE once the submodule is fetched.
- Data: the C1 harness builds small random-initialised model configurations from the transformers library (for example, a T5 with d_model 64 and 2 layers) and downloads no weights. Six rows need the network or trust_remote_code and are off by default (the NETWORK_MODELS set in paper_eval/registry.py). The transformers library is Apache 2.0.
- Feasibility gate:
  - authorship: pass
  - access: pass (arXiv)
  - artifact: pass (MIT). There is a documented non-Docker route, `bash scripts/setup.sh`, which applies the patch to pure-Python Jac compiler source with nothing native to compile.
  - data: pass (configurations are generated in code)
  - compute fit: pass with conditions:
    - Claim C1 (graph breaks before and after, plus an output-equality check) and claim C2 (fullgraph capture) run on CPU.
    - The README says the one-model check takes "a few minutes".
    - My estimate is under 15 minutes for the offline small-config rows, but this is not measured.
    - Pins: Python 3.13, torch==2.12.1, transformers==4.52.4, numpy==2.4.6, torchvision==0.27.1.
  - scale: graph-break counts are a property of the model's code, not of its size. The registry says shared-code rows such as t5-base and t5-3b reuse the t5-small build, so the count effect shows at a tiny configuration.
  - Excluded:
    - claim C3 (GPU cold-start and steady-state latency), which is a GPU wall-clock timing study
    - the Docker route
  - Result: PASS for C1 and C2 at small-config scale
- Substance scores (out of 100): 75
  - scientific value: 22 of 30
  - centrality: 22 of 25. Mars is last author, and the paper builds on the Jaseci and Jac work from his group.
  - headroom: 13 of 20. The 40 breaks the paper leaves unfixed out of 147 (`tensor.item()` calls and dynamic-shape operators) are a clear target to measure.
  - scale invariance: 13 of 15
  - application and fit: 5 of 10
- Risks for the next stage:
  - fetching the pinned Jaseci commit (the shallow fetch may fall back to a full clone)
  - Python 3.13 and torch 2.12.1 wheels for macOS arm64 are not yet checked

## Why the winner won

Candidate 1 fails the gate: its evaluation needs paid OpenAI calls, and its artifact has no license. Candidate 2 passes. It has an MIT artifact, a pip-installable pure-Python compiler, and generated data. Its primary result is a CPU count result: 107 of 147 graph breaks removed, and 21 of 27 models fully fixed. Selected: GraphMend.
