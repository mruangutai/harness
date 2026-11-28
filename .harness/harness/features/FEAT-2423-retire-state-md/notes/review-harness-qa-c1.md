# QA gate — FEAT-2423-retire-state-md, run 2026-11-28-03-validate-validator

**Verdict: PASS.** `matrix_ok: true`, suite green on both required kinds. Every `verify: automated` SC (SC-04, SC-06, SC-07, SC-08) has a named test, and each one was **red at base `f5853fd8` in my own run**. That includes `tests/integration/test-check-state-table.py` failing at base, which SC-04 requires. One low advisory, F-01, is listed below. It is not must-fix.

## Matrix (D-01, DEC-256)
- **Policy blob:** repository `mruangutai/harness` (unbound Harness feature), commit `3f6011d02bc53e82877ce0c8b40b86d6e8ce0a8c`, read with `git show 3f6011d0:.harness/harness.json`, keys `test_matrix` and `test_kinds`.
- **Change types:** T-01 is `cross_module` (always unit and integration). T-02 is `logic` (always unit). T-03 through T-07 are `docs` (always nothing). So the required set is **unit and integration**. No `when:` clause applies.
- **Kinds outside the matrix:**
  - typecheck is not in the matrix, and the diff touches no `.ts` file.
  - The locally_run kinds' `detect` files (`tests/manual/probe-*.py`) are untouched, so none is triggered.
  - component and ui are unresolved, but no started task requires them.

| kind | state | cmd | result |
|---|---|---|---|
| unit | satisfied | `python3 .claude/skills/harness/bin/run-unit-tests.py --kind unit --shard 1/1 --manifest <qa>/manifest-unit.json` | exit 0, 75/75 files exit 0 |
| integration | satisfied | `… --kind integration --shard 1/1 --manifest <qa>/manifest-integration.json` | exit 0, 94/94 files exit 0, 0 `^FAIL` lines |

## Runner receipts (DEC-255)
- **Checkout:** managed pin `.claude/worktrees/.pins/FEAT-2423-retire-state-md--2026-11-28-03-validate-validator--harness-qa`. HEAD is `3f6011d02bc53e82877ce0c8b40b86d6e8ce0a8c`, and `git status --porcelain` was clean.
  - `bun install --frozen-lockfile` was run first (typescript@7.0.2).
  - Both kinds ran with `HARNESS_AGENT_TYPE` unset, one kind at a time and alone.
- **Interpreter:** this host's `/opt/homebrew/bin/python3`, Python 3.15.2. This is not CI.
- **Receipts:** in `runs/2026-11-28-03-validate-validator/qa/`. Both carry `tested_commit` = review_sha, `runner_exit` 0, and selected = completed.

| receipt | files (selected = completed) | sha256 |
|---|---|---|
| `manifest-unit.json` | 75 | `d13f781e…8666` |
| `manifest-integration.json` | 94 | `432c50ce…9259` |

- **Self-check:** I ran `check-integration-shards.py`'s `discover_expected` and `evidence_defects` with validate-digest.py's call shape. Expected was unit 75 and integration 94, with defects `[]` for both.
- **Runner output, unit:** `pool: 8 workers, 75 files, 23.08s wall`. Slowest: test-feature-record.py 21.10s, test-omp-hooks.py 20.15s, test-wayfind.py 6.98s.
  - The 4 `^FAIL` lines are test-factory-claim-mutation.py's own BUG-1290 and KEY-COLLAPSE mutation proof. That file prints them and then `PASS test-factory-claim-mutation.py`, exit 0 (repo G-09).
- **Runner output, integration:** `pool: 8 workers, 94 files, 152.62s wall`. Slowest: test-gh-sync-abandon.py 81.10s, test-check-plan-routes.py 66.18s, test-omp-native-gate-runtime.py 58.19s. The run ended `ALL PASSED.` with zero `^FAIL` lines.
  - test-check-plan-routes.py passed the first time, so no case_19 solo rerun was needed. Host load averages were 2.82 at start and 17.84 at end.
- **Raw logs:** `/tmp/qa2423-unit.log` (4374 lines) and `/tmp/qa2423-integ.log` (8807 lines). Every file's `----- name (exit 0, …)` header is in them, and none is non-zero. They are scratch files outside my grant and are deleted on return; the receipts' `completed_files` hold the per-file record.

## Phase 1 expectations (from BRIEF and plan only)
1. A `--list` and catalogue case showing INV-2/5 retired with DEC-129, INV-23 reading only feature.json and CLAUDE.md, and no number duplicated (SC-04).
2. A check-domain subprocess case covering three budget denials, each bound to its own diagnostic, plus the exact Routing sentence (SC-06).
3. Each touched integration and unit suite green, with retargets keeping their property (SC-07, SC-08).

All three exist. No coverage gap against Phase 1.

## fail_first — my own runs
- **Method:** two whole-tree swaps, never partial (P-07).
  - *Base swap:* `/tmp/qa2423-base` is the `git archive f5853fd8` tree with the pin's `tests/` overlaid, committed as `f9cb480d`.
  - *Inverse swap:* `/tmp/qa2423-inv` is the `git archive 3f6011d0` tree with base `tests/`, committed as `e3acb01f`. It shows which old suites the production change broke, which is why the retargets were needed.
- **Mutants:** run on a pristine `git archive 3f6011d0` copy, `/tmp/qa2423-mut`. The file was restored after each, and `git status --porcelain` came back empty.

### SC-04 (integration)
**Test:** `tests/integration/test-check-state-table.py:126` (`case_retired_numbers`, called at :143), plus the `--list` checks at :104-123.

- **Red at base** (exit 1, natural red): `5 of 30 checks failed`.
  - `FAIL --list names every active row once … INV-51 the last active row (eight retired rows follow the active ones)`
  - `FAIL --list carries the retired numbers, marked retired, never as runnable rows`
  - `FAIL --list INV-23 reads exactly the feature.json glob and CLAUDE.md`
  - `FAIL INV-2 is listed retired and cites DEC-129`
  - `FAIL INV-5 is listed retired and cites DEC-129`
- **Green at pin:** all four of the SC-04 lines PASS.
- **No-duplicate clause:** it is green at base, because base has no duplicate. Mutant M6 adds `"INV-3"` to RETIRED. The result is `FAIL no name is both an INVARIANTS row and a RETIRED key, and none occurs twice` (exit 1), so the clause discriminates.

### SC-06 (integration)
**Test:** `tests/integration/test-check-domain-post.py:932` (`run_budget_denials_route_to_live_records`).

**What it asserts:**
- (a) An orchestrator Write of a 301-line feature.json exits 2 with `It is data a script parses, not a journal.` and no `schema`.
- (b) A 70-line handoff exits 2 with `handoff note is 70 lines — cap is 60.` The case asserts `len(handoff.splitlines()) == 70` and excludes `missing required section` and `Authority pointer`.
- (b) An 81-line CLAUDE.md exits 2 with `CLAUDE.md is 81 lines — budget is 80 (DEC-181).`
- (c) Every stripped `Routing:` line equals the exact ROUTING sentence, and (a) prints at least one.

**Red at base** (exit 1, natural red): `FAIL (c) every routing line names the live records, and (a) prints one`. The captured routes were `[["Routing: current truth REPLACES STATE.md ## Current; per-run findings go in that run's digest.md; rationale goes in notes/. State files carry no history."], [], []]`. (a) and both (b) legs PASS at base, as expected, because those budgets did not change.

**Mutants for each leg** (M0 is the unmutated control):

| mutant | the 70-line handoff leg | the 81-line CLAUDE.md leg | (a) | (c) |
|---|---|---|---|---|
| M0 none | PASS | PASS | PASS | PASS |
| M1 handoff cap 60→80 | **FAIL** | PASS | PASS | PASS |
| M2 CLAUDE.md budget 80→100 | PASS | **FAIL** | PASS | PASS |
| M3 feature.json budget ×10 | PASS | PASS | **FAIL** | **FAIL** |
| M4 ROUTING sentence names the old file | PASS | PASS | PASS | **FAIL** |

Each leg reddens alone under its own mutant.

### SC-07 (integration)
**Tests:** the 16 named suites. All exit 0 at the pin, with per-file `PASS <file>` in the receipt run and no `^FAIL` line.

- **Red at base (base swap):**
  - `test-check-state-table.py`: see SC-04.
  - `test-check-domain-post.py`: see SC-06.
  - `test-validate-feature-json.py`: 4 of 82 failed (`rejected_undeclared_*`). It asserts the new `_REDIRECT` literal.
- **Red under the inverse swap:** old tests failed against the new code, so the retargets were required.
  - `test-check-state-plans.py`: 3 of 49 failed (n/STATE.md over, q/inv5, inv34.d).
  - `test-check-state-table.py`: 10 FAIL lines.
  - `test-check-state-entry.py`: case (o) failed.
  - `test-check-domain-approval.py`: 2 T-09 rows failed.
  - `test-check-domain-post.py`: the SWEEP STATE.md row failed.
  - `test-check-domain-worktree.py`: 6 failed.
  - `test-validate-feature-json.py`: 4 failed.
  - `test-checker-structure-locks.py`: exit 1 on `AssertionError: mutant anchor 'def inv_2(ctx, feat):…' owned by 0 file(s)`.
- **Green under both swaps:** shipped, records, claims, harness-yaml, structure-audit, merge-gitignore, plan-routes and skill-weight. These are comment-only or vehicle-free retargets, so discrimination is unshown and is not claimed (O-05).

### SC-08 (unit)
**Tests:** the 5 named suites. All exit 0 at the pin (`PASS <file>` in the receipt run).

- **Inverse swap:** `test-answers-provenance.py` exits 1 with `FileNotFoundError … templates/STATE.md`, so the old suite cannot run on the new tree. The other four are green under both swaps.
- **Build receipt's claim:** its red for the rewritten provenance case is a mutant-copy run that I did not reproduce. I treat it as narrative tier.
- **Grading:** SC-08 is graded on exit-0 status plus the base and inverse evidence above.

## Findings

**F-01 — low · substance · task T-02**
- **Problem:** the SC-06 case excludes only `missing required section` and `Authority pointer` from the handoff stderr. SC-06 says "no section **or Done when** problem". A Done-when problem that is not an Authority problem is not excluded.
- **Mutant M5:** `handoff_done_when.problems` was made to also return `## Done when Scope: value must be non-empty; follow templates/HANDOFF.md`.
  - `run_budget_denials_route_to_live_records` stays fully **green**. Its stderr carries that message beside the cap.
  - Other cases in the same file redden (file exit 1), so the suite as a whole catches M5. The named case does not.
- **Failure scenario:** a later fixture edit to `_handoff_text` or `_write_handoff_plan` that breaks only the Done-when Scope or grammar would let leg (b) pass while exit 2 no longer rests on the cap alone.
- **Exposure:** trigger contrived, vs_today no_worse, control harness. By the DEC-260 practicality rule it is at most low and never must-fix.
- **Repair, if wanted:** add the absent needle `follow templates/HANDOFF.md`.

## Coverage gaps / test-first audit
- No Phase 1 gap.
- Test-first order cannot be read from history, because each task landed tests and code in one commit. My base-swap reds above stand in for it.

## Principles applied
- None citable: the only leaf in play, Build the Lever, counts only when the diff carries the script, and my `/tmp` drivers are deleted on return.
