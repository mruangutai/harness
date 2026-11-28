# Goal-check: FEAT-2682-backlog-exposure, validate cycle 1

**Pin:** review_sha `446a5e2f`. Diff base: merge-base `eb7f253b`. Commits after the pin (`e9397424`) change only `feature.json` review_sha and `plan.yaml` `status: ready→review`; no code moved. **Reader:** harness-pm (goalcheck).

## BLUF

**PASS. Both perspectives are discharged, and all four decision rows hold.** One low advisory against T-01: an `unrated=<reason>` that contains a colon is split wrong without any error (A-01). It does not change any verdict.

## Perspectives

**operator: PASS.** Carried by SC-01, SC-02, SC-03 and SC-06.
- **"Every issue states its exposure, or why the row has none."** `_backlog_create` builds the body from `exposure_line` (`gh-sync.py` `_backlog_create`, `_backlog_exposure_line`). Evidence: M1 (rated, typed path), M2 (unrated reason), M3 (labels-only path) in `tests/integration/test-gh-backlog-issue-types.py` `case_m`.
- **"No exposure, malformed or discounted never becomes an issue, nothing reaches GitHub."** `main()` runs `_parse_backlog_items` before `load_config`, so no `gh auth status` call is made either. Evidence:
  - J and K1–K6 check, for each case: exit 2, `calls(tmp) == []` and no receipt.
  - K6 covers a bad item after a valid one.
  - L1–L3 cover discounted items under harness, chance and user control, and assert the message names DEC-260.
  - N1 is the positive control: adversary control is filed.
  - No flag reaches `_backlog_exposure_line`. It reads only the item text, so no bypass exists (inspection).
- **"The briefing still shows me every residual, discounted ones included" (no dedicated SC; carried by SC-06, inspection).** At the pin, `references/briefing.md` says a discounted row "is still listed, its exposure cell ending with the words struck by DEC-260". It keeps "anything not listed dies silently — list them all."
  - The evidence is instruction text only. The briefing is authored, not generated, so no test can witness it. That is the right method for this surface.
  - Census: no other doc at the pin carries a proposed-backlog grammar. I checked `.claude`, `.omp` and the templates, excluding `github-mirror.md`, which names the verb only.
- **"Issues and receipts filed before this ships stay as they are" (no dedicated SC; carried by SC-04 plus diff inspection).**
  - *Receipts:* `_load_backlog_receipt` and `_save_backlog_entry` are untouched in the diff, and the key stays `f"{nature}:{title}"`. M4 asserts keys `nature:title` with exactly `{number, typed}`. N2 seeds a pre-existing `bug:a defect` entry and shows it still suppresses re-creation. The D and E receipt checks re-index by KEYS.
  - *Issues:* the diff adds no `issue edit` or `close` and no backfill path. The only GitHub write it touches is the `--body` of `issue create`.

**code maintainer: PASS.** Carried by SC-04 and SC-05.
- **Defined once.** `import panel_findings`. Well-formedness comes from `panel_findings.exposure_faults` and the discount from `panel_findings.is_discounted`. `unrated` comes from `panel_findings.EXPOSURE_UNRATED`. The only tuple is `_BACKLOG_NATURES` (natures, not exposure values). The verify grep for value literals counts 0.
- **Behaviour unchanged.** Labels, no milestone, `_backlog_apply_type`, `_refuse_undeclared_backlog_types` and the compatibility path are untouched apart from tuple unpacking. A colon-less item (`typo-no-colon`) still exits 1, because a bad nature still `die`s.
- **Tests at HEAD (code identical to the pin), run by me with HARNESS_AGENT_TYPE unset:**

  | Test | Exit | FAIL lines |
  |---|---|---|
  | `test-gh-backlog-issue-types.py` | 0 | 0 |
  | `test-gh-sync-open.py` | 0 | 0 |
  | `tests/unit/test-issue-types.py` | 0 | 0 |

  `test-issue-types.py` is unchanged in the diff.
- **Red-first.** The build receipt reports 37/37, from T-01's verify run against a `git archive` of the merge-base. I did not re-run it; qa owns it.

## SC verdicts

| SC | Verdict | Evidence |
|---|---|---|
| SC-01 | met | cases J, K1–K6 (`refused_case`); red-first 37/37 per the build receipt and qa |
| SC-02 | met | L1–L3 and N1. The DEC-260 message is printed to stdout by `refuse()` |
| SC-03 | met | M1–M3 |
| SC-04 | met | M4, N2, the D and E checks; `test-gh-sync-open.py` 0 FAIL; `test-issue-types.py` unchanged and green |
| SC-05 | met | `git show 446a5e2f:.claude/skills/harness/bin/gh-sync.py` symbols `_backlog_exposure_line` and `_parse_backlog_items` |
| SC-06 | met | `briefing.md` (proposed-backlog paragraph) and `.omp/commands/harness.md` shipped row, both at the pin |

**Amendment (`harness-ship.md` step 2): consistent.** It states the same `nature:<exposure>:title`, the same exposure values, and "a row struck by DEC-260 is never passed", matching `harness.md` and `briefing.md`. No live doc at the pin still states `nature:title` as the item form; the only remaining mention is the receipt-key docstring.

## Decision dispositions (DECISIONS.md at 446a5e2f; diff touches no `.harness/harness/docs/`)

| Row | Verdict | Pinned line | Reasoning |
|---|---|---|---|
| DEC-138 keep | met | DECISIONS.md:3212–3213 "unstruck entries become plain backlog issues, labeled `harness` plus `bug`/`chore`…" and :3219 | Labels, no milestone and the briefing-to-verb route are unchanged. Discounted rows are struck, so the clause holds |
| DEC-260 keep | met | DECISIONS.md:8840 "predicate and the non-gating set live once, in `bin/panel_findings.py`" | gh-sync imports rather than copies. The digest-scoped `unrated` rule (D-01 of DEC-260) is untouched: a backlog `unrated=` is CLI grammar per Q-03 |
| DEC-174 keep | met | DECISIONS.md:4550 "Planning such a change through the harness remains fine and useful" | T-01 is `main-session-direct`. The build receipt records a direct build |
| D-01 (dec: none) | met | `plan.yaml` decisions D-01 | The receipt key `nature:title` holds in code and is witnessed by M4 and N2. No DECISIONS.md entry was needed (Q-03) |

## Advisory finding

**A-01 (low; kind: substance; against T-01).** In `_parse_backlog_items`, the exposure is split from the title at the first colon after the nature. An `unrated` reason that contains a colon is therefore cut short without any error, and the rest of the reason becomes part of the title.
- **Measured at HEAD, which has the same code as the pin:** `chore:unrated=needs data: perf:slow start` parses to title `perf:slow start`, key `chore:perf:slow start`, and body `unrated - needs data`.
- **Rated items fail closed:** stray parts fail `exposure_faults`.
- **Exposure:** {trigger: plausible, vs_today: no_worse (the old verb carried no reason at all), control: user}. The severity is low and it does not gate.
- **Possible fix (not mine to make):** forbid `:` in the reason, or say so in `briefing.md`.

## Principles applied

- P-16 (kept decisions' whole entry): I read all of DEC-138, DEC-174 and DEC-260 at the pin, not only the quoted clause.
- O-12 (run the executable edge rather than reason about it): A-01 is measured, not traced.
