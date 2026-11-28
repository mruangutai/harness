# QA gate: FEAT-2643-ship-before-merge, fix run 2026-11-28-05-fix-validator (fix c1)

**VERDICT: PASS.** At `9915590efab322fe236797b08137863224be4596` (the pin and the fixed tip), both required kinds are green: unit has 76 of 76 files at returncode 0 (runner exit 0), and integration has 94 of 94 (runner exit 0). `test-check-state-feat59.py` passes 102/102. `matrix_ok` holds. Must-fix items 1–6 are **resolved**. Each changed or new test has a recorded failing run: against the pre-fix code where a pre-fix defect exists, and against a named mutant where the fix changed only the test. In each mutant case, a control run of c1's version of the test stays green or misses the leg. There are no regressions and nothing else is red. Items 7 and 8 are docs (T-03 and T-01 prose) and outside the QA lens, so I did not assess them. This note is the only independent evidence on these fixes so far (O-07).

## Matrix (D-01/DEC-256: policy read at the pin)

- **Policy source.** Repository `mruangutai/harness` (an unbound Harness feature). Commit `9915590e…`. Blob: `git show 9915590e:.harness/harness.json`.
- **Required kinds.** `test_matrix.cross_module.always = [unit, integration]` (T-01, T-02 and T-04 are `cross_module`). `docs.always = []` (T-03). No `when:` rows apply.
- **Kinds not required.** `typecheck` is active, but no row names it, and `git diff --name-only origin/main...9915590e` has 0 `.ts`/`.tsx` files. `component` and `ui` are unresolved but not required.
- **Checkout.** Managed pin `pinned-checkout.py add … --sha 9915590e…`. `worktree-state.py --verify` exit 0 ("converged"). `git status --porcelain` is empty in the pin, with `bun install --frozen-lockfile` run first. The pin was removed on return (exit 0).
- **Runner.** Installed control-plane `run-unit-tests.py` sha256 `6bb0b8c35006412c…` is byte-identical to the candidate's. Both kinds ran with `HARNESS_AGENT_TYPE` unset.

| kind | state | command (run once each, from the pin) | result |
|---|---|---|---|
| unit | satisfied | `python3 <pin>/.claude/skills/harness/bin/run-unit-tests.py --kind unit --shard 1/1 --manifest <run>/qa/manifest-unit.json` | exit 0; 76 selected = 76 completed, all returncode 0 |
| integration | satisfied | same command with `--kind integration` | exit 0; 94 selected = 94 completed, all returncode 0 |

**Receipts.** Both were written by the runner and never edited:

- `runs/2026-11-28-05-fix-validator/qa/manifest-unit.json`: sha256 `4d347d3f83cbabec…`.
- `…/manifest-integration.json`: sha256 `e19d99b77e76c4e2…`.

Both receipts record `tested_commit = 9915590e…` and `runner_exit 0`. The full runner output is in `/tmp/qa2643fx-unit.log` and `/tmp/qa2643fx-integ.log` (ephemeral). Every test file the feature adds or modifies (`origin/main...9915590e`, 32 paths) appears in a receipt's `selected_files`. The three non-`test-` paths among them are support/fixture files, and those tests import them.

**Run id.** `2026-11-28-05-fix-validator` does not match `validate-digest.py`'s `_FIX_RUN` (`(?:^|-)fix-c[0-9]+-validator$`, line 3051). If the dispatch forwards `harness_mission: fix`, `_fix_run` raises `_Untrusted` on the mismatch. Without it, the run is graded under the validate rule, which requires `tested_commit == review_sha`, and that holds. This is open question Q-1, for the lead.

## Must-fix items 1–6: fail-first

**Method.** Driver `/tmp/qa2643fx-ff.py`:

- Each tree is extracted with `git archive 9915590e | tar -x` under `/tmp/qa2643fx/<tree>`.
- Into each tree go the old blobs (`git show <sha>:<path>`) or one string mutant, each asserted to replace exactly once.
- Each test file runs whole-process from its own tree.
- Logs are in `/tmp/qa2643fx/*.log`. The trees were deleted afterwards and the worktree was not touched.

**Driver control.** On the unmodified 9915590e tree, all four touched test files exit 0.

| # | item | evidence | status |
|---|---|---|---|
| 1 | T-01/SC-16 `_one_saying` | **Red:** the c1 receipt `runs/2026-11-28-04-validate-validator/qa/manifest-integration.json` (sha256 bf31617d…, tested 116a9c2f) has `runner_exit 1`, with `tests/integration/test-check-state-feat59.py` at returncode 1 (NameError). **Green:** this run's integration receipt has that file at returncode 0, and the log reads `102/102 checks passed.` The fix adds the helper at `tests/integration/test-check-state-feat59.py:129`. | resolved |
| 2 | T-02/SC-04 symlinked note | `case_sc04_symlinked_note_never_posted` (`tests/integration/test-post-merge-sweep.py:1329`), run in tree c116 (116a9c2f's `post-merge-sweep.py` and `gh-sync.py`): **FAIL** with `argv='ship … --body-file …/notes/ship-review-2026-11-29.md'`. The old sweep passes the symlink to ship. At 9915590e: PASS. | resolved |
| 3 | T-02/SC-23 D-06 foreign worktree | `_sc29_foreign_worktree` (`test-post-merge-sweep.py:1525`) in tree c116: **FAIL**. Old gh-sync goes ahead with `WOULD DISCARD WORKTREE …/FEAT-944-guarded`, `WOULD DELETE BRANCH feat/FEAT-944-guarded` and `milestone #9 closed`, so it would delete another feature's worktree after a GitHub write. At 9915590e: PASS. The c116 run had 2 of 96 checks failed, exactly items 2 and 3. | resolved |
| 4 | T-02/SC-03 shipped writes nothing | `_sc03_shipped_writes_nothing` (`tests/integration/test-gh-sync-ship.py:66`) in tree b0b5 (0b5aa6e4's `gh-sync.py`): **FAIL**. In-process snapshot diff: `feature.json` `"pr": null` → `"pr": 99`, so base ship's `_record_pr` writes. **Control:** c1's version of the test in the same tree PASSes its no-write leg, which was F-2. At 116a9c2f's `gh-sync.py` the new test PASSes (72/72), because the shipped gate writes nothing. The 0b5aa6e4 ship is the `_record_pr`-restored implementation, so the new stub still asserts the shipped no-write and reddens on a restored write. | resolved |
| 5 | T-02/SC-25 in-worktree cause | Tree m1: c1's mutant M1 (`if False and top and me.startswith(…)` at `gh-sync.py:1861`). **New test:** `test-post-merge-sweep.py` exit 1; `FAIL SC-25: a gh-sync.py copy inside the worktree … naming that cause`, 1 of 96, and nothing else red. **Control:** c1's test file under the same mutant gives `94/94 checks passed.` Only the new cause assertion catches the mutant. | resolved |
| 6 | T-01/SC-07 INV-32 PR window and anti-vacuity | See the two mutants below the table. | resolved |

Item 6 mutants:

- **M6a** removes the PR-window check by exempting every done plan: `_inv32_shape`'s guard gets `or ctx.station(feat) == "done"`.
  - The new `case_2095_pr_window_is_checked` (`tests/integration/test-check-state-records.py:144`) is **FAIL** and is the only failure (1 of 48).
  - `case_2095` stays green.
- **M6b** makes the landed-done leg vacuous: a done plan reads nothing, through `inv_32` returning `[], []` when the station is done.
  - The new `case_2095` shipped leg goes **red**, with checks `[True, True, True, False]`. `case_2095_pr_window_is_checked` is red too.
  - **Control:** c1's test under the same M6b shows `[True, True, True, True, False]`. Its landed-done leg (`"FEAT-INV32" not in done`) stays green, so only its window leg caught the mutant.
  - The restored anti-vacuity leg (`"PF-graded" in twin`) is therefore discriminating.

## Other results

- **Nothing else red.** Both receipts show returncode 0 everywhere.
- **Code-risk splits.** The test files changed for the claimed code-risk grade splits, `tests/integration/test-gh-sync-open.py` and `tests/integration/test-gh-sync-start-task.py`, both pass in the integration receipt. I did not re-run the DEC-209 grade (not in this dispatch).
- **Residual (form, low; T-01, `test-check-state-records.py:120`).** The shipped leg's anti-vacuity comes from a sibling run of the unlanded twin, not from the shipped run itself. A mutant that drops landed done plans at load time looks the same as the exemption, but for INV-32 it behaves the same way, so this is not a finding.
- **Out of scope.** The INV-25/INV-29 scratch worktree was not chased.

## Open questions

- **Q-1 (non-blocking, for the lead).** The registered run id `2026-11-28-05-fix-validator` fails `_FIX_RUN`. If the dispatch forwards `harness_mission: fix`, `validate-digest.py` refuses with `_Untrusted` before it reads any receipt. That would be a harness defect in run-id minting versus the fix-run slug, not a receipt defect. Re-running cannot fix it.

## Principles applied

- **Build the Lever.** One driver (`/tmp/qa2643fx-ff.py`) built every old-code and mutant tree and ran each changed test file whole-process, instead of making the swaps by hand. It is not in the diff, because QA authors nothing here.
