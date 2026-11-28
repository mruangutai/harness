- dec: DEC-252
  disposition: amend
  clause: '"Shipped" is the station'
  successor: D-01
  reason: Shipped becomes done on the branch AND done on the default branch's one authoritative snapshot, each read from one status line; the rule that a shipped feature is checked for nothing stands.
- dec: DEC-252
  disposition: amend
  clause: Both checked only shipped features — a recorded pull request
  successor: D-02
  reason: Ship no longer records the PR number and nothing else does; the sentence must stop saying ship performs that check's subject.
- dec: DEC-252
  disposition: amend
  clause: What this gives up, stated once.
  successor: D-05
  reason: A done feature that has not shipped is in the PR window and owes the validate handoff again, so the note is no longer demanded nowhere.
- dec: DEC-252
  disposition: keep
  clause: Why one line of text, not a parse.
  successor: none
  reason: Both reads of D-01 use the same lenient one-line rule, never the strict loader.
- dec: DEC-200
  disposition: strike
  clause: at ship, the mirror derives a feature's pull request number
  successor: D-02
  reason: Nothing records the number any more, so the entry's choice is flatly contradicted; its title changes and a strike record naming DEC-260 replaces the paragraph.
- dec: DEC-200
  disposition: strike
  clause: Over recording the number when the pull request is OPENED.
  successor: D-02
  reason: The ship-time versus open-time comparison is moot once neither records the number.
- dec: DEC-200
  disposition: strike
  clause: Exactly one, not first match, and that is measured rather than cautious.
  successor: D-02
  reason: The exactly-one rule bounded a read that no longer exists.
- dec: DEC-200
  disposition: strike
  clause: DEC-138's write-only guarantee holds here, and what governs THIS read is the destination.
  successor: D-02
  reason: The write-only argument justified a read that no longer exists.
- dec: DEC-200
  disposition: strike
  clause: The destination test is not all of write-only
  successor: D-02
  reason: The no-competing-receipt bound qualified a read that no longer exists.
- dec: DEC-200
  disposition: strike
  clause: 'SETTLED: this read sits INSIDE the read-back bound'
  successor: D-02
  reason: The paragraph still says merged-only and names ship and record-pr as callers of a read that no longer exists.
- dec: DEC-200
  disposition: strike
  clause: No state check guards the recorded number.
  successor: D-02
  reason: The paragraph says ship records the number via record-pr; neither exists after DEC-260.
- dec: DEC-200
  disposition: keep
  clause: What else this pins, briefly.
  successor: none
  reason: Source tickets mirrored from the signed plan and closing keywords rendered, never posted, are unaffected.
- dec: DEC-200
  disposition: keep
  clause: All eleven previously null features were backfilled and none grandfathered
  successor: none
  reason: History of values recorded before DEC-260; those values stay untouched.
- dec: DEC-203
  disposition: amend
  clause: 5. which merged pull request a recorded branch resolves to
  successor: D-02
  reason: The fifth read-back purpose is retired with its number kept, so the later purposes keep theirs (DEC-205).
- dec: DEC-203
  disposition: amend
  clause: is the fifth purpose above, which bounds its read to
  successor: D-02
  reason: The widening precedent cites a purpose that no longer bounds a live read; it is restated in the past tense.
- dec: DEC-203
  disposition: keep
  clause: The harness does, at
  successor: none
  reason: Post-merge ship stays the sole writer of the Done card station, under the open-child rule.
- dec: DEC-203
  disposition: amend
  clause: The read-back bound, carried forward and now EIGHT purposes.
  successor: D-02
  reason: With the fifth purpose retired and its number kept, seven purposes are live and one slot is retired; the heading's count must say so.
- dec: DEC-203
  disposition: amend
  clause: a failed source write does not suppress later sources or
  successor: D-06
  reason: Local finalization after a failed write now holds only after signature; before signature a reason comment or close that did not land keeps the worktree and branch, and the dry run names the discard instead of a station and prune.
- dec: DEC-203
  disposition: amend
  clause: An unopened mirror still abandons locally.
  successor: D-06
  reason: 'Before signature abandon no longer records abandoned and prunes locally: it refuses a run that would post no reason comment, a discard target that is not its own checkout on the recorded branch and uncommitted work unless --discard-uncommitted is given, and only when every reason comment and close landed deletes that worktree and branch through feature-worktree.py discard, so GitHub is the record; after signature it records, prunes and commits on the feature branch; the closing sentence about reject''s source behaviour goes with reject.'
- dec: DEC-203
  disposition: amend
  clause: DEC-138 requires passing that original file path unchanged
  successor: D-06
  reason: With --superseded-by every abandon comment, parent and sources alike, carries the fixed successor line before the unchanged reason, so the no-prefix rule gains that one exception.
- dec: DEC-220
  disposition: keep
  clause: Ship is post-merge terminal finalization only
  successor: none
  reason: Post-merge ship keeps the GitHub finalization and the sweep's receipt gate; only file writes move before the merge.
- dec: DEC-220
  disposition: keep
  clause: No feature is exempt from the receipt by its age
  successor: none
  reason: 'D-06 leaves the shared receipt predicate unchanged: an abandon before signature has no receipt and deletes its worktree instead of merging, and an abandon after signature carries the receipt its merge needs.'
- dec: DEC-238
  disposition: amend
  clause: Abandon prunes.
  successor: D-06
  reason: 'Before signature abandon writes no station and prunes nothing: it deletes the worktree, runs/ included, through feature-worktree.py discard once its reason comments and closes landed; the prune-after-station order and INV-51 stand for abandon after signature.'
- dec: DEC-146
  disposition: keep
  clause: Flip stays best-effort by design
  successor: none
  reason: Post-merge ship's GitHub writes stay best-effort; finalize makes no GitHub call.
- dec: DEC-153
  disposition: keep
  clause: merge/PR/deploy stay user-gated
  successor: none
  reason: Nothing in the ship sequence opens or merges a pull request; both remain the user's call.
- dec: DEC-174
  disposition: keep
  clause: Planning such a change through the harness remains fine and useful;
  successor: none
  reason: Every task is main-session-direct; the harness plans this enforcement-layer change but does not execute it.
- dec: DEC-145
  disposition: keep
  clause: Expertise is written only under a distillation dispatch
  successor: none
  reason: D-04 moves when the feature-close distill runs; who writes Expertise and how is unchanged, and DEC-260 records the timing.
- dec: DEC-253
  disposition: keep
  clause: Reconcile while the worktree is live.
  successor: none
  reason: D-04 runs distill while the worktree is live, before the merge, which is what this entry already requires.
- dec: DEC-257
  disposition: keep
  clause: every file a run writes under
  successor: none
  reason: Retained run evidence still rides the feature's one pull request after the prune step; T-03 leaves DEC-257 byte-identical, as tests/unit/test-prune-run-evidence.py requires.
- dec: DEC-230
  disposition: strike
  clause: A rejection is decided only at first-run
  successor: D-06
  reason: The rejected outcome, its intake rule, gh-sync.py reject's disposition rules and INV-44 are deleted, so the paragraph is flatly contradicted; a DEC-188 strike record naming DEC-260 replaces it and the rest of DEC-230 stands.
- dec: DEC-230
  disposition: strike
  clause: terminal return additionally carries the closed inline mapping
  successor: D-06
  reason: The reject ledger entry and the rejected return's inline judgement mapping, status and zero cycles are deleted with the orchestrator's judgement field; the same strike record covers them.
- dec: DEC-230
  disposition: amend
  clause: The seven kinds are exhaustive
  successor: D-06
  reason: Six kinds remain once reject is deleted; the sentence keeps its exhaustive rule over the six.
- dec: DEC-230
  disposition: keep
  clause: question and its own recommendation, and it never resolves the doubt
  successor: none
  reason: 'The asking rule stands and now carries the wrong-ticket case: the orchestrator returns awaiting_user with one question recommending abandon with --superseded-by.'
- dec: DEC-138
  disposition: amend
  clause: never from a string the mirror assembled
  successor: D-06
  reason: abandon --superseded-by puts one fixed successor line before the operator's unchanged reason, inherited from the struck reject path; the rule gains that one named exception.
- dec: DEC-252
  disposition: amend
  clause: keep their checks (INV-44, INV-51)
  successor: D-06
  reason: rejected and INV-44 are deleted; the Unchanged sentence names abandoned and INV-51 alone.
