# QA gate — FEAT-2643-ship-before-merge, validate run 2026-11-28-04-validate-validator, cycle 1

**VERDICT: FAIL.** The test_matrix floor is unit + integration (`cross_module` on T-01, T-02 and T-04; T-03 is `docs`, so it adds nothing). Unit passes. **Integration fails at the pin.** `tests/integration/test-check-state-feat59.py` dies with `NameError: name '_one_saying' is not defined`, so SC-16 is unmet. This is a merge regression on the feature branch: both parents are green and the merge is red. Fail-first evidence exists for 17 of the 18 automated SCs. For SC-03, the BRIEF requires the no-file-write assertion to fail at base, and it passes there. Two clauses are not discriminating: one is proven by a mutant (SC-25, the gh-sync.py inside the worktree), and the other is green at base (SC-03, no file written).

## Matrix (D-01/DEC-256: policy read at the pin)

- Repository is `mruangutai/harness` (unbound Harness feature, so the feature's own repository). Commit `116a9c2fc814d56a5319babf2b9496481d4e4ad7` (feature.json `review_sha`). Blob is `git show 116a9c2f:.harness/harness.json`.
- `test_matrix.cross_module.always = [unit, integration]` and `docs.always = []`. There are no `when:` rows for either type. `typecheck` is active but no matrix row names it, and the diff has no `.ts`/`.tsx` file (`git diff --name-only origin/main...116a9c2f`). `component` and `ui` are unresolved but not required.

| kind | state | cmd (from the managed pin, `HARNESS_AGENT_TYPE` unset) | result |
|---|---|---|---|
| unit | satisfied | `python3 <pin>/.claude/skills/harness/bin/run-unit-tests.py --kind unit --shard 1/1 --manifest <run>/qa/manifest-unit.json` | exit 0; 76 files selected and completed, every returncode 0 |
| integration | satisfied (named tests ran) but **red** | same, `--kind integration` | **exit 1**; 94 files selected and completed; one returncode 1: `test-check-state-feat59.py` |

Receipts (runner-written, never edited): `runs/2026-11-28-04-validate-validator/qa/manifest-unit.json` (sha256 455fb48f…, `runner_exit: 0`) and `…/manifest-integration.json` (sha256 bf31617d…, `runner_exit: 1`). Both have `tested_commit = 116a9c2f…`.

Discovered sets: every one of the 29 test files the feature adds or modifies (`git diff --diff-filter=AM origin/main...116a9c2f -- tests/unit tests/integration`) is in a receipt's `selected_files`, and none is missing. The three changed non-test files are `canonical-reader-classification.json`, `check_state_support.py` and `gh_sync_support.py`, and the tests import them. The pass/fail grade comes from the receipts' per-file `returncode`, not from `^FAIL` counts. The unit log reprints `FAIL BUG-1290 …` lines (the test-factory-claim-mutation proof), and the file that prints them has returncode 0.

Candidate versus installed: the diff changes `validate-digest.py` and check-state. The installed control-plane `validate-digest.py` (checkout 36ee67e5) has sha256 eba413de…; the candidate at the pin has feba82f6…. The candidate's behaviour was proven only by tests run from the pin. bun was installed in the pin (`bun install --frozen-lockfile`, exit 0) before the integration run.

### The integration failure (SC-16), verbatim

```
----- test-check-state-feat59.py (exit 1, 10.78s) -----
  File ".../tests/integration/test-check-state-feat59.py", line 452, in case_inv40_signed_text_detects_unledgered_edits
    _one_saying(v, "T-01") and "record-amendments" in v[0] and "T-02" not in v[0], out[:500])
NameError: name '_one_saying' is not defined
FAIL test-check-state-feat59.py
```

Attribution (P-15: whole trees, one per parent):

| tree | `_one_saying` defs / uses | `test-check-state-feat59.py` |
|---|---|---|
| 080d39ee (first parent, the feature tip before the merge) | 0 / 0 | exit 0 |
| 99e623b7 (second parent, main) | 1 / 13 | exit 0 (112/112) |
| 207392e5 and 116a9c2f | 0 / 4 | exit 1 |

T-01 deleted `_one_saying` with the INV-44 block. Main's #2667 (7701b01f) added four new uses in `case_inv40_signed_text`, and the merge resolution kept both changes. The test file belongs to T-01 (`files:` line 541), so the fix is T-01's. T-01's own `verify:` (plan.yaml:551) also runs this file, and at the pin that verify fails too. The receipts for T-01..T-03 predate the merge, which is why they report integration green.

## Fail-first: new tests run against code without the feature

Three trees were used:

- **A**: base `0b5aa6e4` code with the pre-merge feature tests (080d39ee).
- **B**: main tip `99e623b7` code, which has no FEAT-2643 code, with the pin's tests.
- **M1..M3**: the pin with one in-memory-equivalent mutant each, under /tmp.

Each file was run whole-process from its own tree root (driver `/tmp/qa2643-ff.py`, logs `/tmp/qa2643-ff/*.log`; these are ephemeral). A and B agree on every row below.

| SC | covering test (pin) | red without the feature (A and B) | tier |
|---|---|---|---|
| SC-01 | tests/integration/test-gh-sync-ship.py:117 `_sc01_finalize_commits` | all 4 SC-01 checks FAIL: the verb is absent | signature-absent (as the BRIEF names it) |
| SC-02 | test-gh-sync-ship.py:137-158, five `_FINALIZE_REFUSALS` | 5/5 FAIL | signature-absent. Each case asserts its own cause text first, so a dropped check changes the cause and reddens (reasoned, not mutated) |
| SC-03 | test-gh-sync-ship.py:59, 74, 87, 103 | refusal, worktree and no-auth cases FAIL (semantic). **The no-file-write case (:59) PASSES at base in A and B** | **gap; see F-2** |
| SC-04 | tests/integration/test-post-merge-sweep.py:1301 | both FAIL: finalize is absent and the worktree is not removed | semantic |
| SC-05 | tests/unit/test-shipped.py:62-170 (nine cases, each its own check) | ModuleNotFoundError `shipped`. As the BRIEF directs, the semantic red is SC-07's | signature-absent plus SC-07 |
| SC-07 | test-check-state-shipped.py:341, 346, 353; test-check-state-records.py:102 (INV-32 window), :404 (inv33.c2); test-check-plan-routes.py `case_24` | FAIL: shipped note printed for the unlanded done feature; INV-17 `0 != 1`; INV-32 window leg `False`; inv33.c2; case_24 | semantic |
| SC-10 | tests/integration/test-check-state-inv26.py `case_window` | the backlog case FAILs with `board calls: []`, so the done feature is dropped before the board read. The landed case is ok at base, which is the preserved behaviour | semantic |
| SC-15 | runner `--kind unit` | n/a (whole-suite criterion) | receipt exit 0 |
| SC-16 | runner `--kind integration` | n/a | **receipt exit 1: unmet** |
| SC-18 | test-post-merge-sweep.py:1329 | FAIL: stdout shows `SHIP-RAN`, so the base sweep calls ship for a landed abandoned feature | semantic |
| SC-19 | tests/integration/test-gh-sync-abandon.py:103, 124 | FAIL `rc=0 changed=[]`: HEAD unchanged, plan.yaml dirty | semantic |
| SC-20 | test-gh-sync-abandon.py:162-235 | numeric, CRLF, none, bad-value, label-fail and dry-run all FAIL. At 77 the base body is `b'dropped\ndropped\n'`, with no successor line | semantic |
| SC-21 | test-gh-sync-abandon.py:238-276 | all three refusals FAIL. On main the base gives rc=0 with `issue comment 40`, `PATCH …state=closed` and more recorded as mutations. The two dry runs are ok at base, which is the preserved behaviour | semantic |
| SC-22 | test-post-merge-sweep.py:1343 | FAIL: the base sweep never removes the tree | semantic |
| SC-25 | test-post-merge-sweep.py:1380-1438 | 6/6 FAIL: base abandon keeps the worktree and branch | semantic; **but see F-3** |
| SC-26 | tests/unit/test-factory-config.py (T-02/FEAT-61 rows), test-feature-record.py:821, :1477, test-digest-schemas.py:430 | factory-config 4 FAIL; `--kind reject` gives `2 != 0` (base exits 0); strict schema `[]` (base accepts); orchestrator judgement leg FAILs | semantic. The status-rejected leg is base-green (F-4) |
| SC-27 | tests/integration/test-plan-merge.py `_rejected_refused_abandoned_accepted`, test-validate-digest.py DEC-262 cases | both plan-merge verbs FAIL (base accepts `rejected`); the validate-digest judgement case gives `expected REJECT, got PASS` | semantic. The status-rejected case reddens only on reason text (F-4) |
| SC-29 | test-post-merge-sweep.py:1444-1498, four functions | 4/4 FAIL: base abandon proceeds | semantic |

## Discrimination (mutants at the pin)

- **M3: drop `_refuse_unshipped_ship` (gh-sync.py:2538).** The SC-03 never-merged and no-auth cases go red. The gate is discriminating.
- **M2: put `rejected` back in `harness-orchestrator.json`'s status enum.** The unit test (digest-schemas:430) goes red (`[] is not true`), and the validate-digest status-rejected case goes red while the judgement case stays ok. Both are discriminating at the pin.
- **M1: drop the "this gh-sync.py lies inside the worktree" guard (gh-sync.py:1861).** test-post-merge-sweep.py stays **94/94 green**. A direct run under M1 shows the refusal now comes from the untracked-work preflight (`171 change(s) would be discarded … abandon refused: … uncommitted or untracked work`), because `copytree` leaves the copied bin/ untracked in the worktree.

## Findings

- **F-1 (substance, high, must_fix; T-01).** At the pin the integration suite exits 1 (NameError above), which fails SC-16. Scenario: CI on the PR fails this file, and T-01's own verify fails too. Exposure: trigger routine; vs_today regression; control harness.
- **F-2 (substance, med; T-02, test-gh-sync-ship.py).** The BRIEF requires SC-03's no-file-write assertion to fail at base first, and it passes in both A and B. The fixture's plan is already `done` and the stub returns no merged PR, so base `ship`'s writes (station done, `_record_pr`) are byte no-ops on it. Scenario: if someone restores the `_record_pr` write to ship, this assertion stays green. Discrimination is unshown, not disproven (O-05). Exposure: plausible; no_worse; harness.
- **F-3 (substance, med; T-02, test-post-merge-sweep.py:1425).** The SC-25 clause "a gh-sync.py inside the worktree is refused before any gh mutation" is not discriminating (M1 proof). The case asserts exit 1, no mutation and an intact tree, but never the cause. Scenario: if the self-location guard is deleted, a run with `--discard-uncommitted` lets the in-worktree script delete its own checkout, and the suite stays green. Exposure: plausible; regression-undetected; harness.
- **F-4 (form, low; T-04).** The SC-26 unit leg `errors(make(status="rejected"))` passes at base, where it is refused for the missing `judgement` and `cycles_used`, not for the status. The SC-27 validate-digest status-rejected case reddens at base only on reason text. Neither test shows "accepted at base" with its own fixture. Base acceptance was established separately: at 99e623b7 a status-rejected digest with a reject mapping returns `errors == []`. Both legs discriminate against the enum mutant (M2).
- **F-5 (form, low; T-01, test-check-state-records.py:126-134).** The INV-32 PR-window leg that SC-07 requires as its own case is folded into one `all(checks)` assertion with four other legs. The failure detail prints the list, so it can be diagnosed, but it is not a separate assertion. The landed-done leg was also weakened from `"PF-graded" in done` to `"FEAT-INV32" not in done`, while the docstring still claims that the shipped exemption "cannot pass by reading nothing". As written, it can.
- **F-6 (form, low; T-02).** Minor coverage gaps:
  - SC-01's "feature.json when it changed" is never exercised, because the fixture changes only plan.yaml and backlog-issues.json.
  - SC-29(d) checks `gh-sync: FAILED` and `comment #51` anywhere in the output, not on one line.
  - SC-04 asserts the `--body-file` argv but not that the parent comment was posted.

SC-17 (uat) is left to ship.

## Open questions

none blocking beyond F-1's fix, which returns to T-01's owner (the main session under DEC-174).

## Principles applied

- **Build the Lever**: one driver (`/tmp/qa2643-ff.py`) ran every changed test over the base, main-tip and mutant trees, instead of hand-running files one by one. It is not in the diff, because QA authors nothing here.
