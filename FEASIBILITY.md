# Feasibility and environment

Checked 2026-12-02 on macOS 26.7.3 arm64 (Apple silicon, CPU only).

## Tools

- uv 0.11.31 (Homebrew), CPython 3.13.14 fetched by uv.
- Python packages, pinned in environment/pyproject.toml and locked in environment/uv.lock (52 packages resolved): torch 2.12.1, torchvision 0.27.1, numpy 2.4.6, transformers 4.52.4, pytest 8.4.2. torch is the macOS arm64 CPU wheel from PyPI, not the paper's cu126 build.

## Install commands actually used

```
cd environment && uv lock --python 3.13 && uv sync --frozen
cp -R <cache>/repos/CGO_AE_GraphMend work/
cd work/CGO_AE_GraphMend && git submodule update --init --depth 1 jaseci
PYTHON=../../environment/.venv/bin/python bash scripts/setup.sh
```

The setup script was read in full before it ran. It checks the Jaseci pin, applies patches/graphmend.patch with `git apply`, and fetches the typeshed stdlib stubs at a pinned commit, verifying a SHA-256 before extraction. It compiles nothing native.

## Pinned inputs

| Input | Revision | sha256 |
|---|---|---|
| GraphMend artifact | 8ac2d5205751dbd4ed8f09890e8144ca05a2739e | patch file f8875b84f399b5d1c9db920c406806d1c82c8e5a686f86349bc243dd188ea631 |
| Jaseci submodule (MIT, "Copyright (c) 2020 Jason Mars") | e2b6b9f4bdec510622410f046c8bd5427980c33f | git commit hash |
| typeshed stdlib stubs | bbbf7530a987e59c8458127351cacad2e57f04bf | decompressed tarball 12a5c11ff52e55c6089605370ce693b47220ee7eb385ed07d3c8377a43c0d2cb (verified by the fetch script) |
| environment/uv.lock | this package | 1052abefcd9a2012cece75c71901278c297cc2babedc2cc66b4b8bd0b286bc1c |

## Preflight results

- `import torch, transformers, numpy` in the venv: 2.12.1, 4.52.4, 2.4.6 (pass).
- setup.sh: submodule at the pinned commit (verified), patch applied, typeshed fetched (744 files).
- tests/test_extension.py: 5 of 5 passed.
- Disk: venv 626 MB, work tree 80 MB, under the 3 GB package limit.
- Baseline timing: see BASELINE_FIDELITY.md.
