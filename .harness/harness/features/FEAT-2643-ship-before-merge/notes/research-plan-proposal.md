schema: plan/1
feature: FEAT-2643-ship-before-merge
status: plan
source_issues: [2643]
lanes:
  resolved_at: 0b5aa6e40d4bcf541addf40a4fdb7863303e3362
  rows:
    - surface: .claude/skills/harness/bin/**
      lane: main-session-direct
      reason: DEC-174 assigns check-state, check-plan-routes, gh-sync and post-merge-sweep, enforcement-layer scripts, directly to the main session.
    - surface: .github/workflows/tests.yml
      lane: main-session-direct
      reason: check-domain.py --resolve grants harness-dev-ops, but the fetch step is the CI half of the shipped predicate and lands with it under DEC-174.
    - surface: tests/**
      lane: main-session-direct
      reason: DEC-174 keeps each gate's owning tests with the direct change they grade.
    - surface: .omp/commands/**
      lane: main-session-direct
      reason: check-domain.py --resolve answers NOBODY; an ungranted surface is a declared main-session step (DEC-179).
    - surface: .claude/skills/harness/references/**
      lane: main-session-direct
      reason: check-domain.py --resolve answers NOBODY for github-mirror.md and distillation.md (DEC-179).
    - surface: .claude/skills/harness/schemas/feature.json
      lane: main-session-direct
      reason: check-domain.py --resolve answers NOBODY (DEC-179).
    - surface: .harness/harness/docs/**
      lane: main-session-direct
      reason: granted to harness-documentor, but the amendments and DEC-260 describe the enforcement change itself and land with it under DEC-174, as in FEAT-2581.
    - surface: README.md
      lane: main-session-direct
      reason: granted to harness-documentor; its one owner sentence naming the main-session mirror commands changes with the new verb under DEC-174.
decisions:
  - id: D-01
    choice: Shipped is derived, never stored. A feature is shipped only when its own plan.yaml one-line station is done AND the same repo-relative plan.yaml on the default branch (refs/heads/main or refs/remotes/origin/main) reads done by the same one-line rule; one predicate, shipped.is_shipped in a new bin/shipped.py, serves every reader, and any unreadable ref or git failure means not shipped.
    because: Writing done on the branch before the merge would otherwise make the PR's own CI skip the feature under DEC-252; reading the landed plan rather than directory presence keeps a feature whose records landed early (kaya FEAT-01 is on main at ready) from counting as shipped the moment its branch writes done, and reading both refs removes the stale-local-main false negative without ever reading HEAD.
    dec: DEC-260
  - id: D-02
    choice: The pull request number is recorded on the feature branch before the merge. After the PR opens, gh-sync.py record-pr derives the branch's exactly-one open-or-merged pull request, writes feature.json pr and commits feature.json on that branch; it refuses on the default branch, and post-merge ship records no pr.
    because: A post-merge pr write is the last file write that would make the worktree differ from main; DEC-200 rejected open-time recording only because it depended on a human remembering a step, and the ship sequence now names that step.
    dec: DEC-260
  - id: D-03
    choice: A new gh-sync.py finalize verb is the one pre-merge writer of the final records. It refuses a detached HEAD, the default branch, a station other than review or done, and a missing validate handoff (BUG-1129, through one helper shared with ship); it sets done through plan-merge.py set-feature-station and commits plan.yaml, feature.json and backlog-issues.json on the branch. Post-merge ship writes no file, and its 1986 worktree refusal is replaced by a refusal of any feature that is not shipped.
    because: The validate refusal must fire before the irreversible record lands on the branch, and the worktree refusal protected post-merge writes that no longer exist; refusing an unshipped feature is what keeps a branch at done that never merged from changing GitHub state.
    dec: DEC-260
  - id: D-04
    choice: Feature-close distillation runs in the feature worktree after the operator's ship instruction and before finalize, so the one pull request carries the Expertise changes and merges through merge-gate.py merge-distill.
    because: Under the new flow the merge itself lands done, so the first pull's post-merge sweep ships and removes the worktree before a post-merge distill could run in it; the alternative is a second post-merge pull request, which the operator's one-PR goal excludes.
    dec: none
decisions_affected:
  - dec: DEC-252
    disposition: amend
    clause: '"Shipped" is the station'
    successor: D-01
    reason: Shipped becomes done on the branch AND done on the default branch, each read from one status line; the rule that a shipped feature is checked for nothing stands.
  - dec: DEC-252
    disposition: amend
    clause: Both checked only shipped features — a recorded pull request
    successor: D-02
    reason: Post-merge ship no longer records the PR number; record-pr writes it on the branch before the merge.
  - dec: DEC-252
    disposition: keep
    clause: Why one line of text, not a parse.
    successor: none
    reason: Both reads of D-01 use the same lenient one-line rule, never the strict loader.
  - dec: DEC-200
    disposition: amend
    clause: at ship, the mirror derives a feature's pull request number
    successor: D-02
    reason: The number is derived on the branch from its exactly-one open-or-merged pull request after the PR opens, and the title's at-ship-time wording changes with it.
  - dec: DEC-200
    disposition: amend
    clause: Over recording the number when the pull request is OPENED.
    successor: D-02
    reason: The entry's rejection of open-time recording is reversed; the ship sequence names record-pr as the step after opening the pull request.
  - dec: DEC-200
    disposition: amend
    clause: No state check guards the recorded number.
    successor: D-02
    reason: The paragraph says ship records the number via record-pr, which stops being true.
  - dec: DEC-203
    disposition: amend
    clause: 5. which merged pull request a recorded branch resolves to
    successor: D-02
    reason: The fifth read-back purpose becomes an open-or-merged pull request, bounded to record-pr alone.
  - dec: DEC-203
    disposition: amend
    clause: is the fifth purpose above, which bounds its read to
    successor: D-02
    reason: The widening precedent cites ship as a caller of the fifth read, which it no longer is.
  - dec: DEC-203
    disposition: keep
    clause: The harness does, at
    successor: none
    reason: Post-merge ship stays the sole writer of the Done card station, under the open-child rule.
  - dec: DEC-220
    disposition: keep
    clause: Ship is post-merge terminal finalization only
    successor: none
    reason: Post-merge ship keeps the GitHub finalization and the sweep's receipt gate; only file writes move before the merge.
  - dec: DEC-146
    disposition: keep
    clause: Flip stays best-effort by design
    successor: none
    reason: Post-merge ship's GitHub writes stay best-effort; finalize makes no GitHub call.
  - dec: DEC-153
    disposition: keep
    clause: merge/PR/deploy stay user-gated
    successor: none
    reason: record-pr runs after the PR is opened and opens nothing; PR and merge remain the user's call.
  - dec: DEC-174
    disposition: keep
    clause: Planning such a change through the harness remains fine and useful;
    successor: none
    reason: Every task is main-session-direct; the harness plans this enforcement-layer change but does not execute it.
  - dec: DEC-145
    disposition: keep
    clause: Expertise is written only under a distillation dispatch
    successor: none
    reason: D-04 moves when the feature-close distill runs in the doctrine text only; who writes Expertise and how is unchanged.
  - dec: DEC-253
    disposition: keep
    clause: Reconcile while the worktree is live.
    successor: none
    reason: D-04 runs distill while the worktree is live, before the merge, which is what this entry already requires.
tasks:
  - id: T-01
    title: Derive shipped from the default branch in one predicate and move every reader onto it
    traces: [SC-05, SC-06, SC-07, SC-08, SC-09, SC-10, SC-14, SC-15, SC-16]
    change_type: cross_module
    execution_mode: main-session-direct
    execution_reason: DEC-174 assigns check-state, check-plan-routes and the CI gates, with their owning tests, directly to the main session.
    depends_on: []
    status: ready
    files:
      - {path: .claude/skills/harness/bin/shipped.py, create: true}
      - .claude/skills/harness/bin/check_state/ctx.py#is_shipped
      - .claude/skills/harness/bin/check_state/corpus.py#_branch_entry
      - .claude/skills/harness/bin/check_state/runner.py#_shipped_selection
      - .claude/skills/harness/bin/check_state/board.py#_inv26_feature
      - .claude/skills/harness/bin/check-plan-routes.py#_is_shipped
      - {path: .github/workflows/tests.yml, quote: 'name: Plan-route gate'}
      - {path: tests/unit/test-shipped.py, create: true}
      - tests/unit/test-check-state-shipped-ctx.py
      - tests/integration/test-check-state-shipped.py
      - tests/integration/test-check-state-inv26.py
      - tests/integration/test-check-state-handoff.py
      - tests/integration/test-check-state-plans.py
      - tests/integration/test-check-plan-routes.py
    verify: |
      python3 -c 'import yaml;w=yaml.safe_load(open(".github/workflows/tests.yml"))["jobs"];bad=[j for j in ("checks","integration-shards") if not (str(w[j]["steps"][0].get("uses","")).startswith("actions/checkout") and "git fetch" in str(w[j]["steps"][1].get("run","")) and "refs/remotes/origin/" in str(w[j]["steps"][1].get("run","")))];assert not bad,bad;print("default-branch fetch directly after checkout in both jobs")'
      env -u HARNESS_AGENT_TYPE python3 tests/unit/test-shipped.py && env -u HARNESS_AGENT_TYPE python3 tests/unit/test-check-state-shipped-ctx.py && env -u HARNESS_AGENT_TYPE python3 tests/integration/test-check-state-shipped.py && env -u HARNESS_AGENT_TYPE python3 tests/integration/test-check-state-inv26.py && env -u HARNESS_AGENT_TYPE python3 tests/integration/test-check-state-handoff.py && env -u HARNESS_AGENT_TYPE python3 tests/integration/test-check-state-plans.py && env -u HARNESS_AGENT_TYPE python3 tests/integration/test-check-plan-routes.py
      test "$(git grep -l "_STATUS_LINE = re.compile" -- .claude/skills/harness/bin)" = ".claude/skills/harness/bin/shipped.py"
    intent: |
      Product checkout: the FEAT-2643 worktree /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2643-ship-before-merge of the Harness repository itself, baseline 0b5aa6e40d4bcf541addf40a4fdb7863303e3362. Edit only inside that worktree, through its .claude paths (.agents is a symlink to .claude). The Harness repository has no docs/spec.md, docs/decisions.md or docs/architecture.md; the governing record is .harness/harness/docs/DECISIONS.md (DEC-252, DEC-174, DEC-259) plus this feature's BRIEF.md, plan.yaml decision D-01 and notes/research-ship-before-merge.md. Read them before editing.

      1. Create .claude/skills/harness/bin/shipped.py, whose module docstring states D-01. Move from check_state/ctx.py, byte for byte with the FEAT-2206 comment block above them: _STATUS_KEY, _STATUS_LINE and lenient_station. Split lenient_station so the one-line rule is a text function, station_of_text(text) returning the single top-level status token or the empty string, and lenient_station(feature_dir) reads plan.yaml and calls it; the rule itself (count keys first, exactly one plain-token status line, empty string on any doubt) is unchanged. Add is_shipped(feature_dir) returning a bool: False unless lenient_station(feature_dir) is "done"; otherwise find the git top level of feature_dir (git rev-parse --show-toplevel with cwd set to feature_dir), the repo-relative path of its plan.yaml, and the default branch name from worktree_terminal._resolve_default_branch("harness", ...), imported lazily and never respelled. For refs/heads/DEFAULT and then refs/remotes/origin/DEFAULT, whichever resolve, read the blob of that plan.yaml at the ref and return True as soon as station_of_text of its UTF-8 text is "done". Every failure (not a git repository, unresolvable default branch, missing ref, missing blob, git error or timeout, undecodable bytes) returns False and nothing raises. Never read HEAD or the index. Cache per process by (top level, ref) so the whole corpus costs a bounded number of git calls whatever the feature count, for example one git ls-tree -r of the ref under .harness plus one git cat-file --batch read; expose cache_clear() for tests that move refs inside one process.

      2. check_state/ctx.py: delete _STATUS_KEY, _STATUS_LINE, lenient_station and is_shipped; _landed_entry and _split_shipped call shipped.is_shipped. check_state/corpus.py _branch_entry and check_state/runner.py _shipped_selection import is_shipped from shipped instead of check_state.ctx. No alias, wrapper or re-export anywhere. Rewrite the comments that say shipped is one line of text so they name the derived rule and DEC-260.

      3. check-plan-routes.py _is_shipped: keep its never-raise contract and its lazy imports (cases 19b, 19b2 and 21 copy this file alone). A plan at abandoned or rejected is skipped exactly as today. A plan at done is skipped only when shipped.is_shipped(feature_dir) is True, imported inside the function. Update its docstring and the comment block above finished_stations to say so.

      4. check_state/board.py INV-26, in _inv26_feature: replace the terminal exemption that returns early when _station is in FINISHED_STATIONS. Abandoned and rejected still return early. A feature at done that reaches this function is in the PR window, because shipped features never become subjects: compute its projection and accepted sets exactly as for station review, including _inv26_accepted's review widening for done tasks, and additionally accept done for every card, since ship may already have run elsewhere while the local default branch is stale. A card at any other station is a finding naming the feature, worded as the review-station findings are. Replace the THE TERMINAL EXEMPTION comment with one describing the PR window and DEC-260.

      5. .github/workflows/tests.yml: in both the checks job and the integration-shards job, insert one step directly after the actions/checkout step, named Fetch the default branch, whose run is git fetch --no-tags --depth=1 origin +refs/heads/${{ github.event.repository.default_branch }}:refs/remotes/origin/${{ github.event.repository.default_branch }}. Give it a comment saying the shipped predicate (DEC-260) reads the default branch, and that without this ref every shipped feature reads as not shipped and is checked. Change no other step.

      6. Tests. Add tests/unit/test-shipped.py with one named assertion per SC-05 case, each in a fixture git repository built in a temp dir with git init -b main and real commits and branches; the merge-ref case commits the feature at done on a branch checked out at HEAD while main lacks it. Resolve the predicate through one function: shipped.is_shipped, or check_state.ctx.is_shipped when the environment sets SHIPPED_PREDICATE_BASE=1, so qa can run the same cases against the baseline export. In tests/unit/test-check-state-shipped-ctx.py, tests/integration/test-check-state-shipped.py, test-check-state-handoff.py, test-check-state-plans.py and test-check-plan-routes.py, make every fixture feature that a case expects to be skipped as shipped live in a fixture git repository with that feature committed at done on main. Add to test-check-state-shipped.py the SC-07 cases (done but absent from main: check-state.py --feature runs its rows with no shipped note; landed done: the note and exit 0) and the SC-08 case over this repository (for every .harness/SEGMENT/features/ID/plan.yaml on refs/heads/main, or on refs/remotes/origin/main when the local branch is absent, whose working-tree bytes equal the blob, shipped.is_shipped is True exactly when the blob's one-line station is done, and at least 45 such done features exist; the case fails, never skips, when neither ref resolves). Add to test-check-state-inv26.py the SC-10 cases: done and not shipped with cards at review, with task cards at building and with cards at done gives no INV-26 finding; one card at backlog gives a finding naming the feature; a landed done feature produces no INV-26 line. Add to test-check-plan-routes.py a case where a done plan absent from main is counted as a live plan. Change no other expected value. If these files, or the full unit or integration suite, redden a test file this task does not list, stop and report it rather than editing it.

      7. Do not touch factory_config.py, any harness.json or the station table (SC-14). Before committing, with HARNESS_AGENT_TYPE unset, run the verify block, then .agents/skills/harness/bin/run-unit-tests.py --kind unit and --kind integration from the worktree root; both exit 0 with no FAIL line except the four deliberate-mutant lines tests/unit/test-factory-claim-mutation.py prints at base. Commit as [harness:t-01] FEAT-2643: shipped is derived from the default branch.
  - id: T-02
    title: Add the pre-merge finalize verb and make post-merge ship and record-pr write nothing after the merge
    traces: [SC-01, SC-02, SC-03, SC-04, SC-11, SC-15, SC-16]
    change_type: cross_module
    execution_mode: main-session-direct
    execution_reason: DEC-174 assigns gh-sync and post-merge-sweep, which gate worktree removal and terminal GitHub state, with their owning tests directly to the main session.
    depends_on: [T-01]
    status: ready
    files:
      - .claude/skills/harness/bin/gh-sync.py#cmd_ship
      - .claude/skills/harness/bin/post-merge-sweep.py#_ship_allows_removal
      - tests/integration/gh_sync_support.py#stage_ship
      - tests/integration/test-gh-sync-ship.py
      - tests/integration/test-gh-sync-record.py
      - tests/integration/test-post-merge-sweep.py
    verify: |
      python3 -c 'import subprocess,sys;r=subprocess.run([sys.executable,".claude/skills/harness/bin/gh-sync.py"],capture_output=True,text=True);assert "finalize" in r.stdout+r.stderr,r.stderr;print("usage names finalize")'
      env -u HARNESS_AGENT_TYPE python3 tests/integration/test-gh-sync-ship.py && env -u HARNESS_AGENT_TYPE python3 tests/integration/test-gh-sync-record.py && env -u HARNESS_AGENT_TYPE python3 tests/integration/test-post-merge-sweep.py
      ! git grep -n -e 1986 -e _commit_terminal_station -e "plain .git clone" -- .claude/skills/harness/bin/gh-sync.py .claude/skills/harness/bin/post-merge-sweep.py
    intent: |
      Product checkout: the FEAT-2643 worktree /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2643-ship-before-merge of the Harness repository itself, after T-01's commit. Edit only inside that worktree. The Harness repository has no docs/spec.md, docs/decisions.md or docs/architecture.md; the governing record is .harness/harness/docs/DECISIONS.md (DEC-138, DEC-146, DEC-200, DEC-203, DEC-220, DEC-153) plus this feature's BRIEF.md, plan.yaml decisions D-02, D-03 and D-04, and notes/research-ship-before-merge.md. Read them, and cmd_ship's BUG-1129 comment, before editing.

      1. gh-sync.py finalize FEATURE_DIR. Dispatch it in main() before load_config, because the final records are written whatever github.sync says, and add it to the usage line. It makes no gh call. Run these checks in order, each a die() at exit 1 before any write, the cause first and then the remedy: (a) git symbolic-ref --short -q HEAD in the feature directory fails, meaning a detached HEAD; (b) that branch equals the default branch from worktree_terminal._resolve_default_branch("harness", ...), or the default branch does not resolve, with the message saying finalize writes the final records on the feature branch so they land with its merge, and running it on the default branch would make that branch a second writer; (c) shipped.lenient_station(feature_dir) is neither review nor done, naming the station; (d) the validate handoff is absent and handoff_policy.exempt_reason gives no exemption. Extract (d) from cmd_ship into one helper, _require_validate_handoff(feat_dir, verb), that both finalize and cmd_ship call, keeping the message and its No GitHub state was changed sentence. Then, at review, call _record_station(feat_dir, "done"); a False return exits 1, because finalize is a gate where ship was not. Then commit through a helper that replaces _commit_terminal_station: take plan.yaml, feature.json and backlog-issues.json in the feature directory where each exists, git add exactly those paths by absolute path (BUG-1114), and commit only them with the message FEAT: final records at ship, FEAT being the feature directory's name. A commit failure exits 1. When nothing is staged it prints gh-sync: final records already committed — FEAT and exits 0, which makes a second run, or a run at done, a no-op. On success it prints gh-sync: finalized FEAT as SHORT-SHA (the committed file names) — push the branch and open the pull request next. It never pushes.

      2. cmd_ship: delete the 1986 worktree refusal block and its comment. In its place, as the first check, refuse at exit 1 unless shipped.is_shipped(feat_dir): this feature is not shipped, because its plan.yaml must read done here and on the default branch, named; a branch that never merged changes no GitHub state; run finalize on the branch, merge the pull request, pull, then ship. Then call _require_validate_handoff(feat_dir, "ship"). Remove _record_pr, _record_station and the commit from _ship_close_milestone, whose last statement becomes the milestone close and its printed line. Delete _commit_terminal_station. Rewrite the cmd_ship docstring ORDER paragraph: ship writes no file, and post-merge-sweep's SKIP and FAILED contract is unchanged. _record_station stays for abandon and reject; update its docstring's mentions of cmd_ship.

      3. record-pr (D-02). Replace _merged_pull_requests with a query of gh pr list --repo R --head B --state all --limit 10 --json number,state, keeping entries whose state is OPEN or MERGED. Exactly one remaining records the number; zero or several print one line, write nothing and exit 0, as today, with messages saying open or merged. Before any query, refuse at exit 1 when the checkout's HEAD is the default branch, because the number is recorded on the feature branch before the merge. After a successful write, but not on the already-recorded path, commit feature.json alone with the message FEAT: record pull request #N, through the same commit helper. A commit failure prints one WARNING line to stderr and exits 0 (DEC-138: the mirror never gates).

      4. post-merge-sweep.py: _ship_allows_removal passes --body-file with the newest notes/ship-review-*.md in the landed feature directory, by name sort, to gh-sync.py ship when one exists. Reword its SKIP line from not proof the terminal status was recorded to not proof the GitHub-side ship steps ran, and update the module docstring to say ship writes no file. No other behaviour changes.

      5. Tests. tests/integration/gh_sync_support.py stage_ship builds the staged feature in a fixture git repository with the feature committed at done on main, so ship's shipped check passes; existing cases keep their assertions apart from those on the deleted station write and commit. In test-gh-sync-ship.py, replace those assertions with SC-03 (plan.yaml, feature.json and backlog-issues.json byte-identical, HEAD unchanged; a worktree copy of a shipped feature proceeds; a done feature absent from main exits 1 with no gh call recorded), and add finalize cases for SC-01 (done written; one commit holding plan.yaml and backlog-issues.json; no gh call; second run prints already committed and leaves HEAD unchanged) and for each SC-02 refusal (a) to (d) separately, each asserting exit 1, byte-identical files and an unchanged HEAD. In test-gh-sync-record.py add the SC-11 cases: one OPEN PR recorded and feature.json committed on the feature branch; one MERGED PR recorded; one OPEN plus one MERGED writes nothing; a CLOSED unmerged PR is ignored; HEAD on main exits 1. In test-post-merge-sweep.py add the SC-04 case: a fixture repository with origin, a feature worktree on its branch, finalize run there against the stub gh, a squash merge of the branch into main committed in the main checkout, then the sweep, asserting ship received the newest ship-review note as --body-file, feature-worktree.py remove exited 0 and the worktree path is gone, with the test writing nothing into the worktree after finalize. Change no other expected value; if another test file reddens, stop and report it.

      6. Before committing, with HARNESS_AGENT_TYPE unset, run the verify block and both suites as T-01 states. Commit as [harness:t-02] FEAT-2643: finalize writes the final records before the merge; ship writes none.
  - id: T-03
    title: Rewrite the ship sequence and record the change in DEC-252, DEC-200, DEC-203 and a new DEC-260
    traces: [SC-12, SC-13]
    change_type: docs
    execution_mode: main-session-direct
    execution_reason: The doctrine and decision-record changes describe the DEC-174 enforcement change and land with it in the main session, as FEAT-2581's did.
    depends_on: [T-02]
    status: ready
    files:
      - {path: .omp/commands/harness.md, quote: the main checkout is busy at ship}
      - {path: .omp/commands/harness-ship.md, quote: before the PR — prune run evidence}
      - {path: .claude/skills/harness/references/github-mirror.md, quote: are the main session's.}
      - {path: .claude/skills/harness/references/distillation.md, quote: 'runs at MERGE, not at close-out'}
      - {path: .claude/skills/harness/schemas/feature.json, quote: ship threads it before the terminal status write}
      - {path: README.md, quote: 'ship acceptance, '}
      - .harness/harness/docs/DECISIONS.md
      - .harness/harness/docs/DECISIONS-INDEX.md
    verify: |
      python3 .claude/skills/harness/bin/gen-decisions-index.py --stdout | diff - .harness/harness/docs/DECISIONS-INDEX.md
      env -u HARNESS_AGENT_TYPE python3 tests/integration/test-gen-decisions-index.py && env -u HARNESS_AGENT_TYPE python3 tests/integration/test-validate-feature-json.py
      grep -q "^## DEC-260 " .harness/harness/docs/DECISIONS.md && grep -q "^- DEC-260 @[0-9]* .* :: Ship writes done" .harness/harness/docs/DECISIONS-INDEX.md
      for c in '"Shipped" is the station' 'Both checked only shipped features — a recorded pull request' "at ship, the mirror derives a feature's pull request number" 'Over recording the number when the pull request is OPENED.' 'No state check guards the recorded number.' '5. which merged pull request a recorded branch resolves to' 'is the fifth purpose above, which bounds its read to'; do if grep -qF -- "$c" .harness/harness/docs/DECISIONS.md; then echo "clause still present: $c"; exit 1; fi; done
      grep -q finalize .omp/commands/harness-ship.md && grep -q finalize .omp/commands/harness.md && grep -q finalize .claude/skills/harness/references/github-mirror.md && grep -q finalize .claude/skills/harness/references/distillation.md && grep -q finalize README.md
      ! git grep -n -i -e 1986 -e "station PR" -e "chore/ship-" -e "plain .git clone" -- .omp/commands .claude/skills/harness/references .claude/skills/harness/SKILL.md README.md
      ! grep -qF "ship threads it before the terminal status write" .claude/skills/harness/schemas/feature.json
    intent: |
      Product checkout: the FEAT-2643 worktree /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2643-ship-before-merge of the Harness repository itself, after T-02's commit. Edit only inside that worktree. The Harness repository has no docs/spec.md, docs/decisions.md or docs/architecture.md; the governing record is .harness/harness/docs/DECISIONS.md, whose DEC-188 and DEC-205 rules (amend in place, state current truth) bind every edit here, plus this feature's plan.yaml decisions D-01 to D-04 and decisions_affected rows, and notes/research-ship-before-merge.md. Write current truth in the house style of each file, putting code names in code formatting as the surrounding text does.

      1. The ship sequence, stated once in .omp/commands/harness-ship.md under the existing On ship, before the PR section, which it extends, and pointed to from elsewhere: in the feature worktree, (1) prune run evidence as now; (2) gh-sync.py backlog WORKTREE-FEATURE-DIR for each accepted residual; (3) the feature-close distill per distillation.md (D-04); (4) gh-sync.py finalize WORKTREE-FEATURE-DIR, naming its four refusals; (5) push and open the one pull request; (6) gh-sync.py record-pr WORKTREE-FEATURE-DIR, then push its commit; (7) merge, which stays the user's call, through merge-gate.py merge-distill when the PR carries Expertise changes (DEC-253); (8) git pull in the main checkout fires the post-merge sweep, which runs gh-sync.py ship (the ship-review comment from the newest notes/ship-review note, cards to Done, the milestone closed, GitHub closing the issues) and removes the worktree in one feature-worktree.py remove call. In .omp/commands/harness.md: rewrite the shipped / PASS relay row to point at that sequence instead of running ship and backlog at the briefing; rewrite the pull request has merged row so record-pr runs after the PR opens, on the branch; delete the main checkout is busy at ship row entirely. In github-mirror.md add finalize to the main session's subcommands and say ship runs post-merge from the sweep and writes no file. In distillation.md retitle and reword the opening so distillation runs in the feature worktree after the operator's ship instruction and before finalize, its commits riding the feature's one pull request; the rest of the file is unchanged. In README.md add finalize to the main-session list in the sentence beginning The main session owns. In schemas/feature.json rewrite the pr description: record-pr derives the branch's exactly-one open-or-merged pull request and commits it on the feature branch before the merge, and ship does not record it.
      These instruction files keep no history of the old route: do not write the words station PR, chore/ship- or 1986 in them, because DEC-260 carries that history.

      2. DECISIONS.md amendments, each replacing its clause in place so the quoted clause no longer appears. DEC-252 Chose: replace the sentence that begins "Shipped" is the station and ends never through the strict plan loader with: A feature has shipped when its own plan.yaml reads done and the same plan.yaml on the default branch reads done too (DEC-260); each read takes exactly one column-zero status: line, never the strict plan loader. DEC-252's INV-28 and INV-30 paragraph: replace its second sentence with: Both checked only shipped features: a recorded pull request number, which record-pr now writes on the feature branch before the merge (DEC-260), and a closed milestone, which gh-sync.py ship closes. DEC-200: retitle it The pull request number is recorded on the feature branch before the merge, and write-only survives on the destination AND on the absence of a competing local receipt; its Chose opens: after the feature's pull request opens and before it merges, gh-sync.py record-pr derives the number from the branch already recorded in feature.json (one query on that head, open or merged state), writes it to the top-level pr key only when exactly one open-or-merged pull request is found, and commits feature.json on the feature branch (DEC-260); keep the rest of that paragraph. Replace the Over recording the number when the pull request is OPENED paragraph with one headed Recorded once the pull request is open, reversing this entry's first ruling, saying that the entry first preferred ship time because an open-time write depended on a human remembering a step, and that DEC-260 moves every final record before the merge and names record-pr as the step after opening the pull request, so the number lands with the merge and the worktree never differs from the default branch. Replace the paragraph headed No state check guards the recorded number with one headed Nothing checks the recorded number, saying record-pr writes it on the branch before the merge and a shipped feature is checked for nothing (DEC-252), so the warn-level INV-28 this entry once added stays retired. DEC-203 section 5: item 5 becomes which open or merged pull request a recorded branch resolves to, bounded to gh-sync.py record-pr, with the bound no longer naming ship; the widening-precedent sentence becomes: The precedent for widening a purpose by naming a second caller is the fifth purpose above, which bound its read to record-pr and to ship until DEC-260 left it with record-pr alone.

      3. Append DEC-260 at the end of DECISIONS.md, titled: DEC-260 — Ship writes the feature's final records on its branch before the merge; shipped is derived from the default branch. Use sections Chose, Over, Because, Unchanged and Record, in the style of DEC-259. Chose: D-01, D-02 and D-03 in prose, plus the eight-step sequence in one sentence. Over: a shipped station and a seventh board column (operator, rejected as vocabulary plus a column on every repository and in every harness.json); making feature-worktree.py remove tolerate the divergence (2627, superseded); keeping the clean-clone station PR (1986); reading directory presence or the tree at HEAD as landed, since a PR merge-ref checkout tracks the feature before the merge and a feature's records can land before its work ships. Because: two writers made the worktree and main differ on every ship, which cost a clean clone, a second PR and a manual sync on BUG-2565, BUG-2566 and FEAT-2581 (2026-11-27/28; issues 2643, 2627, 2454). Unchanged: done is the final stored station; the six board columns and every harness.json github.board.stations; ship as the sole writer of the Done card station (DEC-203); best-effort GitHub writes (DEC-138, DEC-146); the 45 shipped features need no migration; abandoned and rejected keep their checks. Record: FEAT-2643 (issue 2643), plan decisions D-01 to D-04, signed by the operator; executed main-session-direct under DEC-174. Refs: DEC-145, DEC-153, DEC-174, DEC-200, DEC-203, DEC-220, DEC-252, DEC-253. Issue numbers take the file's usual hash-prefixed form.

      4. Run .claude/skills/harness/bin/gen-decisions-index.py. Then hand-write the ruling text after the :: on three rows. DEC-260: Ship writes done, backlog and the PR number on the feature branch before the merge; shipped is done there and on the default branch; post-merge ship is GitHub-only and the clean-clone station PR is gone. DEC-252: check-state checks nothing for a shipped feature, done on its branch and on the default branch, each read from one plan.yaml status line; INV-24/29/52 read shipped records only as comparison data; INV-28 and INV-30 retire. DEC-200: record-pr derives the PR number on the feature branch from its exactly-one open-or-merged PR before the merge; DEC-138 write-only holds by destination AND absent local receipt; the read is inside DEC-203's read-back bound. Then rerun gen-decisions-index.py --stdout and confirm it equals the file.

      5. Run the verify block with HARNESS_AGENT_TYPE unset. Commit as [harness:t-03] FEAT-2643: the ship sequence and DEC-260.
