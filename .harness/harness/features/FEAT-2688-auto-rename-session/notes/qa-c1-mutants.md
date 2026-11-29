CONTROL unmutated unit filter exit=0

MUTANT SC-03 exit leg: drop non-zero details.exitCode guard
  probe=bun test tests/unit/omp-hooks.test.ts -t session rename exit=1 -> RED
  (fail) session rename (FEAT-2688) > SC-03: failed, refused or non-main commands rename nothing

MUTANT SC-03 isError leg: drop isError guard
  probe=bun test tests/unit/omp-hooks.test.ts -t session rename exit=1 -> RED
  (fail) session rename (FEAT-2688) > SC-03: failed, refused or non-main commands rename nothing

MUTANT SC-03 RESUME leg: drop RESUME-line requirement
  probe=bun test tests/unit/omp-hooks.test.ts -t session rename exit=1 -> RED
  (fail) session rename (FEAT-2688) > SC-03: failed, refused or non-main commands rename nothing

MUTANT SC-03 persona leg: drop !currentAgent
  probe=bun test tests/unit/omp-hooks.test.ts -t session rename exit=1 -> RED
  (fail) session rename (FEAT-2688) > SC-03: failed, refused or non-main commands rename nothing

MUTANT SC-03 non-Main id leg: drop runtimeAgentId === "Main"
  probe=bun test tests/unit/omp-hooks.test.ts -t session rename exit=0 -> GREEN

MUTANT SC-03 parent id leg: drop !runtimeParentAgentId
  probe=bun test tests/unit/omp-hooks.test.ts -t session rename exit=0 -> GREEN

MUTANT SC-03 control: drop BOTH non-Main id and parent id legs
  probe=bun test tests/unit/omp-hooks.test.ts -t session rename exit=1 -> RED
  (fail) session rename (FEAT-2688) > SC-03: failed, refused or non-main commands rename nothing

MUTANT SC-05 return leg: always return a result object
  probe=bun test tests/unit/omp-hooks.test.ts -t session rename exit=1 -> RED
  (fail) session rename (FEAT-2688) > SC-01: a successful worktree create names the session for the plan stage
  (fail) session rename (FEAT-2688) > SC-04: under Herdr the tab is renamed with the label as one argument
  (fail) session rename (FEAT-2688) > SC-05: a main bash that is no trigger still returns undefined and runs no policy script

MUTANT SC-05 no-trigger leg: non-trigger yields a label
  probe=bun test tests/unit/omp-hooks.test.ts -t session rename exit=1 -> RED
  (fail) session rename (FEAT-2688) > SC-03: failed, refused or non-main commands rename nothing
  (fail) session rename (FEAT-2688) > SC-05: a main bash that is no trigger still returns undefined and runs no policy script

MUTANT SC-05 policy leg: drop main-session early return in tool_result
  probe=bun test tests/unit/omp-hooks.test.ts -t session rename exit=1 -> RED
  (fail) session rename (FEAT-2688) > SC-05: a main bash that is no trigger still returns undefined and runs no policy script

MUTANT SC-06 typecheck: pass a number as command
  probe=bun run typecheck exit=1 -> RED
  | .omp/extensions/harness-hooks.ts(2028,40): error TS2345: Argument of type 'number' is not assignable to parameter of type 'string'.
  | $ tsc --noEmit -p tsconfig.json
  | error: script "typecheck" exited with code 1

MUTANT SC-07 port marker: lifecycle listener moved from pi.events.on to pi.on
  probe=python3 tests/integration/test-check-omp-port.py exit=1 -> RED
  | PASS missing door is named
  | PASS absent canonical command root fails
  | PASS absent canonical root names all four doors
  | FAIL 3 of 39 checks failed: live provider-neutral tree passes, task.structured absent passes, task.structured boolean false passes

RESTORE git status --porcelain harness-hooks.ts: ''
driver exit=0
