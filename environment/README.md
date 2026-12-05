# Environment setup on a fresh machine

Needs uv, git and network access to PyPI, GitHub and codeload.github.com. No Docker and no GPU.

1. From this directory: `uv sync --frozen`. This installs Python 3.13 and the locked packages into `.venv`.
2. From the package root: `git clone https://github.com/savini98/CGO_AE_GraphMend work/CGO_AE_GraphMend`, then `git -C work/CGO_AE_GraphMend checkout 8ac2d5205751dbd4ed8f09890e8144ca05a2739e`.
3. `cd work/CGO_AE_GraphMend && git submodule update --init --depth 1 jaseci`. It must land on e2b6b9f4bdec510622410f046c8bd5427980c33f.
4. `PYTHON=<package>/environment/.venv/bin/python bash scripts/setup.sh`. This applies the GraphMend patch and fetches the typeshed stubs.
5. Check: `<package>/environment/.venv/bin/python -m pytest -q tests` from the package root.

Run heavy steps through `cd <toolkit> && python3 -m prt heavy -- <command>`.
