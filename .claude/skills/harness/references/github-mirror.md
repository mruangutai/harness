# The GitHub mirror — the orchestrator's seam (DEC-138)

Read this before your first `gh-sync.py` subcommand of the run. The mirror projects the
feature's lifecycle outward to GitHub — milestone, issues, board stations — and is
**never a gate on successful remote writes**: an ordinary failed write is reported and the run
continues. Invalid routing or unproven local receipts are different: they refuse before any station
change or remote mutation. Read-back purposes and command ownership remain DEC-138/DEC-203.

**You own two subcommands and nothing else.** `status` for a phase you are running and `start-task`
for a `team` task. Signature-time `open`, `finalize`, `ship`, `abandon`, `backlog` and
`recover-terminal` are the main session's. `finalize` records `done` and commits the final records
on the feature branch before the merge; `ship` runs post-merge from the sweep, makes GitHub writes
only and writes no file. Nothing records the pull request number (DEC-262).

| When | Run |
|---|---|
| Build entry | Require the signature-created `github.build_entry` and valid repository provenance. Compatible missing/partial receipts go to main-owned `open`; invalid mappings refuse and need a hand fix of the `github` block, never ordinary `open`. Compatible `recovery-required` may proceed but gates merge. Run `status <feature-dir> building` only after routing/provenance preflight succeeds |
| a `team` task starts | Set that task's status to `building` in `plan.yaml` first, then `gh-sync.py start-task <feature-dir> T-NN`. It records the claim and applies the shared active-phase projection |
| a task's `[harness:t-NN]` commit is recorded | Record the task's status as `done` in `plan.yaml`, in the same act as the commit — and run nothing else. Nothing closes a task sub-issue; ship owns Done |
| an active phase transition you run | `gh-sync.py status <feature-dir> <station>` records `plan.yaml`'s station and applies the same station to every unique recorded source, parent, and non-abandoned task card. Run it in the same act that records the phase |

**Update `plan.yaml`, THEN run the subcommand.** The projection reads the recorded feature phase
and task set. **Recording `done` is the whole of the per-commit act** — task completion never
advances the feature phase; every active phase projects one station across the complete card set,
the validation boundary moves it to Review, and ship alone moves it to Done.

## Wake and recovery are reads of durable receipts, not GitHub polls

No child heartbeat, wait loop, or async-result delivery writes GitHub. On an OMP wake or
`--resume`, re-read `plan.yaml`, `feature.json`, and the stored `github` receipts before deciding
whether an owned transition is still due. A transition already represented by those files is an
idempotent no-op; never call `open` again to discover or replace a receipt.

## Invalid mappings are fixed by hand, not by another open

Non-null `factory.repo` binds the feature to its declared fleet entry and the target's remote
default-branch `product_config`/`board_for`. Missing, malformed, undeclared, sync-disabled or
mismatched target configuration refuses; never fall back to Harness or an ancestor's config.
Nonempty active receipts need matching
`github.repo`; an old `opened` marker or `factory.claims` is not ownership proof.

No command repairs an invalid mapping, because no tool can prove which repository a recorded
number lives in. The refusal names the feature's `feature.json`. The main session reports it,
and the operator corrects the `github` block by hand: set `github.repo` to the bound repository
and keep only numbers that live there. `recover-terminal` is compatible terminal adoption only.
Merge and sweep require the shared binding and receipt proof; an invalid mapping is not
mergeable and its worktree is retained.

## Failure has four shapes, not one

- **Invalid binding or provenance** refuses before local or remote mutation. Bound configuration
  failure is not an environmental skip, and no owner-checkout fallback is allowed.
- **An ordinary environmental precondition** — unbound `sync` off, no repo pinned, `gh` missing
  or unauthenticated, after valid routing/provenance — is one `SKIP` line and exit 0. Report it.
- **No board configured** is narrower: one plain line, no station writes attempted, and the issue
  lifecycle still runs to completion.
- **A write failing while `gh` works** depends on the call. A per-item write (`gh_try`, a board
  projection) prints one line on **stderr** and the run **continues** to its remaining writes, exit
  0. A write the rest of the run depends on (`gh`) is the mid-flight `SKIP`: one line, exit 0, and
  the remaining writes do **not** run. Either way **nothing is ever re-attempted**, and the
  session-entry check is what catches a mirror that silently did not run.

## Caller-to-failure-policy

Every caller reaches `gh` through `github.transport`, the one shared transport. `FACTORY_GH`, read at
call time, is the only binary override; there is no second one. The transport only *represents* a
failure (a `GhResult`, or a raised `GhError`, with `status` None for a launch failure). It never
decides what the failure means. The policy stays at each caller because the callers disagree on
purpose: the mirror never gates, while control-plane and wayfinding tools must never report
success on state they could not read.

| Caller and condition | Caller outcome and exit | Partial writes and recovery |
|---|---|---|
| `gh-sync.py` `gh()`: any failed call, launch failure included | `SKIP` line, exit 0 | Earlier writes stand; later ones in the run do not happen. A re-run resumes from the recorded numbers. |
| `gh-sync.py` `gh_try`: per-item ship/abandon writes (close, label, comment, detach, milestone close) | `(False, diagnostic)`; one stderr line and the next item is attempted; exit 0 | Failed items are listed, never retried. |
| `gh-sync.py` invalid repository binding or provenance | Refusal, exit 2 | Nothing local or remote is changed. |
| `gh-sync.py` checked label create | A gh answer that the label already exists (nonzero and `label with name … already exists`) passes. Any other failure, a launch failure included, goes to the caller's policy: `open` and `recover-terminal` take the `SKIP`, exit 0. `abandon` prints one stderr line per closed ticket and continues, exit 0. | No label is attached after a failed create. `abandon` still attempts every other write independently, in plan order. A ticket whose close succeeds is reported as closed but not labelled, and its reseat to the backlog is attempted when a board is configured. A ticket whose close also fails is reported (`could not close`, and in the closing `FAILED n of m` line) and is neither reseated nor labelled. Later tickets, the milestone close and, after signature, the local `abandoned` station write still run. |
| `gh-sync.py` ordinary milestone create | On **any** failure it looks the milestone up by title; no match is the `SKIP`, exit 0. | The milestone number is recorded immediately after the create or the lookup. |
| `gh-sync.py` ordinary create whose URL is unreadable | `SKIP`, exit 0 | Nothing is recorded. The create may have landed; find and record it before a re-run. |
| `gh-sync.py` issue-type capability query fails | One line, run downgraded to labels only; never `SKIP`, never an exit | Nothing is typed this run. |
| `gh-sync.py` board projection (`BoardError`) | One stderr line per card; later cards are attempted; exit unchanged | The card is left where it was. |
| `board-station.py` write fails (`BoardError` or `GhError`), or the issue's state cannot be read | One stderr diagnostic, exit 0 | The card is left where it was. Its only nonzero exit is its own exit-2 refusal of a bad argument, or of a closed issue named for any station other than `done` (#2639). |
| `factory` tools (`factory_land`, `factory_decompose`, `factory_claim`) `GhError` | One stderr line, exit 2 | Exit 2 may follow irreversible remote writes, such as `factory_land`'s push and PR create or `factory_decompose`'s created issues and recorded receipt. Read the receipt before re-running. |
| `board_lifecycle.py` audit fails to read | Exit 4; never 1 (findings), never a silent empty report | Read-only. |
| `board_lifecycle.py` provision fails after creating or linking a project | Exit 4, not 2, since something was created | stderr names what exists. |
| `board_lifecycle.py` reconcile `--apply` per-card write fails | One line; later cards are attempted; exit 1 with the residual failed findings listed. Exit 4 if detection itself cannot complete. | Successful fixes drop out of the residual. Re-running is idempotent. |
| `wayfind.py` any read or write fails, a read is not strict JSON, or a successful read lacks a field a decision rests on | `wayfind:` diagnostic, exit 1, no traceback | Blocker and parent reads fail closed: only a completed nonzero call that carries gh's `(HTTP 404)` marker reads as absence. Every field `frontier` and `resolve` decide on is checked first: each sub-issue and blocker needs a string state that is `open` or `closed` in any case and each sub-issue a positive integer number; the ticket view needs its own number, a string title, an `assignees` list and a list of named labels; the parent needs a positive integer number, and resolve's ticket title and map body must be strings. Anything else is an unusable payload, never "closed", "unclaimed" or "no section". `resolve --apply` comments on and closes the ticket **before** the mandatory map gist, so a failing gist (map read, unusable map body, missing `## Decisions so far`, map edit) exits 1 after both have landed: exit 1 is not "no mutation". Fix the map and add the gist line by hand; re-running `resolve` would post the comment again. |

**Notes.**
- **Deadlines are a conscious non-goal:** `github.transport` sets no subprocess deadlines, so a hung
  `gh` can hang every consolidated operator path above.
- The enforcement executors (`branch-create-gate.py`, `merge-gate.py`, and the check-state auth
  read) do not use this transport. They keep their private `GH_BIN` and deadline semantics, and
  this table does not describe them.

## Who writes each station — one writer per column

| Station | Writer |
|---|---|
| **Backlog** | whoever files the ticket. Not the harness |
| **Plan** | `board-station.py` at intake for a named source ticket, and receipt-gated `gh-sync.py status <dir> plan` after an approved task mutation resets approval |
| **Ready** | the signature transaction, via `open` followed by `gh-sync.py status <dir> <RESUME station>` |
| **Building** | ordinary Build entry and every must-fix boundary, via `gh-sync.py status <dir> building`; `start-task` records the individual task claim and reuses the same projection |
| **Review** | each validation boundary, via `gh-sync.py status <dir> review`, before dispatch or result handling |
| **Done** | the harness, at `gh-sync.py ship` (main session), on every recorded card. GitHub's `Auto-close issue` workflow turns that write into a close |

There is no `Abandoned` column: an abandoned card is returned to `Backlog`, closed and labelled
`abandoned` (DEC-203 item 8). Every active phase is feature-wide; per-task status is local
execution evidence, never a competing board column.

## Abandon

The main session runs the main checkout's `gh-sync.py` by its absolute path, as
`gh-sync.py abandon <worktree-feature-dir> --reason-file <path>`, first without `--yes` and then
with it. `--superseded-by N` puts `Superseded by #N: ` before the reason on every comment and labels
each abandoned ticket `superseded`; `--superseded-by none` puts `No successor was named: `. With
`--yes` it runs only on the feature branch `feature.json` records, refusing a detached HEAD, the
default branch or any other branch before any GitHub write.

- **No Build-entry receipt (before signature).** It also refuses before any GitHub write when it
  would post no reason comment, when the worktree it would delete is not the checkout it runs in on
  the recorded branch, and when that worktree holds uncommitted or untracked work unless
  `--discard-uncommitted` is given. Once every reason comment and close landed it removes the
  feature's local working files and listed project notes, then deletes that worktree and its
  branch through `feature-worktree.py discard`; GitHub is the record. A failed comment or close
  keeps everything, and abandon is re-run once the cause is fixed. A failed cleanup exits 4,
  keeps the worktree and branch, and names the discard to run once the rest is removed by hand
  (DEC-263).
- **With a Build-entry receipt (after signature).** It records `abandoned` and commits that record
  on the feature branch; it removes no working file. Restore every path outside the feature
  directory to the default branch, commit, and before the pull request check that
  `git diff --name-only <default>...HEAD` lists only the feature directory — a procedure step no
  gate enforces. Once the PR merges, the sweep runs no ship for it, removes the working files with
  `feature-worktree.py clean` and then removes the worktree.
