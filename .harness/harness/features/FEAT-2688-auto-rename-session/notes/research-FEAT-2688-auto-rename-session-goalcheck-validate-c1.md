# Goal-check — FEAT-2688-auto-rename-session — validate cycle 1

Pin: review_sha 453f31d6b1e3681ba63cb903731fcb0f84dfac66, base 36ee67e584e521a1576b54cc67da734f515571bf. All content was read with `git show <sha>:<path>`. Run: 2026-11-28-02-validate-validator.

**BLUF: FAIL (low risk, one cheap remediation).** Five SCs are met: SC-01, SC-02, SC-04, SC-06 and SC-07. SC-05 is met on its own clauses, but its mutation receipt is still owed by qa. SC-03 is **partial**, for two reasons:
- Its two lineage legs ("non-`Main` agent id" and "parent agent id") are exercised only together, by one fixture.
- Its test has no fail-first evidence, and as a negative test it cannot have any.

SC-08 is pending-uat. Both perspectives are therefore **partial**. The shipped code holds every guard, which I confirmed by inspection. The gap is how well the tests defend that code, not how the product behaves.

## Perspectives

- **operator: partial.**
  - SC-01, SC-02 and SC-04 are met.
  - SC-03 is partial: the lineage legs are tested only together.
  - SC-08 (uat) is pending: no real omp host or Herdr tab has been exercised. This perspective cannot pass until the operator runs the UAT.
- **code maintainer: partial.**
  - Met:
    - The rename lives only in the omp host adapter. The diff to source and tests is exactly `.omp/extensions/harness-hooks.ts` and `tests/unit/omp-hooks.test.ts`. `sessionRenameLabel` is module-level and not exported (harness-hooks.ts at the pin, symbol `sessionRenameLabel`).
    - The adapter's behaviour, type check and port markers are unchanged (SC-05, SC-06, SC-07).
  - Not met as worded: "pinned by unit tests that failed before it existed".
    - `notes/fail-first-T-01.log` shows 6 fail and 2 pass at base. The two passing tests are SC-03 and SC-05.
    - SC-05 is a regression guard, so passing at base is correct for it.
    - SC-03 pins part of the new behaviour (its guards), and its test passed before the feature existed. The BRIEF's preamble requires every automated SC except SC-05–SC-07 to fail at base first. SC-03 is not exempted, and a negative test cannot meet that.
    - The plan's own intent asked for "SC-01 to SC-04 cases fail there", which cannot be satisfied for SC-03. This is a planning defect: I authored it and did not catch it.
    - The fair substitute is mutation evidence for each leg. None is on record at the pin, and qa is producing it in this run.

## SC rows

| SC | verdict | method | evidence |
|---|---|---|---|
| SC-01 | met | automated | omp-hooks.test.ts:4613. The test asserts exactly one name, and also covers a BUG id via `--id=`. It was red at base (fail-first log). Pin run: 8/8 green. |
| SC-02 | met | automated | omp-hooks.test.ts:4622 covers the stations ready, building and review, bare and wrapped. omp-hooks.test.ts:4634 covers last-wins across two features and over a hand-set name. Both were red at base. |
| SC-03 | partial | automated | omp-hooks.test.ts:4643 checks each of these legs separately: `details.exitCode: 3`, `isError: true`, no RESUME line, and a persona prompt on a Main context. The child case `ompContext("/repo","child-1","Main")` (test helper `ompContext`) sets a non-Main id **and** a parent together. Because the guard at harness-hooks.ts:2024 is `runtimeAgentId === "Main" && !runtimeParentAgentId`, dropping either half alone stays green [INFERENCE from the code; my mutation run was refused by bash-write-guard]. No fail-first is possible. |
| SC-04 | met | automated | omp-hooks.test.ts:4661 checks the exact argv. :4669 checks that nothing spawns without HERDR_ENV. :4678 checks a fake exit 1, an unset HERDR_TAB_ID and a missing binary: in each case there are exactly 2 content items, the original is first, the failure line follows, there is no `isError` key, and the name is still set. All were red at base. |
| SC-05 | met | automated | omp-hooks.test.ts:4696 checks that `git status` returns undefined with no policy calls. At the pin the whole file shows 282 pass, 0 fail. The one-line mutation receipt required by the BRIEF preamble is owed by qa. |
| SC-06 | met | automated | `bun run typecheck` exited 0 on a git-archive of the pin (my run). |
| SC-07 | met | automated | `python3 tests/integration/test-check-omp-port.py` on the pin archive printed "39/39 checks passed", exited 0 and printed no FAIL line. |
| SC-08 | pending-uat | uat | This needs the operator in a live omp + Herdr session. Automation never grades it. |

The lead's claims I checked:
- **Claim 2 holds.** The bash gate at harness-hooks.ts:2024–2025 requires `isError !== true` and `!Number(details.exitCode)` for both triggers. The sign trigger also needs `/^RESUME: \S+/m` in the output (`sessionRenameLabel`).
- **Claim 3 holds** by test, except the 5 s kill (harness-hooks.ts:2016). That clause comes from the plan's intent, not from an SC, and no test exercises it.
- **Claim 4 holds** (SC-05).

## Decision dispositions

`decisions_affected` has one entry: DEC-174 `keep`. Keep rows are not graded. For the record, its clause "the artifact under change is the artifact doing the checking" is present verbatim at `453f31d6:.harness/harness/docs/DECISIONS.md:4539` (§DEC-174, line 4505), and DECISIONS.md is unchanged from base to pin. No amend or strike rows exist, so there is no disposition row to grade.

## Findings (all against T-01)

1. **SC-03 lineage legs are only jointly defended.**
   - kind: substance. Exposure: trigger contrived (real omp subagents carry both id and parent), vs_today no_worse, control harness.
   - Severity: **low**, not must_fix.
   - Remedy: add two cases, (a) id `child-1` with no parent and (b) id `Main` with a parent, plus qa's per-leg mutation receipts.
2. **SC-03's fail-first obligation cannot be met as written.**
   - kind: form (a defect in the BRIEF preamble and the plan's intent). Exposure: routine, no_worse, harness.
   - Severity: med.
   - Remedy: the operator or lead rules that mutation substitutes for fail-first on SC-03. Otherwise the code-maintainer perspective stays partial.
3. **The 5 s herdr kill budget is untested.**
   - kind: substance. Exposure: plausible (a hung herdr), no_worse, chance.
   - Severity: low. Advisory: no SC names the budget.

## Commands run (pin archive /tmp/fg2688.0niE, HARNESS_AGENT_TYPE unset)

- `bun test tests/unit/omp-hooks.test.ts -t FEAT-2688`: 8 pass, 0 fail. The whole file: 282 pass, 0 fail.
- `bun run typecheck`: exit 0.
- `python3 tests/integration/test-check-omp-port.py`: 39/39, exit 0, 0 FAIL lines.
- Mutation probes were attempted but refused by bash-write-guard (relative `.omp/...` redirect target). None ran.

## Open questions

- Q-1: Will the lead or operator accept per-leg mutation evidence in place of fail-first for SC-03, and treat the code-maintainer perspective's "failed before it existed" as covering only SC-01, SC-02 and SC-04? Non-blocking for qa. It decides whether the code-maintainer perspective can reach pass.
