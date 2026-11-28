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
    reason: check-domain.py --resolve answers NOBODY for github-mirror.md, distillation.md and reject-path.md (DEC-179).
  - surface: .claude/skills/harness/schemas/feature.json
    lane: main-session-direct
    reason: check-domain.py --resolve answers NOBODY (DEC-179).
  - surface: .harness/harness/docs/**
    lane: main-session-direct
    reason: granted to harness-documentor, but the amendments and DEC-260 describe the enforcement change itself and land with it under DEC-174, as in FEAT-2581.
  - surface: README.md
    lane: main-session-direct
    reason: granted to harness-documentor; its one owner sentence naming the main-session mirror commands changes with the new verb under DEC-174.
  - surface: docs/invalid-states-audit.html
    lane: main-session-direct
    reason: check-domain.py --resolve answers NOBODY (DEC-179); the operator ruled its deletion into T-03 (OQ-9).
