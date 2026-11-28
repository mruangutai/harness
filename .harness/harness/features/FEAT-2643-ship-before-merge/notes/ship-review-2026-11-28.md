FEAT-2643 shipped: ship writes the feature's final records on its branch before the merge, and
"shipped" is derived from the default branch (DEC-262).

- `gh-sync.py finalize` records `done` and commits the final records on the feature branch, so the
  one pull request carries them. No second station PR and no clean clone.
- A feature has shipped when its `plan.yaml` reads `done` both on its branch and on the default
  branch (`bin/shipped.py`). A feature at `done` that has not merged is in the PR window and keeps
  every check.
- Post-merge `gh-sync.py ship`, run by the sweep, is GitHub-only. The pull request number is no
  longer recorded.
- `rejected` is deleted; `abandoned` is the one terminal outcome besides shipping. Abandon gains
  `--superseded-by`, and before signature it discards only the feature's own worktree and branch.

Validation: validate c1 and fix runs c1 to c3 at the validator panel. Fix c4 was accepted by advisor
ruling under the operator's routing. Residuals are filed as backlog issues.
