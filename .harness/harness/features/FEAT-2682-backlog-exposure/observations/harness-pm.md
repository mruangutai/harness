# Observations — harness-pm — FEAT-2682-backlog-exposure

- 2026-11-28: A dispatch-prescribed change_type (enhancement) was outside both harness.json test_matrix and gh_issue_types.DEFAULT_TYPE_BY_CHANGE_TYPE; gh-sync open would raise UnknownWorkNature on it. Check change_type against both tables, not just the matrix.
- 2026-11-28: "Refused before any GitHub call" for a gh-sync verb means before load_config, which runs gh auth status; validation inside the cmd_* function is already too late.
- 2026-11-28: Goal-check c1 graded SC-04 met by reading "a colon-less item" as only the unknown-nature typo; the SC text quantified over every colon-less item and `bug` exited 2. Grade a quantified clause against each input shape it covers (unknown nature AND known nature), not the one the existing test happens to exercise.
- 2026-11-28: Fix-round cases (K7, K8, P) sat outside the T-01 verify's red-first regex, so their discrimination rests only on hand mutants; a fixed-count red-first verify silently stops covering cases added after signature.
