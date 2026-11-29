---
name: test-driven-development
description: Use when implementing a feature or bugfix to establish a failing check, choose between a disposable Probe and a retained regression test, and retire tests whose regression condition has disappeared.
---

# Test-Driven Development (TDD)

## Overview

Write the failing check first. Watch it fail. Write minimal code to pass.

A failing check is either:

- a retained regression test whose future regression value is proven; or
- a direct, disposable Probe that never enters the repository.

**Core principle:** If you didn't watch the check fail, you don't know if it
can detect the missing or broken behavior. A useful RED does not by itself
justify keeping a new test forever.

**Violating the letter of the rules is violating the spirit of the rules.**

## Owner Ruling（铁律二，owner 2026-10-10 颁布）

1. 完成一轮 TDD 任务、开发内测试验证通过后，**原测试代码必须立刻删除**。
2. **生产测试单独维护，升为一等公民**。

## When to Use

**Always:**
- New features
- Bug fixes
- Refactoring
- Behavior changes

**Exceptions (ask your human partner):**
- Throwaway prototypes
- Generated code
- Configuration files

Thinking "skip TDD just this once"? Stop. That's rationalization.

## Decide the Artifact Before RED

Do not create a repository test merely because the current change needs a
check. A test may enter or remain in the repository **if and only if** all of
the following are true:

1. It protects a current, stable behavior or invariant owned by this repository.
2. A credible future production change could accidentally break that behavior.
3. The test is part of a regression command or trigger that will run after
   future relevant changes.
4. It adds a failure signal not already provided by an existing retained test.

The proof should be visible in the behavior under test and its regression
execution path. Do not create a separate TDD log just to justify retention.

If any condition is unproven, use a **direct Probe**, not a repository test.

### Direct Probe Rules

- Execute through stdin, an inline command, an interactive request, or a
  temporary directory outside the repository.
- Never create the Probe under the repository, even temporarily.
- Do not add the Probe to source control, fixtures, snapshots, or test helpers.
- Remove external temporary files when the Probe finishes.
- Report the observed RED/GREEN result in the task response; do not preserve
  the Probe as permanent evidence.

If a Probe reveals a stable regression risk and all four retention conditions
become true, write a new retained test and independently observe its RED before
implementation. The Probe itself is not promoted by copying it into the repo.

### Retire Expired Regression Tests

Whenever a behavior, contract, consumer, or failure mechanism changes, inspect
the retained tests that protected the old condition. If that regression
condition no longer exists, delete the test in the same change.

- Do not keep an expired test for history; version control already preserves it.
- Do not rewrite production code to satisfy an obsolete test.
- If only part of the old condition remains, narrow or replace the test so it
  protects only the current behavior.
- A passing test is not evidence that it is still relevant.

## The Iron Law

```
NO PRODUCTION BEHAVIOR CHANGE WITHOUT A FAILING RETAINED TEST OR DIRECT PROBE FIRST
```

Write code before the failing check? Delete it. Start over.

**No exceptions:**
- Don't keep it as "reference"
- Don't "adapt" it while writing tests
- Don't look at it
- Delete means delete

Implement fresh from the observed failure. Period.

## Red-Green-Refactor

```dot
digraph tdd_cycle {
    rankdir=LR;
    red [label="RED\nFailing check", shape=box, style=filled, fillcolor="#ffcccc"];
    verify_red [label="Verify fails\ncorrectly", shape=diamond];
    green [label="GREEN\nMinimal code", shape=box, style=filled, fillcolor="#ccffcc"];
    verify_green [label="Verify passes\nAll green", shape=diamond];
    refactor [label="REFACTOR\nClean up", shape=box, style=filled, fillcolor="#ccccff"];
    next [label="Next", shape=ellipse];

    red -> verify_red;
    verify_red -> green [label="yes"];
    verify_red -> red [label="wrong\nfailure"];
    green -> verify_green;
    verify_green -> refactor [label="yes"];
    verify_green -> green [label="no"];
    refactor -> verify_green [label="stay\ngreen"];
    verify_green -> next;
    next -> red;
}
```

### RED - Write a Failing Retained Test or Run a Direct Probe

First apply the artifact decision gate. Then create one minimal failing check
showing what should happen. The examples below are retained tests only when
their future regression value satisfies the gate; otherwise express the same
check as a direct Probe outside the repository.

<Good>
```typescript
test('retries failed operations 3 times', async () => {
  let attempts = 0;
  const operation = () => {
    attempts++;
    if (attempts < 3) throw new Error('fail');
    return 'success';
  };

  const result = await retryOperation(operation);

  expect(result).toBe('success');
  expect(attempts).toBe(3);
});
```
Clear name, tests real behavior, one thing
</Good>

<Bad>
```typescript
test('retry works', async () => {
  const mock = jest.fn()
    .mockRejectedValueOnce(new Error())
    .mockRejectedValueOnce(new Error())
    .mockResolvedValueOnce('success');
  await retryOperation(mock);
  expect(mock).toHaveBeenCalledTimes(3);
});
```
Vague name, tests mock not code
</Bad>

**Requirements:**
- One behavior
- Clear name
- Real code (no mocks unless unavoidable)

### Verify RED - Watch It Fail

**MANDATORY. Never skip.**

```bash
npm test path/to/test.test.ts
```

Confirm:
- Test fails (not errors)
- Failure message is expected
- Fails because feature missing (not typos)

**Check passes?** The assumed missing behavior may already exist. Investigate
the premise. Do not manufacture a failure or retain a test solely to obtain RED.

**Check errors?** Fix the Probe or test harness, then re-run until it fails for
the expected product reason.

### GREEN - Minimal Code

Write simplest code to pass the test.

<Good>
```typescript
async function retryOperation<T>(fn: () => Promise<T>): Promise<T> {
  for (let i = 0; i < 3; i++) {
    try {
      return await fn();
    } catch (e) {
      if (i === 2) throw e;
    }
  }
  throw new Error('unreachable');
}
```
Just enough to pass
</Good>

<Bad>
```typescript
async function retryOperation<T>(
  fn: () => Promise<T>,
  options?: {
    maxRetries?: number;
    backoff?: 'linear' | 'exponential';
    onRetry?: (attempt: number) => void;
  }
): Promise<T> {
  // YAGNI
}
```
Over-engineered
</Bad>

Don't add features, refactor other code, or "improve" beyond the test.

### Verify GREEN - Watch It Pass

**MANDATORY.**

```bash
npm test path/to/test.test.ts
```

Confirm:
- Test passes
- Other tests still pass
- Output pristine (no errors, warnings)

**Test fails?** Fix code, not test.

**Other tests fail?** Fix now.

### REFACTOR - Clean Up

After green only:
- Remove duplication
- Improve names
- Extract helpers

Keep tests green. Don't add behavior.

### Repeat

Next failing test for next feature.

## Good Tests

| Quality | Good | Bad |
|---------|------|-----|
| **Minimal** | One thing. "and" in name? Split it. | `test('validates email and domain and whitespace')` |
| **Clear** | Name describes behavior | `test('test1')` |
| **Shows intent** | Demonstrates desired API | Obscures what code should do |

When writing or changing any test, read [writing-good-tests.md](writing-good-tests.md) for the rules that keep tests honest:
- Name the production change that would make the test fail — before writing it
- Assert on real behavior, never on mock behavior
- Keep test-only code in test utilities, out of production classes
- Understand a dependency's side effects before mocking it

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "Too simple for a permanent test" | It may be. Apply the retention gate; use a direct Probe when future regression value is unproven. |
| "I'll test after" | Tests written after pass immediately — which proves nothing. They may test the wrong thing, test the implementation instead of the behavior, or miss the edge case you forgot. You never watched it fail, so you never proved it can catch the bug. Test-first forces that failure. |
| "Tests after achieve same goals (spirit not ritual)" | Tests-after answer "what does this do?"; tests-first answer "what should this do?" Tests written after are biased by the code you already wrote — you verify the cases you remembered, not the ones you'd have discovered. Coverage without proof the tests work. |
| "Already manually tested" | An unstructured observation is not an observed RED/GREEN. Use a direct executable Probe, or a retained regression test when the retention gate passes. |
| "Deleting X hours is wasteful" | Sunk cost fallacy — that time is already spent either way. The real choice: rewrite with TDD (high confidence) vs. keep it and bolt tests on after (low confidence, likely bugs). Keeping code you can't trust is the waste. |
| "Keep as reference, write tests first" | You'll adapt it. That's testing after. Delete means delete. |
| "Need to explore first" | Fine. Throw away exploration, start with TDD. |
| "Test hard = design unclear" | Listen to test. Hard to test = hard to use. |
| "TDD will slow me down" | Use the smallest failing check that proves the behavior. TDD does not authorize permanent test or evidence assets without demonstrated future value. |
| "Manual test faster" | Use a bounded executable Probe when the check is one-time; retain a test only when later regression runs will use it. |
| "Existing code has no tests" | Protect only the current behavior affected by the change. Do not backfill unrelated permanent tests. |

## Red Flags - STOP and Start Over

- Code before test
- Test after implementation
- Check passes immediately and the premise is not reconsidered
- Can't explain why test failed
- Tests added "later"
- A one-time check is created anywhere inside the repository
- A test is retained without a named current regression condition
- An obsolete test drives compatibility code after its condition disappeared
- Rationalizing "just this once"
- "I already manually tested it"
- "Tests after achieve the same purpose"
- "It's about spirit not ritual"
- "Keep as reference" or "adapt existing code"
- "Already spent X hours, deleting is wasteful"
- "TDD is dogmatic, I'm being pragmatic"
- "This is different because..."

Code-before-check violations mean: delete the unverified production code and
restart from RED. Asset-lifecycle violations mean: delete an in-repository
Probe, rerun it outside the repository if still needed, or delete/narrow the
expired regression test. Do not preserve production behavior solely for an
obsolete test.

## Example: Bug Fix

**Bug:** Empty email accepted

**RED**
```typescript
test('rejects empty email', async () => {
  const result = await submitForm({ email: '' });
  expect(result.error).toBe('Email required');
});
```

**Verify RED**
```bash
$ npm test
FAIL: expected 'Email required', got undefined
```

**GREEN**
```typescript
function submitForm(data: FormData) {
  if (!data.email?.trim()) {
    return { error: 'Email required' };
  }
  // ...
}
```

**Verify GREEN**
```bash
$ npm test
PASS
```

**REFACTOR**
Extract validation for multiple fields if needed.

## Verification Checklist

Before marking work complete:

- [ ] Classified each new check as retained regression test or direct Probe
- [ ] Every retained test satisfies all four retention conditions
- [ ] No direct Probe or Probe artifact exists inside the repository
- [ ] Watched each check fail before implementing
- [ ] Each check failed for the expected reason (behavior missing, not harness error)
- [ ] Wrote minimal code to pass each failing check
- [ ] All tests pass
- [ ] Output pristine (no errors, warnings)
- [ ] Tests use real code (mocks only if unavoidable)
- [ ] Edge cases and errors covered
- [ ] Deleted tests whose regression condition no longer exists
- [ ] TDD verification report pairs professional terms with `> **大白话**：...` explanations, preserves project core underlying terms (`原词（大白话）`), and includes `## 本轮涉及核心原词速查` when core terms appear

Can't check all boxes? You skipped TDD. Start over.

## TDD 产出与汇报的双轨表达（专业术语 + 场景化大白话对照）

向使用者交付需阅读或审核的 TDD 过程与验证结论（无论是保留回归测试、一次性 Probe、RED/GREEN 观测结果，还是退场测试清退）时，必须采用**专业术语 + 场景化大白话紧跟对照**，避免只贴测试名和命令行输出：

1. **按本轮场景紧跟大白话**：在每一类验证项（测试定位：保留回归 vs 一次性 Probe；RED 失败现象；GREEN 最小修复与通过结果；退场删除的旧测试）下方紧跟一段 `> **大白话**：...`，紧扣本轮业务场景讲清「没修前会怎么坏、修完后看到什么变好了、为什么这条测试要留或要删」。
2. **核心底层原词禁漏、禁错、禁混**：凡涉及项目核心底层关键词，以源码与既有权威文档核准，一律写成 **`原词（贴合本轮场景的大白话）`**，不可只写意译省略原词或张冠李戴。
3. **文末附本轮原词速查**：凡本轮 TDD 汇报涉及专业术语或项目核心底层词，在文末（`## 缺口` 之前）附精简三列表 `## 本轮涉及核心原词速查`（`原词 | 本轮场景大白话 | 本轮验证点`）。

## When Stuck

| Problem | Solution |
|---------|----------|
| Don't know how to test | Write wished-for API. Write assertion first. Ask your human partner. |
| Test too complicated | Design too complicated. Simplify interface. |
| Must mock everything | Code too coupled. Use dependency injection. |
| Test setup huge | Extract helpers. Still complex? Simplify design. |

## Debugging Integration

Bug found? First decide whether the bug represents a credible future regression
condition. If yes, write and retain a failing regression test. If not, reproduce
it with a direct Probe outside the repository. Follow the same RED/GREEN cycle.

Never fix bugs without an observed failing check. Never retain a test without
future regression value.

## Final Rule

```
Production behavior change → retained test or direct Probe failed first
Retained test → future regression use proven
Expired regression condition → test deleted
Otherwise → not TDD
```

No exceptions without your human partner's permission.
