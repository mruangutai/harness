# T-01 receipt — verify block, run before commit

Base 0b5aa6e4; HEAD a6565d3a plus the staged T-01 change; HARNESS_AGENT_TYPE unset.

```
default-branch fetch directly after checkout in both jobs
PASS  landed done on both refs -> shipped
PASS  only refs/heads/main exists and reads done -> shipped
PASS  only refs/remotes/origin/main exists and reads done -> shipped
PASS  done and tracked at HEAD but absent from every default-branch ref -> not shipped
PASS  done locally but review on the default branch -> not shipped
PASS  origin/main reads done while refs/heads/main lacks the directory -> not shipped
PASS  refs/heads/main reads done while origin/main lacks the directory -> not shipped
PASS  not a git repository -> not shipped
PASS  no default-branch ref resolves -> not shipped
PASS  a failing git call -> not shipped
PASS  local station not done, default branch done -> not shipped

0 failure(s)
PASS  precondition: the shipped fixture plan fails the strict loader
PASS  subjects are exactly the unshipped features (missing, unreadable, nested, non-mapping, ambiguous and non-done status stay checked)
PASS  the context records which discovered features shipped
PASS  a strict-invalid shipped plan produces no loading finding
PASS  FEAT-1-shipped: context construction opens only its plan.yaml
PASS  FEAT-2-shipped-quoted: context construction opens only its plan.yaml
PASS  control: an unshipped feature's BRIEF and plan are still read up front
PASS  keep={shipped} leaves no audit subject
PASS  control: keep={unshipped} keeps it
PASS  no shipped feature.json is opened while the context is built
PASS  population entries carry (feature, document, shipped)
PASS  a readable shipped record is in the population, flagged shipped
PASS  an unshipped record is in the population, not flagged shipped
PASS  an unparseable shipped record contributes no claim
PASS  an unparseable shipped record is never reported

0 failure(s)
......................
----------------------------------------------------------------------
Ran 22 tests in 16.786s

OK
ok - (v.1) a mis-columned card is a VIOLATION naming feature, task, plan status and column found
ok - (v.2) the corrected twin reports NOTHING
ok - (v.3) a feature whose status is Done is exempt even with every card wrong
ok - (v.4) tasks in flight with an EMPTY issues map are ineligible for INV-26
ok - (v.5) a recorded issue absent from the board is CANNOT VERIFY, not a clean pass
ok - (v.6) the parent card disagreeing with feature phase is a violation
ok - (v.6b) a source card outside the active phase is a violation
ok - (v.7) a gh binary that does not exist records NO INV-26 finding
ok - (v.8) a mis-columned done card is reported even when the plan derives NO parent station
ok - (v.9) the corrected twin of v.8 reports NOTHING
ok - (v.10) an all-ready plan still reports cards outside Building
ok - (v.11) a factory-published feature with no GitHub mirror is ineligible for INV-26
ok - (v.12) an empty factory map does not make a no-mirror feature eligible for INV-26
ok - an unusable board declaration is the config violation, with no config-dependent invariant continuing
ok - (v.14) an explicit null board records NOTHING — not a violation, and no traceback
ok - (v.T22a) at status Review, a done task's card reading Review is ACCEPTED
ok - (v.T22b) at status Review, a done task's card reading Building is ACCEPTED
ok - (v.T22c) THE BOUND: at status Building, a done task's card reading Review is still a VIOLATION
ok - (v.T22d) the widening does NOT reach Backlog: a done task's card there is a VIOLATION even at status Review
ok - (v.T04-ready) active Ready cards are CLEAN
ok - (v.T04-ready-neg) a card outside the Ready phase is a VIOLATION
ok - (v.T04-building) a building task whose card reads Building is CLEAN
ok - (v.T04-building-neg) a building task whose card reads Ready is a VIOLATION naming building
ok - (v.T04-plan) active Plan cards are CLEAN
ok - (v.T04-plan-neg) a card outside the Plan phase is a VIOLATION
ok - (v.T06-pending) a leftover pending task IS reported by INV-26, naming the value — the fail-open skip is gone (D-11)
ok - (v.T06-pending-neg) the same fixture at a LEGAL station reports nothing
ok - (v.T06-unplaced) a recorded sub-issue project declines to place is a VIOLATION naming the station, not a silent skip
ok - (w.1) an Abandoned feature's unapproved BRIEF raises NOTHING
ok - (w.2) the same fixture at status Plan IS reported
ok - (x.1) a bound feature's cards are read from its own repository; the owner repository is never asked for them
ok - (x.2) a misplaced bound card is a VIOLATION naming the feature, task and column found on the bound board
ok - (x.3) with owner sync off, a bound feature is still checked on its own board
ok - (x.4) mixed owner and bound features: each repository is asked only for its own numbers and each feature is judged on its own board
ok - (x.5) a failed board read is CANNOT VERIFY naming the feature and the error, and the other feature is still compared
ok - (x.6) an unresolvable binding is CANNOT VERIFY for that feature alone, never an owner-board fallback
ok - (window) a PR-window feature with cards at review gives no INV-26 finding, and its board was read
ok - (window) a PR-window feature with the task card at building gives no INV-26 finding, and its board was read
ok - (window) a PR-window feature with cards at done gives no INV-26 finding, and its board was read
ok - (window) a PR-window feature with one card at backlog is a finding naming the feature
ok - (window) a landed done feature gives no INV-26 line and no board read
ok - case (g.1): INV-17 RAISES on Review with handoff-build.md absent, and names it
ok - case (g.2): INV-17 RAISES for FEAT-0190-fixture at Review with no notes: no id is exempt
ok - case (g.3): INV-17 RAISES for FEAT-0290-fixture at Review with no notes: no id is exempt
ok - case (g.4): INV-17 owes nothing at Done: a shipped feature is not checked
ok - case (g.5): INV-17 raises nothing at Plan with no notes at all
ok - case (g.6): all-main-session-direct at Review raises NO handoff violation AND reports the exemption by name
ok - case (g.7): a plan with NO execution_mode keys still RAISES and reports no exemption
ok - case (g.8): an empty tasks: list and an absent tasks: key BOTH raise, never vacuously exempt
ok - case (t14-d): a non-seam stem missing a heading is reported by name (1 line(s))
ok - case (t14-e): a non-seam stem over the cap is reported (78 lines, 1 line(s))
ok - case (t14-f): a malformed seam-stem note is reported EXACTLY once, not twice (count 1)
ok - case (t14-g): a plan-exempt feature still has its EXISTING note shape-checked (1 shape) while missing notes stay suppressed (0 missing) and the exemption is reported (1 reported)
ok - case (t14-h): three well-formed notes, two seam stems and one non-seam, raise ZERO shape lines (0)
ok - case (t14-red): the pass is load-bearing — original reports 1, mutant reports 0
ok - case (t10-a): a handoff with a body under every heading raises no shape line (0)
ok - case (t10-b): the Next section emptied is reported as an empty section, not a missing one (1 line(s))
ok - case (t10-c1): the Trust section emptied is reported as an empty section, not a missing one (1 line(s))
ok - case (t10-c2): the Dead ends section emptied is reported as an empty section, not a missing one (1 line(s))
ok - case (t10-c3): the Working set section emptied is reported as an empty section, not a missing one (1 line(s))
ok - case (t10-red): the empty-body check is load-bearing — original 1, mutant 0
ok - FEAT-54 missing section reports
ok - FEAT-54 resolving block passes
ok - FEAT-54 absent targets do not rot
ok - FEAT-54 shape remains enforced
ok - FEAT-54 grammar remains enforced
ok - FEAT-54 blank Scope remains enforced
ok - FEAT-54 Scope ordering remains enforced
ok - FEAT-54 unsafe target grammar remains enforced
ok - FEAT-54 unsafe approval grammar remains enforced
ok - FEAT-54 nested heading cannot truncate validation
ok - FEAT-54 duplicate heading cannot truncate validation
ok - FEAT-54 no harness.json names a feature-folder path (0 found)
ok - FEAT-54 clean corpus is not mutated
ok - FEAT-54 no per-section cap
ok - FEAT-54 state caller-mode mutation (real=0, mutant=1)
ok - case (h): issue #16 — `review_sha: none` is a placeholder, not a pin, so INV-6 fires
ok - case (i): a pinned SHA does not trip INV-6
ok - case (j): no validator run, so INV-6 stays silent even on a placeholder
ok - case (l1) 21 runs against a 20 budget is NOTED
ok - case (l2) exactly 20 does NOT fire — the boundary is >, not >=
ok - case (l3) a per-feature max_total_runs: 30 silences it
ok - case (l4) INV-22 NEVER gates — exit code identical over and under budget
ok - case (l5) the CONFIGURED value is read — budget 5 with 7 runs names 5, not 20
ok - case (l6) budgets present but key missing counts against the default 20
ok - case (l7) no budgets block at all counts against the default 20
ok - case (n/feature.json over): at 301 feature.json / 120 STATE.md lines, INV-23 fires on [feature.json] — wanted [feature.json]
ok - case (n/STATE.md over): at 300 feature.json / 121 STATE.md lines, INV-23 fires on [STATE.md] — wanted [STATE.md]
ok - case (n/both within): at 300 feature.json / 120 STATE.md lines, INV-23 fires on [nothing] — wanted [nothing]
ok - case (inv35.a) an unquoted ` #217` is reported, naming the line and the number
ok - case (inv35.b) the flagged fixture actually loses `#217` when parsed (real='close out the fix for')
ok - case (inv35.c) a quoted ` #217` is silent
ok - case (inv35.l) a multiline double-quoted `#217` is silent
ok - case (inv35.m) a multiline single-quoted `#217` is silent
ok - case (inv35.n) unquoted `notes: close out #217` is reported
ok - case (inv35.d) a whole-line comment is silent
ok - case (inv35.e) a `#` inside a block scalar is silent
ok - case (inv35.f) `# text` with no digit is silent
ok - case (inv35.g) a digit inside an already-started comment is silent
ok - case (inv35.h) an apostrophe before the truncation point does not suppress the report
ok - case (inv35.i) a coincidental block-indicator substring does not suppress a real truncation earlier on the line
ok - case (inv35.j) a quoted key does not suppress a real truncation in its value
ok - case (inv35.k) a hyphenated key's block scalar is recognised and exempt
ok - case (p/over): CLAUDE.md at 81 lines -> INV-23 fires (want fires)
ok - case (p/at the budget): CLAUDE.md at 80 lines -> INV-23 silent (want silent)
ok - case (p/warn): the CLAUDE.md finding is a `note`, not a `VIOLATION` — warn level, so it cannot halt /harness entry
ok - case (q/approved): INV-3 is silent on plan.yaml
ok - case (q/pending): INV-3 notes on plan.yaml
ok - case (q/malformed): a plan.yaml that does not load is reported, not skipped
ok - case (q/inv5): STATE.md naming a task the plan.yaml lacks is a violation
ok - INV-6 exempts a plan-phase run (code_grade: n_a)
ok - INV-6 still fires on a code run with no pin
ok - INV-6 fails closed on an unknown code_grade
ok - INV-6 fires when a code run sits beside an exempt plan run
ok - INV-6 exemption survives signature (not keyed on approval.status)
ok - INV-6 silent on a pinned feature with both run kinds
ok - INV-6 does not exempt a case-variant code_grade
ok - INV-6's violation names code_grade: n_a
ok - INV-6's exemption has a documented producer (SKILL.md step 6 names code_grade: n_a)
ok - case (inv34.a) a feature with no plan.yaml is reported, naming the file
ok - case (inv34.b) a station-only plan.yaml is enough — no INV-34 line
ok - case (inv34.c) a station-only plan is exempt from the approval and STATE.md-task checks
ok - case (inv34.d) a plan WITH tasks is still checked for approval and for STATE.md task ids
ok - case (inv34.e) a SIGNED plan emptied to `tasks: []` does NOT inherit the station-only exemption
ok - case (inv34.f) the station_only marker CANNOT be minted onto a task-bearing plan to exempt it
ok - case INV-37 uses binding/provenance, never factory claims (claims)
ok - case INV-37 uses binding/provenance, never factory claims (opened)
ok - case INV-37 uses binding/provenance, never factory claims (wrong-repo)
ok - case INV-37 uses binding/provenance, never factory claims (bound-owner-off)
ok - case (38.a) a well-formed by-perspective BRIEF is silent
ok - case (38.a2) a by-perspective BRIEF is NOT graded for `## Requirements`/REQ-NN
ok - case (38.b) a perspective no SC discharges is a VIOLATION naming it
ok - case (38.c) an SC tagged with an undeclared perspective names the SC and the tag
ok - case (38.d) an SC with no perspective tag is a VIOLATION naming the SC
ok - case (38.e) an old-shape BRIEF (REQ-NN, untagged SCs) is not graded
ok - case (38.f) a perspective with a parenthetical qualifier matches its bare tag
ok - case (38.g) the heading with no perspective under it is a VIOLATION
ok - case (39.a) cycles_used 11 > max_total_cycles 10 is a VIOLATION naming both
ok - case (39.b) cycles_used == max_total_cycles is silent — the boundary is >
ok - case (39.c) a raise above the harness.json default with no decision names DEC-157
ok - case (39.d) the same raise with a matching budget_decisions entry is silent
ok - case (39.e) a decision recording a DIFFERENT value does not cover the current one
ok - case (39.f) max_total_cycles equal to the default needs no decision
ok - case (39.g) a record predating the FEAT-59 keys is NOTED, not failed
ok - case (39.h) a by-perspective BRIEF puts a key-less record in era — graded
ok - case (39.i) cycles_used 12 with max_total_cycles inherited from the default 10 is a VIOLATION
ok - case (39.j) cycles_used at the inherited default is silent
ok - case (40.a) mission with no judgement of kind mission is a VIOLATION
ok - case (40.b) mission with its matching judgement is silent
ok - case (40.b2) mission plan whose LAST mission judgement decided patch is a VIOLATION naming both
ok - case (40.b3) two mission judgements, the last matching the current mission, is silent
ok - case (40.c) a FAIL run followed by another run with no regate names the run
ok - case (40.d) the same with a regate judgement is silent
ok - case (40.e) a FAIL run that nothing follows needs no regate yet
ok - case (40.f) two re-gates against one regate judgement names the uncovered run
ok - case (40.g) a handoff at seq-1 with a run after it and no succession names the note
ok - case (40.h) the same with a succession judgement is silent
ok - case (40.i) a handoff at seq-2 with exactly two runs has no successor run yet
ok - case (40.j) an in-era handoff with no seq-N on line one is refused, not skipped
ok - case (40.k) the three checks are independent — all three fire on one record
ok - case (40.l) a record predating the ledger is NOTED once, never failed
ok - case (40.m) a legacy record with nothing to grade emits no note at all
ok - case (40d.a) a freshly signed plan is silent — the hashes agree with sign-approval
ok - case (40d.b) an unledgered intent change is ONE violation naming the task and the remedy
ok - case (40d.g) a files change is caught
ok - case (40d.h) a verify change is caught, on the task it belongs to
ok - case (40d.i) two independently changed tasks are two violations
ok - case (40d.c) the matching amendment judgement silences it
ok - case (40d.d) an OVERRULED matching amendment still covers — the ledger is the record
ok - case (40d.e) an amendment for ANOTHER task does not cover
ok - case (40d.f) another judgement kind naming the task does not cover
ok - case (40d.j) a presentation-only rewrite (quoting, list form) hashes the same — silent
ok - case (40d.k) a plan with no signed_task_hashes (signed before BUG-1716) is not graded
ok - case (40d.l) a pending approval is not graded by this trigger
ok - case (40d.m) the text trigger reports beside, not instead of, the other triggers
ok - case (61.a) a check-skill-weight exec exception is INV-42 CANNOT RUN naming it
ok - case (61.b) the failed exec leaves no check_skill_weight entry in sys.modules
ok - case (61.c) a null module spec is INV-42 CANNOT RUN as an ImportError naming the path
ok - case (61.d) the dataclass loader observes its own name in sys.modules during exec
ok - case (61.e) a duplicate key in schemas/run-state.json is INV-16 CANNOT be checked, never last-wins
ok - case (61.f) a step schema without its properties keeps its natural KeyError
ok - case (61.g) a schema without steps keeps its natural KeyError
ok - case (1928.a) a bare-text digest with no fenced mapping is an INV-15 finding
ok - case (1928.b) a final mapping missing a required key names it
ok - case (1928.c) a historical final mapping with out-of-schema keys is accepted
ok - case a recorded refused BLOCKED closure preserves prose without INV-15
ok - case duplicate run IDs cannot exempt a refused closure
ok - case a refused marker cannot exempt PASS
ok - case a refused marker cannot exempt PENDING
ok - case (41.a) an unscoped check-state.py invocation is a VIOLATION naming the SC
ok - case (41.b) `--feature` scopes it — silent
ok - case (41.c) the feature directory path scopes it — silent
ok - case (41.d) naming the script as a subject is a mention, not an invocation
ok - case (41.e) an old-shape BRIEF is not graded
ok - case (41.f) check-domain.py is covered too
ok - case (41.g) a bare span the SC RUNS is an invocation
ok - case (41.h) the feature id in the SC text scopes it — silent
ok - case (49.a) an excluded-kind SC with no gaps section is a VIOLATION naming it
ok - case (49.b) the same SC named under '## Verification gaps' is silent
ok - case (49.c) an active kind needs no gaps line even when absent
ok - case (49.d) verify: manual needs a gaps line naming the SC too
ok - case (49.e) a manual SC named under '## Verification gaps' is silent
ok - case (49.f) verify: inspection never needs a gaps line
ok - case (49.g) an old-shape BRIEF is not graded
ok - case (49.h) a record with no plan.yaml (DEC-174 direct build) is outside the rule
ok - case (43.a) succession recorded AFTER run 2 started is a VIOLATION naming both
ok - case (43.b) succession recorded before run 2 started is silent
ok - case (43.c) succession at exactly run 2's start is silent (no later than)
ok - case (43.d) an unparseable succession `at` is CANNOT VERIFY naming the field
ok - case (43.e) a successor run with no started_at is CANNOT VERIFY naming started_at
ok - case (43.h) two handoffs match two successions in order; only the second is retrospective
ok - case (43.f) a MISSING succession is INV-40's finding, not INV-43's
ok - case (43.g) a handoff with no successor run yet has nothing to grade
ok - case (43.i) a legacy record is never graded by INV-43
ok - case (43.j) at station review the retrospective succession is a VIOLATION
ok - case (43.j2) at station done and landed on main (shipped) nothing is graded
ok - case (43.j3) at station done but absent from main (the PR window) the retrospective succession is the one VIOLATION the review case gives
ok - case (43.k) before seam_era_start the retrospective succession is a NOTE naming would-fail
ok - case (43.l) on the seam_era_start date it is graded — a VIOLATION
ok - case (43.m) the boundary is by date at a terminal station too
ok - case (63.a) an unimportable feature_record.schema is the diagnosed config violation naming the failure
ok - case (63.b) the 300-line fallback is gone — nothing is graded against a guessed budget
ok - case (47.a) a PASS validate run over a same-cycle qa BLOCKED note is a VIOLATION naming the note and the run
ok - case (47.c) the unsuffixed validate-validator run is cycle 0
ok - case (47.b) member notes at PASS/n/a are silent; an earlier cycle's BLOCKED note belongs to that cycle's FAIL run, not this one
ok - case (47.d) a plan-review note is not a validate member note
ok - case (47.e) a legacy record is not graded
ok - INV-32 plan panel fixtures, including inv32-red
ok - INV-32 unrated severities fail closed
ok - #2095 off-template panel findings are INV-32 violations on unshipped plans, the PR window included
ok - INV-32 pre-era plan is exempt with a note
ok - INV-32 era boundary is exact (08-30 exempt, 08-31 graded)
ok - INV-32 patch mission is exempt with a note; plan and no-mission are graded
ok - INV-32 patch exemption holds for exactly one task; three tasks is a VIOLATION naming the count and SC-02
ok - INV-32 undated approval is a violation naming approval.date
ok - INV-32 era guard is load-bearing (real=0 mutant=1 violations)
ok - INV-32 era boundary comes from harness.json, not a literal
ok - INV-32 null panel_era_start exempts nothing
ok - BUG-440 INV-46 reconciles digest verdicts without mutation
ok - BUG-1305 INV-36 detects clobbers and stays silent on owned/legacy runs
ok - T-06 INV-37 fires for FEAT-9001-fixture with no build_entry
ok - T-06 INV-37 fires for BUG-9-x with no build_entry
ok - T-06 INV-37 accepts a provenanced opened receipt
ok - T-06 INV-37 accepts a provenanced terminal receipt
ok - T-06 INV-37 remains disabled for an unbound sync-off feature
ok - T-06 INV-37 factory claims do not prove a mirror receipt
ok - T-06 recovery_command_for returns open for a building plan with no started work
ok - T-06 recovery_command_for returns recover-terminal for each trigger alone
ok - historical refused completion remains BLOCKED, hash-bound, and distinct from a later accepted return
ok - INV-7 (SC-04): run-end records F's evidenced zero
ok - INV-7 (SC-04): no cycle or FAIL-count violation for three FAILs against a total of 1
ok - INV-7 (SC-04): L's unevidenced count is reported as a note
ok - INV-7 (SC-04): U's absent count is reported as unknown attribution
ok - INV-7 (SC-04): F's evidenced count draws no note
ok - live validation (SC-06): record-refusal records R's provenance
ok - live validation (SC-06): the live validator still rejects R's refused prose
ok - live validation (SC-06): close-run refuses the same prose for a new run, leaving the record unchanged
ok - live validation (SC-06): complete run Q with no digest is still a violation
ok - case (inv33.a) a stale review_sha is reported
ok - case (inv33.b) a current review_sha is silent
ok - case (inv33.c) a shipped feature is silent — a shipped plan is a record, not a contract (operator Q6)
ok - case (inv33.c2) the same stale pin at done but absent from main (the PR window) is reported
ok - case (inv33.d) a pin with no plan file at that path is silent
ok - case (inv33.a) a stale review_sha is reported, naming the feature, the pinned sha and the last sha to touch the plan
ok - case (inv33.b) a current review_sha is silent even though a later commit touched the plan — a content comparison, not a commit comparison
ok - case (inv33.c) a shipped feature is silent — a shipped plan is a record, not a contract (operator Q6)
ok - case (inv33.c2) the same stale pin at done but absent from main (the PR window) is reported
ok - case (inv33.d) a pin that resolves but holds no plan at that path is silent, at a NON-TERMINAL station
ok - case (inv33.e) a station-only change after the pin (top-level and task status) is silent
ok - case (inv33.f) a serialization-only change after the pin is silent
ok - case (inv33.g) a non-station status change after the pin still reports STALE
ok - case (inv33.h) a status nested inside a task still reports STALE
ok - case (inv33.i) control: the same changed plan with a resolvable pin reports STALE
ok - case (inv33.i) a placeholder pin is silent
ok - case (inv33.i) a pin that does not resolve is silent
ok - case (inv33.i) no plan file on disk is silent
ok - case (inv33.i) no git work tree is silent
ok - case (inv33.j) an unloadable plan.yaml edited after the pin reports STALE
ok - case (inv33.j) a legacy PLAN.md compares as bytes, station line included
PASS case_41_t09_comment_only_manifest_difference_is_NOT_a_deviation
PASS case_41_t09_a_ROUTE_difference_still_deviates
PASS case_41_t09_an_unparseable_branch_manifest_still_deviates
PASS case_01_ungranted_undeclared_exits_nonzero
PASS case_02_output_has_task_id
PASS case_03_output_has_offending_path
PASS case_04_all_granted_exits_0
PASS case_05_ungranted_declared_main_session_exits_0
PASS case_06_wildcard_produces_unresolved_glob
PASS case_07_wildcard_exit_status_matches_task_removed
PASS case_08_source_mentions_check_domain_py
PASS case_09_source_has_no_fnmatch
PASS case_16_source_has_no_glob_to_re
PASS case_10_template_has_lanes_section
PASS case_11_template_has_team_token
PASS case_12_template_has_main_session_direct_token
PASS case_13_runner_discovers_integration_directory
PASS case_14_granted_but_main_session_produces_deviation
PASS case_15_deviation_plan_still_exits_0
PASS case_17_midpattern_wildcard_grant_no_violation
PASS case_17_midpattern_wildcard_grant_reports_ok
PASS case_17_midpattern_wildcard_grant_exits_0
PASS case_17b_ok_line_names_the_exact_granting_set
ok case_18a_block_form_first_entry_not_falsely_rejected
ok case_18b_block_form_LATER_entry_is_checked_the_fail_open
ok case_18d_block_form_OK_line_names_the_UNION_of_granted_sets
ok case_18e_wrapped_same_line_continuation_is_read
ok case_18f_unparseable_files_value_is_reported_not_silent
ok case_18c_same_line_form_still_parsed
PASS case_19a_argvless_output_is_independent_of_cwd
PASS case_19a3_argvless_reports_a_count_at_all
PASS case_19a3b_discovery_finds_the_live_plan_and_skips_the_shipped_one
PASS case_19a3c_the_examined_line_reports_dirs_entered_and_shipped_skipped
PASS case_19a3d_explicit_paths_print_no_examined_line
PASS case_19a2_argvless_names_the_root_it_scanned
PASS case_19b_unresolvable_root_exits_2_not_0
PASS case_19b2_unresolvable_root_says_why_on_stderr
PASS case_19b3_unusable_project_dir_is_reported_not_silently_replaced
PASS case_19b4_a_valid_project_dir_is_not_warned_about
PASS case_19b5_an_unset_project_dir_is_not_warned_about
PASS case_19a4_discovery_finds_exactly_the_feature_plans
PASS case_19a5_the_scan_line_matches_the_glob_that_ran
PASS case_19c_zero_feature_project_is_not_an_error
PASS case_19c2_zero_feature_project_scans_the_declared_root
PASS case_19d_explicit_path_unaffected_by_the_root_guard
PASS case_19d2_explicit_path_with_no_tasks_still_exits_0
PASS case_20_logical_lines_is_string_and_comment_aware
PASS case_20_board_station_py_probes_the_manifest
PASS case_20_gh_sync_py_probes_the_manifest
PASS case_20_prune_run_evidence_py_probes_the_manifest
PASS case_20_the_detector_is_not_blind
PASS case_21_a_bare_harness_dir_is_not_a_project_root
PASS case_22a_unreadable_feature_dir_exits_2
PASS case_22b_unreadable_plan_file_exits_2
PASS case_22c_broken_symlink_plan_is_reported_not_skipped
PASS case_22d_a_readable_tree_is_not_flagged
PASS case_23a_plan_yaml_granted_path_is_OK
PASS case_23b_plan_yaml_ungranted_path_is_a_VIOLATION
PASS case_23c_an_annotated_path_resolves_to_NOBODY_not_silently_cleaned
PASS case_23d_a_malformed_plan_yaml_exits_2_not_1
PASS case_23e_the_per_task_machine_budget_fires
PASS case_23f_the_budget_stays_silent_on_a_normal_task
PASS case_23h_an_over_budget_task_sets_the_EXIT_CODE_not_just_stdout
PASS case_23i_the_budget_boundary_is_exact
PASS case_23j_every_budgeted_field_counts_exactly_once
PASS case_23j2_BUDGETED_FIELDS_is_still_the_eleven_this_case_pins
PASS case_23g_both_plan_yaml_and_PLAN_md_is_refused
PASS case_24_backlog_is_checked
PASS case_24_plan_is_checked
PASS case_24_ready_is_checked
PASS case_24_building_is_checked
PASS case_24_review_is_checked
PASS case_24_done_is_skipped
PASS case_24_done_is_checked
PASS case_24_abandoned_is_skipped
PASS case_24_Done_is_checked
PASS case_24_finished_stations_is_a_subset_of_the_station_vocabulary
PASS case_24_no_feature_yaml_is_checked_not_skipped
PASS case_24_feature_yaml_a_sequence_is_checked_not_crashed
PASS case_24_feature_yaml_a_bare_scalar_is_checked_not_crashed
PASS case_24_feature_yaml_status_is_a_list_is_checked_not_crashed
PASS case_24_feature_yaml_a_mapping_with_no_status_is_checked_not_crashed
PASS case_24_ten_key_feature_json_with_a_done_plan_station_is_skipped_end_to_end
PASS case_27a_owner_manifest_controls_routes
PASS case_27b_prior_revision_false_ok
PASS case_27c_unreadable_owner_manifest_refuses
PASS case_41a_legal_task_statuses_is_the_mandate_plus_the_terminal_stations
PASS case_41b_every_legal_task_status_and_an_absent_one_are_accepted
PASS case_41c_task_status_pending_is_a_VIOLATION_naming_the_value
PASS case_41c_task_status_Building_is_a_VIOLATION_naming_the_value
PASS case_41c_task_status_Done_is_a_VIOLATION_naming_the_value
PASS case_41c_task_status_shipped_is_a_VIOLATION_naming_the_value
PASS case_41c_task_status_in-progress_is_a_VIOLATION_naming_the_value
PASS case_41c_task_status_exits_1_with_one_violation_per_value
PASS case_41c_the_violation_names_every_legal_value
PASS case_41d_an_absent_or_legal_top_level_status_is_accepted
PASS case_41f_top_level_status_pending_is_a_VIOLATION_naming_the_value
PASS case_41f_top_level_status_Done_is_a_VIOLATION_naming_the_value
PASS case_41f_top_level_status_nonsense_is_a_VIOLATION_naming_the_value
PASS case_41f_top_level_status_exits_1_with_one_violation_per_value
PASS 2077: a served plan's product paths are granted through the fleet product base
PASS 2077: a segment the fleet does not declare is a violation, not a silent pass
PASS case_41_t07_is_shipped_FEAT-A-shipped_is_shipped
PASS case_41_t07_is_shipped_FEAT-B-building_is_checked
PASS case_41_t07_is_shipped_FEAT-C-no-plan_is_checked
PASS case_41_t07_is_shipped_FEAT-D-plan-md-era_is_shipped
PASS case_41_t07_is_shipped_FEAT-E-both_is_checked
PASS feat64_manifest_deviation_unrelated_RuntimeError_escapes
PASS feat64_live_plan_loaded_exactly_once_per_execution
PASS feat64_shipped_plan_loaded_exactly_once_and_skipped
PASS canonical_reader_audit_module_loads_from_the_bin_under_test
PASS canonical_reader_alias_and_nested_calls
PASS canonical_reader_enclosing_symbol
PASS canonical_reader_ignores_prose_and_helper_strings
PASS canonical_reader_finds_bare_inward_primitive
PASS canonical_reader_every_legal_exemption
PASS canonical_reader_rejects_invented_exemption
PASS canonical_reader_rejects_duplicate_row
PASS canonical_reader_rejects_missing_live_row
PASS canonical_reader_rejects_stale_artifact_row
PASS canonical_reader_rejects_wrong_dec174_route
PASS canonical_reader_task_files_must_name_source
PASS canonical_reader_task_file_glob_names_source
PASS canonical_reader_current_plan_owns_its_source
PASS canonical_reader_cross_plan_omitted_source_refuses
PASS canonical_reader_cross_plan_unreadable_plan_refuses
PASS canonical_reader_planless_rows_read_no_plan
PASS canonical_reader_planless_row_is_not_an_ownership_finding
PASS canonical_reader_live_inventory_has_no_document_plan
PASS canonical_reader_live_inventory_named_plan_resolves[.claude/skills/harness/bin/board_lifecycle.py::_label_owned_numbers::load_feature_json#1]
PASS canonical_reader_live_inventory_named_plan_resolves[.claude/skills/harness/bin/check_state/board.py::_inv37_local_repo::load_fleet#1]
PASS canonical_reader_audit_holds_on_bin_plus_named_plans
PASS canonical_reader_named_plan_check_accepts_a_resolving_row
PASS canonical_reader_named_plan_check_refuses_a_missing_plan
PASS canonical_reader_named_plan_check_refuses_a_missing_task
PASS canonical_reader_accepts_exact_extracted_reader
PASS canonical_reader_relocation_wrong_file_refuses
PASS canonical_reader_relocation_raw_parser_refuses
PASS canonical_reader_missing_relocation_refuses
PASS canonical_reader_second_state_yaml_reader_trips
PASS canonical_reader_live_classification_consistent
PASS canonical_reader_live_audit_is_zero
PASS canonical_reader_scans_converted_python_entrypoints
PASS canonical_reader_T-03_postcondition
PASS canonical_reader_T-04_postcondition
PASS canonical_reader_T-05_postcondition
PASS canonical_reader_T-06_postcondition
PASS canonical_reader_T-07_postcondition
PASS canonical_reader_unclassified_json_file_names_exact_remedy
PASS canonical_reader_unclassified_json_string_names_exact_remedy
PASS canonical_reader_unclassified_pyyaml_names_exact_remedy
PASS canonical_reader_unclassified_harness_yaml_file_names_exact_remedy
PASS canonical_reader_unclassified_harness_yaml_string_names_exact_remedy
PASS canonical_reader_unclassified_load_plan_names_exact_remedy
PASS canonical_reader_unclassified_load_fleet_names_exact_remedy
PASS canonical_reader_unclassified_manifest_domains_names_exact_remedy
PASS canonical_reader_unclassified_load_feature_json_names_exact_remedy
PASS canonical_reader_unclassified_accessor_module_call_is_rejected
PASS canonical_reader_T07_terminal_rejects_missing
PASS canonical_reader_T07_terminal_rejects_task_drift
PASS canonical_reader_T07_terminal_rejects_disposition_drift
PASS canonical_reader_T07_terminal_rejects_remedy_drift
PASS canonical_reader_T07_terminal_rejects_partial_canonical_and_raw
PASS canonical_reader_T07_terminal_rejects_new_raw_row
PASS canonical_reader_T07_terminal_accepts_exact_live_state
PASS canonical_reader_discovery_rejects_1_of_2_files
PASS canonical_reader_discovery_rejects_0_of_2_files

ALL PASS
ok - --list exits 0 and executes nothing (no VIOLATION or note rows)
ok - --list names every active row once, in table order, INV-35 first and INV-51 the last active row (INV-44 is retired, listed after INV-30 among the retired rows)
ok - every row is an INV-N identity — the OMP port check is INV-45, the digest-verdict cross-check INV-46 (ruling 2026-09-21)
ok - --list carries the retired numbers, marked retired, never as runnable rows
ok - --list shows each row's scope, reads and authority
ok - no arguments runs the full table: exit 1 with INV-5 violations for both features
ok - features are iterated in SORTED order, not filesystem order
ok - the report tail is unchanged: rows then exit, no verb-mode chatter
ok - --only INV-5 runs exactly that invariant: its two violations and nothing else
ok - --only INV-3 reports only notes and exits 0
ok - --only takes a comma list and keeps table order (INV-3's notes print after INV-5's violations, as the report always did)
ok - --only on a RETIRED number resolves deterministically: says so, runs nothing, exit 0
ok - --only on an unknown name is a command error: exit 2, names --list
ok - --feature limits feature-scoped rows to that feature
ok - --feature and --only INTERSECT
ok - --feature naming no feature runs no feature-scoped row (repo rows still speak)
ok - --changed on a clean tree runs nothing path-mapped and is SILENT (exit 0, no output)
ok - --changed maps a dirty STATE.md to the rows that read it, scoped to that feature
ok - --changed sees an UNTRACKED file and selects the rows that read handoff notes, for that feature only
ok - --changed handles a RENAME pair: both sides count as dirty, INV-2 runs for that feature and is clean
ok - --changed intersects with --only: a selected row that reads nothing dirty runs nothing (silent)
ok - --changed revalidates arbitrary target-local evidence without a feature.json edit
ok - --changed fleet registry alone revalidates authoritative feature bindings
ok - a repo-scoped row that loops features sees ALL of them without --feature (INV-24 undeclared-repo finding x2)
ok - ...and is narrowed by --feature because it loops ctx.features

ALL PASSED
all T-01 test files passed
0 unresolved reader site(s) across 113 Python file(s)
CENSUS OK 48 compared 47 done
INV-44 retired
verify block exit: 0
```

Suites: run-unit-tests.py --kind unit exit 0; --kind integration exit 0 after bun install --frozen-lockfile (the worktree had no node_modules; test-typescript-typecheck.py alone re-run, PASS).
