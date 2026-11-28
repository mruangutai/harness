# Build receipt: FEAT-2423 retire STATE.md (main-session-direct, DEC-174)

**Base:** origin/main at `eb7f253b` (FEAT-2643 merged). The worktree was rebased onto it before T-01.

## T-01: retire INV-2, INV-5 and the STATE.md half of INV-23
- **Red first.** I wrote `test-check-state-table.py`'s new `--list` assertions and `case_retired_numbers` before touching production code. Run against the unchanged checker, 5 of 30 checks failed: INV-2 and INV-5 were still active, INV-23 read three sources, and both were missing from the retired catalogue.
- **Amendment (T-01.intent), recorded in `feature.json`.** FEAT-2643 had already retired INV-44, so the case asserts INV-51 as the last active row at `rows[-9]` and eight retired rows. The plan text said INV-44 at `rows[-8]` with seven retired rows.
- **Production changes:**
  - `table.py`: INV-2 and INV-5 moved to RETIRED citing DEC-129; INV-23 now reads `feature.json` and `CLAUDE.md` only.
  - `feature_record.py`: `inv_2` and `_inv23_state_md` deleted.
  - `plan.py`: `inv_5` and its helpers deleted, and the comments rewritten for INV-3/4.
  - `ctx.py`: the STATE.md load is gone; `_load_states_and_abandoned` is renamed `_load_abandoned`.
  - Comment and text updates in `brief.py`, `structure_audit.py` and `harness_yaml.py`.
- **Test retargets, each keeping its asserted property:**
  - The two-feature fixture raises INV-1, not INV-5.
  - The rename-pair case is now an INV-7 witness that observes both sides of the rename.
  - Case (n) keeps only the `feature.json` boundary.
  - The station-only cases assert the approval check alone.
  - The reparse mutants target `inv_1`.
- **Verify:** T-01's verify exits 0. Every listed suite is green, the grep finds no STATE.md name, and the INV grammar check counts 2 retired and 0 live.

## T-02: remove the STATE.md shape rule from check-domain
- **Red first.** I added `run_budget_denials_route_to_live_records` before the production edit and ran it with `check-domain.py` stashed back to base. Check (c) failed there, because the feature.json denial carried the old ROUTING sentence. With the edit applied, all four checks pass. The (b) handoff case needed `_write_handoff_plan` so its authority pointer resolves; otherwise exit 2 could come from that pointer instead of the line cap.
- **Production:**
  - `RE_STATE_MD`, `_rule_state_md`, its SHAPE_RULES row and SHAPE_PATTERNS entry, and the sweep glob are deleted.
  - ROUTING now names plan.yaml, the run digest and notes/.
  - Comments are rewritten without the file's measurements.
  - The `check-plan-routes.py` peer list no longer names the file.
- **Test retargets:**
  - The approval suite's fold row and its legal-body entry are gone, and its T-09 routing assertion now checks that `Routing:` is absent.
  - The post suite's sweep row is gone.
  - The worktree suite's deep-shape and clean-tracked cases now use an over-budget `feature.json`, still asserting DEC-150 and every outcome.
- **Fixtures:** the retired name is removed from both `prior-*` fixtures. The changes are the ROUTING constant, the shape block, the sweep entry, the orphan tuple and comments; nothing else in either fixture changed.
- **Verify:** T-02's verify exits 0. The five suites pass, including `test-check-domain-claims.py` and `test-check-plan-routes.py` on the edited fixtures, and the name grep is clean.

## T-03: playbook, templates and agent bodies
- **SKILL.md:**
  - Step 1 now reads the station and approval from plan.yaml, the open run from feature.json `runs`, and the open questions from the latest accepted run digest. It carries D-01's definition verbatim and first-cycle instantiation of `feature.json` only.
  - Step 4 re-reads plan.yaml and feature.json before trusting a digest.
  - Step 6 now has two writes.
- **Supporting files:**
  - `succession.md`, the HANDOFF template, the templates README row, both team-config comments, `gitignore.snippet`, and the orchestrator and product-lead agent bodies are retargeted.
  - `templates/STATE.md` is deleted with `git rm`.
- **_REDIRECT:** rewritten in `feature_record/schema.py`. `REDIRECT_SENTENCE` in `test-validate-feature-json.py` carries the same literal.
- **test-answers-provenance:** both state-template cases are deleted, and the write-grant case asserts the pre-#671 tail without the retired name. Red: with `ORCH_CANONICAL` pointed at a /tmp copy carrying "`notes/answers-*.md`, and your own Expertise file. Read anything.", the case FAILs. Against the real file it PASSes.
- **Verify:** T-03's verify exits 0.

## T-04: SPEC, the .harness README and org.html
- **SPEC.md:**
  - §1, §2, §2.2, §2.3, §2.4, §2.5, the templates list, §10.1, §10.2, §10.5, §10.6, §15 and the cost bullet now describe live state as plan.yaml, feature.json and run digests. The status-file and stale-pointer rows are deleted.
  - §10.1 carries D-01's definition verbatim.
  - The §2.4 logs bullet is unchanged and keeps DEC-45's separation rule.
- **.harness/README.md:** the status-file row and the template-list entry are deleted, and the ownership bullet is rewritten.
- **org.html:** removed with `git rm`.
- **Verify:** T-04's verify exits 0, and test-answers-provenance passes 10/10.

## T-05: decision records
- **DEC-45:** struck under DEC-188, with its heading set to `STRUCK 2026-11-28` and a strike record that points to DEC-129 and SPEC §2.4.
- **Amends rewritten in place:** DEC-71, DEC-95, DEC-120, DEC-129, DEC-138, DEC-150, DEC-159, DEC-180, DEC-181, DEC-182, DEC-199 and DEC-201. DEC-129 carries D-01's definition verbatim. No Amended-by text was added, DEC-90 is unchanged, and DEC-180's dated measurements stay.
- **Index:** regenerated, with the hand-written DEC-45, DEC-129 and DEC-150 tails at 30 words or fewer. `--stdout` diffs clean.
- **Verify:** T-05's verify exits 0. The anchor check and test-lead-stop-and-wake pass, and the section scan returns `[]`.

## T-06 and T-07: tracked status files
- **Deletions:** the 19 BUG-* copies are removed in T-06, and the 20 FEAT-* copies plus the kaya FEAT-01 copy in T-07, each with `git rm --sparse` on exactly its task's `files:` list. Neither guard refused. Before the deletion, the tracked set equalled the union of the two lists: 40 files.
- **Verify:** T-06's and T-07's verify both exit 0. The cumulative sweep finds no tracked copy, no skill, agent, team-config or template mention, no test line naming the file, and no bare-token literal.

## LEAD-02: red at base, green on the build
Base is `3c49011`.
- **T-01 and T-02:** red was shown by the tests themselves (see above).
- **T-03:** red was shown by the provenance mutant.
- **T-03, T-04 and T-07 greps:** each is red at base. At base, SKILL.md has 3 matches, SPEC.md 12, the prior-check-domain fixture 11 and the approval test 4.
- **T-05:** red at base, because DEC-45 is not struck there.
- **T-06 and T-07 listings:** red at base, because `git ls-tree` lists 40 tracked feature status files.
- **Green:** every task's verify exits 0 on the build (see above).
- **code-grade:** run with `--base <merge-base> --head HEAD` on the committed tree. Its one FAIL, in the new routing case (grade 2 against bar 3), was fixed by splitting the case into helpers. There are now no FAIL lines.

## SIMPLIFY
I ran the pass myself under main-session-direct (DEC-174) over reuse, simplification, efficiency and altitude, and it found nothing to apply. The diff is mostly deletions and prose rewrites. Its one new test code, the routing case, already reuses `_handoff_text`, `_handoff_done_when_fixture` and `_write_handoff_plan` and sits below the grade bar. The suites ran after the last code edit: unit exit 0; integration fails only `test-typescript-typecheck.py`, which needs `node_modules`.
