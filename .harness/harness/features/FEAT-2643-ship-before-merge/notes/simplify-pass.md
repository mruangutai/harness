# SIMPLIFY pass — FEAT-2643, 2026-11-28

Four parallel read-only `scout` readers ran, one angle each (harness-simplify), the same arrangement as FEAT-2581. Their input was the code diff `origin/main..207392e5 -- .claude/skills/harness/bin tests`: 52 files after the merge of `origin/main`.

The following were settled and not flaggable:
- decisions D-01 to D-06 and DEC-262;
- the helper splits made for the DEC-209 grade;
- the deletion of reject and record-pr;
- the five gh-sync test files keeping FEAT-2643's side in the merge;
- moved pre-existing logic.

| Angle | Finding | Disposition |
|---|---|---|
| SIMPLIFICATION | `shipped._load_snapshot` returns a commit id nobody reads | **Applied.** It now returns the station map, or None for an unresolved ref. |
| SIMPLIFICATION | `post-merge-sweep.py` `station != "done"` restates the vocabulary | **Applied.** `TERMINAL_STATIONS` alone, since `done` is a board station. |
| SIMPLIFICATION | `--superseded-by` is parsed in `main`, `cmd_abandon` and `_AbandonRun` | Skipped. Reworking the abandon pipeline after the qa gate risks behaviour for a readability gain; filed as a backlog row. |
| REUSE | `_discard_target` re-derives the segment; `harness_boundary.plan_segment` exists | Skipped, false positive. `plan_segment` takes any path's grandparent. `_discard_target` deliberately requires the `.harness/<segment>/features/<id>` shape, so discard never resolves a repository for a stray path. |
| REUSE | `test-gh-sync-abandon-sources.py` and `test-shipped.py` use private reporters, not `Checks` | Skipped. Test-only, and it would change assertion plumbing after the qa gate (the skill forbids weakening assertions); filed as a backlog row. |
| REUSE | new fixture helpers repeat `git_support.init_repo`/`commit_all` | Skipped, same reason; backlog row. |
| REUSE | the same two tests hand-roll the bin bootstrap that `unit_support` provides | Skipped, same reason; backlog row. |
| EFFICIENCY | the snapshot cache is keyed by ref, so equal local and remote commits are read twice | Skipped. Unmeasured, and it costs at most one extra `ls-tree` + `cat-file --batch` per process; backlog row. |
| EFFICIENCY | `Ctx.is_finished` re-reads a plan whose shipped state `_split_shipped` already knows | Skipped. Unmeasured, with one plan-file read per call; backlog row. |
| ALTITUDE | ship-review note discovery lives in the sweep, not in `gh-sync.py ship` | Leave. Moving it changes ship's interface, which is outside this feature's signed scope. |

After the two applies, these ran and passed: `test-shipped.py` (0 failures), `test-check-state-shipped-ctx.py` (15/15), `test-check-state-shipped.py` (OK) and `test-post-merge-sweep.py` (94/94).
