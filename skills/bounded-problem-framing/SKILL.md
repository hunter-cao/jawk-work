---
name: bounded-problem-framing
description: "Explicit levels: L1 / 局部核查, L2 / 深入研究, L3 / 决策推演, L4 / 实证验证 when attached to a bounded-problem-framing invocation. MUST also use before diagnosing failures, degradation, repeated errors, instruction noncompliance, disputed causes, or competing problem definitions that change action, including read-only analysis. Without a level, preserve the existing workflow. Excludes ordinary explanations and clearly specified changes unless explicitly invoked or a diagnosis trigger applies."
---

# Bounded Problem Framing

Treat problem framing as a finite decision process. The goal is not to produce several perspectives or a guaranteed aha moment. Determine whether the stated problem exists, which working explanation best survives available evidence, what cannot be optimized simultaneously, and what action follows. A valid result may be that the problem is misframed, not material, unresolved, or governed by a human value choice.

This Skill is separate from `independent-framing`. Do not invoke that Skill inside this workflow unless the user explicitly requested both. Preserve its files and behavior.

## Explicit depth triggers

Every invocation of this Skill must carry an explicit level (L1-L4, or the exact
Chinese name): either attached by the user, or inferred by the Agent from the
problem's own complexity and stated explicitly at the start of the call. These are explicit research contracts, not inferred importance scores.
Mentioning the words in a quotation, example, or discussion is not an invocation.

| Trigger | Equivalent trigger | Minimum work | Default scope boundary |
| --- | --- | --- | --- |
| `/bounded-problem-framing L1` | `/bounded-problem-framing 局部核查` | Inspect the current object, direct context, and primary evidence; consult official material where needed. Explain the local finding, uncertainty, and direct effects of any suggestion. | Do not proactively expand into general mechanisms, alternative strategies, rollout consequences, or experiments. |
| `/bounded-problem-framing L2` | `/bounded-problem-framing 深入研究` | Systematically investigate the specified claim using primary literature, inspectable cases, competing explanations, counterexamples, and applicability limits. Check local records for local claims. Follow relevant new evidence beyond the initially enumerated angles. | Do not turn research into an adoption decision or implementation. Absence of an immediate action is not a reason to reduce research. |
| `/bounded-problem-framing L3` | `/bounded-problem-framing 决策推演` | Include relevant L2 evidence, the current baseline, viable alternatives, affected parties, and real historical positive and negative cases. Trace adoption and generalization consequences: benefits, costs, false triggers, missed triggers, maintenance burden, scope limits, and reversal conditions. Narrow an unacceptable recommendation. | Do not label counterfactual reasoning as an observed result, or run interventions merely because they could test the recommendation. |
| `/bounded-problem-framing L4` | `/bounded-problem-framing 实证验证` | Include relevant L3 work and actual discriminating validation. Directly run a necessary, informative POC or comparison when authorized; define baseline and competing predictions first, then revise, narrow, or withdraw the recommendation from observed results. | Do not equate POC success with production readiness, or expand into deployment, a complete product, or ongoing maintenance. Do not manufacture a POC when existing observations suffice. |

- An explicit level takes precedence over inferred depth. Do not reclassify from
  sentence length, imperative wording, or whether implementation is imminent.
- A level applies to the current research object and its follow-up questions.
  Do not automatically carry it to a new object or treat it as a session default.
- No default level exists (owner ruling 2026-10-05). If the user did not attach
  one, the Agent infers a level from the problem's impact surface — never from
  phrasing, length, or form — and states it explicitly before starting:
  L1 for bounded local verification; L2 for multi-source investigation of a
  claim; L3 when the answer changes an irreversible or costly action (product
  direction, responsibility boundaries, production cutover) — including when
  the Agent itself is about to PROPOSE such an action (self-initiate L3 before
  submitting major recommendations); L4 when competing hypotheses admit a safe,
  authorized, discriminating probe, however short the prompt is. Never run
  silently, and never fall back to an unstated full/default workflow.
- Budgets are separate, optional limits, for example `L3, at most 30 minutes`.
  Exhaustion means report unmet obligations and unresolved claims, not downgrade
  silently or declare the requested level complete. Research budgets do not add
  external-write or production authority.
- Levels define minimum responsibilities, not exhaustive angle lists or required
  source counts. Reuse verified, still-applicable evidence. Report a material
  consequence discovered outside the scope, but do not silently expand the study.

### Apply the workflow at the selected level

These level-specific rules qualify the general workflow below and the validation
reference. Preserve truthfulness and the external-evidence gate at every level.

- L1 may form and check competing explanations locally, without launching parallel
  routes. Freeze a bounded local finding or uncertainty; if a broader causal claim
  needs research outside L1, leave it unresolved rather than asserting it.
- **Mandatory isolated subagent routes for L2/L3/L4 (Owner ruling 2026-11-26)**:
  For ANY L2, L3, or L4 invocation (research, option evaluation, architecture
  review, or multi-cause diagnosis), the parent Agent **MUST dispatch 2–4 fresh,
  isolated subagents in parallel** with distinct decision-reversal contracts —
  single-thread self-reasoning (`subagents=0`) is strictly forbidden. If subagent
  dispatch is unavailable in the current runtime, stop immediately and report the
  blocker in `## 缺口`; never silently downgrade to single-thread research.
- L2 uses the hypothesis and validation phases for the research question itself.
  A claim or mechanism is material when it changes the answer, its evidential
  status, or applicability, even if it changes no immediate action. State research
  conclusions and gaps instead of inventing an adoption decision. Do not import
  L3 rollout analysis or L4 experiments as mandatory L2 work.
- L3 uses the full workflow and includes the consequence analysis in its contract.
  Historical cases must be traceable; distinguish illustrative examples from real
  cases and counterfactual coverage from measured execution reliability.
- L4 includes the necessary authorized validation in the single bounded validation
  round. Do not stop at proposing a POC when its execution is required and already
  authorized. If decisive validation is unavailable, report L4 as incomplete.
- For explicit levels, stop when the selected contract is met, its validation round
  is complete, or a budget/authority limit is reached; report any unmet obligation.
  An unchanged action alone does not end an unfinished research contract.

## Mandatory entry gate

Execute this workflow before any divergent action (owner ruling 2026-10-05).
Divergent means every input that is not a direct convergent execution: causal
investigation (why a task, system, or workflow failed, degraded, repeatedly went
wrong, or departed from instructions), challenges to a prior causal explanation,
competing problem definitions that could change the action, responsibility, or
decision boundary — and equally any discussion-type, investigation-type,
exploratory, comparative, evaluative, review, or assessment input, whether or not
a failure is involved. Read-only analysis is included. Explicit invocation also
requires this workflow. Do not wait for a Skill mention when an implicit trigger
applies.

Requests such as "analyze why this session degraded", "why does this keep
failing?", and "that is the result, not the cause" trigger this gate. Calling the
request an explanation, review, or debugging task does not exempt causal diagnosis.
Having logs, a reproducible failure, or a plausible explanation does not establish
the cause or make the diagnosis a closed task.

Only convergent actions are exempt (owner ruling 2026-10-05): direct
implementation of a clearly specified change with a stable verifier, execution of
an already-frozen plan or probe, and routine verification runs. Ordinary concept
explanations and summaries of already verified causes also proceed directly.
Brainstorming and open-ended discussion are NOT exempt — they are divergent and
must gate through this Skill. Before code changes, also execute this workflow if
either the problem or required action is unclear. Do not recursively restart it
for routine choices inside an already frozen model.

Announce use, execute the applicable hypothesis and validation phases below, and
freeze a working model, conditional set, or abstention before recommending a remedy
or implementing one. Reading this file, naming the Skill, or presenting several
opinions without its evidence checks does not count as execution. Direct evidence
can bound the validation work as specified below; it does not waive this entry gate.

## Step 0: Model the need explicitly (owner ruling 2026-10-05)

Before responding to ANY prompt — convergent or divergent — model it explicitly,
however briefly, before any tool use or answer:

1. **What is being expressed**: parse the prompt itself — what each sentence
   and each loaded word claims, requests, corrects, or presupposes. Stay on
   the text; do not psychoanalyze the user beyond what the wording and context
   license.
2. **Why this expression, here and now**: read the message as a situated
   reaction to accumulated work history (not an atomic command), using that
   history strictly to interpret WHICH dissatisfaction or need the words carry.
   A mid-exploration criticism does not necessarily reject the route; it may
   instead ask why the route needed this much exploration, or why a mature
   solution was re-derived from scratch.
3. **How to respond**: choose the response shape; this is where the level
   inference below belongs. Need inference itself deserves real effort.

Step 0 is semantic modeling of the prompt, NOT self-reflection. When the
owner's expression calls for examining the Agent's own work quality, do not
reflect inside Step 0: reflection is a separate action, delegated to OTHER
Agents using competing hypotheses and this Skill's bounded method (owner
ruling 2026-10-05: self-reflection by the same Agent is proven ineffective).

## Authority boundary

Identify the permitted evidence, research time, experiment cost, customer or production data boundary, and external-write authority. Default to read-only research and local, reversible probes with public, synthetic, or de-identified material. External writes, paid resources, restricted data, account changes, production access, or communication with third parties require specific authorization.

## Enforce the external-evidence gate

Do not resolve an externally testable problem from Agent reasoning alone. When a working conclusion depends on documented existence beyond the supplied case, general causality, prevalence, a known failure mode, or the relative merits of an architecture or operating model, and the permitted primary material does not already establish it, one external evidence round is mandatory. Index and investigate relevant public literature, official documentation or technical reports, standards, public experiments, and independently inspectable cases before committing. Local existence and materiality still require permitted local observations; public evidence cannot substitute for them.

The evidence round must satisfy all of these requirements:

- preserve a manifest of the permitted local material and the public sources actually inspected;
- compare two to four genuinely competing mechanisms when that many remain plausible;
- for every material mechanism (action-changing, or answer-changing within an explicit research contract), find at least one source that supports its prediction and one counterexample, failure case, boundary condition, or source that weakens it;
- prefer primary and independently inspectable sources over commentary, summaries, vendor claims, or search-result snippets;
- record a claim ledger linking each material claim to its source, whether it supports or weakens the claim, and the limits of the inference;
- distinguish evidence that a mechanism can occur from evidence that it occurs materially in the user's organization or case;
- mark a claim `unresolved` when the only support is Agent analysis, route agreement, analogy, or a thought experiment.

Hypothesis formation may remain search-free to avoid anchoring all routes on the same literature. The parent must then run the external evidence round before adopting a general or causal model. If the user forbids external research, the sources are inaccessible, or the bounded search produces no independent evidence, retain the affected claims as unverified hypotheses, give a conditional answer, or abstain. Do not silently lower the evidence standard and freeze a strong conclusion.

## Define one decision situation

The common object is not merely the topic named in the latest question. Describe the decision situation using:

- the user's original wording and the action currently pending;
- settled commitments and the single problem-definition layer still open;
- relevant prior corrections, rejected attempts, anomalies, timing, and stated constraints;
- the actors who receive benefits, bear costs, decide, or can block action;
- the complete manifest of available primary material and verified observations.

Treat the act and timing of asking as task evidence, not permission to psychoanalyze the user. Any explanation of why the question is being asked now must be labeled as a falsifiable hypothesis and tied to observable wording, history, or decision pressure.

Do not move more than one level above the stated problem in a run. Reopen a higher-level commitment only when direct evidence shows a contradiction, missing authority, or inability to serve the stated purpose.

## Use a finite control horizon

Use up to three phases: independent hypothesis formation, one bounded validation round when the external-evidence gate applies, then commitment and freeze. Validation may be omitted only when permitted direct evidence already determines the action and the result makes no unsupported general, causal, prevalence, or architecture claim. All delegation originates from the parent Agent. Route and validation subagents must not delegate further.

### 1. Form competing problem hypotheses

Start enough fresh, isolated routes to represent the genuinely different actions still plausible, usually two to four. Give every route the same decision situation, source universe, authority boundary, and original user wording. Do not give them the parent's preferred explanation or another route's output.

Construct entrances around different **decision-reversal contracts**, not merely different academic lenses. Hidden labels should still leave routes distinguishable by what evidence would reverse their action and what they refuse to optimize.

Before dispatch, state each proposed entrance's provisional default action and smallest reversal observation. If two entrances have the same action and reversal condition, or differ only in abstraction level or vocabulary, merge or redesign them. When the material contains a credible alternative model that would produce a different action, let one route enter through that model instead of making every route list it as the same secondary competitor. Routes remain free to abandon their entrance when the evidence does not support it; this gate prevents duplicate searches, not natural convergence.

Each route should reason freely but reach a clear position on:

- what observable phenomenon requires explanation, if any;
- a task-grounded hypothesis for why the question matters now;
- its problem thesis and strongest nearby competing explanation;
- which observations are diagnostic and which are currently background noise;
- what legitimate objectives cannot all be preserved under this frame;
- who receives the benefit, who bears the cost, and who owns the choice;
- the smallest new observation that would reverse its recommended action;
- what would show that its apparent tension is fabricated or immaterial.

Every route may conclude that no material problem exists, the problem belongs elsewhere, the stated issue is a symptom, or current evidence cannot distinguish the hypotheses. Do not manufacture conflict or require a single root cause.

Wait for all routes before comparing them. Same-model agreement is correlated judgment, not factual validation.

### 2. Run at most one bounded validation round

Select unresolved claims whose truth would change the action or the answer, evidential status, or applicability required by an explicit research contract. Do not validate every interesting statement outside that scope. Translate each selected dispute into a neutral comparison among a leading hypothesis, its strongest competitor, and a no-problem or misframed alternative where plausible.

Read [validation-routing.md](references/validation-routing.md) before delegating research or running a probe. Use primary local evidence first for local existence and materiality. When the external-evidence gate applies, systematically search the public evidence universe and meet its coverage and claim-ledger requirements; local-first does not mean local-only. External knowledge can establish mechanism plausibility, comparative predictions, boundary conditions, or known failure signatures, but cannot by itself prove that this organization has a material problem. A synthetic experiment can test capability or causal sensitivity, but cannot establish local prevalence, business loss, or authority.

Validation agents may retrieve sources, inspect permitted records, compare timelines or cases, calculate from existing data, search for counterexamples, or run safe reversible experiments. They must report negative and ambiguous results and may not create new meta-problem branches. Do not run a second validation round merely because the first did not produce a winner.

A thought experiment, route consensus, or another Agent's judgment may sharpen a prediction but does not count as validation. A Safe Probe counts only when it has predefined inputs, a baseline, competing predictions, an actual observed result, and stated limits on extrapolation.

### 3. Commit and freeze

After validation, enter one of these states:

- adopt one working problem model;
- retain a small conditional set because different observable conditions imply different actions;
- conclude that the stated problem is not established or is misframed;
- abstain because decisive evidence is unavailable or too costly;
- expose a value or risk choice that evidence cannot decide and return it to the authorized person.

Freeze the selected framing when action or a Probe begins. New Agent interpretations, repeated agreement, or more elegant explanations do not reopen it. Reopen only when external observations materially violate its predictions, a binding constraint changes, or new authority changes the decision boundary. The evidence required to reopen should be stronger than the evidence used to select among initially plausible frames.

## Establish reality without overstating causality

Keep four questions separate:

1. **Existence:** Is there a repeated or consequential deviation from an appropriate baseline?
2. **Mechanism:** Does one explanation predict the observations better than a credible competitor?
3. **Materiality:** Does the condition create enough loss, risk, delay, foregone value, or decision pressure to matter?
4. **Tension:** Which legitimate objectives, actors, time horizons, or resource claims cannot be jointly satisfied, and where does the cost land?

A problem can be real before its mechanism is known. A plausible mechanism does not prove local materiality. A disagreement is not a structural tension unless choices transfer cost, constrain another objective, or create a consequence under action or inaction.

## Synthesize for decision, not coverage

Brief each route's problem definition, evidence path, sacrifice, reversal condition, and conclusion before comparing them. Do not begin with shared themes.

Then state:

- what problem is established, not established, or still conditional;
- why the current wording is accurate, incomplete, or misleading;
- the direct observations and validation results supporting that judgment;
- the public-source manifest and claim ledger when the external-evidence gate applied;
- the binding tradeoff, cost bearer, and decision owner;
- the strongest surviving alternative and what remains unknown;
- the working action, reversible learning step, or reason to abstain;
- the external evidence that would justify reopening the frame.

Use confident language only for verified observations and implications they actually support. Present abductive explanations as working models. Do not turn novelty, depth of vocabulary, or route consensus into evidence.

### 双轨表达（专业术语 + 场景化大白话对照）

向使用者呈报需阅读或审核的问题界定、竞争假设对比与冻结结论时，在每个核心结论段落下方紧跟一段紧扣当前场景现写的 `> **大白话**：...`；行内涉及项目核心底层关键词时以源码与既有权威文档为准核准，按 **`原词（贴合本轮场景的大白话）`** 保留且不得写错混用，文末（`## 缺口` 之前）附精简 `## 本轮涉及核心原词速查`（`原词 | 本轮场景大白话 | 本轮作用`）。

## Stop before meta-recognition runs away

Stop when the action is determined across surviving frames, the single validation round is complete, remaining evidence requires new authority or disproportionate cost, or the residual difference is a human preference. Do not recursively ask what lies behind every explanation.

The success condition is a bounded model that changes or conditions action, or a conclusion with evidence and limits that fulfills the explicit research contract, not the deepest available interpretation. Once the model is frozen, learn from external observations rather than further self-generated reframing.
