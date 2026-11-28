# QA gate — FEAT-2682 validate c2 (run 2026-11-28-03-validate-validator)

**BLUF: PASS.** `matrix_ok: true`. The api row requires **unit + integration** for T-01, and both are satisfied, with runner receipts at `79ba3e93fb39d75583e08fe4c70acc7cb53c12cd` (both `runner_exit: 0`). The T-01 verify exits 0 and prints `red-first: 37 of 37 cases; not green now or not red at base: []`. All three run-02 must-fix items are closed at the pin:
- K7 and K8 go red under the whitespace mutant.
- P goes red under the `or not rest` mutant.
- All three are red against the prior pin `446a5e2f`.
- K7 and K8 are red against the merge-base `eb7f253b`.

No new must-fix. Nothing in this note is a regression.

## Matrix (read at the pin)
- Source: `git show 79ba3e93fb39d75583e08fe4c70acc7cb53c12cd:.harness/harness.json`, in repository harness. The feature is unbound, so the pin is this repo.
- `test_matrix.api` is always `[unit]`, plus `integration` when `touches_db_or_external` holds.
- That predicate is evaluated over the full feature diff `eb7f253b..79ba3e93`. It fires because `gh-sync.py backlog` shells out to `gh`.
- T-01 (`change_type: api`) therefore requires unit and integration. Both are `status: active` with a cmd.
- `typecheck` is not in the api row, and the diff has no `.ts` file. It still passed inside the integration kind (`test-typescript-typecheck.py` PASS).
- `issue_types_live` (`locally_run`) has its detect surface `tests/manual/probe-issue-types.py` untouched (no `tests/manual` path in the diff), so no recorded run is due.

## Runner receipts (DEC-255) — tested commit `79ba3e93fb39d75583e08fe4c70acc7cb53c12cd`
- Checkout: the managed pin `.claude/worktrees/.pins/FEAT-2682-backlog-exposure--2026-11-28-03-validate-validator--harness-qa`. `git status --porcelain` was empty before and after.
- `bun install --frozen-lockfile` ran first; `node_modules` is ignored.
- Each kind ran alone, once, under `env -u HARNESS_AGENT_TYPE`. Load average was 1.7–2.9.
- **unit**: `python3 <pin>/.claude/skills/harness/bin/run-unit-tests.py --kind unit --shard 1/1 --manifest <run>/qa/manifest-unit.json`
  - Exit 0, `ALL PASSED`, 75/75 files (`pool: 8 workers, 75 files, 23.70s wall`).
  - Receipt sha256: `95ac9bb2…6a`.
- **integration**: the same command with `--kind integration` and `manifest-integration.json`.
  - Exit 0, `ALL PASSED`, 94/94 files (`157.73s wall`). No `^FAIL test-` line.
  - `PASS test-gh-backlog-issue-types.py`, `PASS test-gh-sync-open.py` and `PASS test-typescript-typecheck.py` all appear.
  - Receipt sha256: `f95fc917…df`.
- Both receipts are the runner's own files and are not edited: `tested_commit` is the pin, and `selected_files` equals `completed_files`.
- The full stdout was kept in `/tmp` only, per the no-log-copy rule. It is summarised here.

## T-01 verify, verbatim, run in the pin
- Source: extracted from `git show 79ba3e93:…/plan.yaml`, task T-01 `verify:` (script sha256 `02f9c345…dc6`). It was run with `bash` in the pin.
- Result: **EXIT 0**.
  - backlog-issue-types: `108/108 checks passed` (100 at the run-02 pin, plus K7 ×3, K8 ×3 and P ×2).
  - sync-open: `111/111`.
  - test-issue-types: `60/60`.
  - Every grep holds.
- Red-first line: `red-first: 37 of 37 cases; not green now or not red at base: []`.
- `main` = `origin/main` = merge-base = `eb7f253bdf646d8ef9e6e1e078080949fb8b8302`, which is an immutable SHA.
- The verify regex covers only J, K1–K6, L and M. K7, K8 and P are measured below instead.

## Fix-round mutation evidence (P-08) — scratch `git archive` trees in /tmp, removed after
Driver: `/tmp/qa-c2-driver.py` (deleted). It counts case rows matching `^(PASS|FAIL) CASE …` only, never the summary line.

| Tree / mutant | Exit | Red rows | Which |
|---|---|---|---|
| control, unmutated pin | 0 | 0 of 108 | — |
| pin, `if raw_title[:1].isspace():` changed to `if False:` | 1 | 6 | K7 ×3 and K8 ×3 (exits 2 / no gh call / no receipt). Nothing else goes red |
| pin, `or not rest` dropped | 1 | 1 | `CASE P: … exits 1`. P's no-gh-call leg stays green, which is expected because the refusal still precedes gh |
| prior pin `446a5e2f` gh-sync + pin test | 1 | 7 | K7 ×3, K8 ×3, `P exits 1`. This is natural red at the defect the fix closes |
| merge-base `eb7f253b` gh-sync + pin test | 1 | 60 | J, K7 and K8 all red. For P, "exits 1" is **green** at base and "makes no gh call" is **red** |

- None of K7, K8 or P stays green under its mutant.
- P's exit-1 leg was already true before the feature. The exit-2 regression was this feature's own build at `446a5e2f`, so `446a5e2f` is the correct red-first reference for must-fix 2.
- Must-fix 3: `code-grade.py --base eb7f253b… --head 79ba3e93…`, run in the pin, prints `RESULT: PASS` and exits 0.

## Boundary probes at the pin (P-11; fake gh, `FAKE_TYPES=available`)
- `bug:unrated=see: link:a defect`: exit 2, 0 gh calls, no receipt. The cause text is the whitespace refusal, which also answers G-12 for K7.
- `bug:plausible/regression/chance: a defect` and a tab-led title: both exit 2 with the same cause.
- A valid item followed by a K7-shaped item: exit 2, 0 gh calls, no receipt. The whole list is validated before anything is filed.
- `bug`, `bug:` and `chore:unrated=x:`: exit 1, 0 gh calls.
- `bug:a defect` (case J): exit 2, which is unchanged.
- `bug:unrated= see :a defect`: filed with the title `a defect`.
- A title containing a colon (`a defect:with colon`): filed intact. Option D's concern does not arise.
- Accepted residual, unchanged: `bug:unrated=see:link:a defect` files the title `link:a defect`.

## fail_first (natural red against pre-change verb `eb7f253b`; T-01 verify + driver)
| SC | Test (pin) | Evidence |
|---|---|---|
| SC-01 | `test-gh-backlog-issue-types.py:446-457` (J, K1–K8 via `refused_case` :350) | 37/37 verify line covers J/K1–K6. K7/K8 red at base and at `446a5e2f` (driver table) |
| SC-02 | `:459-461` (L1–L3, names DEC-260); N1 positive control in `case_n` :414 | Covered by the 37/37 red-first line |
| SC-03 | `case_m` :380 (M1–M3, available and absent paths) | Covered by the 37/37 red-first line |
| SC-04 | M4 in `case_m` :380; N2 in `case_n` :414; P in `case_p` :402; `test-gh-sync-open.py` typo-no-colon; `tests/unit/test-issue-types.py` is unchanged | M4 is in the 37/37 line. D/E/N2 rows red at base (keyed by full item). P red at `446a5e2f` |

SC-05 and SC-06 are `verify: inspection`.

## Findings / coverage gaps (all bound to T-01; none must-fix)
1. **The red-first regex in T-01's verify omits K7, K8 and P.** The verify cannot re-prove their discrimination. The driver above does.
   - kind: form. Exposure: trigger plausible, vs_today no_worse, control harness. Severity: low.
2. **`refused_case` asserts the exit code only, not the cause text (G-12).** The probe and the mutant show that K7/K8 currently hit the intended refusal. An earlier unrelated exit-2 refusal would still mask a deleted check.
   - kind: substance. Exposure: trigger contrived, vs_today no_worse, control harness. Severity: low.
3. **The module docstring's case list does not name K7, K8 or P.**
   - kind: form. Exposure: trigger routine, vs_today no_worse, control harness. Severity: low.
4. **Unchanged advisories from run 02, already ruled as backlog candidates and not re-raised:**
   - the flag non-admission probe
   - off-enum `vs_today`/`control`
   - the K6 shape
   - Q-02 with sync off
   - the residual `unrated=reason:more`

## Principles applied
- `harness-verification-rules` § fail-first: each fix-round case is cited red against immutable SHAs (`446a5e2f`, `eb7f253b`) with its control tree, not taken from the fix receipt's narrative.
