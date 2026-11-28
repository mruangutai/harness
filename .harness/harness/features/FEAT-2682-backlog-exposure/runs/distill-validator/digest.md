# FEAT-2682 validator distill — run distill-validator

**PASS.** Nine craft replaces landed across four files, and there were no refusals left standing. qa made 3, code-reviewer 3, security-reviewer 2 and the lead 1. ui-reviewer applied nothing, with a reason. Every op was a replace, so every section count is unchanged. No diff was reviewed and no suite was run.

## Members (checked against receipts and the resulting files)
- **harness-qa (PASS)**, receipt `notes/expertise-receipt-4a4a064d…json`:
  - O-01 now covers environment excuses inherited from receipts or dispatches. Source: log bullet 1 and the false "tsc not installed" claim in the build receipt.
  - P-14 now covers red-first case lists that do not grow when fix rounds add cases (K7/K8/P).
  - G-08 is a new gotcha about keeping evidence inside your grant. A copy the guard misses is still not granted (the `cp` gap, #2733). It displaced the FAIL-token tally gotcha, which repository G-09 still holds.
  - Log bullet 2 (the fake-gh call log as the ordering discriminator) is folded into the existing P-06/P-12.
- **harness-code-reviewer (PASS)**, receipt `notes/expertise-receipt-eda9231f…json`:
  - G-14: rerun the grader over the exact merge-base..pin range rather than crediting a receipt's clean grade. This is the catch the build receipt missed.
  - P-15: after a fix adds a refusal, probe the sibling inputs at the fix pin and the prior pin. Source: the rated spaced-title regression.
  - P-01: map a criterion's input class to branches and probe the ones the cited tests miss. Source: SC-04 and the bare `bug` case.
- **harness-security-reviewer (PASS)**, receipt `notes/expertise-receipt-63504eb2…json`:
  - P-12: rate operator control when only the operator can supply argv.
  - G-13: trace every echo of a new free-text field.
  - Rejected candidate 2 (route out-of-lens gate failures as corroboration). Its reason: that is standard handoff practice, not a security rule.
- **harness-ui-reviewer (PASS)**, no ops. The fix-round census candidate is already held by its P-01, O-03 and O-05.

## Lead's own lessons
- **Applied: craft O-02, replaced.** A must-fix acceptance must also require that inputs outside the defect class are refused and admitted exactly as before. Source: run 02's must-fix 1 bound only the defect witness, and the fix then refused rated titles that had filed at the prior pin. Receipt: `notes/expertise-receipt-7ea6025b…json`. The first attempt was refused at 52 words (exit 14) and re-applied at under 50.
- **Rejected:** "re-measure an author's gate claims." It is covered by G-05 and O-07.
- **Rejected:** resolving pm's OQ-1 at the lead tier. That was a single judgment call, not a rule that would change what I do six spawns from now.

## Section counts (before → after)
|File|Patterns|Gotchas|Outcomes|Open|
|---|---|---|---|---|
|qa craft|15→15|15→15|10→10|0→0|
|code-reviewer craft|15→15|15→15|10→10|0→0|
|security-reviewer craft|15→15|15→15|10→10|0→0|
|ui-reviewer craft|unchanged (no ops)|||| 
|validator-lead craft|15→15|15→15|10→10|0→0|

No repository-tier file was touched.

## Process notes
- My second `state.yaml` write was refused because it lacked the minted `run_uid` (check-domain, issue 1305). That write went out in the same message as the code-reviewer dispatch, so that step's `dispatched_at` checkpoint landed after the spawn instead of before it. The record says so.
- The `cp` guard gap stays a harness defect (#2733, run-02 OQ-1). It is not Expertise.

```yaml
VERDICT: PASS
artifact: .harness/harness/features/FEAT-2682-backlog-exposure/runs/distill-validator/digest.md
DIGEST:
  headline: 'Validator distill is clean: 9 craft replaces landed (qa 3, code-reviewer
    3, security 2, lead 1), with no refusal left standing. ui-reviewer applied nothing
    because its Expertise already covers the candidate. Every section count is unchanged
    (15/15/10/0).'
  open_questions: []
  files_touched:
  - .harness/expertise/harness-qa.md
  - .harness/expertise/harness-code-reviewer.md
  - .harness/expertise/harness-security-reviewer.md
  - .harness/expertise/harness-validator-lead.md
  - .harness/harness/features/FEAT-2682-backlog-exposure/runs/distill-validator/state.yaml
  expertise_update:
  - persona: harness-qa
    op: replace
    target: O-01
    section: Outcomes
    entry: "WHEN a required kind is red and anyone \u2014 you, an author's receipt\
      \ or the dispatch \u2014 attributes it to environment or known drift DO falsify\
      \ that in the pinned checkout: supply the prerequisite and rerun, and never\
      \ grade it satisfied until the gate's own captured run is green."
    why: 'Broadens O-01 from self-attribution to inherited excuses: a build receipt
      and the dispatch called the tsc red ''known env''; installing deps in the pin
      made typecheck pass.'
  - persona: harness-qa
    op: replace
    target: P-14
    section: Patterns
    entry: "WHEN crediting a test to a kind's cmd or a verify's red-first set DO confirm\
      \ that runner actually selects it \u2014 explicit file lists, case regexes and\
      \ flag or env gates do not grow when cases are added; witness each excluded\
      \ case with its own mutant and report the gap."
    why: Fix-round cases fell outside the signed verify's red-first regex and were
      witnessed only by hand mutants; same failure shape as the runner-list case P-14
      already held, so sharpened rather than added.
  - persona: harness-qa
    op: replace
    target: G-08
    section: Gotchas
    entry: "WHEN saving evidence DO keep it inside the artifact path you are granted,\
      \ inlining excerpts in your note \u2014 a guard that misses a write, such as\
      \ a shell copy, does not grant it, and the same guard may refuse your cleanup,\
      \ leaving files others must rule on."
    why: Section at cap; displaces the FAIL-token tally gotcha, whose only biting
      instance is already held as repository G-09. Out-of-grant copies the guard let
      through but refused to clean up cost main a ruling.
  - persona: harness-code-reviewer
    op: replace
    target: G-14
    section: Gotchas
    entry: "WHEN a build receipt reports a clean mechanical grade DO rerun the grader\
      \ over the exact merge-base to review-pin range and read its exit status and\
      \ flagged records \u2014 a different tree, base, or grep can hide a blocking\
      \ result."
    why: The corrected build receipt and first review show a false clean grade from
      an uncommitted tree and the wrong grep. This recurring review trap displaces
      the narrower instruction to force-add ignored artifacts.
  - persona: harness-code-reviewer
    op: replace
    target: P-15
    section: Patterns
    entry: "WHEN verifying a fix that adds a refusal DO probe previously accepted\
      \ sibling inputs that reach the same guard and compare admission at the fix\
      \ pin and prior pin \u2014 the original witness can be fixed while another valid\
      \ input starts failing."
    why: The closure review measured that the unrated-reason fix also refused an otherwise
      valid rated input admitted at the prior pin. This recurring review check displaces
      the less role-specific branch-freshness instruction.
  - persona: harness-code-reviewer
    op: replace
    target: P-01
    section: Patterns
    entry: "WHEN a criterion applies to a class of inputs DO map those inputs to distinct\
      \ reachable branches and probe any relevant branch the cited tests miss \u2014\
      \ one representative case can return the required result through the wrong branch."
    why: The retained unknown-nature test exited 1 while a known nature with no delimiter
      exited 2. This branch-level check displaces the weaker reminder to distrust
      test labels.
  - persona: harness-security-reviewer
    op: replace
    target: P-12
    section: Patterns
    entry: WHEN rating who controls a CLI or configuration input DO trace how an untrusted
      party can supply the triggering value under the actual invocation path. If only
      the authorized operator can supply it, rate operator control, even when the
      input reaches a refusal gate.
    why: The lead found no untrusted path to argv; control of a parser-boundary token
      was not evidence of adversary control. This displaces the less discriminating
      capability-delta entry; P-02 still covers comparing existing capabilities.
  - persona: harness-security-reviewer
    op: replace
    target: G-13
    section: Gotchas
    entry: WHEN a change adds a free-text field DO trace where accepted and rejected
      values are echoed, including errors, logs, and receipts. Escaping controls prevents
      forged lines, not disclosure of pasted secrets; identify who can read each echo.
    why: The new reason reached captured stdout on refusal despite repr escaping.
      This cross-repo disclosure check displaces the narrower digest-field consistency
      reminder; G-07 still covers forged diagnostic lines.
  - persona: harness-validator-lead
    op: replace
    target: O-02
    section: Outcomes
    entry: "WHEN writing a must-fix acceptance DO require that inputs outside the\
      \ defect class are refused and admitted exactly as before, witnessed by a sibling\
      \ case at both pins \u2014 a fix can widen a refusal or collapse a check while\
      \ every acceptance clause and the gate's exit stay green."
    why: Run-02 must-fix 1's acceptance bound only the defect witness; the whitespace-title
      fix then refused rated spaced titles that filed at the prior pin (run-03 med
      regression, code-reviewer). Same failure shape as old O-02's collapsed check
      in the opposite direction, so generalized at equal length.
  team: distill (validator)
  steps_run: 4
  cycles_used: 0
  members:
  - step: distill-qa
    persona: harness-qa
    verdict: PASS
    headline: '3 craft replaces: O-01 inherited env excuses, P-14 fixed red-first
      case lists, G-08 evidence inside grant (cp gap). Both log bullets folded.'
    files_touched:
    - .harness/expertise/harness-qa.md
  - step: distill-code
    persona: harness-code-reviewer
    verdict: PASS
    headline: '3 craft replaces: G-14 rerun grader over merge-base..pin, P-15 probe
      siblings after a new refusal, P-01 probe branches cited tests miss.'
    files_touched:
    - .harness/expertise/harness-code-reviewer.md
  - step: distill-security
    persona: harness-security-reviewer
    verdict: PASS
    headline: '2 craft replaces: P-12 operator-vs-adversary argv control, G-13 trace
      free-text echoes. Candidate 2 rejected as standard handoff practice.'
    files_touched:
    - .harness/expertise/harness-security-reviewer.md
  - step: distill-ui
    persona: harness-ui-reviewer
    verdict: PASS
    headline: No ops. The fix-round census candidate is already covered by its P-01,
      O-03 and O-05.
    files_touched: []
  must_fix: []
  branch: feat/FEAT-2682-backlog-exposure
  escalations: []
  adequacy_notes:
  - "Section counts before\u2192after, from the tool results and a file count. qa\
    \ craft: P 15\u219215, G 15\u219215, O 10\u219210, Open 0\u21920. code-reviewer\
    \ craft: 15\u219215, 15\u219215, 10\u219210, 0\u21920. security-reviewer craft:\
    \ 15\u219215, 15\u219215, 10\u219210, 0\u21920. validator-lead craft: 15\u2192\
    15, 15\u219215, 10\u219210, 0\u21920. ui-reviewer: no ops, unchanged. No repository-tier\
    \ file was touched."
  - "Member ops were checked against their receipts: notes/expertise-receipt-4a4a064d\u2026\
    \ (qa), eda9231f\u2026 (code), 63504eb2\u2026 (security), 7ea6025b\u2026 (lead).\
    \ A grep confirmed that sample entries are present in the resulting files."
  - The lead's O-02 replace was refused once at 52 words (exit 14, check-expertise)
    and re-applied at under 50 words. No refusal remains.
  - The lead rejected two of its own candidates. Re-measuring an author's gate claims
    is covered by G-05 and O-07. Resolving pm's OQ-1 at the lead tier was a single
    judgment call, not a durable rule.
  - 'Process: the second state.yaml write was refused for missing the minted run_uid
    (check-domain issue 1305). It went out in the same message as the code-reviewer
    dispatch, so that step''s dispatched_at checkpoint landed after the spawn. This
    is recorded in the state.yaml note.'
  - pm was not re-dispatched, because the product squad already distilled its log.
    The cp guard gap stays a harness defect (#2733), not Expertise.
  - This distill run reviewed no diff and ran no suite.
  sc_status: []
  needs_approval: false
  severity_max: none
  matrix_ok: n/a
  coverage_gaps: []
  findings: []
  readers: []
```
