# UI spec: GraphMend and predicates passed as parameters

## Audience and job

A compiler or ML systems researcher who knows PyTorch 2 and TorchDynamo. In one screen they should see the question, what the paper showed, what we found and why the result is inconclusive. Below that they pick one of the 12 test programs, read its source, see the break counts with GraphMend off and on, compare it with a second program and export the evidence.

## Direction

- Product: an independent check of one GraphMend rewrite rule on 12 small generated programs.
- Character: exact, patient, a little dry.
- World: a compiler trace listing. TORCH_LOGS output on a terminal printout, where a forward pass is split into captured graphs at each break.
- Moment: the break rail, drawn from the rows themselves.
- Signature: the break rail. One forward pass drawn as a horizontal rail; each captured FX graph is a solid moss segment and each graph break is a cut with a small notch. Two rails per form, GraphMend off above and on below, so a fixed break shows as a cut that closes.

## Type pairing

Seravek headings and labels, Charter text, Menlo for source listings, break counts and hashes (system stacks, no downloaded fonts). Weights 400 and 500 only, sentence case, tabular figures for counts.

## Palette with contrast

One warm graphite ramp, one moss accent. Light: page #f6f6f3, raised #ffffff, text #1f2320 (14.7:1 on page), secondary #464b45 (8.2:1), muted #5c615a (5.9:1), accent #47721c (5.3:1 on page, 5.7:1 on raised), hairline #1f2320 at 10%. Dark: page #161816, raised #1e211e, text #e6e8e3, secondary #b9bdb6, muted #9ea39b, accent #9cc26a. Every pair is listed in palette.json and checked by `prt contrast`. The break notch uses the text colour, not a second hue, so the accent marks only captured graphs and the selected program.

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48. Cards 20 padding, page edges 24 on phone and 32 on desktop. Section gaps 48, heading to its content 8.

## Layout archetype

Trace listing split. First screen: question, paper result and our finding in a left column, beside one saved program (template 0, the first pair that fits the hypothesis) as a source listing with its two break rails. Then the paper half beside our half under headings that name their own setting. Then a program bench: program list, form switch, evidence sheet, compare picker, step-through and export. Then one measured chart: breaks after GraphMend for all 12 programs, inline and parameter forms side by side. Then closed disclosures for methods, limits, evidence, sources and licences.

## Signature visualisation

The break rail, as above. Width is fixed per rail; segments = graphs, cuts = breaks, read from rows.json through data.json. No animation on the rail itself.

## Control states

Buttons and the select are 44px tall, radius 8, hairline border. Hover is a surface step inside `@media (hover: hover)`. Focus is a 3px ring in the text colour. Selected program row: raised surface, accent left rule 4px, `aria-pressed` or `aria-current`. Disabled export only while data is loading.

## Motion

One user-started step-through of the 12 programs, one per 1.2 s, finite (stops at the last), pausable, paused when the tab is hidden. Under reduced motion the play button is hidden and the list stays. No entrance animation, no looping motion.

## Copy tone

Plain, specific, with denominators. No exclamation marks, no hype, labels without trailing periods. Every number in the page comes from claims.json or from the validated rows projected into data.json.

## References used

1. TORCH_LOGS graph_breaks output from PyTorch 2: the idea of the forward pass as a sequence of graphs split at breaks, which became the rail.
2. GraphMend paper, Table 1 (rule legality conditions): the decision to show source next to counts, since [Where] matches on source shape.
3. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e): one bright element, quiet chrome, one accent per chart, audit list used for the review.
4. The /ui skill self-check: reading measure capped at 72ch, visible focus, no emoji icons, render at two widths.
