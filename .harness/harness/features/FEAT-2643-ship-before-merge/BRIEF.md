# BRIEF — FEAT-2643-ship-before-merge Ship writes the feature's final records before the merge

## Problem

A feature's records have two writers. The feature branch writes them during the build, and after the
squash merge `gh-sync.py ship` writes the final ones (`plan.yaml` station `done`, `feature.json`
`pr`, `backlog-issues.json`) a second time, straight to `main`. Ship refuses to write inside the
worktree that is about to be deleted (#1986), so every ship needs a clean clone of `main` and a
second "station done" PR with its own CI run. The worktree and `main` then differ by design, so
`feature-worktree.py remove` refuses after every ship (DIFFERS `plan.yaml`) until someone copies
`main`'s files into the worktree by hand. This happened three times on 2026-11-27/28 (BUG-2565,
BUG-2566, FEAT-2581; #2627, #2454). Between the merge and the station PR, `main` holds the merged
feature at `review`, and if the station PR is forgotten it stays wrong. The obvious fix, writing
`done` on the branch, is unsafe today: under DEC-252 a feature reading `done` is checked for nothing,
so the PR's own CI would skip it. Abandon has the same two-writer shape with no route at all:
`gh-sync.py abandon --yes` records `abandoned` and prunes `runs/` in whatever directory it is given
but commits nothing, and no procedure says how that record reaches the default branch, so an
abandoned feature's worktree never lands cleanly (the sweep never sees it, or `remove` refuses with
`WOULD DISCARD` or `DIFFERS`). A feature abandoned before signature has no Build-entry receipt, so
under DEC-220 its record could never merge anyway. Beside it sits a second terminal outcome that
has never been used: no `plan.yaml` at `rejected`, no `reject` judgement and no issue labelled
`superseded` on the default branch (operator, 2026-11-28). Even so, `rejected` carries a station, a
verb, INV-44, a judgement kind and a digest status.

## Done when — by perspective

**operator** — When I say ship, the feature's final records go out in the feature's own pull
request. There is one PR, no clean clone and no station PR. After the merge, the next pull removes
the worktree in one `feature-worktree.py remove` call, with no hand sync. A feature at `done` that
never merged is not treated as shipped by anything. A feature has one terminal outcome besides
shipping: abandoned, and I can name the issue that supersedes it. When I abandon a feature before
signing it, its reason is posted and its tickets closed on GitHub, and only once those landed are
its own worktree and branch, and nothing else, deleted, so GitHub is the record. That is refused
if the worktree holds uncommitted work, unless I confirm, and refused outright when nothing would
be recorded on GitHub. When I abandon one after signing it, its abandoned record is committed on
the feature's own branch, lands with that branch's merge, and the sweep removes the worktree like
a shipped one.

**code maintainer** — One shared predicate decides "shipped" for every reader, and it reads the
default branch. A branch at `done` before its merge is fully checked by check-state, in CI and
locally, with every check a feature under review gets. The features already shipped on `main` stay
shipped with no migration. No station, verb, invariant, judgement kind or digest status names
`rejected` any more, and nothing needed migrating to remove it. The decision record says when the
final records are written, how shipped is derived, that nothing records the pull request number
any more, and why `rejected` is gone.

**orchestrator** — The ship steps I follow give one order: final records on the branch, then the
PR, then the merge, then the GitHub-only steps. The pre-merge step refuses with a reason, and writes
nothing, when the work was never validated or when it is run from the wrong checkout. Abandon
refuses the same way, before any GitHub write, when run anywhere but the feature's own branch. When
a ticket is wrong at first-run intake, I return one question that recommends abandoning it with its
successor, not a terminal verdict of my own.

## Success criteria

- SC-01 (operator): `gh-sync.py finalize <feature-dir>`, run in a feature worktree on its feature branch at station `review` with the validate handoff present, sets `plan.yaml` to `done` and commits `plan.yaml`, plus `backlog-issues.json` and `feature.json` when they changed, as one commit on that branch. It makes no GitHub call. A second run is a no-op that exits 0 and reports the commit already made. qa must first show the case failing at base 0b5aa6e4, where the verb does not exist.
  verify: automated        evidence: integration
- SC-02 (orchestrator): `finalize` exits 1, changing no file and making no commit, in each of five separate cases: (a) `notes/handoff-validate.md` is absent and the plan is not all main-session-direct (BUG-1129's refusal, now made before the merge); (b) the checkout is on the default branch; (c) HEAD is detached; (d) the plan's station is neither `review` nor `done`; (e) the checkout is on a named branch other than the one `feature.json` `branch` records. Each refusal names its cause before any remedy.
  verify: automated        evidence: integration
- SC-03 (operator): post-merge `gh-sync.py ship` writes no file in any checkout: `plan.yaml`, `feature.json` and `backlog-issues.json` stay byte-identical, and no commit is made. It refuses at exit 1, before any GitHub call, for a feature that is not shipped (SC-05's predicate). That refusal comes before the `gh auth status` probe: with a stub `gh` whose auth status fails, an unshipped feature still exits 1 with the not-shipped cause and never prints `SKIP`. It no longer refuses a feature directory just because it sits under `.claude/worktrees/`: a worktree copy of a shipped feature proceeds. qa must first show the no-file-write assertion failing at base.
  verify: automated        evidence: integration
- SC-04 (operator): end to end in a fixture repository with a feature worktree: the feature's newest `notes/ship-review-*.md` committed on the branch, `finalize` on the branch, a squash merge into `main`, then the post-merge sweep with a stubbed `gh`, driven the way the existing sweep cases drive it. The sweep runs ship, passing that ship-review note as `--body-file`, so the parent gets the ship-review comment. Its one `feature-worktree.py remove` call then exits 0 and removes the worktree with no file copied by hand. qa must first show the case failing at base.
  verify: automated        evidence: integration
- SC-05 (code maintainer): `shipped.is_shipped(feature_dir)` is true only when the feature's own `plan.yaml` station is `done`, read from its single column-zero `status:` line, AND the default branch's snapshot of the same repo-relative `plan.yaml` reads `done` by the same one-line rule. The snapshot is `refs/remotes/origin/<default>` when that ref resolves, else `refs/heads/<default>`. When both resolve, both must read `done`: a disagreeing ref means not shipped. Each case has its own assertion: landed `done` on both refs → true; only `refs/heads/<default>` exists and reads `done` → true; only the remote-tracking ref exists and reads `done` → true; `done` locally with the directory tracked at HEAD but absent from every default-branch ref (the PR merge-ref shape) → false; `done` locally but `review` on the default branch → false; the remote-tracking ref reads `done` while `refs/heads/<default>` lacks the directory → false; `refs/heads/<default>` reads `done` while the remote-tracking ref lacks it → false; not a git repository, no default-branch ref, or a failing git call → false; local station not `done` → false. The module does not exist at base, so qa shows the failing-first state through SC-07's public check-state case at base 0b5aa6e4.
  verify: automated        evidence: unit
- SC-06 (code maintainer): every reader of "shipped" calls `shipped.is_shipped`, which includes `check_state/ctx.py`, `check_state/corpus.py` `_branch_entry`, `check_state/runner.py` `_shipped_selection` and the `done` branch of `check-plan-routes.py` `_is_shipped`. At `git show <review_sha>`, no function under `.claude/skills/harness/bin/` decides shipped from the station alone, and the FEAT-2206 one-line station regex exists in `shipped.py` only.
  verify: inspection
- SC-07 (code maintainer): in a fixture git repository, a feature at `done` that is absent from the default branch is a full subject with every check a feature at `review` gets. `check-state.py --feature <it>` prints no shipped note and runs its rows. Three of them each have their own case: INV-17 owes `notes/handoff-plan.md`, `notes/handoff-build.md` and `notes/handoff-validate.md`, so a fixture lacking only the validate note gives exactly one INV-17 finding naming `handoff-validate.md`; INV-33 reports a stale review pin; INV-32 reports an off-template panel finding. `check-plan-routes.py` counts the feature as a live plan. A landed `done` feature in the same fixture still gets the shipped note and the skip. qa must first show the first half failing at base.
  verify: automated        evidence: integration
- SC-08 (code maintainer): no migration is needed. At `review_sha`, the census line in plan task T-01's `verify:`, run from the worktree with `HARNESS_AGENT_TYPE` unset, prints `CENSUS OK`. It checks every feature directory whose `plan.yaml` is byte-identical on every resolving default-branch ref and in the checkout: `shipped.is_shipped` must be true exactly when that blob's one-line station reads `done`, at least 45 such `done` features must exist, and it exits non-zero when no default-branch ref resolves. The census is a one-time proof, not a standing test.
  verify: inspection
- SC-09 (code maintainer): at `git show <review_sha>:.github/workflows/tests.yml`, both the `checks` job and the `integration-shards` job fetch `refs/heads/<default branch>` into `refs/remotes/origin/<default branch>` in a step directly after `actions/checkout`, so the step runs before the unit suite, the `Plan-route gate`, the `Repository-state gate` and every integration shard.
  verify: inspection
- SC-10 (operator): INV-26 during the PR window (station `done`, not shipped) is exercised through `check-state.py` with a stub `gh`, whose call log proves the board was read for that feature. Cards at `review` (and task cards the review phase leaves at `building`) produce no INV-26 finding, cards already at `done` produce none, and a card at `backlog` is a finding naming the feature. A shipped feature is still not examined, and no board read is made for it. qa must first show the `backlog` case failing at base, where every `done` feature is dropped before the board read.
  verify: automated        evidence: integration
- SC-11 (code maintainer): nothing records the pull request number any more. At `git show <review_sha>`, `gh-sync.py` has no `record-pr` verb, no `--pr` flag, no `_record_pr` and no `_merged_pull_requests`. No function under `.claude/skills/harness/bin/` writes `feature.json` `pr`, and the `pr` description in `.claude/skills/harness/schemas/feature.json` says the key is history written before DEC-262 and never written now. Recorded `pr` values on already-shipped features are untouched.
  verify: inspection
- SC-12 (orchestrator): at `review_sha`, `.omp/commands/harness.md`, `.omp/commands/harness-ship.md`, `.claude/skills/harness/references/github-mirror.md`, `.claude/skills/harness/references/distillation.md`, `README.md` and the `pr` description in `.claude/skills/harness/schemas/feature.json` give one ship order: prune, backlog, distill, commit the feature directory, `finalize`, push, open the PR, merge, then post-merge `ship` (GitHub only) from the sweep. A `git grep` at `review_sha` over `.omp/commands`, `.claude/skills` and `README.md` finds no instruction to `git clone` for ship, to land a station PR, to run ship before the merge, or to run `record-pr`.
  verify: inspection
- SC-13 (code maintainer): at `git show <review_sha>:.harness/harness/docs/DECISIONS.md`: DEC-252's shipped clause names the derived rule; its INV-28/30 clause no longer says ship records the PR number; its what-this-gives-up paragraph says the validate handoff is owed during the PR window. DEC-200's pull-request-number paragraphs are gone, replaced by a strike record under DEC-188 that names DEC-262, and its source-ticket paragraph still stands. DEC-203's fifth read-back purpose is retired with its number kept, its section heading counts seven live purposes, and no DEC-203 sentence names `record-pr` as a live caller. A new DEC-262 records when the final records are written, how shipped is derived, why the PR number is no longer recorded and when distillation runs. `DECISIONS-INDEX.md` is regenerated with DEC-262's ruling row.
  verify: inspection
- SC-14 (code maintainer): there is no new station and no board change, and the station table loses exactly one row. `git diff 0b5aa6e4 <review_sha>` shows that the only change to `factory_config.py`'s `STATION_ROWS` is the deleted `rejected` row, that `MANDATED_STATIONS` is unchanged, and that no `harness.json` `github.board.stations` changed.
  verify: inspection
- SC-15 (code maintainer): the unit suite passes at `review_sha` (`run-unit-tests.py --kind unit`, exit 0).
  verify: automated        evidence: unit
- SC-16 (code maintainer): the integration suite passes at `review_sha` (`run-unit-tests.py --kind integration`, exit 0, no FAIL line).
  verify: automated        evidence: integration
- SC-17 (operator): the first real ship under the new flow opens one PR. After its merge and a `git pull`, the post-merge sweep removes that feature's worktree in one call, with no clean clone and no hand sync.
  verify: uat
- SC-18 (operator): the post-merge sweep does not pass a worktree whose landed `plan.yaml` station is `abandoned` to `gh-sync.py ship`, which now refuses every unshipped feature. Such a worktree goes straight to the sweep's existing Build-entry receipt gate and, when that passes, to the same one `feature-worktree.py remove` call. qa must first show at base that the sweep calls ship for it.
  verify: automated        evidence: integration
- SC-19 (operator): after signature, on a feature whose `feature.json` records a Build-entry receipt, `gh-sync.py abandon <feature-dir> --reason-file <path> --yes`, run in a feature worktree on its feature branch, records `abandoned`, prunes `runs/`, and commits `plan.yaml` together with the removal of every tracked `runs/` file as one commit on that branch. A re-run on the already-abandoned, already-committed feature makes no new commit and exits 0. A refused station write (BUG-2161's F1 path) makes no commit. qa must first show at base 0b5aa6e4 that `abandon --yes` leaves HEAD unchanged with `plan.yaml` dirty.
  verify: automated        evidence: integration
- SC-20 (operator): `gh-sync.py abandon --superseded-by <n> --yes` posts, on the parent and on every source it disposes under `--close-sources`, a comment whose body is `Superseded by #<n>: ` followed by the reason file's exact bytes. A reason file whose lines end in CRLF arrives with CRLF kept, compared as bytes. It also creates the `superseded` label and attaches it to every ticket it labels `abandoned`. With `--superseded-by none` each body begins `No successor was named: ` and no `superseded` label is attached. Without the flag each body is the reason file's bytes alone. A value that is neither a positive integer nor `none` exits 1 before any `gh` call. A failed `superseded` label create is reported as one `gh-sync: ERROR -` line, and the closes, reseats and record still happen. The dry run lists the prefixed comment and the label and writes nothing. qa must first show at base that the posted body carries no successor line.
  verify: automated        evidence: integration
- SC-21 (orchestrator): `abandon --yes` exits 1 before any GitHub mutation is recorded by the stub `gh`, with every feature file byte-identical and HEAD unchanged, in three separate cases: on a detached HEAD, on the default branch, and on a named branch other than the one `feature.json` `branch` records. Each refusal names its cause before any remedy. Without `--yes` abandon is not refused: two separate dry-run cases, on the default branch and on a detached HEAD, print the list and exit 0. qa must first show the default-branch case recording GitHub mutations at base.
  verify: automated        evidence: integration
- SC-22 (operator): end to end in a fixture repository with a feature worktree whose record carries a Build-entry receipt that passes the sweep's receipt gate: `abandon --yes` on the branch against the stub `gh`, a squash merge of the branch into `main`, then the post-merge sweep driven the way the existing sweep cases drive it. The sweep does not run ship for it, its one `feature-worktree.py remove` call exits 0, and the worktree is gone, with nothing written into the worktree by hand after `abandon`. qa must first show the case failing at base.
  verify: automated        evidence: integration
- SC-23 (orchestrator): at `review_sha`, the abandon row of `.omp/commands/harness.md` and the abandon text of `.claude/skills/harness/references/github-mirror.md` give both abandon paths. Before signature (no Build-entry receipt), abandon refuses a run that would post no reason comment, a discard target that is not its own checkout on the recorded branch, and uncommitted or untracked work unless `--discard-uncommitted` is given; it makes its GitHub writes, then, only when every reason comment and close landed, deletes the worktree and its branch through `feature-worktree.py discard`. After signature, it commits its record on the branch `feature.json` records. The branch's pull request is then restricted to the feature directory by restoring every other path and checking `git diff --name-only` against the default branch before it opens, a procedure step no gate enforces, and its merge lands the record and the sweep removes the worktree. Both texts name `--superseded-by`. `.claude/skills/harness/SKILL.md` says a ticket found wrong at first-run intake is returned as `awaiting_user` with one question recommending `abandon --superseded-by` with `--close-sources`, and that when no `plan.yaml` exists the main session first writes the `station_only` plan naming the ticket in `source_issues`; `references/reject-path.md` is absent and named nowhere. `references/ledger.md` lists six judgement kinds, and `.harness/glossary.md` counts no eight station names. At `git show <review_sha>:.harness/harness/docs/DECISIONS.md`: DEC-230 carries a strike record under DEC-188 that names DEC-262 in place of its reject clause, says six kinds, and keeps every other sentence. DEC-203 describes the two abandon paths, keeps local finalization after a failed write for the signed path only, and carries the `--superseded-by` exception to its no-prefix rule. DEC-238 scopes its prune to abandon after signature. DEC-138 names the one successor line. DEC-252's Unchanged paragraph no longer names INV-44.
  verify: inspection
- SC-24 (code maintainer): `docs/invalid-states-audit.html`, a FEAT-33 point-in-time report that still says `cmd_ship` calls `_record_pr`, is absent at `review_sha`, and no file outside `.harness/*/features/` names it.
  verify: inspection
- SC-25 (operator): before signature, on a feature whose `feature.json` records no Build-entry receipt, end to end in a fixture repository with a linked feature worktree on the branch `feature.json` records: `abandon --yes --close-sources` closes the plan's source, then the worktree path is gone, `git worktree list` no longer lists it, and the feature branch no longer exists. With an untracked file in the worktree and no `--discard-uncommitted` it exits 1 before any `gh` mutation, naming the file, with worktree and branch intact; with `--discard-uncommitted` the same fixture is discarded. A GitHub write that fails leaves worktree and branch intact and exits 1. The dry run names the worktree and branch and deletes nothing. A `gh-sync.py` that sits inside the worktree is refused before any `gh` mutation. qa must first show at base that the worktree and branch survive `abandon --yes`.
  verify: automated        evidence: integration
- SC-26 (code maintainer): the vocabulary and record layer no longer accept `rejected`, each with its own unit assertion. `factory_config.STATION_ROWS` names exactly `backlog plan ready building review done abandoned` and `TERMINAL_STATIONS` is `("abandoned",)`. `feature-record.py judgement --kind reject` exits 2, and the strict feature schema refuses a `judgements[]` entry of kind `reject`. The orchestrator digest schema refuses `status: rejected` and refuses any `judgement` key. qa must first show each one accepted at base.
  verify: automated        evidence: unit
- SC-27 (code maintainer): the gates refuse `rejected`, each with its own integration assertion. `plan-merge.py set-feature-station` and `set-task-station` each refuse `rejected` with exit 4 and write nothing. `validate-digest.py` refuses an orchestrator digest at `status: rejected`, and one that carries `judgement: none`. qa must first show each one accepted at base.
  verify: automated        evidence: integration
- SC-28 (code maintainer): no reader of the deleted outcome survives and nothing needed migrating. At `review_sha`, plan task T-03's census line (a `git grep` for the quoted `rejected`/`reject` tokens, `inv_44`, `cmd_reject`, `reject-path`, `gh-sync.py reject` and the terminal-station phrasings) exits 1 with no output. It excludes feature directories, Expertise, `DECISIONS.md`, the index, and four test files whose only occurrences are SC-26/SC-27 refusal witnesses. `check_state/table.py` lists INV-44 in `RETIRED` and in no active group. `gh-sync.py`'s usage names no `reject`. T-04's one-time census, run from the worktree with `HARNESS_AGENT_TYPE` unset, printed `NO-REJECTED OK`: no plan or task status `rejected` and no `reject` judgement on any resolving default-branch ref.
  verify: inspection
- SC-29 (operator): before signature, on a feature whose `feature.json` records no Build-entry receipt, in the SC-25 fixture, `abandon --yes` exits 1 with worktree and branch intact in each of four separate cases. (a) Run on a second checkout whose top-level basename equals the linked worktree's and whose branch is the one `feature.json` records: no `gh` mutation, both checkouts and the branch survive, and the output names the ineligible target without suggesting `--discard-uncommitted`. (b) No parent recorded and no `--close-sources`, so no reason comment would be posted: no `gh` mutation, and the output names `--close-sources`. (c) An untracked file in the worktree with `status.showUntrackedFiles=no` configured: no `gh` mutation, the output names the file and suggests `--discard-uncommitted`. (d) The source close lands but the reason comment fails: the `FAILED` kept line names the comment. qa must first show each case's exit-1 assertion failing at base 0b5aa6e4.
  verify: automated        evidence: integration

## Verification gaps

none. Every automated SC rests on `unit` or `integration`, both active with runners. No touched
surface falls under a null or excluded kind: no TypeScript changes, so `typecheck` is unaffected,
and `component` and `ui` cover no file here. Live GitHub behaviour (real cards, the real PR
lookup) is proven only against a stubbed `gh`. SC-17 is the user's live check of it.

## Constraints

- DEC-174 BLOCKS team execution. Every task is main-session-direct, because check-state, gh-sync,
  post-merge-sweep, check-plan-routes and CI are enforcement surfaces.
- **D-01 is signed (operator, OQ-1).** It replaces the grilling's settled Q1 ("`done` plus the
  feature directory in the default branch's tree") with "the default branch's own `plan.yaml` reads
  `done`", because a feature's records can land before its work ships: kaya `FEAT-01-kaya-platform`
  is on `main` at `ready`. The default branch is read from one authoritative snapshot, and a
  disagreeing or unresolvable ref means not shipped.
- DEC-252 is AMENDED. Its rule that shipped features are checked for nothing stands, but "shipped"
  becomes the derived rule. The one-line, never-a-parse reading survives for both reads. A `done`
  feature that is not shipped keeps every review-station check, the validate seam included.
- DEC-200's pull-request-number clauses are STRUCK and DEC-203's fifth read-back purpose is retired
  (D-02, operator OQ-3): the number is no longer recorded at all, because nothing in `bin/` reads
  `feature.json` `pr` except its own writer. DEC-200's source-ticket paragraph stands.
- D-03 and D-04 are signed (operator, OQ-2 and OQ-5). D-06 extends D-03's one-writer rule to
  abandon after signature, and before signature it deletes the worktree instead (operator, OQ-10).
- **DEC-230 is STRUCK in part (operator, OQ-10).** Its reject clause gets a DEC-188 strike record
  naming DEC-262: the seventh kind, the rejected return and its mapping, the `rejected` station,
  `gh-sync.py reject`'s disposition rules and INV-44. The rest stands, including the asking rule,
  which now carries the wrong-ticket case. DEC-203 is AMENDED: its unopened-mirror paragraph
  becomes the two abandon paths, and its no-prefix rule gains the `--superseded-by` successor
  line. DEC-138 is AMENDED to name that one assembled line. DEC-238 SUPPLIES abandon's prune in the
  same act as its station write after signature.
- DEC-220 SUPPLIES the shared Build-entry receipt predicate, and no task changes it. An abandon
  before signature has no receipt and deletes its worktree rather than merging. An abandon after
  signature carries the receipt its merge needs. A receipt that does not pass the gate
  (`recovery-required`) still stops the merge, exactly as DEC-220 already does for any feature.
- **Distillation directive (operator, OQ-9).** This feature's feature-close distillation (D-04)
  revisits harness-orchestrator Expertise G-06 and G-10 (ship from the main checkout; the worktree
  refusal), which the new flow contradicts.
- DEC-203 SUPPLIES ship as the sole writer of the `Done` card station, plus the open-child rule.
- DEC-138 and DEC-146 SUPPLY best-effort GitHub writes. Post-merge ship keeps that posture.
- DEC-220 SUPPLIES the sweep's receipt gate and "Ship is post-merge terminal finalization". That
  stays true: post-merge ship is GitHub-only.
- DEC-153 SUPPLIES user-gated PR and merge. Nothing in the ship sequence opens or merges a PR.
- DEC-253 and DEC-257 SUPPLY `merge-gate.py merge-distill` for a PR carrying Expertise changes
  (see Q-01). DEC-257 SUPPLIES retained run evidence riding the feature's own pull request.
- DEC-188 and DEC-205 SUPPLY in-place amendment of decision text.
- Station table: `factory_config.STATION_ROWS` loses only its `rejected` row (operator, OQ-10),
  which supersedes the grilling's "not touched" for that one row. The six `MANDATED_STATIONS`
  and every `harness.json` board declaration are not touched (operator, grilling Settled).

## Out of scope

- A `shipped` station or a new board column. Rejected by the operator: it needs extra vocabulary
  and a new column on every repository and in every `harness.json`.
- The `plan.yaml` package refactor. A separate todo, done after this one so it moves the final code.
- Making `feature-worktree.py remove` tolerate divergence (#2627's content-proof and station-rule
  fixes). Superseded, because the divergence no longer happens.
- `gh-sync.py recover-terminal` keeps its post-merge write; it is a recovery path, not ship
  (operator, OQ-7).
- A retried ship after `FAILED` may post the ship-review comment twice; no idempotence work
  (operator, OQ-6).
- Fixing #2666, the validator refusing a `verify:` line that starts with `env`; until it is fixed no
  verify line here starts with `env` (operator, OQ-8).

## Approval

status: approved
approved-by: operator
date: 2026-11-28
