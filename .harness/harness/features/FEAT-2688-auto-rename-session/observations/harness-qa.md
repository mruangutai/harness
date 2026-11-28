# Observations — harness-qa — FEAT-2688-auto-rename-session

- 2026-11-28: omp-hooks.test.ts ompContext(id, parentId) always pairs a non-Main id with a parent id, so a one-line drop of either main-session identity leg stays green; only the conjunction is bound (12-mutant driver, notes/qa-c1-mutants.md).
- 2026-11-28: harness-hooks.ts carries every check-omp-port required_wiring marker on 3+ lines; the single-line SC-07 mutant is the pi.events.on lifecycle registration.
- 2026-11-28: c2 dispatch named 36ee67e5..pin and 453f31d6..pin as feature/fix diffs, but the branch was rebased onto main between cycles (453f31d6 not an ancestor); both ranges carried ~158 main files. Check `git merge-base --is-ancestor <prior pin> <pin>` before trusting dispatch diff ranges.
- 2026-11-28: a rebase onto main silently voided SC-07 discrimination: 008a2828 removed check-omp-port.py harness-hooks.ts marker checks, so the c1 SC-07 mutant went GREEN at the c2 pin; the marker guard now lives in omp-hooks.test.ts.
