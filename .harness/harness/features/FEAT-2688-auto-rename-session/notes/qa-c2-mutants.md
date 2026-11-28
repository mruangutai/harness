CONTROL unmutated full omp-hooks.test.ts exit=0 ::  285 pass  0 fail

MUTANT SC-03/G1 exit gate on create dropped (exitedZero removed from create trigger)
  probe=bun test tests/unit/omp-hooks.test.ts exit=1 -> RED
  (fail) session rename (FEAT-2688) > SC-03: failed, refused or non-main commands rename nothing
  (fail) session rename (FEAT-2688) > SC-03: a non-create worktree subcommand or a refused create never renames

MUTANT SC-03 isError leg dropped
  probe=bun test tests/unit/omp-hooks.test.ts exit=1 -> RED
  (fail) session rename (FEAT-2688) > SC-03: failed, refused or non-main commands rename nothing

MUTANT SC-03 RESUME requirement dropped
  probe=bun test tests/unit/omp-hooks.test.ts exit=1 -> RED
  (fail) session rename (FEAT-2688) > SC-03: failed, refused or non-main commands rename nothing

MUTANT SC-03 persona leg dropped (!currentAgent)
  probe=bun test tests/unit/omp-hooks.test.ts exit=1 -> RED
  (fail) session rename (FEAT-2688) > SC-03: failed, refused or non-main commands rename nothing

MUTANT SC-03 non-Main id leg dropped
  probe=bun test tests/unit/omp-hooks.test.ts exit=1 -> RED
  (fail) session rename (FEAT-2688) > SC-03: each subagent identity guard blocks on its own

MUTANT SC-03 parent id leg dropped
  probe=bun test tests/unit/omp-hooks.test.ts exit=1 -> RED
  (fail) session rename (FEAT-2688) > SC-03: each subagent identity guard blocks on its own

MUTANT M1 create anchoring reverted to /\bcreate\b/ anywhere
  probe=bun test tests/unit/omp-hooks.test.ts exit=1 -> RED
  (fail) session rename (FEAT-2688) > SC-03: a non-create worktree subcommand or a refused create never renames

MUTANT M2 --file/--id extractor reverted to [^\s"']+
  probe=bun test tests/unit/omp-hooks.test.ts exit=1 -> RED
  (fail) session rename (FEAT-2688) > SC-02: a signature renames even when a later wrapper step exits non-zero, and a quoted spaced path

MUTANT G1 exit gate re-applied to the sign trigger
  probe=bun test tests/unit/omp-hooks.test.ts exit=1 -> RED
  (fail) session rename (FEAT-2688) > SC-02: a signature renames even when a later wrapper step exits non-zero, and a quoted spaced path

MUTANT SC-05 return leg: always return a result object
  probe=bun test tests/unit/omp-hooks.test.ts exit=1 -> RED
  (fail) session rename (FEAT-2688) > SC-01: a successful worktree create names the session for the plan stage
  (fail) session rename (FEAT-2688) > SC-04: under Herdr the tab is renamed with the label as one argument
  (fail) session rename (FEAT-2688) > SC-05: a main bash that is no trigger still returns undefined and runs no policy script

MUTANT SC-05 no-trigger leg: non-trigger yields a label
  probe=bun test tests/unit/omp-hooks.test.ts exit=1 -> RED
  (fail) session rename (FEAT-2688) > SC-03: failed, refused or non-main commands rename nothing
  (fail) session rename (FEAT-2688) > SC-03: a non-create worktree subcommand or a refused create never renames
  (fail) session rename (FEAT-2688) > SC-05: a main bash that is no trigger still returns undefined and runs no policy script

MUTANT SC-05 policy leg: drop main-session early return in tool_result
  probe=bun test tests/unit/omp-hooks.test.ts exit=1 -> RED
  (fail) OMP task lifecycle adapter > the main session's writes and edits are untouched, URIs included
  (fail) session rename (FEAT-2688) > SC-05: a main bash that is no trigger still returns undefined and runs no policy script

MUTANT SC-06 typecheck: pass a number as command
  probe=bun run typecheck exit=1 -> RED
  | .omp/extensions/harness-hooks.ts(2034,40): error TS2345: Argument of type 'number' is not assignable to parameter of type 'string'.
  | $ tsc --noEmit -p tsconfig.json
  | error: script "typecheck" exited with code 1

MUTANT SC-07 port marker: lifecycle listener moved from pi.events.on to pi.on
  probe=python3 tests/integration/test-check-omp-port.py exit=0 -> GREEN
  | PASS missing door is named
  | PASS absent canonical command root fails
  | PASS absent canonical root names all four doors
  | 36/36 checks passed.

RESTORE git status --porcelain harness-hooks.ts: ''
driver exit=0
