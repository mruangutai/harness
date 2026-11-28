# FEAT-2643 plan panel, cycle 1: reader fan-in (product lead)

**BLUF.** The scope reader returned FAIL with five high substance findings. should-not-exist ran
and returned three findings. design self-scoped out because the plan has no UI. Two
contradictions are settled at lead tier below, and every finding goes to pm's apply.

Reader notes:
- scope: `.harness/harness/features/FEAT-2643-ship-before-merge/notes/review-harness-code-reviewer-plan-c1.md`
- design: `.harness/harness/features/FEAT-2643-ship-before-merge/notes/review-harness-ui-reviewer-plan-c1.md`
- should-not-exist: fable-advisor has no write grant. Its block is transcribed below, unchanged in severity and kind.

## Lead resolutions for apply

1. **D-02 (pre-merge record-pr) is dropped.** should-not-exist says not to build it. scope says to harden it.
   The lead verified at source that `feature.json` `pr` has no reader in `bin/` except `_record_pr`
   itself (`gh-sync.py:871–889`), and the schema says no state check guards it. Dropping D-02 also
   resolves scope's PR-receipt finding, so pm should not harden it. Post-merge ship stops writing
   `pr`. The DEC-200 and DEC-203 rows must say the number is no longer recorded; they must not
   describe moving it to open time. pm re-derives those rows. The operator may override this at signature.
2. **D-01 departs from the operator's settled Q1 rule.** The settled rule is "directory in the default
   branch tree". D-01 instead requires the default branch's plan.yaml to read `done`. Both readers say
   the kaya hole is real, and scope verified it at baseline. Changing a settled decision is the
   operator's call. The lead returns it as a blocking signature question and recommends the stricter
   D-01 rule. Whichever rule the operator picks, the either-ref read is fixed now:
   - Read one authoritative default-branch snapshot.
   - A disagreeing or unresolvable ref means not shipped (fail toward checking, as constraint 2 requires).
3. Every other scope substance finding is applied through `plan-merge.py`:
   - Make INV-26 reachable by handling `_inv26_feature_numbers`' done exclusion at `board.py:441`; the lead verified that line. Also cover INV-33 and owed-handoff.
   - Refuse unshipped features before `load_config` in ship, and route the sweep's non-done terminal candidates.
   - Own the `test-check-state-feat59.py` and `test-gh-sync-abandon.py` migrations, plus the canonical-reader audit.
   - Trace SC-17.
4. The two `scope: task` proportionality findings are pm's to trim: the `SHIPPED_PREDICATE_BASE` toggle and SC-08's permanent live-repo test.
5. The DEC-200 form finding is applied in place. With D-02 dropped, re-derive the DEC-200 strike/amend rows.
6. No `scope: mission` finding exists. No downgrade is recommended.

```yaml
VERDICT: FAIL
DIGEST:
  readers:
    - reader: scope
      status: ran
      persona: harness-code-reviewer
      reason: FAIL; 5 high substance, 1 med substance, 1 med form
    - reader: should-not-exist
      status: ran
      persona: fable-advisor
      reason: returned 3 findings (1 med substance, 2 low proportionality scope task)
    - reader: design
      status: ran
      persona: harness-ui-reviewer
      reason: PASS; self-scoped out, plan touches no user-facing surface
  findings:
    - reader: code-reviewer
      summary: T-01 / D-01 changes the operator's definition of shipped and can trust a stale ref.
      severity: high
      kind: substance
    - reader: code-reviewer
      summary: T-01 leaves the INV-26 PR-window check unreachable and does not preserve all applicable review checks.
      severity: high
      kind: substance
    - reader: code-reviewer
      summary: T-02 puts the unshipped refusal too late and leaves the sweep's wider terminal set unhandled.
      severity: high
      kind: substance
    - reader: code-reviewer
      summary: T-02/T-03 do not ensure the PR number lands in the one PR.
      severity: high
      kind: substance
    - reader: code-reviewer
      summary: T-01 and T-02 leave existing, incompatible gate consumers outside the task files.
      severity: high
      kind: substance
    - reader: code-reviewer
      summary: SC-17 is orphaned.
      severity: med
      kind: substance
    - reader: code-reviewer
      summary: T-03 omits DEC-200's live read-back clause and misclassifies the displaced open-time choice.
      severity: med
      kind: form
    - reader: should-not-exist
      summary: D-02/SC-11 pre-merge record-pr should not be built; deleting ship's _record_pr call satisfies every stated goal
      severity: med
      kind: substance
    - reader: should-not-exist
      summary: T-01's SHIPPED_PREDICATE_BASE env toggle ships a permanently dead branch in test-shipped.py
      severity: low
      kind: proportionality
      scope: task
    - reader: should-not-exist
      summary: SC-08's live-repo no-migration assertion is a one-time proof frozen as a permanent, ref-coupled integration test
      severity: low
      kind: proportionality
      scope: task
  severity_max: high
```
