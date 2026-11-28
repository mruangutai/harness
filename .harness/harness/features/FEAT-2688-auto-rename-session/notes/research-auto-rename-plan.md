# BLUF: one main-session-direct task adds a host-only rename branch to the omp tool_result handler; no D-NN meets the DEC-149 bar.
# This research receipt is also the machine-readable proposal consumed by plan-merge.py apply.
# Input: /Users/molchairuangutai/GitHub/harness/.harness/notes/grilling-auto-rename-session-2026-11-28.md (mission patch, operator-confirmed); issue 2688.
# Grilling facts reused at d0d13c7e, unchanged at 36ee67e5: handler early return, main identity predicate, test home, port markers, typecheck script.
# Verified here at 36ee67e5 / omp 18.14.1 source (src/tools/bash.ts #buildCompletedResult): a non-zero bash exit is NOT isError;
#   it sets details.exitCode to the non-zero code and leaves it absent on exit 0. Success therefore = !isError and no non-zero details.exitCode.
# The wrapped sign-approval call ends in printf, so its command exit is 0 even on refusal; the RESUME line is the success signal there.
# check-domain --resolve: harness-hooks.ts NOBODY; omp-hooks.test.ts backend-dev, dev-ops, qa. Both built main-session-direct (DEC-174).
# change_type feature needs unit + integration: integration evidence is tests/integration/test-check-omp-port.py clean-tree run over the changed file (no integration file edited).
# Cheap reversible choices (digest notes, not D-NN): ID = TYPE-NN prefix of the full id; setSessionName failure is also a one-line notice;
#   herdr gets a 5 s kill budget so best-effort never blocks; a failure line is appended to result content, the adapter's advisory pattern.
schema: plan/1
feature: FEAT-2688-auto-rename-session
status: plan
source_issues: [2688]
lanes:
  resolved_at: 36ee67e584e521a1576b54cc67da734f515571bf
  rows:
    - surface: .omp/extensions/harness-hooks.ts
      lane: main-session-direct
      reason: DEC-174, the omp host adapter is enforcement-layer code.
    - surface: tests/unit/omp-hooks.test.ts
      lane: main-session-direct
      reason: DEC-174 includes each gate's own test.
decisions: []
decisions_affected:
  - dec: DEC-174
    disposition: keep
    clause: "the artifact under change is the artifact doing the checking"
    successor: none
    reason: the change edits the hook adapter, so the build is main-session-direct as DEC-174 requires.
tasks:
  - id: T-01
    title: Rename the omp session and Herdr tab on main-session feature create and plan signature
    traces: [SC-01, SC-02, SC-03, SC-04, SC-05, SC-06, SC-07, SC-08]
    change_type: feature
    execution_mode: main-session-direct
    execution_reason: DEC-174 makes the omp hook adapter and its test main-session-direct; built in the FEAT-2688 worktree.
    depends_on: []
    status: ready
    files:
      - .omp/extensions/harness-hooks.ts
      - tests/unit/omp-hooks.test.ts
    verify: |
      set -e
      bun test tests/unit/omp-hooks.test.ts
      bun run typecheck
      python3 tests/integration/test-check-omp-port.py
      # expected: exit 0; bun reports 0 fail; the integration test prints no FAIL line
    intent: |
      PRODUCT: the harness repository itself, checkout /Users/molchairuangutai/GitHub/harness/.claude/worktrees/harness/FEAT-2688-auto-rename-session (FEAT-2688 worktree; every relative path and edit stays inside it). This repository ships no docs/spec.md, docs/decisions.md or docs/architecture.md; its authority is .harness/harness/docs/DECISIONS.md (DEC-174 binds this build) and the BRIEF .harness/harness/features/FEAT-2688-auto-rename-session/BRIEF.md, whose SC-01 to SC-08 this task serves. Grilling source: /Users/molchairuangutai/GitHub/harness/.harness/notes/grilling-auto-rename-session-2026-11-28.md.
      Tests first, in tests/unit/omp-hooks.test.ts, in a new describe block "session rename (FEAT-2688)". Build the host with registerHarnessHooks directly (as mockHost does) adding setSessionName as an async spy that records each name, and a policy runner that records calls. Drive the main session with ompContext("/repo", "Main", undefined, "main-session") after before_agent_start with systemPrompt ["project"]; drive subagents with ompContext("/repo", "child-1", "Main") and, separately, a session whose before_agent_start systemPrompt carries "HARNESS_AGENT_ID: harness-backend-dev". Bash results are { toolName: "bash", toolCallId, input: { command }, content: [{ type: "text", text: output }], isError, details }. For Herdr, write an executable fake herdr shell script into a mkdtempSync directory that appends its argv to a log file and exits with a code read from an env var; prepend that directory to process.env.PATH and set or delete HERDR_ENV and HERDR_TAB_ID per case, restoring all three env vars in afterEach. Cases: (SC-01) main bash "python3 .claude/skills/harness/bin/feature-worktree.py create --id FEAT-2688-auto-rename-session" with isError false and no details.exitCode calls setSessionName once with "FEAT-2688: auto rename session · plan"; also a BUG id, BUG-2524-spend-rework-miscount gives "BUG-2524: spend rework miscount · plan". (SC-02) main bash whose command contains plan-merge.py sign-approval --file /x/.harness/harness/features/FEAT-2688-auto-rename-session/plan.yaml, both bare and wrapped as approval_receipt="$( python3 … sign-approval --file … )"; printf '%s\n' "$approval_receipt", with output lines "RESUME: ready" (then building, then review, one case each) plus a SIGNED line, calls setSessionName with "FEAT-2688: auto rename session · build"; a create for FEAT-2688-auto-rename-session followed by a signature for BUG-2524-spend-rework-miscount leaves "BUG-2524: spend rework miscount · build" as the last recorded name, and setSessionName is called even after a prior hand-set name. (SC-03) no setSessionName call and an empty herdr log when: create has details.exitCode 3; the result has isError true; sign-approval output has no RESUME line; the same create and sign commands come from the child-1 subagent context or from the persona session. (SC-04) with HERDR_ENV=1 and HERDR_TAB_ID=w7:tP the herdr log holds exactly the argv tab rename w7:tP and the label as one argument; with HERDR_ENV unset the log is empty; with the fake exiting 1, with HERDR_TAB_ID deleted, and with PATH lacking herdr, the handler returns { content: original content plus exactly one text item starting "Harness: Herdr tab rename failed" } with no isError key, and setSessionName was still called. (SC-05) a main bash result with command "git status" returns undefined and records no policy runner call. Run the new cases against the base copy git show 36ee67e5:.omp/extensions/harness-hooks.ts and record that SC-01 to SC-04 cases fail there, saving the command, exit and failing test names under .harness/harness/features/FEAT-2688-auto-rename-session/notes/.
      Then in .omp/extensions/harness-hooks.ts: add a module-level, non-exported pure function sessionRenameLabel(command: string, output: string): string | undefined. It returns undefined unless the command is a trigger. Sign trigger, checked first: command contains "plan-merge.py" and "sign-approval", a --file argument (space or = separated, optionally quoted) whose value matches the regex /features\/((?:FEAT|BUG)-\d+)-([a-z0-9][a-z0-9-]*)\/plan\.yaml$/, and output has a line matching /^RESUME: \S+/m; stage is build. Create trigger: command contains "feature-worktree.py" and the word create and an --id argument (space or = separated, optionally quoted) whose whole value matches /^((?:FEAT|BUG)-\d+)-([a-z0-9][a-z0-9-]*)$/; stage is plan. Label is group1 + ": " + group2 with every hyphen replaced by a space + " · " + stage. Inside registerHarnessHooks add an async helper renameSession(label: string): Promise<string | undefined> that awaits pi.setSessionName(label) inside try/catch, then, only when process.env.HERDR_ENV === "1", runs spawn("herdr", ["tab", "rename", process.env.HERDR_TAB_ID, label]) with stdio ignored and a 5000 ms kill timer, resolving on close or error. It returns one line "Harness: Herdr tab rename failed: <reason>" when HERDR_TAB_ID is empty, the spawn errors, the process exits non-zero or is killed at the budget, or "Harness: session rename failed: <reason>" when setSessionName throws; otherwise undefined. It never throws. In the tool_result handler, immediately before the line if (!currentAgent && !ompMainTask) return;, add: when toolName is "bash", !currentAgent, runtimeAgentId === "Main", !runtimeParentAgentId, event.isError is not true, and event.details has no non-zero exitCode, compute the label from text(input.command) and the joined text of event.content items; if a label results, await renameSession(label), and when it returns a line, return { content: [...content, { type: "text", text: line }] } with no isError key; otherwise fall through unchanged. A main bash with no label must still reach the existing return. Remove no existing marker string that check-omp-port.py requires.
      Review reads committed content at review_sha with git show. No exported symbol, no new public interface, no change outside the two files, no retries, no rename at ship or abandon, no GitHub lookup, no prefix preservation.
