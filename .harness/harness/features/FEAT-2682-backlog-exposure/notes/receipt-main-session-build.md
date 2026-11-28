# Build receipt: FEAT-2682 T-01 (main-session-direct, DEC-174)

**Base:** main at `eb7f253b` (FEAT-2643 merged, PR #2732). The branch was rebased onto it before the build, which satisfies T-01's precondition.

## Test first
- **Tests written before the code.** `tests/integration/test-gh-backlog-issue-types.py` gained CASE J, K1-K6, L1-L3 and M1-M4 (37 checks), plus N1-N2 as positive controls. ITEMS moved to the new form; KEYS holds the receipt keys.
- **Run against the unchanged `gh-sync.py`:** 54 FAIL and 47 PASS. Every J/K/L/M check was red.
- **Against the pre-change verb:** T-01's verify measures red-first from a `git archive` of the merge-base. Result: `red-first: 37 of 37 cases; not green now or not red at base: []`.

## Change
- **`gh-sync.py`:**
  - Imports `panel_findings`.
  - `_parse_backlog_items` parses `nature:<exposure>:title`. A bad nature or title still dies with exit 1; a missing exposure refuses with exit 2.
  - The new `_backlog_exposure_line` handles `unrated=<reason>` and three-part ratings, using `panel_findings.exposure_faults` and `is_discounted`. It refuses a malformed or discounted exposure with exit 2.
  - `main()` validates the items before `load_config`, so no `gh` call is made, not even `gh auth status`.
  - The issue body appends the exposure line. The receipt key stays `nature:title` and its shape is unchanged.
- **Docs:** `references/briefing.md` adds the exposure column and the "struck by DEC-260" rule. `.omp/commands/harness.md` states the shipped-row item form.
- **Amendment (T-01.files), recorded in `feature.json`:** FEAT-2643 moved the backlog step's item grammar into `.omp/commands/harness-ship.md` step 2, so that line now states `nature:<exposure>:title` too.
- **Test moves:** `tests/integration/test-gh-sync-open.py` uses the new item form, and `typo-no-colon` still exits 1.

## Verification after the last edit
- **T-01 verify: exit 0.**
  - `test-gh-backlog-issue-types.py` 111/111.
  - `test-gh-sync-open.py` 100/100.
  - `test-issue-types.py` 60/60, unchanged.
  - The `panel_findings` import and the no-literal-values grep both hold, and both doc greps hold.
  - red-first 37/37.
- **Full suites:** unit exit 0. Integration fails only `test-typescript-typecheck.py`, because tsc is not installed on this host and the diff touches no TypeScript.
- **Code grade (`code-grade.py --base origin/main`):** no FAIL or grade-2 lines.
- **SIMPLIFY:** one pass over the diff (reuse, simplification, efficiency, altitude) found nothing to apply. The predicate and value sets come from `panel_findings`. Parsing is one function and the body line one helper. The test helpers reuse `stage`/`run`/`calls`.

## Corrections to the build section above (validate run 02)
- The code-grade line was wrong. `cmd_backlog` graded 3 against bar 4 (`code-grade.py --base eb7f253b --head 446a5e2f` exits 1). My check had grepped the uncommitted tree's output for the wrong pattern.
- The typecheck failure is not inherent to this host. QA's managed pin passes it after `bun install --frozen-lockfile`. This worktree simply has no node_modules.

## Fix round 1 (rework round 1 of 1)
Run 02 must-fix items, applied in this order:
1. **Colon in an unrated reason.** `bug:unrated=see: link:title` used to file the title `link:title`. Advisor ruling (fable-advisor, option B, recorded in `notes/answers-2026-11-28-fix-c1.md`): a title that starts with whitespace is refused with exit 2, before any gh call. The rule lives in the new `_backlog_title`. `briefing.md` and `harness-ship.md` now say an unrated reason may not contain `:`. New cases: K7 (`bug:unrated=see: link:a defect`) and K8 (a rated item with a spaced title).
2. **Colon-less known nature.** A colon-less item with a known nature (`bug`) now dies with exit 1, per SC-04's letter. New case: P.
3. **Code grade.** `cmd_backlog`'s native-type path is split out into `_backlog_typed`. `case_m`'s two fixture runs share `_backlog_log`.

Mutation proof: removing the whitespace check turns K7 and K8 red (6 checks); dropping `or not rest` turns P red. The file was restored byte for byte (`cmp`). The T-01 verify exits 0 with red-first 37/37.

## Post-pin form fix (validate run 03 advisory, no re-gate)
`briefing.md` and `harness-ship.md` now say the title follows the exposure's ':' directly, because a spaced title is refused. The test module docstring lists K7, K8 and P. Afterwards `test-gh-backlog-issue-types.py` 108/108, `test-prune-run-evidence.py` 52/52 and `test-check-omp-port.py` 36/36 pass.
