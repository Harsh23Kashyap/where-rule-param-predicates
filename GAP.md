# Gap analysis: GraphMend (arXiv 2509.16248v5)

## Demonstrated

- GraphMend is a source-level pass in the Jac compiler. It rewrites three graph-break patterns before TorchDynamo traces the code: validation guards ([Trap]), data-dependent conditionals ([Where], selecting with torch.where) and print or logger calls ([Defer]).
- Data: 27 Hugging Face models with graph breaks, out of 195 screened (top 100 trending, top 30 by downloads, 65 random).
- Result (Section 5.1, Table 2): 107 of 147 breaks removed (73%); 21 of 27 models fully fixed, 3 partly fixed, 3 unfixed. Outputs of the 24 fixed or partly fixed models are reported bit-identical in FP32 with the transform on and off.
- Assumptions: a rule fires only when its legality conditions hold (Table 1). For [Where], both branches must give tensors of the same shape and dtype, neither may be None, and the region must have no side effects. A predicate counts as data-dependent when it applies a Torch operation that depends on tensor contents, or when use-def analysis traces it back to one. Function parameters are not assumed data-dependent.
- GPU latency results (2x to 26x cold start, 1.05x to 1.39x steady state) are reported but are out of scope here.

## Reproducible here

- The break counts (claim C1) and the output-equality check, through the authors' MIT harness on CPU with small random-initialised model configurations. The development slice is 3 rows: t5-small, biogpt and whisper-base.
- Not reproducible here: GPU latency and throughput (claim C3, needs an NVIDIA GPU), and the 6 rows that need network downloads or remote code.

## Weakness

- The evaluation measures fix rate on breaks as they occur in 27 real models. It does not test how the analysis behaves when the same break is written in a different but equivalent way.
- The stated rule "function parameters are not assumed data-dependent" suggests a concrete blind spot: a data-dependent predicate computed by the caller and passed into a helper method as an argument may not be tagged, so the break would stay. The paper does not measure this; how often it occurs in real model code is also not measured.
- The output-equality evidence is empirical on the evaluated workloads, as the paper itself says.

## Prior work

- The paper's own limitation section names `tensor.item()` calls and dynamic-shape operators as unfixed. It does not discuss inter-procedural predicates.
- No search was run at quick depth for later work that tests this.
- The closest prior work met in the reading is TorchDynamo itself (PyTorch 2), whose graph-break behaviour GraphMend targets; the related-work page was only skimmed, so no claim is made about what it covers.

## Outcomes

- Useful: on matched program pairs, the inline form is fixed and the parameter-passed form is not, in at least 10 of 12 pairs. That locates a specific, nameable limit of the analysis.
- Tie: both forms are fixed (or both not) in at least 10 of 12 pairs. That says the analysis handles the parameter case, and the weakness above does not hold.
- Failure (inconclusive): the inline control is not fixed in more than 2 of 12 pairs, or any transformed program changes its output. Then the test setup, not the hypothesis, is what failed.
