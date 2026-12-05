# Data and licenses

- Our code (src/, scripts/, tests/, validate/, website/ source and build scripts): MIT, see LICENSE.
- GraphMend artifact, savini98/CGO_AE_GraphMend at 8ac2d5205751dbd4ed8f09890e8144ca05a2739e: MIT. Fetched by environment/README.md, not copied into website/.
- Jaseci compiler, jaseci-labs/jaseci at e2b6b9f4bdec510622410f046c8bd5427980c33f (submodule of the artifact): MIT, "Copyright (c) 2020 Jason Mars".
- Python packages pinned in environment/uv.lock (torch 2.12.1 CPU, transformers 4.52.4, numpy 2.4.6 and their dependencies): each under its own license, installed by uv, not redistributed here.
- Model configs: the runs use small random-initialised configs built by the artifact harness; no pretrained weights are stored in this package.
- Data in results/: produced by our own runs (actual local execution), released under MIT with the code.
- Paper: GraphMend, arXiv 2509.16248v5. Cited, not redistributed.
- Site build tools: Vite (MIT) and TypeScript (Apache-2.0), dev dependencies only.
