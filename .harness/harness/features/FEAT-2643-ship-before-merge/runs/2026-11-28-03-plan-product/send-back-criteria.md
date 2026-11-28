# Send-back criteria — run 03 draft (revise to OQ-10/11/12) — written before dispatch

Send the revise step back if any of these fail on its return:

1. A reader census of `rejected` / `reject` exists in the plan or a cited note, built by command
   (grep over `.claude/skills/harness/bin`, `.omp/`, schemas, skills, tests, docs), and every
   reader listed is owned by exactly one task's `files:`. Lead's own pre-dispatch grep found at
   least: factory_config.py station table, gh-sync.py cmd_reject + superseded label code,
   validate-digest.py `status: rejected` pairing, check_state/{plan.py INV-44, table.py, ctx.py},
   structure_audit.py INV-44 row, feature_record/judgements.py JUDGEMENT_KINDS, plan_merge/stations.py,
   worktree_terminal.py, .omp/agents/harness-orchestrator.md status/judgement schema. A census
   missing any of these without a reason is a send-back.
2. A verify confirms by command that nothing on main is at `rejected` and no feature.json carries a
   `reject` judgement (no `env`-prefixed line).
3. `gh-sync.py abandon --superseded-by <issue|none>` is specified with reject's successor comment and
   `superseded` label behaviour, with tests.
4. Abandon splits on the Build-entry receipt: pre-signature = GitHub steps, then delete worktree and
   branch, refusing on uncommitted work unless confirmed; post-signature = commit `abandoned`, the
   feature-directory-only PR (OQ-11), merge, D-03 sweep. DEC-220 / `receipt_allows_merge` unchanged
   (no task owns `feature_record/binding.py` for a loosening).
5. decisions_affected: DEC-230 reject clause STRUCK with a DEC-188 strike record (rest stands);
   DEC-203 amended. harness.md and every skill naming reject/rejected updated.
6. D-01, D-03, D-04 unchanged; D-02 stays dropped; OQ-6/7/9 honoured; OQ-12 removed as moot.
7. Five run-01 highs (PF-c412, PF-6877, PF-7a23, PF-2fd1, PF-145c) remain `disposition: open`.
8. Every task `execution_mode: main-session-direct`; no `verify:` line begins with `env`;
   `plan-merge.py check` exits 0 with no OVERLAP line (or overlap argued with evidence); approval
   stays `pending`.
