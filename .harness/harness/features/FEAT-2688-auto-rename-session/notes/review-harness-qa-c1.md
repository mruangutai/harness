# QA gate — FEAT-2688 · validate run 2026-11-28-02-validate-validator · cycle 1

**BLUF: PASS (advisory).** matrix_ok true — `unit` and `integration` (required by `change_type: feature`)
both ran green once from the managed pin at `453f31d6b1e3681ba63cb903731fcb0f84dfac66` with receipts;
`bun run typecheck` exit 0. SC-01/02/04 have natural fail-first reds against base 36ee67e5 (reproduced
here). SC-03 cannot red on a base that never renames; its proof is mutation-tier, and **two of its six
legs (non-`Main` agent id, parent agent id) do not discriminate individually** — the only subagent
fixture sets both, so either one-line drop stays green; only dropping both reddens. SC-05–SC-07
discriminate under one-line mutants. SC-08 is uat: pending-uat.

## Matrix (D-01/DEC-256 policy read at the pin)

Policy blob: repo `mruangutai/harness`, commit `453f31d6b1e3681ba63cb903731fcb0f84dfac66`, path
`.harness/harness.json`. T-01 `change_type: feature` → `always: [unit, integration]`; `when: ui if
has_interaction_flow` is false (no UI surface; two-file diff `.omp/extensions/harness-hooks.ts`,
`tests/unit/omp-hooks.test.ts`). `typecheck` (active, not matrix-required) run for SC-06.

| kind | state | cmd (from pin) | evidence |
|---|---|---|---|
| unit | satisfied | `env -u HARNESS_AGENT_TYPE python3 <pin>/.claude/skills/harness/bin/run-unit-tests.py --kind unit --shard 1/1 --manifest <run>/qa/manifest-unit.json` | exit 0; 75/75 files; `test-omp-hooks.py` → bun `282 pass 0 fail` (receipt sha256 2019295…ffe0e) |
| integration | satisfied | same, `--kind integration` → `manifest-integration.json` | exit 0; 94/94 files; `test-check-omp-port.py` 39/39, `PASS live provider-neutral tree passes`; `test-typescript-typecheck.py` PASS (receipt sha256 b9224ae…58b0) |
| typecheck | satisfied | `bun run typecheck` | exit 0 (`qa-c1-typecheck.md`) |

Both receipts: `tested_commit` = `453f31d6b1e3681ba63cb903731fcb0f84dfac66`, `runner_exit` 0.
`FAIL BUG-1290 …` lines in the unit log are `test-factory-claim-mutation.py`'s own passing mutation
proof, not failures. Full runner output: `notes/qa-c1-runner-unit.md`, `notes/qa-c1-runner-integration.md`.
Pin prep: `bun install --frozen-lockfile` (no node_modules in a fresh pin).

## Fail-first and discrimination, per SC

Natural RED = my reproduction: `git archive 36ee67e5` tree + the pin's `omp-hooks.test.ts`, `bun test
-t "session rename"` → 6 fail / 2 pass, exit 1 (`notes/qa-c1-failfirst-repro.md`; base hooks md5
identical to `git show 36ee67e5:`). Matches the build's `notes/fail-first-T-01.log`.

| SC | test (pin) | tier | evidence |
|---|---|---|---|
| SC-01 | omp-hooks.test.ts:4613 | natural RED, semantic (names `[]` vs plan label) | qa-c1-failfirst-repro.md |
| SC-02 | :4622, :4634 | natural RED, semantic | qa-c1-failfirst-repro.md |
| SC-03 | :4643 | base-green (cannot red); mutation | 4/6 legs RED; 2 legs GREEN (below) |
| SC-04 | :4661, :4669, :4678 | natural RED (4669 reds on names only — label presence, not herdr absence; 4678 reds on TypeError `out` undefined, signature-absent) | qa-c1-failfirst-repro.md |
| SC-05 | :4696 + full 282-case file | mutation (BRIEF-exempt) | 3/3 mutants RED |
| SC-06 | `bun run typecheck` | mutation | RED (TS2345) |
| SC-07 | test-check-omp-port.py:105 | mutation | RED (3 of 39 failed) |
| SC-08 | — | uat | pending-uat |

One-line mutants of `.omp/extensions/harness-hooks.ts` in the pin (driver `notes/qa-c1-mutants-driver.md`,
output `notes/qa-c1-mutants.md`); unmutated control exit 0; restore `git status --porcelain` = `''`:

- SC-03 exit leg (drop `!Number(details.exitCode)`) → RED :4643
- SC-03 isError leg (drop `event.isError !== true`) → RED :4643
- SC-03 RESUME leg (drop `/^RESUME: \S+/m` test) → RED :4643
- SC-03 persona leg (drop `!currentAgent`) → RED :4643
- **SC-03 non-Main id leg (drop `runtimeAgentId === "Main"`) → GREEN**
- **SC-03 parent id leg (drop `!runtimeParentAgentId`) → GREEN**
- control: drop both id legs → RED :4643 (proves the fixture tests only the conjunction:
  `ompContext("/repo","child-1","Main")` sets id≠Main AND a parent)
- SC-05 always return a result object → RED :4613, :4661, :4696
- SC-05 non-trigger yields a label → RED :4643, :4696
- SC-05 drop tool_result `if (!currentAgent && !ompMainTask) return;` → RED :4696 (policy-call leg bound)
- SC-06 `sessionRenameLabel(42, output)` → typecheck exit 1, TS2345
- SC-07 lifecycle listener `pi.events.on(` → `pi.on(` → check-omp-port test exit 1 (live-tree case among 3 failed)

## Lead claims probed

1. Confirmed: SC-03 has no literal fail-first and cannot; mutation shows 4/6 legs bound, 2 not.
2. Confirmed by reading the pin: the guard is `event.isError !== true && !Number(details.exitCode)`
   (applies to both triggers); sign requires `/^RESUME: \S+/m` on output, not exit.
3. Herdr: SC-04 :4678 covers non-zero exit, no `HERDR_TAB_ID`, missing binary — content length 2,
   original kept, no `isError`, names still set. The 5 s kill (`setTimeout … child.kill()`) has **no test**.
4. Confirmed: :4696 + the policy-leg mutant.

## Findings (all T-01)

- F-1 · substance · med · SC-03 non-Main-id and parent-id legs each survive a one-line drop; add a
  sub fixture with id≠Main and no parent, and one with id=Main and a parent. Exposure: trigger
  contrived (an omp subagent always has both), vs_today no_worse, control harness → never must_fix.
- F-2 · substance · low · Herdr 5 s kill budget untested (a hung `herdr` would block the result).
  Exposure: plausible, no_worse, chance.
- F-3 · form · low · BRIEF's letter requires SC-03 to fail against base; a negative criterion cannot.
  The BRIEF should name SC-03 as mutation-proven (like SC-05–SC-07). Ruling is the lead's.
- F-4 · form · low · :4643 is absence-only (would pass if the handler never fired); its presence pair
  lives in :4613/:4661 on the same `host()` fixture and the mutants show the subject is bound.

## Principles applied

- Build the Lever — one scripted mutation driver (`qa-c1-mutants-driver.md`) applied, ran and reverted
  all 12 mutants with a byte restore and porcelain check, instead of hand edits.
