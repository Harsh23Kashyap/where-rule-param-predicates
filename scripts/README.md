# scripts

- run_baseline.py: runs the authors' C1 break analysis for named models (`run_baseline.py <run name> <model> ...`).
- run_extension.py: the sealed 48-call extension run; writes results/extension/.
- analyze_extension.py: computes the primary endpoint and verdict from rows.json.
- rerun_clean.py: reruns all 48 calls into a new directory with no bytecode cache and a fresh HOME (`--shared-home` shares one fresh HOME across calls).

Run the heavy ones through `prt heavy`. They need the work/CGO_AE_GraphMend link to environment/CGO_AE_GraphMend.
