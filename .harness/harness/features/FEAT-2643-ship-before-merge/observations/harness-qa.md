# Observations — harness-qa — FEAT-2643-ship-before-merge

- 2026-11-28: A merge of main into a feature branch silently broke a test helper: the feature deleted _one_saying with INV-44 while main (#2667) added new uses; both parents green, merge red. Task receipts recorded before the merge reported integration green, so re-run the matrix at the post-merge pin, never trust pre-merge receipts.
- 2026-11-28: A refusal test asserting only exit 1 + no mutation can pass on a different refusal: copytree of bin/ into a worktree trips the untracked-work preflight, masking a deleted self-location guard. Assert the cause text.
