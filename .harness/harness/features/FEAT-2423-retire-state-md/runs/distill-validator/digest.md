# FEAT-2423 validator distill — distill-validator

**PASS. Every member applied its ops and no refusal remains. SC-11 is delivered on the validator side.** Validator-lead repository G-01 and code-reviewer repository G-05 are both dropped. A grep for `STATE.md` over both tiers of all five validator-squad Expertise files (validator-lead, qa, code-reviewer, security-reviewer, ui-reviewer) found no match after apply.

## Inputs
- Observation logs: no validator-squad member logged an observation this feature. The only log is `observations/harness-pm.md`.
- I took the candidates from three places: the validate-c1 lead digest (`runs/2026-11-28-03-validate-validator/digest.md`), the `notes/review-*-c1.md` reports, and the pm log. Each member got at most 3 candidates, and none relayed back what that member's own note already held (P-05).

## Members (receipts in `notes/`)

| member | batch | ops | candidates |
|---|---|---|---|
| qa | bb5b663b | replace G-12, replace O-02, replace P-14 | QC-1 → O-02, QC-2 → G-12, QC-3 → P-14 |
| code-reviewer | 26948b1b | drop repo G-05 (SC-11), add repo P-04 and P-05 | CC-1 → P-04, CC-2 → P-05 |
| security-reviewer | a8c31f15 | drop G-08, add G-16 | SC-1 → G-16 |
| ui-reviewer | 7ccecd28 | add repo P-05 | UC-1 → P-05 |
| validator-lead (self) | 80d94cbd | drop repo G-01 (SC-11), add repo P-03 | see below |

**QA's replaces.**
- The O-02 replace displaced O-02 at the section cap. That was the member's call.
- **Reservation, recorded and not overturned:** P-14 and G-12 were widened to carry QC-3 and QC-2. The distill rule forbids folding a lesson into a survivor at cap. QA judged both to be the same rule family, so each one sharpens a rule rather than adding a story, and `check-expertise` accepted them.

**Security's return needed one re-prompt.**
- Its first return was refused 6 times. It reported a `drop G-16` that matched no receipt, and it left its applied `add G-16` unreported.
- I read its receipt (`expertise-receipt-21a943fb…json`) and re-prompted that same runtime with the exact two ops. No new op was applied, and the second return validated.

**Validator-lead (self).**
- **Dropped G-01** with no replacement. The pin-drift lesson is not evidenced on the live records (plan.yaml, feature.json runs, accepted digest), so the weakest supported statement is a drop.
- **Added repository P-03:** sweep both Expertise tiers when a feature retires a name. Two stale entries outlived this retirement, outside every task's files.
- **Considered and rejected:** a craft rule on re-prompting the same runtime when a member misreports its applied ops. It is rare and the refusal text already directs the fix, so it fails the six-spawns test against full craft sections.

## Counts per section (Patterns/Gotchas/Outcomes/Open, before → after)

| file | before | after |
|---|---|---|
| validator-lead craft | 15/15/10/0 | unchanged |
| validator-lead repo | 2/5/0/0 | 3/4/0/0 |
| qa craft | 15/15/10/0 | 15/15/10/0 |
| qa repo | not touched | unchanged |
| code-reviewer craft | 15/15/10/0 | unchanged |
| code-reviewer repo | 3/12/0/0 | 5/11/0/0 |
| security craft | 15/15/10/0 | 15/15/10/0 |
| security repo | 8/9/1/0 | unchanged |
| ui craft | 15/15/10/0 | unchanged |
| ui repo | 4/0/0/0 | 5/0/0/0 |

```yaml
VERDICT: PASS
artifact: /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2423-retire-state-md/.harness/harness/features/FEAT-2423-retire-state-md/runs/distill-validator/digest.md
DIGEST:
  headline: 'Validator distill complete with no refusals remaining. SC-11 is delivered:
    validator-lead repo G-01 and code-reviewer repo G-05 are dropped, and no validator-squad
    Expertise entry names STATE.md. All four members and the lead applied their ops.'
  open_questions: []
  files_touched:
  - .harness/expertise/harness-qa.md
  - .harness/expertise/harness-security-reviewer.md
  - .harness/harness/expertise/harness-code-reviewer.md
  - .harness/harness/expertise/harness-ui-reviewer.md
  - .harness/harness/expertise/harness-validator-lead.md
  expertise_update:
  - persona: harness-validator-lead
    op: drop
    target: G-01
    section: Gotchas
    why: 'Names a retired file (ship condition SC-11): the live record is plan.yaml
      station/approval, feature.json runs and the latest accepted run digest. No unverified
      live-record replacement is written; the surviving pin-drift lesson is not evidenced
      on the new records.'
  - persona: harness-validator-lead
    op: add
    target: P-03
    section: Patterns
    entry: "WHEN validating a feature that retires a file, record or rule here DO\
      \ grep both Expertise tiers of every persona for its name and route each hit\
      \ to its owner's distillation \u2014 Expertise sits in no task's files, so a\
      \ stale entry keeps steering spawns after the retirement ships."
    why: This feature's retirement shipped with two repository-tier entries (mine
      and code-reviewer's) still naming the retired file; no task's files covered
      them and only a ship condition caught them. The validator is the one tier that
      sees every persona's surface at close.
  - persona: harness-qa
    op: replace
    target: G-12
    section: Gotchas
    entry: "WHEN a test asserts a refusal or red, above all one retargeted onto a\
      \ surviving artifact, DO enumerate every diagnostic producer reaching that target,\
      \ assert the intended cause text and exclude the others \u2014 a co-firing or\
      \ unrelated diagnostic satisfies exit code and absent mutation, masking a deleted\
      \ guard."
    why: 'Sharpens G-12 with QC-2 and my own miss: a reviewer found a second co-firing
      producer on a cap witness and a schema diagnostic satisfying a retargeted sweep
      red; my mutant enumerated only one sibling producer. Replace, not add: same
      rule family.'
  - persona: harness-qa
    op: replace
    target: O-02
    section: Outcomes
    entry: "WHEN rating exposure of a test-witness gap DO rate the trigger as the\
      \ routine edit that would hide behind it \u2014 a fixture, helper or sibling-diagnostic\
      \ change \u2014 not as a production regression; in a test-heavy repo that edit\
      \ is plausible, and 'contrived' under-reports it."
    why: 'QC-1: I rated a witness gap contrived and the lead kept the reviewer''s
      plausible/med. Displaces O-02, which P-11 (probe adjacent route/boundary) and
      O-06 (mutate each site) already subsume; Outcomes is at cap.'
  - persona: harness-qa
    op: replace
    target: P-14
    section: Patterns
    entry: "WHEN crediting a test to a kind's cmd or a verify clause DO confirm the\
      \ runner selects it and fails closed \u2014 file lists, case regexes and env\
      \ gates never grow with added cases, and a multi-line script exits on its last\
      \ command, masking earlier failed checks; report each gap."
    why: 'QC-3 (pm observation: multi-line verify masks an earlier failed absence
      check) is the same runner-credibility family as P-14; folded in by replacement
      since Patterns is at cap.'
  - persona: harness-code-reviewer
    op: add
    target: P-04
    section: Patterns
    entry: WHEN a Harness task-path audit finds changes outside the declared files
      DO account for the current feature's administrative records separately before
      reporting scope creep. Check remaining changes against the brief and signed
      decisions; a task file list alone is not a scope verdict.
    why: "The pinned audit found only the current feature\u2019s own planning and\
      \ evidence records outside the declared paths; the lead dismissed the scope\
      \ label. Separating them prevents repeated false positives without exempting\
      \ implementation paths or other features\u2019 records."
  - persona: harness-code-reviewer
    op: add
    target: P-05
    section: Patterns
    entry: WHEN proving tracked content was removed from a Harness sparse feature
      worktree DO search the full reviewed revision with `git grep <pattern> <sha>`
      and use `git ls-tree -r` for filenames. A filesystem sweep cannot see paths
      outside the sparse checkout.
    why: A filesystem sweep missed tracked sites. Craft P-05 and P-09 establish the
      need for a complete sweep, but neither selects the revision tree over sparse
      working-tree bytes.
  - persona: harness-code-reviewer
    op: drop
    target: G-05
    section: Gotchas
    why: The referenced artifact was retired. The still-valid absolute-path requirement
      is already in the preloaded handoff rule; the duplicate and old synchronization
      rationale are not needed.
  - persona: harness-security-reviewer
    op: add
    target: G-16
    section: Gotchas
    entry: WHEN auditing a write guard that matches command text or paths DO pair
      denial cases with policy-allowed cases that resemble writes to protected paths.
      Assert that quoted data and authorized targets outside the protected root are
      allowed; false refusals can block legitimate verification.
    why: Validation reports show that textual matching can reject quoted data and
      prevent a permitted fixture from being built. Existing entries cover structural
      classification and attribution, not probing the guard's allow side.
  - persona: harness-security-reviewer
    op: drop
    target: G-08
    section: Gotchas
    why: Verifying newly added safety claims is baseline review practice; a two-sided
      guard probe is a more actionable reminder at the section cap.
  - persona: harness-ui-reviewer
    op: add
    target: P-05
    section: Patterns
    entry: WHEN checking incoming links to a deleted or renamed rendered artifact
      DO run `git grep` from the repository root at the pinned SHA across all tracked
      paths; a filesystem sweep in a sparse feature worktree can miss tracked referrers
      outside its cone.
    why: The PM's filesystem inventory missed tracked references, while the UI review's
      pinned git grep covered the full tree. Craft P-05 addresses reading the correct
      revision, not the coverage hole in a clean sparse checkout.
  team: distill
  steps_run: 4
  cycles_used: 0
  members:
  - step: distill-qa
    persona: harness-qa
    verdict: PASS
    headline: 'Applied 3 craft replaces: G-12 from QC-2, O-02 displaced by QC-1, P-14
      from QC-3. Counts unchanged at 15/15/10/0. Batch bb5b663b.'
    files_touched:
    - .harness/expertise/harness-qa.md
  - step: distill-code
    persona: harness-code-reviewer
    verdict: PASS
    headline: Dropped repo G-05 (SC-11) and added repo P-04 and P-05. Repo counts
      went from 3/12/0/0 to 5/11/0/0; craft unchanged. Batch 26948b1b.
    files_touched:
    - .harness/harness/expertise/harness-code-reviewer.md
  - step: distill-security
    persona: harness-security-reviewer
    verdict: PASS
    headline: Added craft G-16 (probe a write guard's allow side) by displacing G-08.
      Counts unchanged at 15/15/10/0. Batch a8c31f15. Its first return misreported
      an op and validated after one re-prompt.
    files_touched:
    - .harness/expertise/harness-security-reviewer.md
  - step: distill-ui
    persona: harness-ui-reviewer
    verdict: PASS
    headline: 'Added repo P-05: incoming-link sweeps use pinned git grep. Repo Patterns
      went from 4 to 5; craft unchanged. Batch 7ccecd28.'
    files_touched:
    - .harness/harness/expertise/harness-ui-reviewer.md
  must_fix: []
  branch: none
  escalations: []
  adequacy_notes:
  - SC-11 delivered. After apply, grep -n STATE.md over both tiers of every validator-squad
    Expertise file returned no matches. The 10 files checked are .harness/expertise/
    and .harness/harness/expertise/ for harness-validator-lead, harness-qa, harness-code-reviewer,
    harness-security-reviewer and harness-ui-reviewer. Validator-lead repo G-01 was
    dropped in batch 80d94cbd; code-reviewer repo G-05 was dropped in batch 26948b1b.
  - 'Counts per section, as Patterns/Gotchas/Outcomes/Open before -> after: validator-lead
    repo 2/5/0/0 -> 3/4/0/0, craft 15/15/10/0 unchanged. qa craft 15/15/10/0 -> 15/15/10/0,
    repo not touched. code-reviewer repo 3/12/0/0 -> 5/11/0/0, craft unchanged. security
    craft 15/15/10/0 -> 15/15/10/0, repo 8/9/1/0 unchanged. ui repo 4/0/0/0 -> 5/0/0/0,
    craft unchanged. Sources are the tool results and members'' receipts in notes/expertise-receipt-*.json.'
  - No validator-squad member wrote an observation log this feature. Every candidate
    came from the validate-c1 digest, the review-*-c1 notes, or the harness-pm log,
    with at most 3 per member.
  - 'Security''s first return was refused 6 times: it reported a drop of G-16, but
    the receipt shows it added G-16 and dropped G-08. I re-prompted the same runtime
    once with the receipt''s exact ops. No second apply happened, and that return
    validated.'
  - 'Reservation, recorded and not overturned: QA widened P-14 and G-12 to carry relayed
    lessons at full sections rather than displacing an entry. It judged each to be
    the same rule family, and check-expertise accepted both.'
  - 'Lead self-distill: I dropped G-01 with no replacement, because the pin-drift
    lesson is not evidenced on the live records. I added repo P-03 (sweep Expertise
    tiers on a retirement). I rejected a craft rule about re-prompting after a misreported
    op as failing the six-spawns test.'
  - This distill run reviewed no diff and ran no suite.
  sc_status:
  - id: SC-11
    verdict: met
    method: inspection
    evidence: grep STATE.md over both Expertise tiers of all 5 validator-squad personas
      in the feature tree returned no matches after apply. G-01 dropped in batch 80d94cbd;
      G-05 dropped in batch 26948b1b.
  needs_approval: false
  severity_max: none
  matrix_ok: n/a
  coverage_gaps: []
  findings: []
  readers: []
```
