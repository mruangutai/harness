# QA gate — FEAT-2688 · validate run 2026-11-28-03-validate-validator · cycle 2

**BLUF: PASS.** At pin `b8a91e85597fa82f78601a31d949e68de0ab23c8`, `unit` and `integration`, the two kinds
`change_type: feature` requires, are green. Each ran once from the managed pin and wrote a receipt. `bun run typecheck`
exits 0. All c1 gaps are closed by a test that goes red:

- SC-03: all six guards each redden on their own, including the two M3 legs that survived in c1.
- M1, M2 and G1 (both directions) each redden.

The fix cycle's new tests were reproduced red against c1 source. SC-01/02/04 still fail naturally against base. Two
non-gating findings: F-1 is an echo residual of M1's summary; F-2 says SC-07's named integration test no longer reads
`harness-hooks.ts`, a main-branch change. SC-08 is pending-uat.

**Diff-range correction (sent to the lead).** 453f31d6 is not an ancestor of the pin. After c1, the branch was rebased
onto main `f0218da7`, and `d970aae4` is the rebased c1 commit. Its hooks and test blobs are byte-identical to
453f31d6's. The real ranges are:

- feature diff: `f0218da7..b8a91e85`, two product files
- fix diff: `d970aae4..b8a91e85`

`harness-hooks.ts` has the same md5 (`ce39d41a…`) at 36ee67e5 and at f0218da7, so the BRIEF's base copy still holds.

## Matrix (policy read at the pin, D-01/DEC-256)

- Policy source: repo `mruangutai/harness` (unbound, `factory: null`), commit `b8a91e85597fa82f78601a31d949e68de0ab23c8`,
  path `.harness/harness.json`.
- T-01 has `change_type: feature`, so `always: [unit, integration]` applies.
- `when: ui if has_interaction_flow` does not apply: the change has no UI surface.
- Pin prep: `bun install --frozen-lockfile`. The pin was clean before and after.
- Runner command (DEC-255):
  `env -u HARNESS_AGENT_TYPE python3 <pin>/.claude/skills/harness/bin/run-unit-tests.py --kind <k> --shard 1/1 --manifest <FD>/runs/2026-11-28-03-validate-validator/qa/manifest-<k>.json`

| kind | state | discovered files / evidence | receipt |
|---|---|---|---|
| unit | satisfied | 75/75 files. `tests/unit/test-omp-hooks.py` runs `bun test tests/unit/omp-hooks.test.ts`: **285 pass, 0 fail** (c1 had 282; the fix adds 3). Runner exit 0 | `manifest-unit.json` sha256 `ea5dfb88…52d7`, tested_commit = pin, runner_exit 0 |
| integration | satisfied | 94/94 files. `tests/integration/test-check-omp-port.py`: 36/36 checks, including `PASS live provider-neutral tree passes`. `test-typescript-typecheck.py` passes. Runner exit 0 | `manifest-integration.json` sha256 `9a882a3e…53cf`, tested_commit = pin, runner_exit 0 |
| typecheck (not in the matrix; SC-06) | satisfied | `bun run typecheck` exits 0 | — |

The T-01 verify lines were also run in the pin: `bun run typecheck` exits 0, and `python3 tests/integration/test-check-omp-port.py`
reports 36/36 with exit 0. The `FAIL BUG-1290 …` lines in the unit log are `test-factory-claim-mutation.py`'s own passing proof.
Full runner output is in `qa-c2-runner-unit.md` and `qa-c2-runner-integration.md`.

## Fail-first

Method (P-07, whole-tree): `git archive <sha>`, overlay the pin's `omp-hooks.test.ts`, then run
`bun test tests/unit/omp-hooks.test.ts -t "session rename"`. Output is in `qa-c2-failfirst-repro.md`.

- **Base 36ee67e5:** 7 fail, 4 pass, exit 1. The reds are SC-01 :4613, SC-02 :4622 :4634 :4680, and SC-04 :4691 :4699 :4708.
  This matches c1. :4708 is a signature-absent TypeError, the same as in c1.
- **c1 source 453f31d6:** 2 fail, 9 pass, exit 1. This matches `fail-first-fix-c1.log` exactly. Both reds are semantic:
  - :4672 received `["FEAT-1: worktree create · plan"]` where `[]` was expected (M1).
  - :4680 received `[]` where the build label was expected (G1). This test stops at its G1 assertion against c1, so its
    M2 leg is proven by the M2 mutant below instead.

## Mutation (one clause each; managed pin; restore porcelain `''`)

The unmutated control is 285 pass and 0 fail. Driver source and output: `qa-c2-driver-and-probe.md`, `qa-c2-mutants.md`.

| mutant | result | reddened |
|---|---|---|
| exit gate dropped from create (SC-03 exit leg; G1 create direction) | RED | :4643, :4672 |
| isError guard dropped | RED | :4643 |
| RESUME requirement dropped | RED | :4643 |
| persona guard `!currentAgent` dropped | RED | :4643 |
| non-Main id guard dropped (**c1 GREEN**) | RED | :4661 |
| parent id guard dropped (**c1 GREEN**) | RED | :4661 |
| M1: create matched by `/\bcreate\b/` anywhere | RED | :4672 |
| M2: extractor reverted to the c1 blob's `[^\s"']+` (byte-identical) | RED | :4680 |
| G1: exit gate re-applied to the sign trigger | RED | :4680 |
| SC-05: always return / non-trigger label / drop policy early return | RED ×3 | :4613/:4691/:4726; :4643/:4672/:4726; :4726 plus a lifecycle test |
| SC-06: `sessionRenameLabel(42, …)` | RED | TS2345 |
| SC-07: `pi.events.on("task:subagent:lifecycle"` → `pi.on(` | **GREEN** in test-check-omp-port.py; **RED** in omp-hooks.test.ts (3 lifecycle tests) | see F-2 |

No mutant stayed green within its SC's own test, so no fixture-liveness follow-up was needed.

## Sibling preservation (probe, `qa-c2-driver-and-probe.md`)

`sessionRenameLabel` was evaluated as committed at 453f31d6 and at b8a91e85. These cases give the same result at both:

- unquoted `--file <p>` → build
- `--file=<p>` → build
- `--file "<p>"` → build
- plain `create --id` → plan
- `create --id=` → plan
- quoted script path → plan
- create with exit 3 → none
- sign without RESUME → none
- uppercase slug → none
- `create && path --id FEAT-2-y` → plan for FEAT-1

These cases changed, each as intended:

- `path --id FEAT-1-x-create`, `path --id FEAT-1-worktree-create` and `discard --id FEAT-1-create`: plan at c1 → none
- quoted spaced `--file`: none at c1 → build
- RESUME plus exit 1: none at c1 → build

## Findings (T-01; non-gating)

- **F-1 · substance · low · advisory.** The `echo`/`printf` leg of M1's c1 summary is still open, one boundary past the
  must_fix text. The pin probe sends `echo python3 …/feature-worktree.py create --id FEAT-1-x` (exit 0) to
  `FEAT-1: x · plan`, which is the same as c1. `grep "feature-worktree.py create" …` no longer renames.
  - Exposure: trigger contrived; vs_today regression against base (no_worse against c1); control user.
  - Scenario: the operator echoes a create line to show it, and the title and tab switch to a feature that was never created.
  - M1's must_fix wording (subcommand anchoring plus the path-lookup test) is met.
- **F-2 · form · low.** SC-07's wording no longer holds at the pin. The BRIEF says test-check-omp-port.py
  "runs check-omp-port.py over the real `harness-hooks.ts`". Since main's `008a2828` (#2698), merged here by the rebase,
  `check-omp-port.py` has 0 references to `extensions` or `hooks.ts`. The lifecycle-marker mutant therefore stays GREEN
  there and reddens 3 cases in omp-hooks.test.ts (`qa-c2-sc07-control.md`). The integration test still passes, so SC-07
  is met on its literal "still passes" clause, but its own test cannot fail on this file. The marker guard now lives in
  the unit kind.
  - Exposure: trigger routine; vs_today no_worse; control harness.
  - Scenario: a later edit drops a wiring marker. SC-07's named test stays green, and only the unit kind catches it.
  - Ruling on whether SC-07 evidence should name the unit test: lead or pm.
- A1, A2 and A3 are unchanged by the fix: `renameSession` and the herdr timer were not touched (`d970aae4..b8a91e85`).

## Principles applied

- **Build the Lever:** one scripted driver (`/tmp/feat2688-qa-c2/mutants.py`, source in `qa-c2-driver-and-probe.md`)
  applied, ran and byte-restored all 14 mutants. A second script (the probe) diffed both SHAs over 18 inputs, so nothing
  was hand-edited.
