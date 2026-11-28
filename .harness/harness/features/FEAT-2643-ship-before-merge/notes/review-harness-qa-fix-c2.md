# QA gate: FEAT-2643-ship-before-merge, fix run 2026-11-28-06-fix-c2-validator (fix c2)

**VERDICT: PASS.** The receipts of record were run at the fix run's clean HEAD, `c400c15bf94222c6b292af7fd1fd7637119ea5d8`. It descends from `f2d3a09ce094e4df5a9e2d9423e615abf060a749` and changes only this feature's `feature.json`. Both required kinds are green there:

- **unit**: 76 of 76 files at returncode 0, runner exit 0.
- **integration**: 94 of 94 at returncode 0, runner exit 0.

The earlier runs from the f2d3a09c pin are recorded below. The validator refused them because their `tested_commit` was not the checkout HEAD, so I ran its repair commands.

Several mutation legs are not witnessed by any committed test: 1a, 1d, 2b, 2d and 2e. My ad hoc probes do witness 2d and 2e. These are coverage gaps, not gating findings: the code is correct at the tip on every leg I probed. Only my evidence has examined the c2 fix, and no second QA reviewed it (O-07).

## Matrix (D-01/DEC-256: policy read at the pin)

- **Policy.** Repository `mruangutai/harness` (an unbound Harness feature), commit `f2d3a09c…`, blob `git show f2d3a09c:.harness/harness.json`.
- **Required kinds.** T-01, T-02 and T-04 are `cross_module`, so `always = [unit, integration]`. T-03 is `docs`, so `always = []`. No `when:` row applies. `typecheck` is active, but no row names it.
- **Checkout.** Managed pin `pinned-checkout.py add --sha f2d3a09c…`, followed by `bun install --frozen-lockfile`. `worktree-state.py --verify` exited 0 ("converged"), and `git status --porcelain` was empty at the end. The pin was removed (exit 0).
- **Runner.** The installed `run-unit-tests.py` has sha256 `6bb0b8c3…`, byte-identical to the candidate's. Every run used `env -u HARNESS_AGENT_TYPE`.

| kind | state | command | receipt |
|---|---|---|---|
| unit (pin, superseded) | n/a | `python3 <pin>/.claude/skills/harness/bin/run-unit-tests.py --kind unit --shard 1/1 --manifest <run>/qa/manifest-unit.json` | was sha256 `2539b3d1…`; tested f2d3a09c; 76/76; runner_exit 0; overwritten |
| integration (pin run 3, superseded) | n/a | the same, with `--kind integration` | was sha256 `58152c7c…`; tested f2d3a09c; 94/94; runner_exit 0; overwritten |
| unit | satisfied | `python3 <worktree>/.claude/skills/harness/bin/run-unit-tests.py --kind unit --shard 1/1 --manifest <run>/qa/manifest-unit.json`, run from the feature worktree at HEAD c400c15b | sha256 `d62b2202…`; tested c400c15b; 76/76 at rc 0; runner_exit 0; log `/tmp/qa2643c2-unit-head.log` |
| integration | satisfied | the same, with `--kind integration` | sha256 `03467bcc…`; tested c400c15b; 94/94 at rc 0; runner_exit 0; log `/tmp/qa2643c2-integ-head.log` |

**The validator refused the first receipts.** I first ran both kinds from the managed pin at f2d3a09c, where unit was 76/76 and the integration kind's third run was 94/94. `check-digest` refused those receipts: "tested_commit f2d3a09c… is not the checkout's HEAD c400c15b… — a fix run's receipt is recorded at its fixed tip". I ran its two repair commands verbatim from the worktree, which is clean outside the feature directory and has `node_modules` present. Both exited 0, and their receipts, listed above, replaced the pin receipts.

**Integration at the pin ran three times. The record is honest about all three.** Runs 1 and 2 had runner exit 1. In each, the only red was `test-check-plan-routes.py`, with `case_19` → `run(cwd="/tmp")` → `subprocess.TimeoutExpired ... timed out after 60 seconds`. I kept those receipts as `/tmp/qa2643c2-manifest-integration-run1.json` (sha256 `670451b2…`) and `…-run2.json` (sha256 `7c8299be…`). Run 3 was green, with exit 0. No receipt was hand-edited.

- **Alone it passes.** The file run alone at the pin gives `167/167 checks passed.` (82s). On run 3 it gave exit 0 in 77s.
- **Host load.** The 15-minute load average was 72.6 during runs 1 and 2, from other agents' suites; it was 53 during run 3. My fail-first tree build also overlapped run 1.
- **The script is fast on its own.** `check-plan-routes.py` over the real 49-feature corpus takes 11.0–11.2s alone, against the test's 60s cap.
- **The feature's code is not the cost.** One-factor control: with `shipped.is_shipped` stubbed to `True` (the pre-feature behaviour), the 47 calls ran in 15.4s, which is not faster.
- **The c2 diff cannot reach it.** The fix touches only `gh-sync.py`, `post-merge-sweep.py` and the sweep test; none is on the `check-plan-routes` path.

Advisory (proportionality, low; exposure plausible, no_worse, chance): `case_19`'s fixed 60s subprocess cap trips under a host load average of about 70. This is not bound to a FEAT-2643 task, so treat it as a scope note.

## Fail-first and mutants

**Method.** Driver `/tmp/qa2643c2-ff.py`. Each variant is a `git archive f2d3a09c | tar -x` tree under `/tmp/qa2643c2/<variant>`, with either the 9915590e blob or one string mutant applied; each mutant is asserted to replace exactly once. The test files run whole-process from their own tree, together with a probe file `qa_probe_c2.py` that imports the tip test helpers. Logs are in `/tmp/qa2643c2/*.log`. The trees were deleted afterwards, and the worktree and pin were never edited.

**Control.** On the unmodified tip, `test-post-merge-sweep.py` passes 98/98 and `test-gh-sync-abandon.py` passes 178/178.

### Item 1: T-02/SC-04, `_ship_review_body` (resolved)

**Natural red.** The tree with the old `post-merge-sweep.py` from 9915590e gives `FAIL SC-04: a symlinked notes/ directory is never read; ship gets no body` (1 of 98), in `case_sc04_linked_notes_dir_never_posted` (`tests/integration/test-post-merge-sweep.py:1365`). `case_sc04_symlinked_note_never_posted` (`:1346`) passes at 9915590e, because c1 had already fixed it; its red was recorded at c1 against 116a9c2f. `case_sc04_finalize_then_merge` (`:1318`) only changed its assertion form, from path to bytes.

| leg | mutant | result |
|---|---|---|
| a | drop `os.path.islink(feat_dir) or` | **Unwitnessed.** 98/98 green. Probe `linked_feat_dir`: in every variant, the tip included, the sweep SKIPs a landed symlinked feature dir upstream with `landed feature.json for FEAT-949-linked-feat is missing` before ship runs. In this shape the leg is defence-in-depth and cannot be reached from the sweep's entry. |
| b | drop `os.path.islink(notes) or` | **Red.** `case_sc04_linked_notes_dir_never_posted`, 1 of 98. |
| c | `O_RDONLY \| O_NOFOLLOW` → `O_RDONLY` | **Red.** `case_sc04_symlinked_note_never_posted` (`not for GitHub` was posted), 1 of 98. |
| d | pass the verified note's own path, not the temp copy | **Unwitnessed.** 98/98 green; the mutant reached its marker. The bytes match, and only a swap between verify and gh's reopen (TOCTOU) tells the two apart. |

### Item 2: T-02/SC-23, D-06 discard identity (resolved)

**Natural red.** The tree with the old `gh-sync.py` from 9915590e gives `FAIL SC-29 (f)` in `case_sc29_aliased_feature_dir_refused` (`:1572`). The old code printed `WOULD DISCARD WORKTREE …/FEAT-944-guarded`, closed milestone #9, and posted and closed #51. `_sc29_foreign_worktree` (`:1553`) is unchanged in c2 and was red-proven at c1.

| leg | mutant | result |
|---|---|---|
| a | `fid = real_id` | **Red.** SC-29 (f). It is still refused by the link leg, but under the wrong name: `not feature FEAT-944-guarded itself`. So the test catches this leg by its message, while the behaviour is masked by leg b. |
| b | drop the `islink(feat_dir)` disjunct | **Unwitnessed.** 98/98 and 178/178 green. `real_id != fid` catches every link whose target has a different basename, so only a same-named link reaches this leg. |
| c | `basename(top) != fid` → `False` | **Red.** SC-29 (e) `_sc29_foreign_worktree`, 1 of 98. |
| d | `branch != feat/<fid>` → `False` | **No committed test witnesses this leg.** 98/98 and 178/178 green. Probe `branch_mismatch` (feature.json and the checkout both on `feat/FEAT-950-elsewhere`, in worktree FEAT-944-guarded): the tip gives rc 1, 0 gh mutations, the worktree kept and `records branch` named. Under G-d and under 9915590e: rc 0, 5 gh mutations, worktree deleted. |
| e | restore the dry-run `--yes` footer after a refusal | **No committed test witnesses this leg.** All three files are green, `test-gh-sync-abandon-sources.py` included. Probe `dry_run_footer` (the foreign-worktree dry run): the tip gives `footer=False`; G-e and 9915590e give `footer=True`. |

### Item 3: T-03 form (open, non-gating)

`git diff 9915590e f2d3a09c` does not touch DECISIONS.md. DEC-262 D-06 (`.harness/harness/docs/DECISIONS.md:8932-8935`) still says only that "the main session first writing a station-only `plan.yaml`". It does not record `feature.json`'s `branch` first, as `.claude/skills/harness/SKILL.md:57-62` does. The optional DEC-138 qualified phrase ("has no text of its own", line 3155) is unchanged. Neither has regressed.

## Coverage gaps

- **1a.** The linked-feature-dir refusal in `_ship_review_body` has no test, and the sweep's entry cannot reach it.
- **1d.** Temp copy versus the note path is unwitnessed. It needs a TOCTOU fixture.
- **2b.** The link leg is unwitnessed apart from the same-named-link case.
- **2d.** The branch ≠ `feat/<id>` refusal has no committed test. SC-23 names "on the recorded branch", and this probe is the only witness.
- **2e.** Footer suppression after a dry-run refusal has no committed test. Only the probe witnesses it.

## Open questions

- **Q-1 (non-blocking, for the lead or the T-02 owner).** Should 2d and 2e get committed tests? The probes in `/tmp/qa2643c2-ff.py` (`branch_mismatch`, `dry_run_footer`) are ready-made shapes for them.

## Principles applied

- **Build the Lever.** One driver built all twelve variant trees and the three probes, and ran every file whole-process; no swap was made by hand. It is not in the diff, because QA authors nothing here.
