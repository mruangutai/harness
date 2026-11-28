# FEAT-2643 plan, cycle 3 reader wave: applied

**BLUF.** All nine c3 remedies are applied to T-01, T-02, T-03 and D-06, plus one new criterion, SC-29.
The panel is recorded as cycle 3 and nine findings are resolved. The `info` finding PF-8444
(recovery-required corner) stays open, as do the five run-01 highs held for OQ-4.
`plan-merge.py check`: 4 tasks, 68 anchors, 0 failures, and the one already-argued OVERLAP
(`test-check-plan-routes.py`: T-01, T-04). No `APPROVAL-RESET:` receipt, so no gh-sync call.
Approval stays `pending`.

## What changed, by lead resolution

1. **Discard target binding (PF-5289).** `feature-worktree.py discard` now requires
   `--expect-worktree` and `--expect-branch`. The artifact-holding target's realpath must equal the
   expected worktree, and every target's checked-out branch must equal the expected branch; either
   mismatch exits 3. gh-sync resolves `_discard_target` once, before any GitHub write, and passes
   that same tuple to the preflight and to the real call. Tests: the same-basename `git clone` case
   (SC-29a) and the CLI mismatch cases in test-feature-worktree.py.
2. **GitHub evidence (PF-ef85, PF-3ef8).** One `unlanded` list collects every failed reason
   comment, close and milestone close. `_post_abandon_reason` and `_close_milestone` now return
   their ok value. Discard runs only when that list is empty. Labels, detaches and reseats stay
   best-effort, and the SC-20 label exception is unchanged. A plan that would post no reason
   comment is refused before any GitHub write. Tests: a failed comment while the close succeeds
   (SC-29d, plus a unit case), and an empty disposition (SC-29b, plus a unit case).
3. **Wrong-ticket intake (PF-7c72).** The code side: no discard ever happens on a disposition
   without a reason comment. The procedure side (T-03 SKILL.md, harness.md, D-06, DEC-260): the
   question recommends `--superseded-by` together with `--close-sources`. On the operator's yes,
   when no plan.yaml exists, the main session first writes the station-only plan naming the ticket
   in `source_issues` (the reject path's existing station-only shape).
4. **Untracked work (PF-c31d).** Discard's gate (d) runs `git status ... --untracked-files=all`,
   and a git failure inside the gates exits 3, never 4. remove and `_gate_removal` are unchanged;
   D-06 now says so. Test: `status.showUntrackedFiles no` (SC-29c, plus a CLI case).
5. **Distinct refusals (PF-6014).** Exit 4 is the only refusal that names `--discard-uncommitted`.
   Every other non-zero exit is an eligibility refusal with its own remedy, and no GitHub write
   happens before it.
6. **Bytes (PF-09fa).** `_successor_comment_file` reads and writes in binary mode. The stub logs
   body bytes, and the SC-20 CRLF case compares bytes.
7. **T-03 text (PF-aa54).** The glossary's Lifecycle bucket count changes to seven. DEC-238 is
   amended ("Abandon prunes after signature."). The DEC-203 section-5 heading now says seven live
   purposes and the retired fifth slot. DEC-203 §8's local-finalization sentence and its dry-run
   effects now cover the signed path only. Three decisions_affected rows were added or changed,
   and the T-03 verify asserts all three plus the glossary.
8. **Form (PF-8460).** Tasks are serialized T-01, T-02, T-04, T-03 (T-03 deleted and re-added).
   T-01 now says its census is the sixth verify line, and T-03 now reads "after T-04's commit".

## SCs

- Added: SC-29 (operator, integration), covering the four pre-signature refusals and keeps. T-02
  traces it.
- Changed: SC-13 (DEC-203 seven live purposes), SC-20 (CRLF bytes), SC-23 (refusal set,
  intake `--close-sources` and station-only plan, glossary count, DEC-203 §8, DEC-238), and the
  operator perspective (delete only after the record landed; refuse when nothing would be recorded).
- Removed: none.

## Open questions changed

- OQ-13: the recommendation changes. See the digest.
- OQ-15: the recommendation changes; the operator's yes now also closes the wrong ticket. See the
  digest.
- OQ-14: the text changes only so that the prefix precedes the reason file's unchanged bytes.

Receipts: `notes/research-apply-c3rw-receipts.md`. Proposals: `notes/research-apply-c3rw-*.md`.

## Principles applied

- Attack the Premise: the failed-list premise behind PF-ef85 and PF-3ef8 was replaced with a
  required-write list rather than patched with a second check.
