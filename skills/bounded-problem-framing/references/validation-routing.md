# Validation Routing

Read this reference after independent routes have returned whenever the external-evidence gate applies or a factual disagreement could change the next action. Agreement among routes does not waive the gate.

Apply the explicit level contract in SKILL.md when selected. L1 can perform local
checks without delegated routes. For L2-L4, a material claim can change the answer,
its evidential status, or applicability without changing an immediate action.
Do not require adoption analysis at L2 or experiments below L4 solely because this
reference lists those methods. At L4, execute necessary, discriminating validation
within existing authority rather than ending with an unexecuted POC proposal.

## Select the claim to test

Classify the disputed claim before choosing a method:

- **Existence:** whether the stated phenomenon occurs beyond noise or an unsuitable baseline.
- **Mechanism:** whether one causal or generative explanation fits better than a competitor.
- **Materiality:** whether the observed condition produces a consequential cost, risk, delay, or foregone value.
- **Tension:** whether legitimate objectives or actors actually compete for a constrained resource, decision, or time horizon.

Test claims that can change the working model, action, or the answer required by the explicit research contract. Leave unrelated interesting claims outside the investigation.

External research is mandatory when a material claim concerns documented existence beyond the supplied case, general causality, prevalence, a known failure mode, or architecture or operating-model superiority and the permitted primary material does not already establish it. Do not interpret the one-round limit as permission to skip public evidence or to replace it with Agent opinions. Claims about local existence or materiality require permitted local observations and remain unresolved when those observations are unavailable.

## Write a neutral validation brief

Do not ask a validator to prove a route. State:

- leading hypothesis, strongest competitor, and a no-problem or misframed alternative when plausible;
- distinct predictions each would produce;
- primary sources or observations available to inspect;
- the smallest query, comparison, calculation, or experiment that could separate them;
- how each possible result would change the action or research conclusion;
- cost, time, data, safety, and authorization limits.

Bad: `Find evidence that repeated delays are caused by scope creep.`

Better: `Compare scope expansion, estimation error, and an isolated delay. Inspect scope and deadline changes across the permitted project history. Report observations that support or weaken each explanation and how the result changes the next action.`

## Choose the evidence route

Prefer the cheapest direct evidence with enough discriminating power:

1. **Existing primary records:** timelines, source documents, logs, transactions, decisions, revisions, or observed outcomes.
2. **Within-case comparison:** before/after states, exceptions, repeated episodes, blocked versus unblocked work, or cohorts under different conditions.
3. **External direct sources:** official documentation, research, standards, prices, or documented cases. Use these to test plausibility and boundary conditions, not to assert local prevalence.
4. **Safe Probe:** a local, reversible experiment with public, synthetic, or de-identified data. Predefine inputs, competing predictions, baseline, result-to-action mapping, and limits on extrapolation.
5. **Human evidence:** ask a small, discriminating question of the person who owns the fact. Do not ask them to choose the diagnosis or technical solution.

Do not substitute more Agent opinions for independent evidence. Do not average validator conclusions.

## Meet the public-research coverage floor

When the external-evidence gate applies, use a bounded but broad search across the relevant public evidence universe rather than accepting the first confirming source. Within the single validation round:

- inspect primary research, official technical material or standards, public experiments, and independently inspectable cases where they exist;
- cover every material competing mechanism, not only the leading route;
- obtain at least one supporting source and one counterexample, failure case, boundary condition, or weakening source for each such mechanism;
- search explicitly for negative results and cases where the proposed mechanism did not predict the outcome;
- record the queries or source-discovery paths used, the sources inspected, and material gaps in coverage;
- reject search-result snippets, uncited summaries, repeated copies of one source, and Agent-generated prose as independent evidence.

This is a coverage floor, not a source-counting exercise. Prefer fewer direct, inspectable sources with diagnostic value over many derivative mentions. If a source class does not exist or cannot be accessed within the authorized budget, record that gap and narrow or abstain from the affected conclusion.

## Keep delegation bounded

All validators are dispatched by the parent Agent after the framing routes finish. Validators must not spawn subagents, redesign the problem, or start another validation wave. They may identify a newly observed fact, but the parent records it for a later externally triggered cycle unless it directly resolves the current comparison.

When a tool call, calculation, or source inspection is sufficient, the parent may perform it directly instead of delegating.

## Record the result

For each tested claim, preserve:

- direct observations and their provenance;
- what was inferred rather than observed;
- which hypothesis was strengthened, weakened, falsified, or left unresolved;
- sample, baseline, environment, and important limitations;
- consequence for the action or research conclusion;
- what cannot be generalized to the real system.

Maintain a compact claim ledger with one row per material claim: `claim | source or observation | supports/weakens | scope and limitation | action or research consequence`. Also preserve a source manifest that distinguishes permitted local material from public external material.

Use `supported`, `weakened`, `falsified`, or `unresolved` as epistemic states, not probability theater. `Supported` requires at least one independent observation or inspectable source; Agent reasoning, agreement among routes, analogy, and thought experiments alone remain `unresolved`. A useful negative result may justify no action, a narrower claim, or abstention.

## Respect authorization

Reading public sources and permitted local material is normally safe. Obtain specific authorization before using restricted or non-de-identified data, querying customer production systems, creating paid resources, changing accounts or permissions, writing to an external system, sending messages, or running an intervention that affects real people or operations.
