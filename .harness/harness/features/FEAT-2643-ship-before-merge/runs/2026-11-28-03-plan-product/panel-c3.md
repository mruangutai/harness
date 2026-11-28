# FEAT-2643 plan panel, cycle 3: reader fan-in (product lead)

**BLUF.** The c3 delta (delete `rejected`, abandon `--superseded-by`, receipt-split abandon with
`feature-worktree.py discard`) has one critical and three high substance findings, all on the new
pre-signature discard path. scope: FAIL, 1 critical, 3 high, 2 med substance, 1 low form. design
did NOT self-scope out: it treated the CLI refusal/remedy surface as user-facing and returned FAIL
with 1 high, 1 med substance. should-not-exist ran and tested every candidate it was given
(discard verb, `--discard-uncommitted`, DEC-138/252 amends, judgement-field deletion, successor
prefix); it judged all of them warranted and returned one `info` finding. No reader re-raised a
settled ruling. No `scope: mission` finding, so no downgrade.

Reader notes:
- scope: `.harness/harness/features/FEAT-2643-ship-before-merge/notes/review-harness-code-reviewer-plan-c3.md`
- design: `.harness/harness/features/FEAT-2643-ship-before-merge/notes/review-harness-ui-reviewer-plan-c3.md`
- should-not-exist: fable-advisor has no write grant; its block is transcribed below with severity and kind unchanged.

## Lead resolutions for apply

One defect is reported twice: scope's "incomplete GitHub disposition" high and design's "delete
condition does not establish the record landed" high are the same gap (the `failed` list tracks
close failures only and is empty when nothing was planned). Apply one remedy and resolve both.

1. **Discard target binding (scope, critical).** Discard deletes exactly the worktree path and the
   `feature.json` branch that abandon validated, resolved before any GitHub write; any mismatch
   refuses with no deletion and no GitHub write. Test the same-basename second-checkout case.
2. **GitHub evidence for discard (scope high + design high).** Pre-signature discard proceeds only
   when every attempted GitHub write the disposition requires landed: close AND reason/successor
   comment. SC-20's best-effort `superseded` label exception stays as ruled. An empty disposition
   (nothing to write) refuses discard; "GitHub is the record" must be true. Tests: comment fails
   while close succeeds; empty plan.
3. **Wrong-ticket intake (scope, high).** Follows from 2: the T-03 intake procedure must bind the
   grilling/source ticket so the disposition is non-empty (pm picks the mechanism, e.g. the source
   opt-in), and the code never discards on an empty disposition. Update OQ-13/OQ-15 text if this
   changes their recommendation.
4. **Untracked work (scope, high).** The discard preflight enumerates untracked files explicitly
   (independent of `status.showUntrackedFiles`); test with that config set to `no`. If this
   changes the gate `remove` shares, say so in D-06 and keep the file in T-02.
5. **Distinct refusals (design, med).** Exit 3 (ineligible target) and exit 4 (dirty worktree)
   get distinct causes and remedies; only exit 4 suggests `--discard-uncommitted`; an eligibility
   refusal makes no GitHub write. Test both.
6. **Byte-preserving reason (scope, med).** The successor comment carries the reason file's bytes
   unchanged (no CRLF normalization); the SC-20 witness must detect a rewrite.
7. **T-03 text (scope, med).** Glossary line 33's eight-name count; DEC-238's station/prune
   sequence applies only after signature; DEC-203's seven read purposes vs eight slots and signed
   finalization vs unsigned retention. Add decisions_affected rows where a clause becomes false.
8. **Order and pointer (scope, low form).** Serialize tasks in dependency order and fix T-01's
   census-line pointer.
9. **recovery-required corner (should-not-exist, info).** No task change; it is the ruled
   consequence of leaving DEC-220 unchanged. Leave open; the lead carries it to signature.
10. The five run-01 highs stay `open` (OQ-4). Touch no other earlier disposition.

```yaml
VERDICT: FAIL
DIGEST:
  readers:
    - reader: scope
      status: ran
      persona: harness-code-reviewer
      reason: FAIL on the c3 delta; 1 critical, 3 high, 2 med substance, 1 low form
    - reader: should-not-exist
      status: ran
      persona: fable-advisor
      reason: returned 1 finding (info substance); judged all named candidates warranted
    - reader: design
      status: ran
      persona: harness-ui-reviewer
      reason: FAIL; scoped in on the CLI refusal surface; 1 high, 1 med substance
  findings:
    - reader: code-reviewer
      summary: T-02 discard can delete a different checkout and branch from the one abandon validated.
      severity: critical
      kind: substance
    - reader: code-reviewer
      summary: T-02 treats an incomplete GitHub disposition as sufficient to discard.
      severity: high
      kind: substance
    - reader: code-reviewer
      summary: T-02/T-03 wrong-ticket intake can delete the worktree without recording anything on GitHub.
      severity: high
      kind: substance
    - reader: code-reviewer
      summary: T-02 discard preflight can miss untracked work and mutate GitHub before refusing removal.
      severity: high
      kind: substance
    - reader: code-reviewer
      summary: T-02 successor comment can rewrite the reason bytes.
      severity: med
      kind: substance
    - reader: code-reviewer
      summary: T-03 misses a glossary reader and misstates the surviving DEC-238/203 clauses.
      severity: med
      kind: substance
    - reader: code-reviewer
      summary: The serialized task order and census pointer do not match the draft's dependencies and verify block.
      severity: low
      kind: form
    - reader: ui-reviewer
      summary: The pre-signature delete condition does not establish that the required reason/successor record landed.
      severity: high
      kind: substance
    - reader: ui-reviewer
      summary: Every discard preflight failure recommends --discard-uncommitted, including target eligibility failures.
      severity: med
      kind: substance
    - reader: should-not-exist
      summary: "Abandon's pre/post split keyed on receipt presence (build_entry is not None) sends a recovery-required record down the commit-on-branch path whose merge DEC-220 refuses, preserving the stranded-worktree disease in that one corner"
      severity: info
      kind: substance
  severity_max: critical
```
