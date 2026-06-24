# Development, review, contribution

This is the complete development guideline for this project. Load it whenever
you are going to write, modify, delete, or commit any code, tests, docs, or
build files. Unless explicitly told otherwise, hold yourself to it as a very
strict pedantic perfectionist reviewer would.

## Dependencies

Only use the standard Python library where possible. Avoid adding a third-party
package unless doing the same work locally would cost too much effort.

## Code style

Code simplicity is most important unless it hurts performance noticeably.

Avoid type annotations. It keeps the code simple.

Naming: `ClassNames`, `funcs_and_vars`, `_private_attributes`, `CONSTANTS`.
Short, understandable names. Names like `i`, `f` as obvious locals are fine. No
overly verbose or random names.

All imports at the top of the file. Never delay an import to dodge a cycle. If a
cycle is forming, the design is wrong; fix the layering instead.

Avoid comments unless the logic is really nontrivial. Never narrate what the
code does. Never reference commits, AI, prompts, the session, or the user in
comments or code. Code and comments are time snapshots independent from AI
sessions output. No stale-prone references to specific external line numbers and
internal function and file names.

No code duplication — reuse existing code as much as possible.

Library code MUST NOT exit the process or print errors. Raise exceptions for
error conditions. Only CLI tools and tests may print to stderr and exit the
process.

Code and comments are compact, concise.

## Architecture

Never let a lower layer import a higher one, or reference a higher-level concept
(even in a comment). Put new code in the file where it logically belongs. Create
a new file if new code seems to belong nowhere. Create a new folder when new
code seems to be too different from what the existing folders contain.

## Testing

Every functional change ships with tests in the same commit. No exceptions.

Use `unittest` or `pytest`.

The automatic core tests must not need real `clang`, `cmake`, or anything else
external. When needed, these must be simulated in-process. When that is not
possible, use a separate process (like a fake compiler driven through a
compile_commands.json in tests). Mocking and monkey-patching is forbidden.

## Commits

Format:

    [module] Title             # imperative, ideally <= 60 characters
                               # blank line
    Body explaining the big picture, wrapped at 80 characters.

Module tag is short and clear, matching the area touched. Such as, but not
limited to: `[scanner]`, `[graph]`, `[storage]`, `[cli]`, `[test]`, `[docs]`,
`[ai]`, `[build]`, etc.

The message must match what the commit does and be grammatically correct. Be
concise and explain the why/big-picture; do not narrate obvious diff details.

There is no ticket system in this repo — do not invent ticket refs.

AI-authored commits end with the AI reference:
  
  `Co-Authored-By: <model-name> (<optional email>)`.

### Atomicity

One logical change per commit. A change and its tests together are one atomic
commit. Unrelated changes go in separate commits.

Every commit must import cleanly and pass all tests when checked out.

No commit may fix a problem introduced by an earlier commit of the same
patchset. Squash the fix into the commit that introduced it so the problem never
appears in history.

Rebase non-interactively (no interactive flags are available):
- `git commit --fixup=<sha>`
- `git rebase --autosquash`
- `GIT_SEQUENCE_EDITOR="sed -i ..." git rebase -i`
- `git rebase --onto`

Use these to change, add, reorder, and drop commits. Keep in mind and beware
that if a rebase fails to `pick` a commit due to a conflict, then
`git commit --amend` would squash your changes into the previous successful
commit instead of finishing the conflicted one.

## Docs and other text

Plain-text and markdown wrap at 80 columns, except where impossible (long URLs,
data lines).

Update README/AGENTS.md in the same commit as any behavior or API change they
describe.

AGENTS.md is the canonical AI file. Other ones like CLAUDE.md, GEMINI.md, etc
are symlinks to it — edit AGENTS.md, never the symlinks.

## Temporary files

Delete any temporary files (rebase helpers, scratch experiments, command output
dumps) once they are no longer needed. Do not let scratch files accumulate.

---

If anything in this file appears wrong, outdated, or misleading based on what
you observe in the code, warn the user immediately.
