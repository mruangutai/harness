# Send-back criteria — written before any return (P-05)

## draft (pm) is sent back / FAILed if any holds
1. `plan-merge.py check` not reported exit 0.
2. Any task not `execution_mode: main-session-direct` (operator constraint 6).
3. No task writes the pre-merge final records (plan `done` + backlog-issues.json filed) on the branch before the PR, or post-merge path still writes files (constraint 1).
4. Shipped rule keyed on HEAD tracking / `landed_dirs` instead of default-branch `git ls-tree`; or no fail-toward-checking on unreadable/stale default branch; or CI checks job not given the default branch (constraint 2).
5. Any new station, board column, `STATION_ROWS`/`harness.json` stations edit, or a migration of the 45 shipped plans (constraint 3).
6. Clean-clone fallback / station PR (#1986) not removed from gh-sync, `.omp/commands/harness.md` and the ship skill (constraint 4).
7. No SC covering one-call `feature-worktree.py remove` after squash merge, and branch-at-`done`-pre-merge fully checked locally and in CI (constraint 5).
8. `decisions_affected` empty, or lacks the FEAT-2206 shipped rule amendment with a successor; no task owns DECISIONS.md; no statement whether a new DEC is needed (constraint 7).
9. Out-of-scope work planned: `shipped` station, plan.yaml package refactor, #2627 remove tolerance (constraint 8).
10. Any of the three "Not yet specified" items neither resolved in the plan nor raised as an open question.

## readers
- A reader return with no VERDICT / unparseable findings → re-prompt once, then BLOCKED (contract violation).
- fable-advisor unresolvable → skip, record `status skipped` with host reason.

## apply (pm)
- `record-panel` and `check` both exit 0; every substance finding addressed or reasoned; mission-scope findings untouched.

## goalcheck (pm)
- One grade line per declared perspective; any fail grade → consolidated FAIL or open question.
