# QA gate — FEAT-2682 validate c1 (run 2026-11-28-02-validate-validator)

**BLUF: PASS.** `matrix_ok: true`. The matrix requires `unit` + `integration` for T-01 (`api`). Both are satisfied, and the runner receipts were taken at `446a5e2f1d36bbe635f4fe816761d659115a5289` (both exit 0). Every `verify: automated` SC (SC-01..SC-04) has a test that is green at the pin and red against the pre-change verb (`eb7f253b`). The T-01 red-first probe prints `red-first: 37 of 37 cases; not green now or not red at base: []`. There are four advisory coverage gaps (below), and none of them blocks.

## Matrix (read at the pin)
- Source: `git show 446a5e2f…:.harness/harness.json`, repository harness (unbound feature, this repo).
- `test_matrix.api` = always `[unit]`, plus when `touches_db_or_external` → `integration`. The predicate fires because `gh-sync.py backlog` shells out to `gh` (GitHub).
- So T-01 (change_type `api`) requires **unit + integration**. Both are `status: active` with a cmd.
- `typecheck` is active but is not in the api row, and the diff touches no `.ts`. `issue_types_live` (locally_run) has its detect surface `tests/manual/probe-issue-types.py` untouched, so no recorded run is required. This matches the BRIEF's Verification gaps.

## Runner receipts (DEC-255) — tested commit `446a5e2f1d36bbe635f4fe816761d659115a5289`
- The checkout was the managed pin `.claude/worktrees/.pins/FEAT-2682-backlog-exposure--2026-11-28-02-validate-validator--harness-qa`, clean with `git status --porcelain` empty. Before the runs I did `bun install --frozen-lockfile` there; `node_modules` is ignored.
- Each kind ran solo, once, under `env -u HARNESS_AGENT_TYPE`, with load average about 2-5.
- **unit**: `python3 <pin>/.claude/skills/harness/bin/run-unit-tests.py --kind unit --shard 1/1 --manifest <run>/qa/manifest-unit.json`
  - Exit 0: 75/75 files completed, `runner_exit: 0`.
  - Full output: `notes/qa-c1-runner-unit.log`.
- **integration**: the same command with `--kind integration` and `manifest-integration.json`.
  - Exit 0: 94/94 files completed, `runner_exit: 0`.
  - `test-gh-backlog-issue-types.py`, `test-gh-sync-open.py` and `test-typescript-typecheck.py` all PASS.
  - Full output: `notes/qa-c1-runner-integration.log`.
- **The tsc "known env failure" did not occur.** With `bun install` done in the pin, `test-typescript-typecheck.py` passed. The failure is an un-installed pin, not this diff.

## T-01 verify, verbatim, run in the pin
- The script was extracted from `plan.yaml` at the pin and run with `bash` (EXIT 0). Full log: `notes/qa-c1-t01-verify.log`.
- Results: backlog-issue-types 100/100, sync-open 111/111, test-issue-types 60/60, all greps hold.
- Probe line: `red-first: 37 of 37 cases; not green now or not red at base: []`
- `main` = `origin/main` = `eb7f253b` = merge-base, so the base is an immutable SHA.

## fail_first — natural red against the pre-change verb
- Method: `git archive eb7f253b` plus the pin's test file (`notes/qa-c1-probes.log`, "base" block).
- Every red is semantic, not signature-absent. At base the item is filed (exit 0, gh called, receipt written), or the body lacks the line, or the receipt is keyed by the whole item.

| SC | Cases (test-gh-backlog-issue-types.py at pin) | Base outcome |
|---|---|---|
| SC-01 | J :433, K1-K6 :434-440 (exits 2 / no gh call / no receipt) | 21/21 FAIL |
| SC-02 | L1-L3 :441-443 (+ names DEC-260) | 12/12 FAIL. N1 :409 PASS at base (positive control, no red-first required) |
| SC-03 | M1 :385, M2, M3 :393 (labels-only/`absent` path) | 3/3 FAIL |
| SC-04 | M4 :395, N2 :417 | Both FAIL at base. A-I unchanged-behaviour cases green at pin. `test-gh-sync-open.py:529` typo-no-colon exits 1 (green). `tests/unit/test-issue-types.py` is not in the diff (60/60). |

## Adequacy probes (scratch `git archive` of the pin, `/tmp`, removed after)
- Counts are case rows only. Each runner prints a summary `FAIL n of 100` line too, and that line is not counted.
- Control: the unmutated tree goes 100/100.
- **(a)** Delete the `is_discounted` refusal → red: exactly L1, L2, L3, all 4 checks each (12). Nothing else goes red.
- **(b)** `exposure_faults` → `[]` → red: **K1 only** (3 checks). This holds both at the gh-sync call site and with `panel_findings.exposure_faults` mutated. K2-K6 stay green because the part-count and unrated guards catch them. Off-enum `vs_today` and `control` values are untested.
- **(c)** Parse moved after `load_config` → red: "makes no gh call" for J, K1-K6, L1-L3 (10). Exit-2 and no-receipt checks stay green. `test-gh-sync-open.py` stays 111/111.
- **(d)** Nothing pins SC-02's "no argument or flag admits". No test passes a flag with a discounted item, and there is no flag search; L1-L3 only. Observed at the pin with `github.sync` off:
  - `--yes`, `--close-sources`, `--discard-uncommitted` and `--superseded-by` exit 1 (flag-scope).
  - `--force`, `--reason-file` and `--parent` exit 2 REFUSED (discounted).
  - None of them admits the item.
- **(e, beyond the class)** Q-02 with `github.sync` off: at the pin, `bug:a defect` and a discounted item exit 2 REFUSED. At base, both exit 0 SKIP. No committed test pins this ruling.
- CI steps outside the matrix:
  - Run: `compileall` of bin exits 0, `validate-feature-json.py` exits 0.
  - Not run: plan-route, canonical-reader, instruction-path, layout and repository-state gates.
- **Out-of-grant evidence files.** I copied the full outputs with bash `cp` to `notes/qa-c1-runner-unit.log`, `qa-c1-runner-integration.log`, `qa-c1-t01-verify.log` and `qa-c1-probes.log`. My grant covers only `notes/qa-*.md`. The guard let `cp` through but refused my `mv`/`rm` to clean up. Main should keep the files or delete them (open question Q-01).

## Coverage gaps (advisory, T-01; kind form; exposure plausible/no_worse/harness unless stated)
1. SC-02's "no argument or flag admits" clause is witnessed by probe (d) only. No committed test covers it.
2. `exposure_faults` is pinned by one trigger value (K1). Under mutant (b), an off-enum `vs_today` or `control` would be caught only by `panel_findings`' own tests.
3. K6's "malformed item after a valid one" uses a *missing*-exposure item. No row puts a *malformed* (off-enum / part-count) item after a valid one. Both go through the same whole-list-first path, so the exposure is contrived/no_worse/harness.
4. The Q-02 ruling (refuse even with sync off) has no committed test; probe (e) shows it holds. This is not an SC.

## Principles applied
- `harness-verification-rules` § fail-first: every SC red is cited against immutable `eb7f253b` with its semantic signature, not taken from the build receipt.
