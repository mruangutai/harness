Mode B — **PASS, out of scope for FEAT-2688** at `b8a91e85597fa82f78601a31d949e68de0ab23c8`: its `origin/main` merge base `f0218da75b5e8f2301bbf1457299282407212983` gives a 32-path feature delta (host hook supplying text to existing surfaces, unit test, 30 records), with no renderer change or pinned root/feature `DESIGN.md`; accessibility and light/dark parity are not applicable. The requested `36ee67e5..b8a91e85` has 450 paths (32 feature, 418 inherited), including two HTML documentation deletions on main, not by T-01. SC-08 (live omp session title and Herdr tab label) remains **pending-uat**, for the operator.

<details>
<summary>Changed-path census</summary>

**32 feature paths**, grouped by surface class:

- Host integration, not renderer: `.omp/extensions/harness-hooks.ts` (supplies the session/tab label and appends a plain-text failure notice).
- Unit test: `tests/unit/omp-hooks.test.ts`.
- Requirements/lifecycle records under `.harness/harness/features/FEAT-2688-auto-rename-session/`: `BRIEF.md`, `STATE.md`, `approval-decision.md`, `feature.json`, `plan.yaml`.
- Review/evidence records under that feature's `notes/`: `fail-first-T-01.log`, `fail-first-fix-c1.log`, `qa-c1-failfirst-repro.md`, `qa-c1-mutants-driver.md`, `qa-c1-mutants.md`, `qa-c1-runner-integration.md`, `qa-c1-runner-unit.md`, `qa-c1-typecheck.md`, `research-FEAT-2688-auto-rename-session-goalcheck-validate-c1.md`, `research-auto-rename-plan.md`, `review-harness-code-reviewer-c1.md`, `review-harness-qa-c1.md`, `review-harness-security-reviewer-c1.md`, `review-harness-ui-reviewer-c1.md`, `ruling-validate-c1.md`.
- Observations under that feature's `observations/`: `harness-pm.md`, `harness-qa.md`.
- Run records under that feature's `runs/2026-11-28-01-plan-product/`: `.run-identity.json`, `digest.md`, `state.yaml`.
- Run records under that feature's `runs/2026-11-28-02-validate-validator/`: `.run-identity.json`, `digest.md`, `qa/manifest-integration.json`, `qa/manifest-unit.json`, `state.yaml`.

**418 inherited paths** (disjoint from the 32 above): 3 configuration/CI, 15 documentation/reference, 12 expertise, 7 instructions, 237 other feature records, 2 rendered documentation, 3 schemas, 6 templates, 84 test/support, 49 tooling/CLI. The two visual-extension hits are deletions already on main: `.harness/harness/docs/org.html` (generated org reference diagram, `f0218da7`) and `docs/invalid-states-audit.html` (standalone audit report, `fab8dd6f`). The c1-to-c2 range `453f31d6..b8a91e85` has 442 paths and the same HTML deletions; it crosses the baseline change and is not the fix commit's own delta.

Exact listing of the 418 inherited paths and their surface classes from the pinned objects (renames counted by endpoint):

```sh
git diff --name-only --no-renames 36ee67e5..f0218da75b5e8f2301bbf1457299282407212983 | awk -F/ '
{
  if ($0 ~ /\.html$/) c="rendered documentation";
  else if ($1==".harness" && $3=="features") c="other feature record";
  else if ($1==".harness" && ($2=="expertise" || $3=="expertise")) c="expertise";
  else if ($1=="tests") c="test/support";
  else if ($1==".claude" && $4=="bin" && $0 ~ /\.py$/) c="tooling/CLI";
  else if ($1==".claude" && $4=="schemas") c="schema";
  else if ($1==".claude" && $4=="templates") c="template";
  else if ($1==".github" || $0==".gitignore" || $0==".harness/team-config.yaml") c="configuration/CI";
  else if ($1==".omp" || $NF=="SKILL.md") c="instructions";
  else if ($0 ~ /\.md$/) c="documentation/reference";
  else c="unclassified";
  print c "\t" $0;
}'
```

</details>
