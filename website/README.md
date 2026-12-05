# website

Static site for this study. `npm ci && npm run build` projects the results into public/data.json (build/project_data.py) and builds dist/. `npm run check` rebuilds the projection and compares every field. `npm run preview` serves on 127.0.0.1. Set `SITE_BASE` at build time for a non-root host path. tools/check_export.py checks an exported comparison against the data.
