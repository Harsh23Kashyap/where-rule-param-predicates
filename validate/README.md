# validate

- validate_extension.py: separate validator. Reads only the saved rows, progress log, receipts, freeze.json and the summary, recomputes every number and runs 8 planted corruptions. `--out <file>` writes the report elsewhere.
- compare_rerun.py: compares a rerun directory with the sealed run and writes results/rerun.json once; it refuses to overwrite it.
