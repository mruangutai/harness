# Build receipt: FEAT-2423 retire STATE.md (main-session-direct, DEC-174)

**Base:** origin/main at `eb7f253b` (FEAT-2643 merged). The worktree was rebased onto it before T-01.

## T-01: retire INV-2, INV-5 and the STATE.md half of INV-23
- **Red first.** I wrote `test-check-state-table.py`'s new `--list` assertions and `case_retired_numbers` before touching production code. Run against the unchanged checker, 5 of 30 checks failed: INV-2 and INV-5 were still active, INV-23 read three sources, and both were missing from the retired catalogue.
- **Amendment (T-01.intent), recorded in `feature.json`.** FEAT-2643 had already retired INV-44, so the case asserts INV-51 as the last active row at `rows[-9]` and eight retired rows. The plan text said INV-44 at `rows[-8]` with seven retired rows.
- **Production changes:**
  - `table.py`: INV-2 and INV-5 moved to RETIRED citing DEC-129; INV-23 now reads `feature.json` and `CLAUDE.md` only.
  - `feature_record.py`: `inv_2` and `_inv23_state_md` deleted.
  - `plan.py`: `inv_5` and its helpers deleted, and the comments rewritten for INV-3/4.
  - `ctx.py`: the STATE.md load is gone; `_load_states_and_abandoned` is renamed `_load_abandoned`.
  - Comment and text updates in `brief.py`, `structure_audit.py` and `harness_yaml.py`.
- **Test retargets, each keeping its asserted property:**
  - The two-feature fixture raises INV-1, not INV-5.
  - The rename-pair case is now an INV-7 witness that observes both sides of the rename.
  - Case (n) keeps only the `feature.json` boundary.
  - The station-only cases assert the approval check alone.
  - The reparse mutants target `inv_1`.
- **Verify:** T-01's verify exits 0. Every listed suite is green, the grep finds no STATE.md name, and the INV grammar check counts 2 retired and 0 live.
