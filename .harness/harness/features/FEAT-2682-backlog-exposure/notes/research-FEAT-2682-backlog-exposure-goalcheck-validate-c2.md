# Goal-check: FEAT-2682-backlog-exposure, validate cycle 2

**Pin:** review_sha `79ba3e93`. Base: merge-base `eb7f253b`. Prior pin `446a5e2f`. **Reader:** harness-pm (goalcheck).

The worktree HEAD is `78962f53`. It differs from the pin only in `feature.json`, so every subject under test is the pinned one. I ran every test below from a `git archive` of the pin, with HARNESS_AGENT_TYPE unset.

## BLUF

**PASS. Both perspectives pass, all six SCs are met, and every decision row holds.**

- **SC-04 is now met on its literal text.** `bug` exits 1 with no gh call (case P), and `bug:a defect` still exits 2 (case J).
- **SC-03 and SC-06 still match their signed wording without re-signing.** The new rules narrow which inputs the verb accepts. They do not change the item form, the body line, or any doc clause the SCs quote.
- **All three run-02 must-fix items are closed at the pin, each with a mutation that reddens its case.**

## Run-02 must-fix items, re-measured at the pin (P-06: fixed, not resolved by amendment)

1. **Colon in an unrated reason: fixed.**
   - `_backlog_title` (in `gh-sync.py`) refuses a title that starts with whitespace, before any gh call.
   - K7 (`bug:unrated=see: link:a defect`) and K8 (a rated item with a spaced title) each pass three checks: exit 2, no gh call, no receipt.
   - Mutant: replacing the `raw_title[:1].isspace()` guard with `False` turns all 6 K7/K8 checks red. I ran this myself.
   - The rule is documented: `briefing.md` line 25 says "the reason may not contain `:`", and `harness-ship.md` line 62 says "a reason with no `:`".
2. **Colon-less known nature: fixed.**
   - `nature not in _BACKLOG_NATURES or not rest` sends `bug` to `die` with exit 1.
   - Case P passes "exits 1" and "makes no gh call". Case J still passes all three of its checks.
   - Mutant: dropping `or not rest` turns "CASE P … exits 1" red.
   - `test-gh-sync-open.py` (including `typo-no-colon`, test line 529) has 0 FAIL lines.
3. **cmd_backlog code grade: fixed.**
   - `code-grade.py --base eb7f253b --head 79ba3e93` exits 0, with 9 PASS and no FAIL.
   - `_backlog_typed` is split out of `cmd_backlog` (grade 4, bar 4). `_backlog_title` grades 5.
   - The T-01 verify's red-first check stays at 37 cases. K7, K8 and P are outside its regex (`J|K[1-6]|L|M`), so they have no automated red-at-base witness. Their discrimination comes from the two mutants above. That is qa's call to accept or extend.

## Perspectives

**operator: PASS.** Carried by SC-01, SC-02, SC-03 and SC-06.
- **"Every issue states its exposure":** M1–M3 pass.
- **"No exposure, malformed or discounted never becomes an issue":** J, K1–K8 and L1–L3 pass, each with exit 2, zero gh calls and no receipt. N1 is the positive control.
- **"The briefing still shows every residual":** `briefing.md` lines 25–29.
- **"Old issues and receipts unchanged":** M4 and N2.
- **Unchanged advisory:** the ruled residual `unrated=reason:more` (no space after the colon) still mis-files. It is accepted in `notes/answers-2026-11-28-fix-c1.md`, and I do not re-raise it.

**code maintainer: PASS.** Carried by SC-04 and SC-05.
- `import panel_findings` (line 117) is present, and the code uses `exposure_faults` (2192), `is_discounted` (2195) and `EXPOSURE_UNRATED` (2181).
- The value-literal grep counts 0.
- The three test files pass (table below).

| Test (at pin) | Exit | FAIL lines |
|---|---|---|
| `tests/integration/test-gh-backlog-issue-types.py` | 0 | 0 (108 checks) |
| `tests/integration/test-gh-sync-open.py` | 0 | 0 |
| `tests/unit/test-issue-types.py` (unchanged) | 0 | 0 |

## SC verdicts

| SC | Verdict | Evidence |
|---|---|---|
| SC-01 | met | J, K1–K6; red-first 37/37 per T-01 verify and qa. K7 and K8 add more refusals |
| SC-02 | met | L1–L3 (names DEC-260), N1 |
| SC-03 | met | M1–M3. See the re-grade below |
| SC-04 | met (was partial in run 02) | Case P: `bug` exits 1 with no gh call. M4 and N2 for the receipt; the D and E checks re-index by KEYS; open-test 0 FAIL; unit test unchanged and green |
| SC-05 | met | Symbols at `git show 79ba3e93:.claude/skills/harness/bin/gh-sync.py`: lines 117, 2181, 2192 and 2195 |
| SC-06 | met | `briefing.md` lines 25–29 (exposure per row, "struck by DEC-260", never passed, `nature:<exposure>:title`); `.omp/commands/harness.md` shipped row (1 match). See the re-grade below |

**SC-04, literal re-grade.** In run 02 I graded SC-04 met by reading "colon-less" as `typo-no-colon`, an unknown nature. That reading was too generous. The SC's text quantifies over any colon-less item, and `bug` exited 2 at `446a5e2f`, so the lead's partial was correct. At `79ba3e93` both colon-less shapes exit 1: `typo-no-colon` (open test) and `bug` (case P). Met.

**SC-03 and SC-06, re-signing re-grade: no re-signing needed.**
- *Signed terms.* The BRIEF's signed **Item form** is `nature:<exposure>:title` with `unrated=<reason>` and a non-blank reason. It never says how a `:` inside a reason, or whitespace after the exposure's colon, should parse. Under the colon-delimited form, both inputs are ambiguous.
- *Refusing them breaks no SC.* No SC promises to file such an item. Refusing it (exit 2, no gh call) fits SC-01's refusal class.
- *SC-03* grades only the body of issues that are filed, and M1–M3 are unchanged.
- *SC-06* quotes three doc clauses: an exposure per row in the item form's values, the struck-by-DEC-260 row, and the shipped row's item form. All three are present at the pin unchanged. The added "may not contain `:`" sentence narrows the input but contradicts none of them.
- Each SC's verdict therefore stands on its signed words. The narrowing lives in the advisor ruling (operator-delegated), not in the BRIEF.

## Decision dispositions

The pin's diff touches no `.harness/harness/docs/`.

The plan has no `amend` or `strike` rows, so Mode 2 grades none. The keep premises are recorded for the record:

| Row | Holds | Pinned line (`git show 79ba3e93:.harness/harness/docs/DECISIONS.md`) |
|---|---|---|
| DEC-138 keep | yes | :3213 "unstruck entries become plain backlog issues". Labels, milestone and route are untouched by the fix round |
| DEC-260 keep | yes | :8840 "predicate and the non-gating set live once". The new `_backlog_title` adds no value literal |
| DEC-174 keep | yes | :4550 "Planning such a change through the harness remains fine". The fix commit is `[harness:t-01]`, built main-session-direct per the receipt |
| D-01 (plan) | yes | The receipt key `nature:title` is unchanged; M4 and N2 pass |

## Advisories (none gating)

- **A-02 (form, low, T-01).** The refusal of a leading-whitespace title is stated in the refusal message and in `_backlog_title`'s docstring. It is not stated in `briefing.md`, `harness-ship.md` or `harness.md`. Those docs show only the unspaced form, and the advisor required documenting just the colon rule.
  - Exposure: {trigger: plausible, vs_today: no_worse, control: user}.
- **A-03 (form, low, T-01).** `.omp/commands/harness.md`'s shipped row states `unrated=<reason>` without the no-colon rule. It defers to `harness-ship.md`, which carries the rule.
  - Exposure: {trigger: plausible, vs_today: no_worse, control: user}.
- **Unchanged advisory.** The `harness-ship.md` amendment is recorded in `feature.json` (kind amendment, T-01.files), not in `plan.yaml`'s T-01 `files`. Same as run 02.

## Principles applied

- **P-06:** I re-measured each failed premise at the pin and separated "fixed" from "authority change". All three are fixed. The colon rule is an advisor-ruled narrowing, not an SC amendment.
- **O-12 / O-07:** both fixes' discrimination is measured by mutants I ran, not traced.
- **P-16:** I graded the operator perspective's "malformed never becomes an issue" against measured behaviour, and named the ruled residual.
