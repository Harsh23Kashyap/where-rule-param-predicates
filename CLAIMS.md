# Claims

Every sentence and number intended for the site or the email, with its evidence label and evidence files. Machine-readable copy: claims.json.

## C1

The result is inconclusive: 5 of 12 matched pairs went in the predicted direction against a registered bar of 10, and 0 of 12 went in reverse (sign test p = 0.0625).

- Label: actual local execution
- Evidence: results/extension-summary.json#/discordant_predicted, results/extension-summary.json#/discordant_reverse, results/extension-summary.json#/sign_test_p, results/extension-summary.json#/verdict
- Display values: 5, 12, 10, 0, 0.0625

## C2

7 of 12 inline controls were not fixed by GraphMend, where the protocol allowed at most 2.

- Label: actual local execution
- Evidence: results/extension-summary.json#/inline_control_not_fixed, PROTOCOL.md
- Display values: 7, 12, 2

## C3

With the (x * 2, x - 1) branches the inline form went from 1 break to 0 in 5 of 6 templates; template 8 (norm) stayed at 1.

- Label: actual local execution
- Evidence: results/extension/rows.json, results/extension-validation.json#/recomputed
- Display values: 1, 0, 5, 6, 8

## C4

With the (torch.relu(x), torch.tanh(x)) branches the inline form reached 0 breaks in 0 of 6 templates.

- Label: actual local execution
- Evidence: results/extension/rows.json, results/extension-validation.json#/recomputed
- Display values: 0, 6

## C5

The parameter form had 3 breaks with GraphMend off and 3 with it on, in 12 of 12 templates.

- Label: actual local execution
- Evidence: results/extension/rows.json, results/extension-validation.json#/recomputed
- Display values: 3, 12

## C6

Output fingerprints changed between arms in 0 of 24 pairs, and 0 of 48 calls were missing.

- Label: actual local execution
- Evidence: results/extension-summary.json#/outputs_changed, results/extension-summary.json#/missing
- Display values: 0, 24, 48

## C7

On t5-small the authors' C1 harness read 3 breaks before GraphMend and 0 after, with identical output.

- Label: actual local execution
- Evidence: results/baseline/dev-t5-small.json.gz, BASELINE_FIDELITY.md
- Display values: 3, 0

## C8

A separate validator passed 13 of 13 checks and rejected 8 of 8 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed, results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests
- Display values: 13, 8

## C9

A clean rerun matched the original on 48 of 48 rows with 0 differences.

- Label: clean rerun
- Evidence: results/rerun.json#/matched, results/rerun.json#/rows_compared, results/rerun.json#/differences
- Display values: 48, 0

## C10

The test programs are 12 generated templates (6 predicates times 2 branch pairs), not the paper's 27 models.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/freeze.json
- Display values: 12, 6, 2, 27

## Not claimed

- The paper's overall figures (107 of 147 breaks removed, 21 of 27 models fully fixed) are cited from arXiv 2509.16248v5 and are not claims of this package.
- Nothing here says [Where] fails on parameter predicates in general: the control failed, so the primary result is inconclusive.
