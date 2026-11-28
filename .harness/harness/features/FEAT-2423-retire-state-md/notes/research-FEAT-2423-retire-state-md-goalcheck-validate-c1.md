# Goal-check (validate c1) — FEAT-2423 retire STATE.md

**BLUF:** All four perspectives are discharged by the diff f5853fd8..3f6011d0. All 23 amend/strike rows in
`decisions_affected` have landed in `DECISIONS.md` at the pin. The seven inspection SCs are met. SC-04, SC-06,
SC-07 and SC-08 are automated, and their tests are present and do discriminate at the pin. Their final grade
depends on qa's c1 digest, which had not landed when this note was written (only `qa/manifest-unit.json`
exists). I did not re-run any suite. By operator ruling Q-04, SC-11 is **pending by ruling**: it is a ship
condition that distillation delivers, so it is not a build failure. Two low-severity advisories follow, and
neither is must_fix.

Every reading below comes from `git show 3f6011d0:<path>` or `git grep … 3f6011d0`. For each empty sweep, the
same pattern was run at base f5853fd8 as a positive control. The worktree HEAD is 0a103fe9. It differs from the
pin only in this feature's own `feature.json` and `plan.yaml`, so the generator and anchor runs below are
equivalent to running them at the pin. `git diff --quiet 3f6011d0 -- .harness/harness/docs .claude/skills`
exits 0.

## Perspectives — one line each

| Perspective | Grade | SCs | Evidence |
|---|---|---|---|
| operator | **pass** (SC-11 pending by ruling Q-04) | SC-01, SC-10, SC-11 | 0 tracked `features/*/STATE.md` at the pin (40 at base). `templates/STATE.md` and `docs/org.html` are absent at the pin (`cat-file -e` exits 128) and present at base. `git grep -w STATE` over README and SPEC finds 0 matches (22 at base). SPEC §2.4 and §2.5 describe live state as plan.yaml, feature.json and the latest accepted digest; §10.1 carries D-01 verbatim (whitespace-normalised); §15.1 names "plan.yaml, feature.json and the run digests". Outside history, the only files that still name the file are BUILD.md and DECISIONS.md (historical by GC-03) and the two Expertise files that SC-11 drops at distillation (39 files matched at base). |
| orchestrator | **pass** | SC-02 | SKILL.md "The loop": step 1 reads `plan.yaml` `status` and `approval.status`, the PENDING entry in `feature.json` `runs`, and the latest accepted digest's `open_questions` with only the handed `answers-*` paths. It carries D-01 verbatim, plus the refused-versus-BLOCKED sentence. On the first cycle it instantiates `feature.json` only. Step 4 re-reads plan.yaml and feature.json, and reads the digest only after verification. Step 6 has two separate writes after close-run: the handoff note at a seam, and the commit. It writes no status file. `references/succession.md#The disk-only path` names `plan.yaml` (station and approval), `feature.json` (runs and the open run) and the cited run digests' `open_questions`, "read by the loop's step-1 scoping". These are the same records. See advisory A-2 on the word "cited". |
| code maintainer | **pass on inspection; the automated clauses wait on qa c1** | SC-03, SC-04, SC-05, SC-06, SC-07, SC-08 | **SC-03:** all four greps are empty at the pin. At base they returned 64, 6 and 75 matches, and the bare-literal pattern was proven able to match by a synthetic positive. **SC-05:** `check-domain.py` at the pin has no `RE_STATE_MD` or `_rule_state_md`. `_SWEEP_PATTERNS` holds CLAUDE.md, feature.json, run state.yaml, handoff-*.md and plan.yaml. `SHAPE_PATTERNS` holds the feature.json, state.yaml, handoff, CLAUDE.md, plan.yaml and run-identity patterns. `SHAPE_RULES` holds run digest, run identity, plan.yaml, feature.json, state.yaml, handoff and CLAUDE.md. **SC-04:** in `table.py`, `RETIRED` has INV-2 and INV-5 citing DEC-129, and the INV-23 row reads `_FEATURE_JSON` and `path:CLAUDE.md`. `test-check-state-table.py#case_retired_numbers` and the `--list` checks assert the INV-23 reads, the 8 retired rows and uniqueness. **SC-06:** `test-check-domain-post.py#run_budget_denials_route_to_live_records` asserts all three denials with their own diagnostics and every `Routing:` line equal to ROUTING. The build receipt records each red at base. Pass/fail for SC-04, 06, 07 and 08 is qa's to cite. |
| reader | **pass** | SC-09 | 23 of 23 amend/strike rows landed (table below). DEC-45 keeps its heading as `## DEC-45 — STRUCK 2026-11-28` (line 504) with a strike record that names DEC-188 and its successor (DEC-129 and D-01). The diff adds 0 "Amended by" lines. The `gen-decisions-index.py --stdout` diff is empty, and `check-decision-anchors.py` reports "examined 25 anchor(s), 0 failed" and exits 0. Every touched index ruling is 30 words or fewer: across all re-anchored rows the maximum is 30, DEC-45 is 26, DEC-129 is 24 and DEC-150 is 28. |

## SC status

| SC | Verdict | Method | Evidence |
|---|---|---|---|
| SC-01 | met | inspection | ls-tree sweep: 0 at pin, 40 at base; template absent at pin, present at base |
| SC-02 | met | inspection | SKILL.md "The loop" steps 1, 4, 6; succession.md disk-only path at the pin |
| SC-03 | met | inspection | four greps empty at pin (base 64/6/75); bare-literal pattern positive-controlled |
| SC-04 | pending qa c1 | automated | test-check-state-table.py#case_retired_numbers + --list checks; table.py#RETIRED |
| SC-05 | met | inspection | check-domain.py#_SWEEP_PATTERNS, #SHAPE_PATTERNS, #SHAPE_RULES at the pin |
| SC-06 | pending qa c1 | automated | test-check-domain-post.py#run_budget_denials_route_to_live_records |
| SC-07 | pending qa c1 | automated | 15 integration suites; build receipt says green, which is the author's claim and not qa's |
| SC-08 | pending qa c1 | automated | 5 unit suites; same |
| SC-09 | met | inspection | per-row table below; index generator diff empty; anchor check exits 0 |
| SC-10 | met | inspection | `-w STATE` grep empty (22 at base); §2.4, §2.5, §10.1, §15.1; org.html absent |
| SC-11 | pending by ruling Q-04 | inspection | at the pin, `harness-code-reviewer.md` G-05 and `harness-validator-lead.md` G-01 still name the file, as expected; their persona distillations drop them before ship |

## Decision dispositions — at 3f6011d0:.harness/harness/docs/DECISIONS.md

DECISIONS.md is owned by T-05. Every row is **met**: each clause is gone and its intended text has replaced it.

| DEC | Rows (plan clause → landed text, pinned line) | Verdict |
|---|---|---|
| DEC-45 (strike) | heading and strike record, DEC-188, successor DEC-129 and D-01 → 504 | met |
| DEC-71 | "would put un-assessed work into STATE.md" → "the feature's record" 837; "In exchange STATE.md sees a" → "the orchestrator sees a" 838 | met (2/2) |
| DEC-95 | "STATE.md ## Current being singular" → "a feature's station and open run" 1167 | met |
| DEC-120 | "STATE.md moves per-feature" → "Live state is per-feature" 2396 | met (see A-1) |
| DEC-129 | dir listing → plan.yaml/feature.json, no status file, D-01 verbatim, 2899–2908; "INV-1..5…INV-4/5" → "INV-1, INV-3 and INV-4" 2915; no Amended-by | met (2/2) |
| DEC-138 | "competes with STATE.md" → "the run digests and plan.yaml" 3150 | met |
| DEC-150 | spec sentence 3536; STATE.md budget clause 3544; "legal/illegal STATE.md" removed 3546; "REPLACE ## Current" → 3555; no Amended-by | met (4/4) |
| DEC-159 | transitions 3909; Next validation 3933; durable truth 3934; separate writes 3981 | met (4/4) |
| DEC-180 | INV-23 sweep 5030; "Now 200, 120, 20 and 60 do" now dated, 5039–5042 (claim checked: `test-check-state-entry.py#case_o` loop pairs only CLAUDE.md) | met (2/2) |
| DEC-181 | "STATE.md 120" removed 5076; "four state files … fourth" → "as it does feature.json. That made…" 5106 | met (2/2) |
| DEC-182 | "INV-3 and INV-4 must keep working" 5174; "the handoff note is both" 5188 | met (2/2) |
| DEC-199 | the gitignored-run claim is now dated and cites DEC-257 → 6089 | met |
| DEC-201 | "re-reads plan.yaml and feature.json" 6127 | met |

The keep rows (DEC-31, 121, 160, 173, 180 narrative, 131, 171, 191, 193, 174, 188, 205) are not graded. Their
surviving mentions at lines 362, 2435, 4003, 4009, 4497, 5018, 5034 and 5048, plus DEC-90 at 1094, are the
dated narrative that GC-03 keeps.

## Advisories (none must_fix)

- **A-1. low · substance · T-05.** The new DEC-120 text says "the main session lists in-flight features from
  features/*/feature.json" (line 2396). `feature.json` holds no station (DEC-191), and a shipped feature also
  has one, so a reader who acts on that sentence cannot tell which features are in flight without plan.yaml.
  Exposure: trigger plausible, vs_today no_worse (the struck text claimed a STATE.md scan that nothing
  implemented either), control harness. The plan row's own reason carries the same wording, so this landed as
  signed.
- **A-2. low · form · T-03.** succession.md's disk-only path says "the cited run digests' open_questions". On
  that path no note exists, so nothing has cited a digest. Its trailing "read by the loop's step-1 scoping"
  routes the reader to the latest-accepted-digest definition, which resolves it. SC-02's own wording asks for
  "the cited run digests". Exposure: trigger plausible (crash resume), vs_today no_worse, control harness.
- **Info, not a finding.** DEC-105 line 1544's cost table row "BRIEF + PLAN + STATE" is a dated per-spawn
  measurement outside the `decisions_affected` census, which grepped `STATE\.md`. It asserts no duty, so GC-03
  covers it.
- **Info for qa and the lead.** The build receipt names three bases: `eb7f253b` (the rebase), `3c49011`
  (LEAD-02's red-at-base) and the dispatch's merge-base f5853fd8. The red-at-base claims for SC-04 and SC-06
  should be read against the commit qa actually ran.
