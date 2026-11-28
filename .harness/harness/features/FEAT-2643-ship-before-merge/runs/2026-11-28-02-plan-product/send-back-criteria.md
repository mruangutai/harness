# Send-back criteria — run 02 draft (revise) — written before dispatch

Send the revise step back if any of these fail on its return:

1. Abandon AND reject are both addressed: the plan states, with a cited line, whether `cmd_reject`
   (gh-sync.py ~2093, `_record_station(feat_dir, "rejected")` ~2112) writes a terminal record like
   `cmd_abandon`; each that does writes and commits its terminal record on the feature branch, with
   new SCs, tests, and procedure text in `.omp/commands/harness.md` plus the skill.
2. No file is owned by two tasks (`plan-merge.py check` prints no `OVERLAP` line), or pm argues an
   overlap with evidence. gh-sync.py is T-02's, harness.md is T-03's.
3. T-03 deletes `docs/invalid-states-audit.html`; the plan directs feature-close distillation to
   revisit harness-orchestrator Expertise G-06 and G-10.
4. D-01, D-03, D-04 are unchanged in substance; D-02 stays dropped (no record-pr).
5. No `verify:` line begins with `env`.
6. `plan-merge.py record-panel --digest runs/2026-11-28-01-plan-product/digest.md --cycle 1` ran
   (stdout printed) or its refusal is reported verbatim.
7. The five PF high findings (c412, 6877, 7a23, 2fd1, 145c) remain `disposition: open`.
8. Every task `execution_mode: main-session-direct`; no recover-terminal, ship-review idempotence
   or #2666 work. `plan-merge.py check` exits 0; approval stays `pending`.
