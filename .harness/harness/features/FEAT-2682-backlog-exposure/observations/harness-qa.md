# Observations — harness-qa — FEAT-2682-backlog-exposure

- 2026-11-28: With `bun install --frozen-lockfile` in the managed pin, the integration kind went fully green, test-typescript-typecheck.py included. The dispatch had called the tsc failure "known env"; it is only an un-installed pin, so install before taking the receipt.
- 2026-11-28: For gh-sync backlog refusal tests, a parse-after-load_config mutant reddens only the "makes no gh call" rows, and the exit-2 and no-receipt rows stay green. The fake-gh call log is the only discriminator for refusal ordering.
