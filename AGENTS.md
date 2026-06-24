# AGENTS.md

Guidance for AI coding agents working in this repository.

Read the `README.md` file to learn the project's context.

## Skills

Skills are reusable guidelines stored as plain markdown under `ai/skills/`, so
that any agent can read them. Before doing matching work, read the relevant file
and follow it:

- `ai/skills/dev.md` — development, review, and contribution rules: code style,
  architecture, dependency policy, mandatory tests, atomic commits, and commit
  message format. MUST load before writing, changing, deleting, or committing
  any code, tests, docs, or build files. DO NOT load when it is not needed.

For Claude these skills are also wired under `.claude/skills/` and load on
demand; other agents should load them from `ai/skills/` directly.
