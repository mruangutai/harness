# FEAT-2643 run 03 draft — deleting `rejected` (OQ-10): reader census and design

**BLUF.** 36 tracked files (35 from the census command plus one from the broad grep, DECISIONS.md apart) name the `rejected` station, `gh-sync.py reject`, INV-44, the `reject`
judgement kind or the orchestrator's `rejected` return (one more, `tests/unit/test-code-grade.py`,
is a false positive). Each is owned by exactly one task, except one declared overlap:
`tests/integration/test-check-plan-routes.py` (T-01 migration, T-04 one literal). The rest of
the deletion lands in a new task, T-04, between T-02 and T-03. Pre-signature abandon deletes the
worktree and branch through a new `feature-worktree.py discard`, and post-signature abandon keeps
run 02's commit-on-branch route. Measured at base `0b5aa6e4` in the FEAT-2643 worktree.

## The census command

```bash
git grep -n -I -E '"rejected"|'"'rejected'"'|`rejected`|"reject"|'"'reject'"'|`reject`|INV-44|inv_44|cmd_reject|_reject_steps|_RejectHalt|_RejectWrites|_reject_successor|_reject_reason_file|reject-path|gh-sync\.py reject|kind:? reject|status: rejected|rejected-shape|- rejected$|- reject$|abandoned(, | and | or |/)rejected|abandoned \| rejected|rejected \(' -- . \
  ':(exclude).harness/*/features/**' ':(exclude).harness/expertise/**' ':(exclude).harness/*/expertise/**' \
  ':(exclude).harness/harness/docs/DECISIONS.md' ':(exclude).harness/harness/docs/DECISIONS-INDEX.md' \
  ':(exclude).harness/harness/backlog/**' | awk -F: '{print $1}' | sort | uniq -c
```

Two broader greps were also run: `\brejected?\b` and `abandoned.{0,40}reject` over the same tree.
They added `tests/integration/gh_sync_support.py` (a comment about "the shape a first-run reject
leaves behind"), `tests/unit/test-gh-board.py` (a comment), and `ledger.md`'s "seven judgement
kinds". `DECISIONS.md` is census-checked by clause, below.

## Census: 36 files, each with its owner

| File | Hits | Owner | What goes |
|---|---|---|---|
| bin/check_state/plan.py | 15 | T-01 | INV-44 block and its six dimension helpers |
| bin/check_state/table.py | 3 | T-01 | `inv_44` import and Group `rejected-shape`; INV-44 joins RETIRED |
| bin/check_state/ctx.py | 1 | T-01 | SEAM_NOTES comment, INV-44 docstring mention |
| bin/structure_audit.py | 1 | T-01 | INV-44 in the plan row tuple |
| tests/integration/test-check-state-feat59.py | 13 | T-01 | INV-44 cases 44.a–44.k |
| tests/integration/test-check-state-table.py | 2 | T-01 | `--list` tail expectation |
| bin/gh-sync.py | 26 | T-02 | `cmd_reject` and its helpers, dispatch, usage, docstring |
| tests/integration/test-gh-sync-abandon.py | 25 | T-02 | every reject case |
| tests/integration/test-gh-sync-open.py | 2 | T-02 | reject entries |
| tests/integration/gh_sync_support.py | (broad grep) | T-02 | comment |
| bin/factory_config.py | 2 | T-04 | the `rejected` STATION_ROWS row and its comments |
| bin/plan_merge/stations.py | 3 | T-04 | comments |
| bin/worktree_terminal.py | 1 | T-04 | comment |
| bin/feature_record/judgements.py | 1 | T-04 | `reject` in JUDGEMENT_KINDS |
| bin/validate-digest.py | 8 | T-04 | `_rejection_message` pairing |
| schemas/digest/common.json | 1 | T-04 | `$defs/judgement` |
| schemas/digest/harness-orchestrator.json | 2 | T-04 | `rejected` status, judgement property, allOf |
| schemas/feature.json | 1 | T-04 (moved from T-03) | `reject` kind; also run 02's `pr` description |
| templates/plan.yaml | 2 | T-04 | vocabulary comments |
| .omp/agents/harness-orchestrator.md | 4 | T-04 | generated output, plus the status and judgement bullets |
| tests/integration/test-board-lifecycle.py | 1 | T-04 | FEAT-REJECTED case |
| tests/integration/test-check-plan-routes.py | 1 | **T-04 and T-01 (OVERLAP)** | `case_41a` literal |
| tests/integration/test-plan-merge.py | 5 | T-04 | legal-station and resume cases |
| tests/integration/test-validate-digest.py | 17 | T-04 | FEAT-1714 reject block |
| tests/integration/test-worktree-terminal.py | 5 | T-04 | rejected fixtures |
| tests/unit/test-digest-schemas.py | 6 | T-04 | reject judgement test |
| tests/unit/test-factory-config.py | 4 | T-04 | vocabulary tuples |
| tests/unit/test-feature-record.py | 5 | T-04 | reject-kind tests |
| tests/unit/test-gh-board.py | 1 | T-04 | comment |
| tests/unit/test-handoff-done-when.py | 1 | T-04 | rejected satisfaction case |
| SKILL.md (harness) | 4 | T-03 | intake procedure, references row, station sentence |
| references/github-mirror.md | 2 | T-03 | reject caller clause, label-policy sentences |
| references/ledger.md | 1 | T-03 | reject row; seven → six kinds |
| references/reject-path.md | 9 | T-03 | deleted (`git rm`) |
| .harness/glossary.md | 2 | T-03 | Station and finished entries |
| .harness/harness/docs/SPEC.md | 4 | T-03 | station vocabulary section |
| DECISIONS.md / DECISIONS-INDEX.md | — | T-03 | DEC-230 strike, DEC-203/138/252 amends, DEC-260 |

**False positive:** `tests/unit/test-code-grade.py:176`. It passes `"rejected"` as a `check()`
outcome label for a refused git revision, and has nothing to do with stations.

**Derived readers that need no edit.** They read `TERMINAL_STATIONS`/`FINISHED_STATIONS`, which
shrink by derivation: board_lifecycle.py, check-domain.py, check-plan-routes.py, check_state/{board,
ctx,feature_record}.py, gh_board.py, plan-merge.py, plan_merge/{check,guards}.py, structure_audit.py,
post-merge-sweep.py (T-02 rewords its comment).

## Why the overlap is argued rather than removed

Whichever task deletes the station must own `test-check-plan-routes.py` `case_41a`, which pins
the eight-name vocabulary as a literal. T-01 must own the same file too: its fixtures need the
shipped migration (T-01 item 7) or they redden the moment `_is_shipped` changes. Deleting the
station before T-01/T-02 would redden INV-44's fixtures and reject's tests, which still use
`rejected` legally. Deleting it inside T-01 would redden T-02's reject tests until T-02 lands. So
T-04 runs after T-02 (`depends_on: [T-02]`). Its only edit to the file is the one literal in
`case_41a`, a function T-01 never touches. `plan-merge.py check` prints `OVERLAP` as an advisory,
not a FAIL (`plan_merge/check.py` `_overlap_lines`).

## Design choices made here (cheap, reversible; recorded in D-06)

- **Pre/post split predicate:** `load_recorded(feat_dir)["build_entry"] is None` marks the
  pre-signature path, as the operator ruled ("before signature (no Build-entry receipt)"). A
  receipt reading `recovery-required` takes the post-signature path, and DEC-220's
  `receipt_allows_merge` refuses its merge. That is unchanged DEC-220 behaviour for a mirror open
  that failed, not the reject/pre-signature strand OQ-10 dissolved. Existing unopened-record
  abandon tests are restaged with `build_entry: recovery-required` (a signed record whose open
  failed) so they keep their meaning.
- **Who deletes the worktree:** a new `feature-worktree.py discard` keeps worktree removal in the
  one CLI that manages worktrees, and covers the fleet pair through `targets()`. It runs gates 1
  and 2 of `remove` and skips the landed gate. gh-sync calls it with `--dry-run` before any
  GitHub write, so a dirty worktree refuses up front, and for real only when every GitHub write
  landed.
- **Running from inside the worktree:** `feature-worktree.py` resolves its owner root from its
  own file location (`worktree_terminal._repo_arg_for_segment` docstring). The pre-signature path
  therefore refuses a gh-sync.py that sits inside the worktree it would delete, and the procedure
  runs the main checkout's copy by absolute path.
- **Untracked planning artifacts count as uncommitted work.** In a pre-signature worktree the
  feature directory is usually untracked (this one is: `?? .harness/harness/features/FEAT-2643…`).
  So the refusal fires on almost every pre-signature abandon until the operator passes
  `--discard-uncommitted`. That follows the ruling: the BRIEF and plan are uncommitted work.
- **`--superseded-by` on abandon** keeps reject's prefixes (`Superseded by #N: `,
  `No successor was named: `) and its numeric-only `superseded` label. It uses abandon's
  best-effort label policy, not reject's halt. The one-line restriction on the reason file is
  dropped. Without `--close-sources` the sources still get nothing (DEC-203 opt-in): see OQ-13.
- **The orchestrator's `judgement` digest field is deleted, not reduced to `none`.** Its only
  non-`none` value was the reject mapping. No orchestrator digest in the repository carries the
  key (`git grep -l '^\s*judgement:'` over `runs/*/digest.md`: 0), so nothing historical is
  re-read against the narrower schema.
- **A wrong ticket at intake** becomes an `awaiting_user` return with one question recommending
  `abandon --superseded-by` (DEC-230's asking rule). That keeps BUG-285's lesson, stopping at
  intake, without an autonomous terminal verdict: see OQ-15.

## Verification

- `record-panel --cycle 2` from run 02's digest restored `goalcheck` to `panel.readers`. It carried
  all 9 c2 findings and left the five run-01 highs `open`.
- The no-migration proof is T-04's one-time census (no plan or task status `rejected`, no `reject`
  judgement, on every resolving default-branch ref). The no-reader proof is T-03's terminal census
  driver, which requires `git grep` exit 1 with empty output. It excludes four witness files whose
  only surviving occurrences are SC-26/SC-27 refusal assertions.

## Run 03 result (for the lead)

**Tasks.** Order: T-01, then T-02, then T-04, then T-03. All are main-session-direct.

- **T-01:** derive shipped, the PR window, and INV-44 retired. Adds table.py, structure_audit.py and test-check-state-table.py.
- **T-02:** finalize; ship writes nothing; record-pr and gh-sync.py reject deleted; abandon gets `--superseded-by` and `--discard-uncommitted` and splits on the receipt. Adds feature-worktree.py `discard` and test-feature-worktree.py.
- **T-04 (new):** deletes the rejected station row, the reject kind and the orchestrator's rejected status and judgement field (factory_config, judgements, validate-digest, the digest schemas, schemas/feature.json, templates, the orchestrator agent) plus 10 test files.
- **T-03:** procedures in harness.md, github-mirror, SKILL.md, ledger, glossary and SPEC; reject-path.md deleted; DEC-230 strike, DEC-203/138/252 amends, DEC-260; terminal census.

**SCs.**
- **Added:** SC-25 (pre-signature discard), SC-26 (unit refusals), SC-27 (integration refusals), SC-28 (census, no reader and no migration).
- **Changed:** SC-14, SC-18, SC-19, SC-20 (now `abandon --superseded-by`), SC-21 (abandon only), SC-22 and SC-23.
- **Removed:** none by id; reject's SC texts were rewritten in place.

**decisions_affected.**
- DEC-230: the reject clause is struck (2 strike rows), "seven kinds" is amended to six, and the asking rule is kept.
- DEC-203: the unopened-mirror paragraph and the no-prefix rule are amended; run 02's DEC-230 amend row is replaced.
- DEC-138 and DEC-252 (its Unchanged sentence) are amended.

**Panel.** `record-panel --cycle 2` restored goalcheck. The five run-01 highs stay open, and no other disposition was touched.
