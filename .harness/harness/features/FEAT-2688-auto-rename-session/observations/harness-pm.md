# Observations — harness-pm — FEAT-2688-auto-rename-session

- 2026-11-28: harness_yaml verify allowlist (_VERIFY_BARE_COMMANDS) lacks bun; a pending plan verify opening with bun loads as a VIOLATION, yet plan-merge apply still printed APPLIED and exit 0. Open the block with set -e.
- 2026-11-28: omp bash tool (18.14.1 src/tools/bash.ts) returns isError false on a non-zero exit and only sets details.exitCode; success detection in a tool_result hook must read details.exitCode, not isError.
- 2026-11-28: A BRIEF preamble demanding fail-first for every non-regression SC is unsatisfiable for a negative (no-op) SC like SC-03; plan intent repeated it ("SC-01 to SC-04 fail there"). Exempt negative SCs to per-leg mutation at authoring time. Also: one fixture setting two disjunctive guard inputs (child id + parent) defends neither leg alone.
