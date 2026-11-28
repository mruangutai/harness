# Handoff — FEAT-2643, validate → ship — written at cdbb5fd3

## Next

The operator has asked for clean CI and a merge ("take this to clean CI and merge. defer
questions to advisor"). Run the DEC-262 ship sequence in this worktree: prune run evidence,
`backlog` for the accepted residuals, the feature-close distill, commit, `gh-sync.py finalize`,
merge origin/main, push, open the one PR, and merge once CI is green. `git pull` in the main
checkout fires the sweep, which ships (UAT SC-17) and removes the worktree.

## Trust

- Validate c1 FAILed with 8 must-fix items. Fix c1 FAILed on the 2 T-02 security highs, fix c2 FAILed on an SC-04 reader regression and a D-06 form item, and fix c3 FAILed on 2 MED letter gaps. Fix c4 closes those, accepted by advisor ruling (b) per the operator's routing, with no fourth panel — `notes/answers-2026-11-28-fix-c3-advisor.md` — verified-at cdbb5fd3
- Fix c3 panel: security, QA and UI PASS; the code reviewer FAILed only on the two items fix c4 closes — `runs/2026-11-28-07-fix-c3-validator/digest.md` — verified-at bf54a858
- review_sha is 2648acdd (fix c4) — `feature.json` review_sha — verified-at cdbb5fd3
- At 2648acdd: unit and integration suites rc=0, DEC-209 grade vs merge-base 99e623b7 passes, DECISIONS-INDEX fresh — host runs by the main session — verified-at 2648acdd
- Rework was extended to 3 rounds and 180 minutes by the operator's instruction — `notes/answers-2026-11-28-rework-extension.md` — verified-at cdbb5fd3
- check-state --changed reports no FEAT-2643 violation — `.claude/skills/harness/bin/check-state.py` — verified-at cdbb5fd3

## Dead ends

- `test-check-plan-routes.py` case_19 hits its 60s cap under host load (load average 70-89) and passes alone. This is a load flake, not a FEAT-2643 defect — verified-at 2648acdd
- The eval `commit` helper commits in the session's main checkout, never in a worktree. Commit feature work with `git` inside the worktree.

## Working set

- `.harness/harness/features/FEAT-2643-ship-before-merge/notes/ship-review-2026-11-28.md`
- `.harness/harness/features/FEAT-2643-ship-before-merge/runs/2026-11-28-07-fix-c3-validator/digest.md`
- `.omp/commands/harness-ship.md`

## Done when

Scope: operator ships FEAT-2643
Authority: brief-perspective:.harness/harness/features/FEAT-2643-ship-before-merge/BRIEF.md#operator
