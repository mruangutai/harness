# Receipt: T-02, finalize before the merge; ship writes nothing; reject deleted; abandon split (D-04, D-06)

Main-session-direct (DEC-174). This receipt was written before the commit; it records the checks run against the final tree.

## What changed

**`gh-sync.py`**
- `finalize FEATURE_DIR`: dispatched before `load_config` and makes no gh call. Its refusals:
  - (a) `_require_feature_branch`;
  - (b) the station is not review or done;
  - (c) `_require_validate_handoff`.

  At review it records `done`. It then commits `plan.yaml`, `feature.json` and `backlog-issues.json` through `_commit_feature_records`. A second run prints `final records already committed` and is a no-op. It never pushes.
- `ship` is refused in `main()` before `load_config` unless `shipped.is_shipped`. The #1986 worktree refusal, `_commit_terminal_station`, and the station, PR and commit writes in `_ship_close_milestone` are deleted. Ship now writes no file.
- The PR record is deleted: `_merged_pull_requests`, `_only_pr_number`, `_merged_pr_number`, `_record_pr`, `--pr`, `record-pr` and every `pr_arg` parameter. The TRUTH DIRECTION paragraph is rewritten. The `_record_pr` mentions in `factory_decompose.py` and `feature_record/write.py` are reworded, and the three classification rows are removed.
- Reject is deleted. `_reject_successor` is renamed `_successor_arg`. `_reject_reason_file` becomes `_successor_comment_file`, which works on raw bytes, so a CRLF reason stays CRLF.
- Abandon splits on `build_entry`:
  - **Post-signature:** branch check → GitHub writes → station → prune → commit of `plan.yaml` and `runs/`.
  - **Pre-signature:** branch check → preflight (i)–(iv) → GitHub writes, collecting the unlanded required writes → `feature-worktree.py discard`. If any required write did not land it prints FAILED, keeps the worktree and branch, and exits 1.

  `--superseded-by N|none` prefixes every reason comment and adds a best-effort `superseded` label. `--discard-uncommitted` is passed through to `discard`. The successor value is validated before any gh call.
- Flag scope is now a single `_FLAG_SCOPE` table.

**`feature-worktree.py`**
- New `discard --repo --id --expect-worktree --expect-branch [--discard-uncommitted] [--dry-run]`, with gates (a)–(d). Exit 3 means the target is ineligible or git failed. Exit 4 means uncommitted work and nothing else. There is no landed-artifact gate.

**`post-merge-sweep.py`**
- Passes the newest `notes/ship-review-*.md` to ship as `--body-file`.
- Skips ship when the landed station is `abandoned`.
- The SKIP line is reworded, and the docstring now says ship writes no file.

**`shipped.py`**
- `_PLAN_PATH` also accepts the segment-less `.harness/features/<id>/plan.yaml` layout that the gh-sync fixtures use.

**Tests (item 9)**
- `gh_sync_support.py` gains:
  - `land_on_main`, which `stage_ship` now uses with the station at done;
  - `on_feature_branch`;
  - `head`;
  - a fixture-repo exclude for `.harness/**/*.lock`, mirroring `.gitignore`.
- `test-gh-sync-ship.py`: the station-commit, #1986 and F-01 ship cases are replaced by the SC-03 cases, plus the SC-01 case and the five SC-02 finalize refusals.
- `test-gh-sync-record.py`: the record-pr cases are deleted, and the ship cases now stage a shipped feature.
- `test-gh-sync-open.py`: the reject and record-pr entries are removed. Ship entries are staged shipped; abandon entries are staged on their feature branch.
- `test-gh-sync-abandon.py`: the reject cases are removed. The not-shipped ship case is added, along with SC-19, SC-20 and SC-21. A documented `run` wrapper stages each `abandon --yes` on the branch the record names.
- `test-gh-sync-abandon-sources.py`: the four FEAT-2643 seams are stubbed, and the D-06 ordering cases are added. The BUG-2161 expectations are unchanged; they are compared with the new seams filtered out.
- `test-feature-worktree.py`: seven `discard` cases.
- `test-post-merge-sweep.py`: SC-04, SC-18, SC-22, SC-25 (6) and SC-29 (4).

## Checks (final tree)

| Check | Result |
|---|---|
| T-02 verify block | exit 0. The `! git grep` lines do not stop a `set -e` run, so a hit had to be read off the output: the first run showed one stale `_record_pr` comment in `gh_sync_support.py:187`, which was then fixed. The audit reports `0 unresolved reader site(s) across 113 Python file(s)`. |
| T-02 test files (the 7 in the verify block) | all pass |
| DEC-209 gated grade vs `0b5aa6e4` | `pass` (168 gated). New helpers were split to grade ≥4 in production and ≥3 in tests. |
| `run-unit-tests.py --kind unit` | exit 0 |
| `run-unit-tests.py --kind integration` | First run: 2 files outside T-02's list reddened, both green at `a610900f`. `test-hooks-install.py` e-green did an unpushed local merge (D-01 correctly refuses); `test-gh-sync-start-task.py` loud pair borrowed `stage_ship`, now at done. Fixture-only fixes, user-approved, ledgered as a T-02.files amendment; both re-run alone: all pass. |
| `check-state.py --changed` | exit 0 |
