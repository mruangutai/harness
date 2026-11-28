# QA gate: FEAT-2643-ship-before-merge, fix run 2026-11-28-07-fix-c3-validator (fix c3)

**VERDICT: PASS.** The fix-c2 must-fix list is closed at review_sha `bf54a858`. Both required kinds are green at the fix run's clean HEAD `99e2d8015ca9eba849e91b234890a42cbe9cb741`, which is bf54a858 plus the pin record in `feature.json`; per Q-FIXRUN-HEAD, the receipts name HEAD.

- **unit**: 76 of 76 files at returncode 0, runner exit 0.
- **integration**: 94 of 94 at returncode 0, runner exit 0.

Every predicate leg of `_read_regular` and `_ship` was mutated:

- Six legs are reddened by a committed test: a, b1, b2, d1, d2 and f.
- Two legs have no committed test: c (FIFO / `O_NONBLOCK`) and e (fd close). My probes witness both, and both are recorded as low coverage gaps.

Only my evidence has examined the c3 fix, and no second QA reviewed it (O-07).

## Must-fix status

| # | item | status | evidence |
|---|---|---|---|
| 1 | T-02/SC-04 `_read_regular` / `_ship` fail-closed | **resolved** | The f2d3a09c sweep reddens the directory and unreadable cases. Every mutant on a committed leg reddens its credited test (table below). |
| 2 | T-03 DEC-262 D-06 intake order | **resolved** | `DECISIONS.md:8934-8936` now records `feature.json`'s `branch` first, then the station-only `plan.yaml`, which matches `SKILL.md:57-62`. The INDEX was regenerated; its only change is the tag order. |

No regression was found. `test-post-merge-sweep.py` passes 103/103 at the tip, up from 98 at c2 with the 5 new cases.

## Matrix (D-01/DEC-256)

- **Policy.** Repository `mruangutai/harness` (an unbound Harness feature); the blob is `git show 99e2d801:.harness/harness.json`. It hashes to `56b77df1…`, byte-identical to the one at bf54a858.
- **Required kinds.** T-01, T-02 and T-04 are `cross_module`, so `always = [unit, integration]`. T-03 is `docs`, so `always = []`. No `when:` row applies.
- **Runner.** `.agents/skills/harness/bin/run-unit-tests.py` has sha256 `6bb0b8c3…`, identical to the control plane's copy. Every run used `env -u HARNESS_AGENT_TYPE`. `node_modules` is present.
- **Checkout.** The worktree HEAD is 99e2d801, and `git status` is clean outside the feature directory.

| kind | state | command | receipt |
|---|---|---|---|
| unit | satisfied | `python3 .agents/skills/harness/bin/run-unit-tests.py --kind unit --shard 1/1 --manifest <run>/qa/manifest-unit.json` | sha256 `68799e9c…`; tested 99e2d801; 76/76 at rc 0; runner_exit 0; log `/tmp/qa2643c3-unit.log` |
| integration | satisfied | the same, with `--kind integration` (run 2) | sha256 `dc70224f…`; tested 99e2d801; 94/94 at rc 0; runner_exit 0; log `/tmp/qa2643c3-integ2.log`. `test-post-merge-sweep.py` passed 103/103. |

**Integration run 1 was red and was replaced; the record keeps it.** It had runner exit 1, with one red file: `test-check-plan-routes.py` → `check-plan-routes.py timed out after 60 seconds` (case_19, after case_18c). This is the known load flake that was already ruled. My 4-way mutant driver was running at the same time, and the load average was 82–89. The receipt is kept at `/tmp/qa2643c3-manifest-integration-run1.json` (sha256 `433d083b…`). Run 2 ran alone, at load average 20–51, and was green. No receipt was hand-edited.

## Fail-first and mutants

**Method.** Driver `/tmp/qa2643c3-ff.py`. Each variant is a `git archive bf54a858 | tar -x` tree with either the f2d3a09c blob or one string mutant applied; each mutant is asserted to occur exactly once. Each test file runs whole-process from its own tree. Probe `qa_probe_c3.py` adds a FIFO sweep (120s timeout) and an in-process fd count over 100 `_read_regular` calls. Logs are in `/tmp/qa2643c3/*.log`. The trees were deleted, and the worktree was never edited.

**Control.** On the unmodified tip, the sweep test passes 103/103, the FIFO probe gives rc 0 (note posted, worktree removed), and the fd probe shows 0 leaked.

**Natural red at f2d3a09c.** I swapped in the old `post-merge-sweep.py` and kept the tip tests. The result was `FAIL 2 of 103`:

- **`case_sc04_directory_note_skipped`.** The old `fdopen` raised `IsADirectoryError` and crashed the sweep, so nothing was posted (`log=''`).
- **`case_sc04_unreadable_note_keeps_worktree`.** The old sweep posted the **older** note: `ship … --body-file … BODY<<ship review\n>>`.

The old `gh-sync.py` gives 103/103 green. So `case_sc04_parent_comment_body` and SC-29 (g)/(h) only add test witnesses for code that was already correct; their discrimination is shown by the mutants below.

| leg | mutant | credited test | result |
|---|---|---|---|
| a | drop `O_NOFOLLOW` | `case_sc04_symlinked_note_never_posted` | **red**, 1 of 103 |
| b1 | `fdopen` before `fstat` | `case_sc04_directory_note_skipped` | **red**, 1 of 103 |
| b2 | drop the `S_ISREG` check | `case_sc04_directory_note_skipped` | **red**, 1 of 103 |
| c | drop `O_NONBLOCK` | **none.** No committed test makes a FIFO. | 103/103 green. Probe `fifo_note`: the **sweep hung for more than 120s** (the old sweep did the same); the tip does not hang. |
| d1 | `_read_regular`: any `OSError` → `return None` | `case_sc04_unreadable_note_keeps_worktree` | **red**, and the older note was posted |
| d2 | `_ship`: `OSError` → `body=None`, then ship anyway | `case_sc04_unreadable_note_keeps_worktree` | **red**, 1 of 103 |
| e | `finally: os.close(fd)` → `pass` | **none.** Not observable from the subprocess cases. | 103/103 green. Probe `fd_leak`: **100 fds leaked over 100 calls**, against 0 at the tip. The sweep is a short-lived process, so the leak cannot be seen from outside it. |
| f1 | gh-sync's parent-comment block → `if False:` | `case_sc04_parent_comment_body` | **red**, 1 of 103. `test-gh-sync-ship.py` stays 72/72 green, so this test is the only witness. |
| f2 | remove the `BODY<<…>>` logging from `_stub_gh` | `case_sc04_parent_comment_body` | **red**, 1 of 103 |
| g-2d | `branch != feat/<fid>` → `False` | `case_sc29_branch_must_be_the_features_own` | **red**, 1 of 103 |
| g-2e | restore the dry-run `--yes` footer after a refusal | `case_sc29_dry_run_refusal_has_no_yes_footer` | **red**, 1 of 103 |

**Fallback (dispatch item 4): confirmed.** The unreadable case keeps a readable `ship-review-2026-11-28.md` beside the `chmod 0` `-29` note. The tip ships nothing: `"ship " not in` the argv log, the worktree is kept and the output says `could not be read`. Mutant d1 and the f2d3a09c sweep both post the older note's bytes and red.

## Coverage gaps (non-gating, low)

- **c.** A FIFO `ship-review-*.md` has no committed test; only the probe witnesses `O_NONBLOCK`. Git cannot commit a FIFO, so a test has to make the FIFO in the landed checkout just before the sweep, as the probe does with `before_sweep`.
- **e.** Closing the fd has no committed test. It is observable only in-process.
- **Carried from c2, unchanged.** 1a (the linked feature-dir leg cannot be reached from the sweep entry), 1d (temp copy versus note path, which needs a TOCTOU fixture) and 2b (a same-named link).
- **Form, advisory.** The 2d test's `not feature X's own` substring is shared with the worktree-identity message, and `case_sc04_parent_comment_body` checks `BODY<<…>>` anywhere in the gh log without tying it to the `issue comment 40` call (P-02/P-12). Both tests still discriminate, as g-2d and f1 show; neither binds which call or which cause produced the text.

## Principles applied

- **Build the Lever.** One driver built all 14 variant trees and both probes and ran every file whole-process; no swap was made by hand. It is not in the diff, because QA authors nothing here.
