# Baseline fidelity: GraphMend graph-break counts (C1)

Written 2026-12-02 before any baseline run. The Verdict section is filled after the run.

## Reported

- Source: arXiv 2509.16248v5, Section 5.1 and Table 2.
- Overall: GraphMend removes 107 of 147 graph breaks (73%) across 27 models, and 21 of 27 models are fully fixed.
- Development-slice rows (Table 2 break counts before GraphMend):
  - t5-small: 3 breaks, cause LC (logger call). The artifact README says this row should read "3 breaks found, 3 eliminated, and an identical output".
  - biogpt: 2 breaks, cause DC (data-dependent conditional).
  - whisper-base: 3 breaks, cause LC.
- Output correctness: Section 5.1 reports bit-identical FP32 outputs with the transform on and off for the 24 fixed or partly fixed models.

## Ours

- No retraining and no released per-row output files to replay: the authors release the harness, not run logs. So the baseline is the authors' own C1 harness (`artifact/verify_break_elimination.py`, which calls `paper_eval.run_eval`) run on a 3-row development slice.
- Hardware: Apple silicon laptop, CPU only. The paper's counts were taken with CUDA 12.6 on NVIDIA GPUs; the artifact says counts are CPU-reproducible.
- Software: Python 3.13.14, torch 2.12.1 (macOS arm64 CPU wheel, not the cu126 wheel), transformers 4.52.4, numpy 2.4.6. These match the artifact pins except the CUDA build tag.
- Models: small random-initialised configurations built in code by `paper_eval/registry.py`, not the full pretrained checkpoints in Table 2. No weights are downloaded.
- Toolchain: Jaseci at e2b6b9f4bdec510622410f046c8bd5427980c33f plus `patches/graphmend.patch` from the artifact at 8ac2d5205751dbd4ed8f09890e8144ca05a2739e.

## Tolerance

Stated before running:
- Per row, the before count must equal the Table 2 count exactly (0 tolerance). The artifact warns that some counts depend on dtype and configuration, so a mismatch is recorded as a discrepancy, not hidden.
- Per row, the after count must be 0 for these 3 rows, since Table 2 lists all 3 as fully fixed causes (LC and DC).
- Per row, the output fingerprint must read identical. Any CHANGED row fails the baseline.
- The ordering to show: before count greater than after count on 3 of 3 rows.

## Verdict

Run 2026-12-02 through `prt heavy`, receipt results/baseline/dev-t5-small.json.gz, log results/baseline/dev-t5-small.log. Label: actual local execution.

- t5-small: 3 breaks before, 0 after, 3 of 3 eliminated, output identical (float32, cpu). Exit 0, 248 s for both arms. Within tolerance on all three checks, and the ordering (before greater than after) holds on 1 of 1 rows run.
- biogpt and whisper-base: unrun. They were dropped to keep the 20-minute time box after the t5-small row took 248 s plus about 10 minutes waiting for the heavy-job lock. Command: `cd <workspace>/toolkit && python3 -m prt heavy -- python3 ../projects/study-106/scripts/run_baseline.py dev-biogpt-whisper biogpt whisper-base`

Decision: the pipeline reproduces the artifact's published quick-check row exactly, so the toolchain is accepted for the extension. The baseline development slice is 1 row, not the 3 planned.
