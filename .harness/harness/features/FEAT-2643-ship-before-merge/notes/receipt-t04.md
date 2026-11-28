# Receipt: T-04, rejected is deleted; abandoned is the one terminal outcome

Main-session-direct (DEC-174).

## Changes
- `factory_config.py`: the `rejected` row is gone; `TERMINAL_STATIONS == ("abandoned",)` by derivation. The axis comments are rewritten.
- Comment-only edits: `plan_merge/stations.py` (`_review_complete`, `_WORK_STARTED`, the approval-reset comment), `worktree_terminal.py` (cites DEC-262) and `templates/plan.yaml` (seven names; disposition comment).
- `feature_record/judgements.py`: six kinds; `reject` is removed. `schemas/feature.json`: `reject` is out of the kind enum and its description, and the `pr` description says history only since DEC-262.
- Orchestrator return: in `harness-orchestrator.json`, `rejected` left the status enum, and the `judgement` property, its `required` entry and the `allOf` block are deleted. `common.json` loses `$defs/judgement`. In `validate-digest.py`, `_rejection_message` and its `_field_message` branch are deleted. `.omp/agents/harness-orchestrator.md` frontmatter was regenerated; its body drops the judgement field and adds the D-06 awaiting_user rule.
- Tests updated as the intent specifies:
  - `test-factory-config.py`: seven stations;
  - `test-plan-merge.py`: rejected is refused with exit 4 by each verb, and the resume cases use abandoned. The DEC-262 tail is split into `_rejected_refused_abandoned_accepted` for DEC-209;
  - `test-worktree-terminal.py` and `test-board-lifecycle.py`: rejected cases deleted. `test-handoff-done-when.py`: the rejected satisfaction case deleted;
  - `test-gh-board.py`: comment reworded;
  - `test-digest-schemas.py`: the orchestrator schema refuses rejected and any judgement;
  - `test-feature-record.py`: `--kind reject` exits 2 naming the six, and the strict schema refuses a reject kind;
  - `test-validate-digest.py`: the FEAT-1714 block, including the missing-judgement hint case built on `_reject_digest`, is replaced by two DEC-262 refusal cases;
  - `test-check-plan-routes.py`: `case_41a` lists seven names.

## Checks (final tree)
| Check | Result |
|---|---|
| T-04 verify block | exit 0; `all T-04 test files passed`; `agent output: ok`; `seven stations; abandoned is the one terminal station`; feature.json grep clean |
| Census | `NO-REJECTED OK 96 plans 96 records on refs/remotes/origin/main,refs/heads/main` |
| DEC-209 gated grade vs `0b5aa6e4` | `pass` (173 gated), after the `case_illegal_station_exit_4` split |
| `test-plan-merge.py` after the split | exit 0, no FAIL line |
| `run-unit-tests.py --kind unit` / `--kind integration` | both exit 0 |
| `check-state.py --changed` | exit 1. The only violation is INV-29 on `.claude/worktrees/chore-test-helper-gaps`, an unrelated dirty worktree outside the feature layout that this task neither owns nor touches. |
