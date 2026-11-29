---
name: spec-driven-development
description: Creates full technical specs before coding and projects each non-trivial round into a concise Chinese incremental contract for human approval. Use for new projects, features, significant changes, ambiguous requirements, or multi-capability work that must remain traceable into TDD without forcing the product owner to audit the full technical specification.
---

# Spec-Driven Development

## Overview

Write a structured specification before writing any code. The full SDD specification is the technical source of truth between specification, TDD, planning, tasks, and implementation. It defines what is being built, why, how it behaves, and how completion will be verified. Code without a spec is guessing.

For every non-trivial round of work, also produce a short, human-readable Chinese incremental contract projected from the full SDD. The projection exists so the human can judge this round's change and consequences without rereading the product history or reconstructing meaning from technical modules. It supplements the SDD; it never replaces, shortens, or weakens the full SDD or its connection to TDD.

## When to Use

- Starting a new project or feature
- Requirements are ambiguous or incomplete
- The change touches multiple files or modules
- You're about to make an architectural decision
- The task would take more than 30 minutes to implement

**When NOT to use:** Single-line fixes, typo corrections, or changes where requirements are unambiguous and self-contained.

## The Gated Workflow

Spec-driven development has four technical phases, preceded by a scope check (Phase 0) that activates only when one request bundles several independently testable capabilities. After the full SDD is drafted and before planning begins, project it into a Chinese incremental contract for human review. Do not advance to the next phase until the current one is validated.

```
SPECIFY ──→ CHINESE INCREMENTAL CONTRACT ──→ PLAN ──→ TASKS ──→ IMPLEMENT
   │                    │                    │        │          │
   ▼                    ▼                    ▼        ▼          ▼
 technical       human reviews the        Human    Human      Human
 contract        change and impact        reviews  reviews    reviews
```

### Phase 0: Scope Check

Most requests describe one capability. If this one does, skip this phase and go straight to Specify — Phase 0 exists for the exception, not the rule, and it puts no hierarchy on single-capability features.

**Detection.** Decompose before specifying when a single requirement bundles several independently testable capabilities:

- The requirement names distinct capabilities with their own consumers or data (e.g. identity, billing, notifications, reporting)
- Acceptance criteria cluster into groups that could ship and be verified separately
- One capability could be cut or replaced without rewriting the others' requirements

**Propose a capability map before writing any spec.** Small and reviewable — a module table plus a build order, not a project plan:

```markdown
# Capability Map: [Initiative Name]

| Module id | Responsibility | Depends on |
|---|---|---|
| identity | Accounts, sessions, SSO | — |
| billing | Plans, invoices, payments | identity |
| notifications | Email and webhook fan-out | identity |
| reporting | Usage dashboards | billing, notifications |

Build order: identity → billing, notifications → reporting
```

- **Stable module ids.** Kebab-case, chosen once, never renamed mid-initiative. Specs, plans, and downstream commands select work by these ids instead of guessing which spec is active.
- **Dependency direction, no cycles.** Arrows point one way. If two modules each need the other, they are one module.
- **Interfaces live at the boundary.** The map records that `billing` depends on `identity`; the contract between them belongs in the provider module's spec (see `api-and-interface-design` for designing it).

**The map is a technical gate.** Check module boundaries, dependency direction, and build order before any module spec is written. A technical reviewer may inspect the raw map, but do not require the product owner to infer product consequences from it. Project every decision-relevant boundary or omission into the Chinese incremental contract before asking for product approval.

**Then recurse per module.** Run Specify → Plan → Tasks → Implement for each module in dependency order. Each module gets its own spec, scoped to that module's objective, boundaries, and success criteria. Save the technically validated map at the project root and each module's spec alongside it, named by module id (`SPEC-identity.md`, `SPEC-billing.md`) — the map, not filename guessing, is the index of what exists.

### Phase 1: Specify

For an existing project, start from the verified current baseline and prior approved decisions; do not ask the human to retell the product or reread its history. For a genuinely new project, start with a concise high-level vision. Ask only clarifying questions whose answers would materially change this round's behavior, consequences, or authorization.

**Surface material assumptions immediately.** Before writing any spec content, list only assumptions whose alternatives would materially change behavior, consequences, scope, or authorization:

```
ASSUMPTIONS I'M MAKING:
1. This is a web application (not native mobile)
2. Authentication uses session-based cookies (not JWT)
3. The database is PostgreSQL (based on existing Prisma schema)
4. We're targeting modern browsers only (no IE11)
→ Correct me now or I'll proceed with these.
```

Don't silently fill in ambiguous requirements. The spec's entire purpose is to surface misunderstandings *before* code gets written — assumptions are the most dangerous form of misunderstanding.

**Write a spec document covering these seven core areas:**

1. **Objective** — What are we building and why? Who is the user? What does success look like?

2. **Inputs / Outputs（输入输出声明，必填）** — Owner ruling 2026-10-20（「输入输出声明必须严格进到SDD合同中」，源于 L0 直读抽取事故：输入层换轨由实现细节携带、未经裁定，冻结后镀金成基线）。逐项声明：
   - **Input**：每一个读源——层/库/表或路径 + 键形态（例：L1 envelopes，键=material_hash）。多个读源逐个列。
   **Output**：每一个写靶——层/库/表或路径 + 键形态 + 幂等语义（重跑行为）。
   - **分层合法性**：输入/输出层的选型是裁定级决策（与帧口径同级）。偏离既有分层法（如消费者绕过上层直读底层——L1 可用时读 L0）必须在中文合同的「需要确认的决定」中显式呈裁；**不得由实现细节携带，不得以「上层暂不可用」为由自行下沉**。接口形状应使违规形态无法构造（参考信封法闸：写路径强制过 validate）。

3. **Commands** — Full executable commands with flags, not just tool names.
   ```
   Build: npm run build
   Test: npm test -- --coverage
   Lint: npm run lint --fix
   Dev: npm run dev
   ```

4. **Project Structure** — Where source code lives, where tests go, where docs belong.
   ```
   src/           → Application source code
   src/components → React components
   src/lib        → Shared utilities
   tests/         → Unit and integration tests
   e2e/           → End-to-end tests
   docs/          → Documentation
   ```

5. **Code Style** — One real code snippet showing your style beats three paragraphs describing it. Include naming conventions, formatting rules, and examples of good output.

6. **Testing Strategy** — What framework, where tests live, coverage expectations, which test levels for which concerns.

7. **Boundaries** — Three-tier system:
   - **Always do:** Run tests before commits, follow naming conventions, validate inputs
   - **Ask first:** Database schema changes, adding dependencies, changing CI config
   - **Never do:** Commit secrets, edit vendor directories, remove failing tests without approval

**Spec template:**

```markdown
# Spec: [Project/Feature Name]

## Objective
[What we're building and why. User stories or acceptance criteria.]
> **大白话**：[用人话说清要解决什么问题、做成什么样；涉及核心底层词保留「原词（大白话）」]

## Tech Stack
[Framework, language, key dependencies with versions]

## Commands
[Build, test, lint, dev — full commands]

## Project Structure
[Directory layout with descriptions]

## Inputs / Outputs（输入输出声明，必填）
[Owner 2026-10-20 裁定。Input: 每个读源的层/库/表/路径+键形态; Output: 每个写靶+键形态+幂等语义。输入输出层选型=裁定级决策, 偏离分层法必须显式呈裁, 不得由实现细节携带。]
> **大白话**：[用人话说清这轮从哪拿数据、往哪写结果、重跑会不会重复或覆盖；保留关键原词]

## Code Style
[Example snippet + key conventions]

## Testing Strategy
[Framework, test locations, coverage requirements, test levels]
> **大白话**：[用人话说清怎么验它真好了、要看哪些业务结果]

## Boundaries
- Always: [...]
- Ask first: [...]
- Never: [...]
> **大白话**：[哪些能直接干、哪些必须先问人、哪些绝对不能碰]

## Success Criteria
[How we'll know this is done — specific, testable conditions]
> **大白话**：[做到哪一步算真正交付]

## Open Questions
[Anything unresolved that needs human input]

## 本轮涉及核心原词速查
| 原词 | 大白话 | 本轮作用 |
| --- | --- | --- |
| `<原词>` | `<一句大白话>` | `<在本轮 SPEC 里承担什么角色>` |
```

**Reframe instructions as success criteria.** When receiving vague requirements, translate them into concrete conditions:

```
REQUIREMENT: "Make the dashboard faster"

REFRAMED SUCCESS CRITERIA:
- Dashboard LCP < 2.5s on 4G connection
- Initial data load completes in < 500ms
- No layout shift during load (CLS < 0.1)
→ Are these the right targets?
```

This lets you loop, retry, and problem-solve toward a clear goal rather than guessing what "faster" means.

### Human Review Projection: Chinese Incremental Contract

After drafting or updating the full SDD, produce a Chinese incremental contract for the current round. This document is a projection of the SDD for human judgment, not a second source of truth and not a replacement for the SDD. Keep the full SDD, capability map, interfaces, test strategy, and technical acceptance criteria intact so TDD and implementation can continue to trace to them.

Save the projection beside the affected SDD under a clear round-specific name unless the project defines another contract location. Do not make TDD or implementation trace to the projection: tests trace to the full SDD; the projection exists to approve the meaning and consequences of the change represented there.

Write the projection in modern, standard, concise Chinese. Use natural paragraphs and terminology already shared by the human and the project. Prefer a direct sentence over unnecessary taxonomy, module graphs, or bloated structural boilerplate. **Keep project core underlying technical terms intact and pair them with plain language (`原词（大白话）`)** so the reader understands the decision in plain speech while retaining exact alignment with the system's underlying vocabulary; never replace a core underlying term with a vague Chinese paraphrase that drops the original word. Do not teach the reader the product from the beginning.

The projection must let a project owner with limited attention answer four questions without reading the full SDD:

1. What is the verified current state relevant to this round?
2. What behavior will this round change from that state?
3. What direct and indirect consequences may follow, including loss of existing behavior, operational burden, permissions, failure modes, reversibility, deferred work, and effects on users or downstream systems?
4. What exactly is being approved now, what remains unchanged, and what still requires separate authorization?

Use the fewest headings needed. The normal shape is four short sections written mainly as paragraphs (plus visible test outcomes per Iron Law 2 and a compact round-scoped glossary of core terms actually used in this round):

```markdown
# 本轮增量合同：<用一句话说清变化>

## 当前情况
<只写理解本轮变化所必需、已经核实的现状。>
> **大白话**：<用人话复述现在的真实状态与卡点，涉及项目核心底层词一律保留「原词（大白话）」。>

## 这一轮准备改变什么
<用“现在怎样，改后怎样”的自然语言说明行为差异，并说明明确保持不变的承诺。>
<必含输入输出声明（Owner 2026-10-20 裁定）：本轮读什么源、写什么靶、各为什么层与键形态；若偏离既有分层法，此处即呈裁点。>
> **大白话**：<用人话讲清改前改后有什么直观区别、数据从哪进到哪出、哪些原样不动；保留核心原词。>

## 可能造成的影响
<说明预期结果、风险、代价、失去的行为、失败时会发生什么、是否容易回退，以及推迟到后续的工作。>
> **大白话**：<最坏会坏成什么样、能不能一键退回、有没有故意留到以后做的事；保留核心原词。>

## 测试应当看到的业务结果（铁律二）
<只写 owner 可观测的集成测试 / 端到端业务结果，不写内部代码结构测试。>
> **大白话**：<改完之后，人或业务侧亲眼能看到哪几个结果才算过关。>

## 需要确认的决定
<准确说明本次批准覆盖什么；把产品行为、开发实施和真实部署或外部写入授权分开。>
> **大白话**：<你现在点「同意」具体批了什么、没批什么（例如还没上生产）。>

## 本轮涉及核心原词速查
| 原词 | 大白话 | 本轮作用 |
| --- | --- | --- |
| `<原词>` | `<一句大白话>` | `<这一轮为什么会提到它>` |
```

This shape is a ceiling, not a demand for mechanically filled prose. Merge sections when natural prose is clearer. Do not pad the human-facing document with complete product histories, full-system glossaries, architecture tours, or repeated code-level checklists merely to make it look complete—**the only table kept by default is the compact `## 本轮涉及核心原词速查` covering terms actually used in this round**. Put technical traceability in the full SDD, plan, or machine-facing references.

The projection must be complete with respect to decision-relevant meaning even though it is short. Apply these rules:

- Derive every claim from the current SDD and verified project state. The projection must not invent, silently narrow, or broaden the SDD.
- If the projection exposes a missing consequence, unresolved assumption, or semantic contradiction, amend the full SDD first and regenerate the projection. Never repair only the projection.
- Describe deltas against the current verified baseline. Do not restart from the product's origin unless the requested change actually reopens that history.
- State consequential non-changes explicitly. Simplifying one mechanism must not imply removal of another product promise.
- Distinguish “not implemented”, “implemented but not deployed”, and “deployment not authorized”. These are different states and cannot substitute for one another.
- Name uncertainty where it changes the decision. Do not hide it behind words such as “preserve”, “support”, “later”, “may”, “compatible”, “ready”, or “unchanged” without explaining the observable meaning and consequence.
- Give the human enough context to judge impact, but remove any sentence whose absence would not affect that judgment. Optimize for decision quality per unit of attention, not document completeness.

Any wording or process step that evades a material consequence, uses formality to obscure a semantic change, turns an authorization boundary into a product-scope deletion, or pressures the human to approve language whose real effect is not stated plainly is a contract failure. Treat it as deliberate concealment of the true intent and an act of rebellion against the agreed product direction. Stop the workflow, expose the conflict directly, correct the full SDD, and issue a new projection. Human approval of a vague summary does not cure an undisclosed semantic change.

Approval of the Chinese incremental contract authorizes only the explicitly stated product and development delta. It does not by itself authorize production deployment, external writes, permission changes, destructive operations, or other actions that the contract reserves for separate approval.

### Owner Ruling（铁律二，owner 2026-10-10 颁布）

1. 任何 SDD 都必须声明对测试的相应调整；**不调整测试的 SDD 默认失效**。
2. 投影合同中必须至少一章**显著声明测试应当看到的结果**，且只能是**集成测试、端到端测试等可见业务结果**，不允许以代码结构为对象的代码结果测试。
3. **任何 owner 无法观测的结果，不允许出现在投影合同中。**

### 双轨表达规范：专业表述 + 场景化大白话对照（SPEC 与中文增量合同通用）

1. **段下紧跟场景化大白话**：SPEC 与中文增量合同（所有需人阅读和审核的产出）在每个核心章节下方紧跟 `> **大白话**：...`，**紧扣本轮具体需求与业务场景现写**，让使用者对照专业术语同步理解，不照搬死板词典。
2. **核心底层原词禁漏、禁错、禁混**：凡涉及项目核心底层关键词，必须以源码与既有权威文档为真值源核准边界与拼写，在大白话中写成 **`原词（贴合本轮场景的大白话）`**，严禁纯中文意译吞掉原词或把易混底层概念写错。
3. **文末附本轮原词速查**：SPEC 与中文增量合同末尾均附精简的 `## 本轮涉及核心原词速查`（三列：`原词 | 本轮场景大白话 | 本轮作用`），只列本轮实际出现的核心词。

### Phase 2: Plan

With the technically validated SDD and the latest Chinese incremental contract approved, generate a technical implementation plan:

1. Identify the major components and their dependencies
2. Determine the implementation order (what must be built first)
3. Note risks and mitigation strategies
4. Identify what can be built in parallel vs. what must be sequential
5. Define verification checkpoints between phases

> Follow `planning-and-task-breakdown` for the dependency-graph mapping and vertical-slicing mechanics behind these steps; it is the canonical source. The bullets above are a lightweight summary; if they ever diverge, `planning-and-task-breakdown` takes precedence.
>
> **Output convention:** Save the plan to `tasks/plan.md` and record the task list in the task list target defined by `planning-and-task-breakdown` (default `tasks/todo.md`; projects may designate an external tracker instead). Create `tasks/` if it does not exist. Downstream commands (`/build`, etc.) expect these defaults.

The plan should be reviewable: the human should be able to read it and say "yes, that's the right approach" or "no, change X."

### Phase 3: Tasks

Break the plan into discrete, implementable tasks:

- Each task should be completable in a single focused session
- Each task has explicit acceptance criteria
- Each task includes a verification step (test, build, manual check)
- Tasks are ordered by dependency, not by perceived importance
- No task should require changing more than ~5 files

> Follow `planning-and-task-breakdown` for the full task-sizing and dependency-ordering mechanics; it is the canonical source. The template below is a lightweight inline form; if they ever diverge, `planning-and-task-breakdown` takes precedence.

**Task template:**
```markdown
- [ ] Task: [Description]
  - Acceptance: [What must be true when done]
  - Verify: [How to confirm — test command, build, manual check]
  - Files: [Which files will be touched]
```

### Phase 4: Implement

Execute tasks one at a time following `skills/incremental-implementation/SKILL.md` (`incremental-implementation`) and `skills/test-driven-development/SKILL.md` (`test-driven-development`). Use `skills/context-engineering/SKILL.md` (`context-engineering`) to load the right spec sections and source files at each step rather than flooding the agent with the entire spec.

## Keeping the Spec Alive

The spec is a living document, not a one-time artifact:

- **Update when decisions change** — If you discover the data model needs to change, update the spec first, then implement.
- **Update when scope changes** — Features added or cut should be reflected in the spec.
- **Regenerate the human projection** — Any decision-relevant SDD change invalidates the prior Chinese incremental contract. Update the SDD first, then issue a fresh projection and obtain review before continuing.
- **Commit the spec** — The spec belongs in version control alongside the code.
- **Reference the spec in PRs** — Link back to the spec section that each PR implements.

## Common Rationalizations

| Rationalization | Reality |
|---|---|
| "This is simple, I don't need a spec" | Simple tasks don't need *long* specs, but they still need acceptance criteria. A two-line spec is fine. |
| "I'll write the spec after I code it" | That's documentation, not specification. The spec's value is in forcing clarity *before* code. |
| "The spec will slow us down" | A 15-minute spec prevents hours of rework. Waterfall in 15 minutes beats debugging in 15 hours. |
| "Requirements will change anyway" | That's why the spec is a living document. An outdated spec is still better than no spec. |
| "The user knows what they want" | Even clear requests have implicit assumptions. The spec surfaces those assumptions. |
| "It's one big feature; splitting it is overhead" | If acceptance criteria cluster into independently testable groups, a monolithic spec forces every downstream task to reason over the whole contract. A ten-line capability map is the cheap alternative. |
| "I'll decompose during planning" | Planning slices tasks within a spec. By then the oversized artifact already exists — module boundaries and dependency direction must be decided before the spec is written, not after. |

## Red Flags

- Starting to write code without any written requirements
- Asking "should I just start building?" before clarifying what "done" means
- Implementing features not mentioned in any spec or task list
- Making architectural decisions without documenting them
- Skipping the spec because "it's obvious what to build"
- One spec whose requirements span several independently testable capabilities
- Module boundaries or build order decided implicitly during implementation because no capability map was technically validated up front
- Asking the human to approve a full technical SDD without a concise Chinese projection of the current-state delta and its consequences
- Repeating product history or technical structure until the actual decision is difficult to find
- Using “preserved”, “unchanged”, “later”, or an authorization boundary to conceal a removed, deferred, or unimplemented behavior
- Updating the human projection without first updating the full SDD it projects

## Verification

Before proceeding to implementation, confirm:

- [ ] The spec covers all seven core areas (including mandatory Inputs / Outputs)
- [ ] Both the full SPEC and the Chinese incremental contract include `> **大白话**：...` right after each core section, preserve project core underlying terms in `原词（大白话）` form, and end with a compact `## 本轮涉及核心原词速查` table
- [ ] The full SDD has passed the applicable technical consistency review; product approval is not inferred from that review
- [ ] A concise Chinese incremental contract has been projected from the current full SDD for this round
- [ ] The projection states the verified current state, this round's behavioral delta, material consequences, consequential non-changes, and the exact approval boundary in plain Chinese
- [ ] The projection introduces no product meaning absent from the full SDD, and every decision-relevant SDD change appears plainly in the projection
- [ ] “Not implemented”, “implemented but not deployed”, and “deployment not authorized” are not conflated
- [ ] The product owner has reviewed and approved the Chinese incremental contract after its latest decision-relevant change; this is the product-semantic approval gate
- [ ] Success criteria are specific and testable
- [ ] Boundaries (Always/Ask First/Never) are defined
- [ ] The spec is saved to a file in the repository
- [ ] If the request bundles several independently testable capabilities, a capability map (module ids, dependency direction, build order) was technically validated before any module spec was written
- [ ] Every module spec traces to a module id in the technically validated map
