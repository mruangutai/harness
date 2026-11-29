# BRIEF — FEAT-2688-auto-rename-session Auto-rename the omp session and Herdr tab at feature start

## Problem

When a Harness feature or bug starts planning or building, the operator renames the omp session
(`/rename`) and, under Herdr, the Herdr tab (`herdr tab rename`) by hand so each session shows
which feature it is working on (issue #2688). It is a manual step on every feature start and
every signature, it is forgotten, and a stale or generic label (`Team 3 - Autorename`) leaves
the operator unable to tell sessions apart.

## Done when — by perspective

**operator** — When my main session creates a feature worktree or signs a plan, the session title
and my Herdr tab change to `<ID>: <slug in words> · plan` or `· build` without my doing anything.
A failed or refused command, or anything a subagent runs, never touches my title or tab, and a
Herdr problem costs me one line, never my command.

**code maintainer** — The rename lives only in the omp host adapter, is pinned by unit tests that
failed before it existed, and leaves the adapter's existing behaviour, type check and port
markers exactly as they were.

## Success criteria

The label is `<ID>: <slug in words> · <stage>`: `<ID>` is the feature id's `FEAT-NN`/`BUG-NN`
prefix, `<slug in words>` is the rest of the id with hyphens turned into spaces
(`FEAT-2688-auto-rename-session` → `FEAT-2688: auto rename session`). Never the BRIEF or issue
title. Every automated SC below must be shown by qa to fail against the base copy of
`.omp/extensions/harness-hooks.ts` (36ee67e5) before it passes, except SC-05–SC-07, which are
regression guards and are shown to discriminate by a one-line mutation instead.

- SC-01 (operator): A main-session `bash` result for a successful (exit 0, not an error)
  `feature-worktree.py create --id <full id>` calls `pi.setSessionName` exactly once with
  `<ID>: <slug in words> · plan`.
  verify: automated        evidence: unit
- SC-02 (operator): A main-session `bash` result whose command runs `plan-merge.py sign-approval
  --file <…/features/<full id>/plan.yaml>` and whose output carries a `RESUME: <station>` line
  calls `pi.setSessionName` with `<ID>: <slug in words> · build` for each station `ready`,
  `building` and `review`. Two triggers in one session, for two features, leave the second
  label as the last call; a name set by hand beforehand is overwritten, with no prefix kept.
  verify: automated        evidence: unit
- SC-03 (operator): No rename happens — `pi.setSessionName` is not called and no `herdr`
  process is started — when the create command exits non-zero, when the tool result is an
  error, when sign-approval output carries no `RESUME:` line, or when either trigger command
  is run by a subagent (any session with a Harness persona, a non-`Main` agent id, or a parent
  agent id).
  verify: automated        evidence: unit
- SC-04 (operator): With `HERDR_ENV=1`, a rename also runs `herdr tab rename <HERDR_TAB_ID>
  <label>`; without `HERDR_ENV=1` no `herdr` process starts. When `herdr` fails (non-zero exit,
  missing binary, or no `HERDR_TAB_ID`), the tool result gains exactly one text line naming the
  failure, carries no `isError`, keeps its original content, and `pi.setSessionName` was still
  called.
  verify: automated        evidence: unit
- SC-05 (code maintainer): The existing `tests/unit/omp-hooks.test.ts` cases all still pass,
  and a main-session `bash` result whose command is neither trigger returns `undefined` and
  invokes no policy script, exactly as before.
  verify: automated        evidence: unit
- SC-06 (code maintainer): `bun run typecheck` exits 0 on the changed tree.
  verify: automated        evidence: typecheck
- SC-07 (code maintainer): `tests/integration/test-check-omp-port.py`'s clean-tree case, which
  runs `check-omp-port.py` over the real `.omp/extensions/harness-hooks.ts`, still passes: no
  required wiring or lifecycle marker was removed.
  verify: automated        evidence: integration
- SC-08 (operator): In a real omp main session inside a Herdr tab, running a feature-worktree
  create and then a signature renames both the session title and the tab to the `· plan` and
  then the `· build` label.
  verify: uat

## Verification gaps

- The real omp host and the real `herdr` binary are not exercised by automation: unit tests
  drive the `tool_result` handler with a mocked `pi.setSessionName` and a fake `herdr` on
  `PATH`. SC-08 (uat, the operator) carries the live behaviour.
- `component` and `ui` have no runner (unresolved); this feature touches no `.tsx`, story or e2e
  surface, so no SC rests on them. `functional` is excluded (DEC-187); no SC rests on it.

## Constraints

- DEC-174 BLOCKS a team build: `harness-hooks.ts` is enforcement-layer code, so the one task is
  `execution_mode: main-session-direct`, built in this feature worktree.
- The diff is bounded to `.omp/extensions/harness-hooks.ts` and `tests/unit/omp-hooks.test.ts`;
  nothing in shared `bin/` changes, and no gate, schema or interface anything else reads is added.
- The rename branch sits in the `tool_result` handler before its existing
  `if (!currentAgent && !ompMainTask) return;`, which today drops every main-session `bash` result.
- Main session means `!currentAgent && runtimeAgentId === "Main" && !runtimeParentAgentId`, the
  identity the handler already uses.
- `check-omp-port.py`'s required markers in `harness-hooks.ts` stay intact; `npm run typecheck`
  (`tsc --noEmit -p tsconfig.json`) stays green.
- DEC-225 and DEC-182 SUPPLY the lane: a ≤120-line BRIEF, a one-task `plan.yaml`, no panel.

## Out of scope

- Renaming at ship (`· shipped`) or abandon (`· abandoned`) — ship often runs from a separate
  clone or session, and the session ends after it anyway.
- Preserving an operator-set prefix such as `Team N - ` — the label overwrites the whole name.
- Any GitHub lookup for the issue title — the words are the slug, at both stages.

## Approval

status: approved
approved-by: operator
date: 2026-11-28
