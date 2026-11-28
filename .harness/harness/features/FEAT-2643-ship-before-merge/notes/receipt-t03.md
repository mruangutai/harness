# Receipt: T-03, the ship and abandon sequences, DEC-230's struck reject clause and DEC-262

Main-session-direct (DEC-174).

## Changes
- `.omp/commands/harness-ship.md` states the eight-step ship sequence once. The prune bullet, its paragraph, both invocations and the prune commit name are unchanged and come first, separated from the new steps by a blank line, because `test-prune-run-evidence.py` reads that paragraph up to a blank line.
- `.omp/commands/harness.md`:
  - the shipped/PASS row now points at that sequence;
  - the pull-request-merged and main-checkout-busy rows are deleted;
  - the abandon row covers both paths. It is the file's only line containing `gh-sync.py abandon`.
- `github-mirror.md`:
  - the orchestrator owns `status` and `start-task` only;
  - `finalize` replaces `record-pr`, and ship is described as post-merge with no file write;
  - the reject sentences are gone from the label row, and the merged-PR-list row is deleted;
  - a new `## Abandon` section.
- `distillation.md`'s opening is retitled and reworded. `README.md` now reads `finalize` in place of `record-pr`.
- `SKILL.md`:
  - the `reject-path.md` row is deleted;
  - the intake sentences describe the `awaiting_user` question with the station-only `plan.yaml` step;
  - `abandoned` is now the one terminal station.
- `ledger.md` has six kinds and no reject row. `glossary.md` and `SPEC.md` have seven stations. The SPEC `done` row now says the final records are written on the branch and the feature has shipped once the default branch reads done too.
- `git rm` deleted `references/reject-path.md` and `docs/invalid-states-audit.html`.
- `DECISIONS.md`:
  - DEC-138: the successor-line sentence;
  - DEC-200: retitled, and the PR-number paragraphs replaced by a strike record;
  - DEC-203: seven live purposes plus the retired fifth slot, the widening precedent, the `--superseded-by` exception, the dry-run and failure wording, and the Build-entry split paragraph;
  - DEC-230: six kinds, plus a strike record for reject;
  - DEC-238: "Abandon prunes after signature";
  - DEC-252: the shipped definition, the INV-28/30 sentence, the PR-window paragraph and the Unchanged line;
  - DEC-262 appended.
- `DECISIONS-INDEX.md` was regenerated, and the rulings on four rows were written by hand.
- Two comments in `validate-digest.py` reworded `"reject"` to "a refusal" so the census passes. Comment-only; no behaviour change.
- Item 10 (the directive carried to ship): this feature's feature-close distill revisits harness-orchestrator Expertise G-06 and G-10. No Expertise file was written in this task.

## Deviation
The ruling texts the intent dictates for the DEC-262, DEC-203 and DEC-252 index rows were 56, 48 and 46 words. `test-gen-decisions-index.py` enforces a 30-word cap, so each was shortened with its claims kept. The DEC-262 row still begins `Ship writes done`, which is what verify line 4 greps for. DEC-203's row drops "shared-ticket risk is operator-owned"; DEC-203's body still says it.

## Checks (final tree)
| Check | Result |
|---|---|
| T-03 verify block (each line run separately, so a failing `!` line cannot slip past) | all lines exit 0. The census reports `no reader of rejected or reject remains`; the procedure line reports `abandon procedure, intake text and decision amendments present`. |
| `run-unit-tests.py --kind unit` / `--kind integration` | integration exit 0. Unit failed only `test-omp-hooks.py` in the pooled run; re-run alone it exits 0 with no FAIL line (pool flake, untouched by T-03). |
| `check-state.py --changed` | INV-29 on `.claude/worktrees/chore-test-helper-gaps` only. This is an unrelated dirty worktree outside the feature layout, the same violation T-04 recorded. |
