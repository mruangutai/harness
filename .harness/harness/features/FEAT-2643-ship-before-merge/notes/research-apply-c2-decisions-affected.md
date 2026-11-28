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
  disposition: keep
  clause: An unopened mirror still abandons locally.
  successor: none
  reason: Under --yes abandon still records abandoned and prunes runs/ for an unopened record; D-06 adds where it runs and that the record is committed on the feature branch, which DEC-260 records and this paragraph does not contradict.
- dec: DEC-220
  disposition: keep
  clause: Ship is post-merge terminal finalization only
  successor: none
  reason: Post-merge ship keeps the GitHub finalization and the sweep's receipt gate; only file writes move before the merge.
- dec: DEC-220
  disposition: keep
  clause: No feature is exempt from the receipt by its age
  successor: none
  reason: D-06 leaves the shared receipt predicate unchanged, so a terminal record with no Build-entry receipt still stops at INV-37, merge-gate and the sweep; whether to exempt it is the operator's open ruling.
- dec: DEC-230
  disposition: keep
  clause: last on the numeric-successor path
  successor: none
  reason: rejected stays the last record mutation, after every GitHub write; the commit D-06 adds after it changes no content, and the dry run lists it so --yes still executes exactly the printed list.
- dec: DEC-238
  disposition: keep
  clause: Abandon prunes.
  successor: none
  reason: The prune still follows the station write in the same act; D-06's commit lands both together on the feature branch.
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
