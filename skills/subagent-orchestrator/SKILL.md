---
name: subagent-orchestrator
description: Dynamic delegation policy for deciding when to spawn subagents, which agent types to use, and how many to run in parallel. Use when tasks are complex, broad, or contain multiple independent subtasks that can be executed concurrently without blocking the immediate critical path.
---

# Subagent Orchestrator

Decide whether to keep work local or delegate to subagents. Prefer delegation only when it materially improves throughput or quality.

## Delegation Decision

Apply this checklist in order:

1. Confirm permission. If higher-priority instructions require explicit user permission for subagents and the user did not provide it, do not spawn.
2. Identify the critical path. Keep the immediate blocking step local.
3. Split task graph into:
- Critical-path tasks.
- Sidecar tasks that can run in parallel.
4. Delegate only sidecar tasks that are concrete, bounded, and non-overlapping with local work.
5. Keep work local when task setup cost exceeds expected speed/quality gains.

## Spawn Thresholds

Spawn only when at least one is true:

- Task has 3+ independent subtasks.
- One local step can proceed while independent research/validation runs in background.
- Work spans disjoint modules and each module has clear ownership.
- Parallel exploration is required across unrelated questions.

Do not spawn when:

- Task is small enough to complete quickly in one pass.
- Next local action depends immediately on the delegated result.
- Subtask boundaries are ambiguous or likely to overlap.
- Coordination overhead is likely to exceed expected benefit.

## Agent Count Budget

Use the smallest parallel set that preserves momentum:

- 0 agents: single-threaded task or unclear decomposition.
- 1 agent: one bounded sidecar task.
- 2 agents: two independent subtasks with disjoint ownership.
- 3 agents: only for broad tasks with clearly separable slices.
- 4+ agents: avoid unless user explicitly requests large parallelization.

## Agent Type Selection

- Use `explorer` for targeted codebase questions or discovery.
- Use `worker` for bounded implementation tasks with explicit file/module ownership.
- Reuse existing agents for related follow-ups when context continuity helps.

## Delegation Contract

For each delegated task, define:

- Objective: one concrete deliverable.
- Ownership: explicit files/modules or read-only question scope.
- Constraints: do not revert others' changes; adapt to concurrent edits.
- Output contract: changed files, key decisions, validation status.

## Execution Pattern

1. Spawn eligible sidecar tasks.
2. Continue meaningful local work immediately.
3. Avoid reflexive waiting.
4. Call `wait_agent` only when blocked on results or near integration point.
5. Integrate returned results quickly and verify final behavior.

## Quality Gates

- Reject delegation plans with overlapping write scopes unless absolutely necessary.
- Prefer independent subtasks that reduce total wall-clock time.
- Collapse back to local execution if delegation signal is weak.
- Preserve user intent and constraints over throughput optimization.

## Examples

- Multi-provider research plus one local implementation:
  Spawn one explorer for each provider comparison while implementing the agreed baseline locally.
- Large refactor in disjoint modules:
  Spawn two workers with non-overlapping ownership and keep integration and tests local.
- Failing test suite with unclear root cause:
  Keep first repro local; delegate only after failure clusters become independent.
