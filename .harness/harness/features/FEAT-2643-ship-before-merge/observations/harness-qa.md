# Observations — harness-qa — FEAT-2643-ship-before-merge

- 2026-11-28: A merge of main into a feature branch silently broke a test helper: the feature deleted _one_saying with INV-44 while main (#2667) added new uses; both parents green, merge red. Task receipts recorded before the merge reported integration green, so re-run the matrix at the post-merge pin, never trust pre-merge receipts.
- 2026-11-28: A refusal test asserting only exit 1 + no mutation can pass on a different refusal: copytree of bin/ into a worktree trips the untracked-work preflight, masking a deleted self-location guard. Assert the cause text.
- 2026-11-28: post-merge-sweep.py ends in an unconditional sys.exit(main()) (no __main__ guard), so importlib exec_module of it runs the sweep and SystemExits the importer; in-process probes must exec the source with that last line stripped.
- 2026-11-28: test-check-plan-routes.py case_19 (60s subprocess cap) reddened the fix-c3 integration receipt again at load avg ~82-89 while a 4-way mutant driver ran alongside; run mutant drivers and the receipt run sequentially, not concurrently.
