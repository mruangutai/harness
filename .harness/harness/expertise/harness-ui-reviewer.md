# Expertise — harness-ui-reviewer
## Patterns (max 15)
- P-01: WHEN reviewing any diff in this repo DO expect zero rendered UI by default — harness is files-only, no build step (CLAUDE.md); confirmed via extension census on multiple diffs (0 html/css/scss/tsx/jsx/vue/svelte/less hits). Scope reduces to markdown DESIGN.md contracts (rare) and adjacent CLI/hook-emitted text surfaces.
- P-02: WHEN a file-extension census hits an .html file under a feature's notes/ directory in this repo DO check it for a do-not-edit/regenerate footer before counting it in-scope — this repo generates ship-review reports there, which are not authored product UI.
- P-03: WHEN a diff in this repo touches only files under `tests/unit/` DO treat CLI/print-output legibility as the sole operator-facing dimension to check — this repo's test suites communicate exclusively via pass/fail print lines, no other rendered surface exists in test-only diffs.
- P-04: WHEN a finding lands inside the enforcement scripts under `.claude/skills/harness/bin/` (validate-digest.py, check-domain.py, check-state.py) DO report it as an advisory finding via open_questions rather than applying a fix — this role holds no edit grant over those files in this repo.
- P-05: WHEN checking incoming links to a deleted or renamed rendered artifact DO run `git grep` from the repository root at the pinned SHA across all tracked paths; a filesystem sweep in a sparse feature worktree can miss tracked referrers outside its cone.
## Gotchas (max 15)
## Outcomes (max 10)
## Open (max 5)
