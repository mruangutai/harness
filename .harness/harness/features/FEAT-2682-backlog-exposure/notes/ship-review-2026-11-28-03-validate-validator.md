# Ship review: FEAT-2682 backlog exposure (2026-11-28)

**BLUF: shipped under the operator's standing instruction to take this feature through clean CI and merge, with open questions routed to fable-advisor.** Every issue `gh-sync.py backlog` files now states a DEC-260 exposure, as `nature:<exposure>:title`. The verb refuses a missing, malformed or discounted exposure, a spaced title and a colon-less item before any GitHub call. The briefing's backlog table carries the exposure. All 6 SCs are met, and validate run 03 passed with every reader PASS.

No report round was spawned. Assembled from:
- `runs/2026-11-28-01-plan-product/digest.md` (intake PASS)
- `runs/2026-11-28-02-validate-validator/digest.md` (FAIL, 3 must-fix)
- `runs/2026-11-28-03-validate-validator/digest.md` (PASS)

## Done when, graded

| Perspective | Verdict | SCs | Evidence |
|---|---|---|---|
| operator | met | SC-01, SC-02, SC-03, SC-06 | run 03 digest `sc_status`; red-first 37/37 |
| code maintainer | met | SC-04, SC-05 | run 03 digest; case P; panel_findings import, 0 value literals |

## Runs

- **Intake (product, PASS):** BRIEF SC-01..06 and a one-task plan.
- **Validate 02 (FAIL):**
  - `cmd_backlog` graded 3 against bar 4.
  - An unrated reason containing ':' was mis-filed.
  - A colon-less known nature exited 2 instead of 1.
  - All three were fixed in rework round 1 of 1, with a mutant proof per fix.
- **Validate 03 (PASS):** must_fix empty, severity_max med.

## Open questions and escalations

- **OQ-3** (colon rule), ruled by fable-advisor under the operator's delegation: option B, refuse a spaced title (`notes/answers-2026-11-28-fix-c1.md`). The accepted residual is that `unrated=reason:more` with no space after the colon still mis-files.
- **OQ-1** (qa's `cp` slipped past bash-write-guard): filed as #2733.
- **OQ-2:** the build receipt's code-grade and typecheck claims were wrong; they are corrected forward in the receipt.

## Spend

| Runs | Wall clock | Rework | Tokens |
|---|---|---|---|
| 3 | 34 min | 1 of 1 round, 25 of 45 min | not recorded |

## Amendments

| at | decision | reason | overruled |
|---|---|---|---|
| T-01.files | harness-ship.md step 2 added | FEAT-2643 moved the backlog item grammar there | no |

overrule rate: 0/1

## Post-pin form fix

After the run 03 PASS, without a re-gate: `briefing.md` and `harness-ship.md` now state that a title follows the exposure's ':' directly, as run 03's code reviewer advised, and the test module's docstring lists K7, K8 and P.

## Backlog (DEC-260 applied)

| ID | Nature | Exposure | Row |
|---|---|---|---|
| B-1 | bug | plausible/no_worse/adversary | Value-taking options are stripped before backlog validation, so an item placed as an option operand escapes the whole-batch refusal. It is never filed. |
| B-2 | chore | plausible/no_worse/harness | T-01 verify's red-first regex omits K7, K8 and P. Run-02 coverage gaps remain: flag non-admission, off-enum vs_today/control, the K6 shape, sync-off. |
| B-3 | chore | plausible/regression/user | A refused item is echoed as a repr, including its free-form reason. Low. |
| B-4 | chore | contrived/no_worse/harness, struck by DEC-260 | `refused_case` asserts the exit code, not the cause text. |
