# Code review · FEAT-2682 · validate c2

**PASS with one T-01 documentation advisory.** All three run-02 code blockers are closed at `79ba3e93fb39d75583e08fe4c70acc7cb53c12cd` (merge-base `eb7f253b`; prior pin `446a5e2f`). No `[harness:human]` commits or tracked working-tree edits. No source or test edits by this review.

## Stage 1 — scope and compliance

- **SC-01/02:** `gh-sync.py:2610–2614` parses the whole batch before `load_config` at :2632. J/K/L and the adversary control cover the exposure refusals and exception. **SC-03/04 and D-01:** the body carries the exposure; receipt key/fields stay `nature:title` / `number, typed`. M/N, the legacy tests and the probes below cover both paths. Labels and milestones are unchanged.
- **SC-05 inspection** (pinned `git show`): `.claude/skills/harness/bin/gh-sync.py:117` imports `panel_findings`; `.claude/skills/harness/bin/gh-sync.py:2192` calls `panel_findings.exposure_faults`; `.claude/skills/harness/bin/gh-sync.py:2195` calls `panel_findings.is_discounted`. The value-literal grep had zero matches.
- **SC-06 inspection** (pinned `git show`): `.claude/skills/harness/references/briefing.md:20–29` gives each row an exposure and retains discounted rows, marked `struck by DEC-260` and never passed; `.omp/commands/harness.md:162` states the item form. The recorded amendment to `.omp/commands/harness-ship.md:60–64` carries the grammar to the actual ship step without changing the ship order. No SC/D mismatch.

**Finding — T-01, med, form (`plausible/regression/user`): neither caller guide explicitly warns that a title cannot start with whitespace.** Both forbid `:` in the unrated reason (`briefing.md:25`; `harness-ship.md:62`) and show the compact grammar. Neither says that `nature:<exposure>: title` is rejected even for a rated row. An operator adding a natural space after the delimiter now gets exit 2 before any row is filed; the diagnostic explains direct adjacency but also suggests a colon in an unrated reason, impossible for the rated example (`gh-sync.py:2167–2170`). This costs a visible, recoverable retry, not a silent misfile. Explicitly say there must be no whitespace after the title delimiter on either form; no code change or new cycle needed.

## Stage 2 — closure and behavior

| Run-02 blocker | Closure measurement |
|---|---|
| 1. Colon in an unrated reason | **Closed under option B.** The exact witness now refuses pre-`gh`; both docs state the no-colon rule. Committed K7 and K8 pass at the pin; deleting only the whitespace guard from a scratch copy makes all six assertions red. The rated-spacing documentation gap is separate from the approved parser rule. |
| 2. Colon-less known nature | **Closed.** `bug` now exits 1 before `gh`, while CASE J still exits 2. Removing only `or not rest` from a scratch copy makes P's exit assertion red (actual exit 2); its zero-call assertion remains green. |
| 3. Code grade | **Closed.** Grader exit 0, nine passing records. The serial T-01 verify exceeded this reader's 60 s timeout; split checks passed: backlog integration **108/108**, open integration **111/111**, unit issue types **60/60**, FEAT-2643 ancestry and pin inspection greps, focused red-first **37/37** (committed J–M assertions against pin and merge-base verb), plus **8/8** new K7/K8/P assertions green. Not a claim that the serial command returned 0 in this run. |

Fake `gh`, fresh native-type fixture each time; `—` means no `backlog-issues.json`:

| Item | Exit | gh calls | Receipt |
|---|---:|---:|---|
| `bug` | 1 | 0 | — |
| `bug:a defect` | 2 | 0 | — |
| `bug:unrated=see: link:title` | 2 | 0 | — |
| `bug:plausible/regression/chance: a defect` | 2 | 0 | — |
| `bug:plausible/regression/chance:a defect` | 0 | 5 | `bug:a defect → {number: 41, typed: true}` |
| `bug:unrated=post-ship measurement:a chore` | 0 | 5 | `bug:a chore → {number: 41, typed: true}` |

Each success made one create with the expected rating or reason. Against `446a5e2f`, the wrong issue `link:title` and the spaced rated title had both filed; no delta on the two compact successes. Differential probes compared exit, ordered fake-`gh` argv, receipt and normalized output: identical for typed create/rerun (11/2 calls), labels-only create/rerun (5/5, no receipt), seeded typed skip (8/2), failed type application then backfill (7/8; `typed: false` to `true`), undeclared native type with a pending entry (exit 2, two reads, seed unchanged), and a compact item with a colon inside its actual title. No new fail-open on those paths. The accepted residual and already ruled advisories are not reopened.

`code-grade.py --base eb7f253b --head 79ba3e93fb39d75583e08fe4c70acc7cb53c12cd` (all emitted function lines, `Cyc/Cog/ABC`):

| File:line · function | Cyc/Cog/ABC | Grade / bar | Driver | Result |
|---|---|---|---|---|
| `gh-sync.py:2163` · `_backlog_title` | 3/2/5.1 | 5/4 | cyclomatic+cognitive+abc | PASS |
| `gh-sync.py:2177` · `_backlog_exposure_line` | 6/6/16.4 | 4/4 | cyclomatic+cognitive+abc | PASS |
| `gh-sync.py:2311` · `_backlog_typed` | 3/2/10.0 | 4/4 | abc | PASS |
| `test-gh-backlog-issue-types.py:350` · `refused_case` | 2/2/14.2 | 4/3 | abc | PASS |
| `test-gh-backlog-issue-types.py:367` · `_create_with` | 4/1/4.2 | 5/3 | cyclomatic+cognitive+abc | PASS |
| `test-gh-backlog-issue-types.py:371` · `_backlog_log` | 2/2/6.4 | 5/3 | cyclomatic+cognitive+abc | PASS |
| `test-gh-backlog-issue-types.py:380` · `case_m` | 4/2/18.4 | 4/3 | abc | PASS |
| `test-gh-backlog-issue-types.py:402` · `case_p` | 1/0/8.5 | 4/3 | abc | PASS |
| `test-gh-backlog-issue-types.py:414` · `case_n` | 8/4/21.6 | 3/3 | abc | PASS |

The grader emitted no record for `cmd_backlog` or `test-gh-sync-open.py`; no grade-2 reasons are due.

**Open questions:** none.
