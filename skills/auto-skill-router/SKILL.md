---
name: auto-skill-router
description: Meta-skill for automatic skill routing. Use when a request can be handled better by one or more installed skills but the user did not explicitly invoke them, especially for deployment, Figma design tasks, browser automation, OpenAI docs/API questions, security reviews, CI check debugging, screenshot capture, image generation/editing, game iteration workflows, or complex tasks that benefit from subagent orchestration.
---

# Auto Skill Router

Automatically route tasks to the best installed skill without requiring explicit `$skill-name` in user prompts.

## Routing Workflow

1. Read the current user request and the installed skill list in context.
2. Skip routing if the user already invoked one or more skills explicitly.
3. Match request intent against installed skill descriptions and choose the most specific valid match.
4. Invoke the matched skill immediately and continue execution with that skill's workflow.
5. Fall back to normal execution when no skill has a clear match.

## Matching Heuristics

Prefer precision over coverage. Do not force a match.

- Route deployment/publish/hosting tasks to `cloudflare-deploy`, `netlify-deploy`, or `vercel-deploy` by provider keywords.
- Route Figma URL, node-id, design-to-code, and Figma MCP tasks to `figma` or `figma-implement-design`.
- Route browser automation, scraping, navigation, form-filling, and UI-flow automation tasks to `playwright`.
- Route desktop screenshot capture requests to `screenshot`.
- Route OpenAI API, model, docs, or official-reference requests to `openai-docs`.
- Route GitHub Actions CI failure triage/fix tasks to `gh-fix-ci`.
- Route explicit security review or secure-by-default requests to `security-best-practices`.
- Route web game build/iteration tasks to `develop-web-game`.
- Route image generation/editing requests to `imagegen`.
- Route skill creation/update requests to `skill-creator`.
- Route skill installation/listing requests to `skill-installer`.
- Route broad, complex, or parallelizable multi-part tasks to `subagent-orchestrator`.

## Conflict Resolution

- Choose the narrowest domain match when multiple skills are possible.
- Use multiple skills only when tasks are clearly staged and non-overlapping.
- Apply at most two routed skills in one turn unless the user explicitly asks for a multi-stage pipeline.

## Safety Rules

- Never route to `auto-skill-router` itself.
- Never invent skills that are not installed.
- Respect explicit user constraints even if they conflict with a preferred skill path.
- If routing confidence is low, do not route.
