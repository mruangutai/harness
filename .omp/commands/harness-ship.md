# /harness-ship — build, validate, and bring a planned feature to the ship decision

Read `.omp/commands/harness.md` and follow it with **mission: ship**. The differences:

- **Precondition, hard:** BRIEF *and* PLAN both `status: approved`. Anything less routes to
  `/harness-plan` — the orchestrator will refuse anyway (playbook step 1), so catch it here.
- **Precondition, mechanical — the worktree must not be behind the default branch.** After step 0b
  names the worktree and **before any orchestrator is spawned**, run:

  ```
  python3 .claude/skills/harness/bin/feature-worktree.py behind --repo <repo> --id <flow-id>
  ```

  Exit 0 means current. **Exit 6 means REFUSED**: it prints the count, every missing commit's
  subject, and the command that fixes it. Run that, re-run the check, then spawn. Exit 3 means
  there is no worktree at that path — cut it at step 0b first.

  This is not belt-and-braces. Measured 2026-08-21: FEAT-31's worktree sat **six** commits behind
  `main` at the moment its build was about to be dispatched, and the gap held `expertise-merge.py`
  and DEC-197 — a tool and a decision that two of that plan's own tasks needed. The build would have
  re-derived a rule it should have cited, against a tree that did not contain it. Nothing reported
  it; the operator asked.

  **It compares against `origin/main` after one fetch (#1850).** Until 2026-09-22 it compared
  against LOCAL `main`, on the reasoning that feature branches are not on the remote before PR
  time — true, and beside the point, because the target is the default branch. Measured cost of
  the old target: FEAT-61's local `main` had missed one merge, the door printed `current with
  main`, and the PR was CONFLICTING with zero CI runs. When the fetch fails it falls back to LOCAL
  `main` and says `COULD NOT FETCH` on stderr — a named fallback, and then the count is a floor.

  **What it does NOT catch:** a build that starts current and drifts behind while it runs. This fires
  at the door, once, not mid-flight.
- The orchestrator sequences the phases (build → SIMPLIFY → one pinned `review_sha` → one `validate`
  run holding qa, code, security, ui and pm's goal-check → `fix` rounds inside the signed rework
  ruling → docs) and owns the cycle budget and the ledger.
- **Terminus:** the CEO briefing, presented by you verbatim. The user decides ship / fix first /
  re-scope / stop. PR and merge follow their call — never automatically.
- **On "ship", before the PR — prune run evidence (#1997).** The UI lane commits `runs/<id>/ui/`
  per run so each reader's judgement binds to a pin; nothing else prunes them, and two features
  reached 98 run ids. In the feature worktree, after the last validate and before the PR:

  ```
  python3 .claude/skills/harness/bin/prune-run-evidence.py --feature <flow-id> --dry-run
  python3 .claude/skills/harness/bin/prune-run-evidence.py --feature <flow-id>
  ```

  It keeps every validator-squad validate or fix run recorded PASS (a reader's judgement lives in
  that run's directory, so that is the last PASS of every reader) and every run whose
  `results.json` names the shipped `review_sha`; for every other run (eng, product,
  reconciliation, distill) it deletes only `runs/<id>/ui/`, and refuses a feature whose
  `review_sha` is unset, empty or a placeholder. Before any mutation, including dry-run, it
  refuses with exit 2 naming every recorded cycle_evidence path missing from disk and with exit 1
  naming every unreadable directory under a recorded run. Every run directory, `digest.md`, `state.yaml`
  and `.run-identity.json` survives — check-state pins each recorded run's digest as cycle
  evidence (#2177). Commit the removal as `[harness:human] <flow-id>: prune run evidence at
  ship`.

- **Then the rest of the ship sequence, in the feature worktree, in this order (DEC-262).** The
  prune above is step 1.
  2. `gh-sync.py backlog <worktree-feature-dir> nature:<exposure>:title ...` (nature: `bug`,
     `chore` or `enhancement`; exposure: `trigger/vs_today/control` in DEC-260's values or
     `unrated=<reason>`, a reason with no `:`; the title follows that `:` with no space) for the residual findings the user accepted as backlog; a row struck by
     DEC-260 is never passed, and the verb refuses it. It records each receipt in
     `backlog-issues.json`.
  3. The feature-close distill, per `references/distillation.md` (DEC-262).
  4. Commit everything in the feature directory, the newest `notes/ship-review-*.md` included, so
     the worktree holds no uncommitted change.
  5. `gh-sync.py finalize <worktree-feature-dir>` records `done` and commits the final records on
     the feature branch. It refuses a detached HEAD, the default branch, a branch other than the
     one `feature.json` records, a station other than `review` or `done`, and a missing
     `notes/handoff-validate.md`. A second run reports the records already committed and changes
     nothing.
  6. Push the branch and open the feature's one pull request.
  7. Merge — the user's call, never automatic — through `merge-gate.py merge-distill` when the PR
     carries Expertise changes (DEC-253).
  8. `git pull` in the main checkout fires the post-merge sweep. It runs `gh-sync.py ship` (the
     ship-review comment from the newest `notes/ship-review-*.md`, every card to `Done`, the
     milestone closed, GitHub closing the issues) and removes the worktree in one
     `feature-worktree.py remove` call. Ship writes no file; it refuses a feature that is not
     `done` both on its branch and on the default branch.
