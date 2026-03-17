# Codex Skill Pack

Reusable custom Codex skills with discovery-driven install and validation tooling.

## Included Skills

<!-- SKILLS_TABLE_START -->
| Skill | Description | Path |
| --- | --- | --- |
| `auto-skill-router` | Meta-skill for automatic skill routing. Use when a request can be handled better by one or more installed skills but the user did not explicitly invoke them, especially for deployment, Figma design tasks, browser automation, OpenAI docs/API questions, security reviews, CI check debugging, screenshot capture, image generation/editing, game iteration workflows, or complex tasks that benefit from subagent orchestration. | `skills/auto-skill-router` |
| `subagent-orchestrator` | Dynamic delegation policy for deciding when to spawn subagents, which agent types to use, and how many to run in parallel. Use when tasks are complex, broad, or contain multiple independent subtasks that can be executed concurrently without blocking the immediate critical path. | `skills/subagent-orchestrator` |
<!-- SKILLS_TABLE_END -->

## Prerequisites

- macOS or Linux shell environment
- Python 3

## Quickstart

Install all skills:

```bash
./scripts/install.sh --skills all
```

Install a single skill:

```bash
./scripts/install.sh --skills auto-skill-router
```

Use symlinks instead of copying:

```bash
./scripts/install.sh --skills all --method symlink
```

Preview actions without writing:

```bash
./scripts/install.sh --skills all --dry-run
```

## List and Validate

List discovered skills:

```bash
python3 scripts/skills.py list
```

Validate all skills:

```bash
./scripts/validate.sh --skills all
```

Validate selected skills:

```bash
./scripts/validate.sh --skills auto-skill-router subagent-orchestrator
```

## Keep README Table in Sync

Update the generated table:

```bash
python3 scripts/sync-readme-table.py
```

CI checks table drift with:

```bash
python3 scripts/sync-readme-table.py --check
```

## Add a New Skill

1. Create a folder at `skills/<skill-name>/`.
2. Add required file `skills/<skill-name>/SKILL.md` with frontmatter keys:
   - `name`
   - `description`
3. Optionally add `skills/<skill-name>/agents/openai.yaml`.
4. Run:
   - `./scripts/validate.sh --skills all`
   - `python3 scripts/sync-readme-table.py`

The installer and validator are discovery-driven, so new skills should not require code changes to scripts.

