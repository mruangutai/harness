# Handoff — FEAT-2643, validate → ship — written at 57599a46, seq-9

## Next

PR #2732 carries the finalized records (`done` at 57599a46). Merge it once CI is green: the
operator asked for clean CI and a merge, through `merge-gate.py merge-distill`, because the PR
carries Expertise. Then `git pull` in the main checkout fires the sweep, which ships (UAT SC-17)
and removes the worktree.

## Trust

- Validate c1 FAILed with 8 must-fix items. Fix c1 FAILed on the 2 T-02 security highs, fix c2 FAILed on an SC-04 reader regression and a D-06 form item, and fix c3 FAILed on 2 MED letter gaps. Fix c4 closes those, accepted by advisor ruling (b) per the operator's routing, with no fourth panel — `notes/answers-2026-11-28-fix-c3-advisor.md` — verified-at 57599a46
- review_sha is 2648acdd (fix c4) — `feature.json` review_sha — verified-at 57599a46
- Distill: product PASS, and validator accepted by advisor ruling — `notes/answers-2026-11-28-distill-advisor.md`; the replay onto fab8dd6f is up to date and check-expertise passes — verified-at 57599a46
- After merging origin/main (fab8dd6f): unit and integration suites rc=0 on the host, and DEC-209 grade vs origin/main passes — verified-at 67a42472
- `gh-sync.py finalize` committed `done` and the final records as 57599a46 — `git show 57599a46` — verified-at 57599a46
- The rework ruling was extended to 3 rounds and 180 minutes by the operator's instruction — `notes/answers-2026-11-28-rework-extension.md` — verified-at 57599a46

## Dead ends

- `test-check-plan-routes.py` case_19 hits its 60s cap under host load and passes alone. This is a load flake, not a FEAT-2643 defect — verified-at 2648acdd
- The eval `commit` helper commits in the session's main checkout, never in a worktree. Commit feature work with `git` inside the worktree.
- The main checkout's `gh-sync.py` predates `finalize` until this PR merges, so run the worktree's copy.

## Working set

- `.harness/harness/features/FEAT-2643-ship-before-merge/notes/ship-review-2026-11-28.md`
- `.harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-07-fix-c3-validator/digest.md`
- `.omp/commands/harness-ship.md`

## Done when

Scope: operator ships FEAT-2643
Authority: brief-perspective:.harness/harness/features/FEAT-2643-ship-before-merge/BRIEF.md#operator
