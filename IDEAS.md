# Extension ideas

## Candidates

1. Inter-procedural predicate test. Write matched pairs of small nn.Module programs with one data-dependent conditional each. In the inline form the predicate is computed inside the branching method; in the parameter form the caller computes it and passes it to a helper method as an argument. Measure whether GraphMend removes the break in each form. Cost: CPU only, minutes per pair.
2. Legality-boundary test for [Where]. Write conditionals that break one legality condition at a time (shape mismatch between branches, a None branch, a side effect in a branch) and check that GraphMend leaves each one unchanged and that no output changes. Cost: CPU only.
3. Rule attribution on the development slice. Count which rule fired per removed break using the markers the compiler leaves (`__gm_cond_`, `__jac_log_emit__`, `__jac_tensor_eq_assert__`) and check it against the cause column of Table 2. Cost: one extra dump per row.

Only 3 candidates are listed; the quick-depth card asks for at least 2.

## Novelty check

- Not searched (quick depth).
- Closest paper met in the reading: the GraphMend paper itself (arXiv 2509.16248v5), whose limitation section lists `tensor.item()` calls and dynamic-shape operators but not parameter-passed predicates.

## Chosen hypothesis

Candidate 1.

- Mechanism: the analysis tags a predicate as data-dependent only when it applies a Torch operation on tensor contents or traces back to one by use-def analysis, and it does not assume function parameters are data-dependent (Section 4). A predicate that arrives as a parameter therefore has no in-function definition to trace, so [Where] should not fire and the graph break should stay.
- Prediction: in at least 10 of 12 matched pairs, the inline form reaches 0 breaks with GraphMend on and the parameter form keeps at least 1 break.
- Outcomes that can be told apart:
  - supported: at least 10 of 12 pairs discordant in the predicted direction
  - not supported (tie): at most 2 of 12 pairs discordant, with both forms fixed
  - inconclusive: the inline control fails to reach 0 breaks in more than 2 of 12 pairs, or any program changes its output with GraphMend on
