# Substance

## What an expert learns

On 12 small generated programs, GraphMend's [Where] rule fixed the inline data-dependent conditional in only 5 of 12 cases (0 of 6 with relu and tanh branches), so the planned test of predicates passed as parameters is inconclusive, though in the 5 working pairs the parameter form kept all its breaks.

## Strongest objection

The positive control failed on 7 of 12 templates, so the experiment mostly measures which generated program shapes [Where] matches, not how it treats parameters. The templates are not drawn from the paper's 27 models, the [Where] skips were not diagnosed, and 5 supporting pairs are too few to separate a parameter effect from a pattern-matching gap.

## Auditor verdict

Accept. The finding is narrow and the primary test is inconclusive, but every number traces to a validated, rerun record, and the package says plainly that the positive control failed on 7 of 12 templates. The one concrete thing an expert gets is a scope observation: on these generated programs [Where] did not fire with relu and tanh branches (0 of 6) or on the norm predicate. Not thin enough to park, because the reproduction row (t5-small, 3 to 0) and the control failure are both checked and stated with denominators.
