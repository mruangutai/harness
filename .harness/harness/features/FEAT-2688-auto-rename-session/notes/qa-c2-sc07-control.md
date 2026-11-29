SC-07 control at b8a91e85: check-omp-port.py at the pin no longer reads harness-hooks.ts (008a2828, #2698);
the lifecycle-wiring marker is owned by the unit kind. Same mutant, unit probe:

MUTANT SC-07 port marker: lifecycle listener moved from pi.events.on to pi.on
  probe=bun test tests/unit/omp-hooks.test.ts exit=1 -> RED
  (fail) BUG-1898 run-start claims on the real registry > a settled agent woken by message reclaims the same exact id
  (fail) BUG-1898 run-start claims on the real registry > background children are released by their own settlement on pi.events
  (fail) FEAT-2337 async bounded policy runtime > FEAT-2337: a lifecycle settlement resolves only after release-run and the call's receipt release
  |  1336 expect() calls | Ran 285 tests across 1 file. [17.85s]

MUTANT SC-07 port marker: lifecycle listener moved from pi.events.on to pi.on
  probe=python3 tests/integration/test-check-omp-port.py exit=0 -> GREEN
  | PASS absent canonical root names all four doors | 36/36 checks passed.

RESTORE git status --porcelain harness-hooks.ts: ''
grep 'extensions|hooks.ts' in pin check-omp-port.py: 0
