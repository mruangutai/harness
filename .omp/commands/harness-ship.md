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
- **On "ship", the ship sequence runs in the feature worktree, in this order (DEC-262).** Nothing
  is pruned: a feature's `notes/`, `runs/`, `observations/` and `scratch/` are git-ignored local
  working files, never staged or force-added (DEC-263).
  1. `gh-sync.py backlog <worktree-feature-dir> nature:<exposure>:title ...` (nature: `bug`,
     `chore` or `enhancement`; exposure: `trigger/vs_today/control` in DEC-260's values or
     `unrated=<reason>`, a reason with no `:`; the title follows that `:` with no space) for the
     residual findings the user accepted as backlog; a row struck by DEC-260 is never passed, and
     the verb refuses it. It records each receipt in `backlog-issues.json`.
  2. The feature-close distill, per `references/distillation.md` (DEC-262). When the user declines
     it, record that instead: `feature-record.py judgement --file <feature.json> --by operator
     --kind distill --decision declined --reason <why>` (DEC-263).
  3. Commit the feature's tracked records (and any Expertise the distill wrote), so the worktree
     holds no uncommitted tracked change.
  4. `gh-sync.py finalize <worktree-feature-dir>` records `done` and commits the final records on
     the feature branch. It refuses a detached HEAD, the default branch, a branch other than the
     one `feature.json` records, a station other than `review` or `done`, and a feature whose
     `feature.json` records no validator validate or fix run at PASS (DEC-263). A second run
     reports the records already committed and changes nothing.
  5. Push the branch and open the feature's one pull request.
  6. Merge — the user's call, never automatic — through `merge-gate.py merge-distill` when the PR
     carries Expertise changes (DEC-253).
  7. `git pull` in the main checkout fires the post-merge sweep. It runs `gh-sync.py ship` (the
     ship-review comment from the newest `notes/ship-review-*.md` in the feature worktree, every
     card to `Done`, the milestone closed, GitHub closing the issues), then removes the feature's
     local working files with `feature-worktree.py clean` and the worktree in one
     `feature-worktree.py remove` call. Ship writes no file; it refuses a feature that is not
     `done` both on its branch and on the default branch. A sweep that keeps the worktree names
     why; once the cause is fixed, run that clean and remove yourself.
