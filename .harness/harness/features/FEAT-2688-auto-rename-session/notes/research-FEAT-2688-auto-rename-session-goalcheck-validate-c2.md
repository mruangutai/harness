# Goal-check — FEAT-2688-auto-rename-session — validate cycle 2

Pin: review_sha b8a91e85597fa82f78601a31d949e68de0ab23c8. Pre-feature base: 36ee67e5. c1 reviewed 453f31d6. Run: 2026-11-28-03-validate-validator. I read all content with `git show b8a91e85:<path>`. I ran everything in a git-archive of the pin (`/tmp/fg2688c2.OcC5`, outside the tree, with HARNESS_AGENT_TYPE unset). I made no edits in the tree.

**BLUF: PASS.** SC-01 to SC-07 are met. SC-08 is pending-uat.
- The **code maintainer** perspective now **passes**. Operator ruling Q-F1 accepts mutation as SC-03's evidence, and I re-measured that evidence at the pin: every one of the c1 must_fix items M1, M2 and M3, plus the G1 ruling, is killed by its own mutant.
- The **operator** perspective is **partial**, and only because SC-08 is a UAT. Automation cannot discharge it.
- The T-01 intent amendment matches the ruling, and the code at the pin matches the amended intent.
- The only decision in decisions_affected is DEC-174 with disposition `keep`, so there is nothing to grade.

## Rebase note (it affects what "the diff" means)

The branch was rebased onto main f0218da7. 453f31d6 is not an ancestor of the pin; it was rewritten as d970aae4. Two checks show this does not change the feature:
- `git diff 453f31d6 d970aae4 -- .omp/extensions/harness-hooks.ts tests/unit/omp-hooks.test.ts` is empty.
- `git diff f0218da7..b8a91e85` outside `.harness/` touches only those two files.

So the diff stays bounded to the two named files. `36ee67e5..b8a91e85` also pulls in about 430 unrelated files from main; read the feature diff as `327d313a..b8a91e85` instead. Main did not touch either product file, so the base copy of `harness-hooks.ts` used for fail-first is the same at 36ee67e5 and at f0218da7.

## Perspectives

- **operator: partial.** SC-01, SC-02, SC-03 and SC-04 are met. SC-08 is pending-uat: no live omp + Herdr session has run. This perspective can only pass after the operator runs the UAT.
- **code maintainer: pass.**
  - The rename lives only in the adapter. `sessionRenameLabel` is a module-level function and is not exported (harness-hooks.ts, symbol `sessionRenameLabel`).
  - The diff is exactly the two files.
  - SC-01, SC-02 and SC-04 failed at base, per `notes/fail-first-T-01.log` from c1. The fix-cycle tests at 4672 and 4680 failed against the pre-fix code, per `notes/fail-first-fix-c1.log`.
  - SC-03 is evidenced by mutation, per Q-F1. My mutants are listed below.
  - The adapter's existing behaviour, type check and port markers are unchanged (SC-05, SC-06, SC-07).

## SC rows (test lines at the pin)

| SC | verdict | method | evidence |
|---|---|---|---|
| SC-01 | met | automated | omp-hooks.test.ts:4613 is green. The `create` subcommand regex sits at harness-hooks.ts `sessionRenameLabel`, b8a91e85:1339. |
| SC-02 | met | automated | :4622 covers the ready, building and review stations, bare and wrapped. :4634 covers last-wins. :4680 covers RESUME with a wrapper `exitCode: 1`, and a quoted `--file` containing a space in both `"…"` and `='…'` forms. Mutant e (unquoted extractor) turns :4680 red; mutant f (exit gate on sign too) turns :4680 red. |
| SC-03 | met | automated (mutation, Q-F1) | :4643, :4661 and :4672. Mutant a (drop `runtimeAgentId === "Main"`) and mutant b (drop `!runtimeParentAgentId`) each turn :4661 red on its own, which closes M3. Mutant c (`/\bcreate\b/` anywhere) turns :4672 red, which closes M1. Mutant d (drop `exitedZero` on create) turns :4643 and :4672 red. Mutant g (drop the isError check) turns :4643 red. The RESUME and persona legs are covered by qa's c1 mutants (`notes/qa-c1-mutants.md`); those tests and the code they guard did not change in the fix. |
| SC-04 | met | automated | :4691, :4699 and :4708 are green. `renameSession` did not change in the fix. |
| SC-05 | met | automated | :4726 is green. The whole file is 285 pass, 0 fail. qa's c1 mutants still apply because neither the test nor its code path changed. |
| SC-06 | met | automated | `bun run typecheck` exits 0 on the pin archive. |
| SC-07 | met | automated | `python3 tests/integration/test-check-omp-port.py` printed "36/36 checks passed" with 0 FAIL lines. The count is 36 rather than c1's 39 because main's #2698 removed 6 checks; this is not a regression from this feature. |
| SC-08 | pending-uat | uat | This needs the operator in a live omp + Herdr session. |

Mutation driver: `/tmp/fg2688c2.OcC5/mutants_c2.py`. Each anchor matched exactly once. Every mutant ran `bun test -t FEAT-2688` and exited 1, and the source was restored afterwards (`restored True`).

## Intent amendment versus the ruling

- The plan.yaml T-01 intent at the pin moves the exit gate onto create only: "Create trigger: only when the command exited 0" and "the exit gate applies to create only; for sign the RESUME line is the success signal, operator ruling Q-G1".
- It keeps `event.isError is not true` for both triggers.
- This matches `notes/ruling-validate-c1.md` Q-G1.
- The same amendment also writes in M1 (create as the subcommand) and M2 (quoted values may contain spaces). Both fixes were already within intent, per c1.
- It is ledgered as feature.json `judgements[]` kind `amendment`, decision `T-01.intent`, which cites the ruling. A check-state run on the pin archive raises no INV-40 line for FEAT-2688.
- Q-F1 left the BRIEF unedited, as ruled.

Code against the amended intent:

| Intent clause | Code at the pin | Matches |
|---|---|---|
| Signature `(command, output, exitedZero)` | harness-hooks.ts:1329 | yes |
| Quoted `"…"` or `'…'` value, unquoted `[^\s"']+`, separated by a space or `=` | :1331 | yes |
| Sign trigger checked first and not exit-gated | :1336 | yes |
| `exitedZero && /feature-worktree\.py["']?\s+create(?:\s\|$)/` | :1339 | yes |
| Handler predicate: Main, no parent, no currentAgent, isError not true | :2029 | yes |
| `exitedZero` is computed from `details.exitCode` and passed in | at the predicate | yes |

## Decision dispositions

decisions_affected lists only DEC-174, with disposition `keep`, so it is not graded. For the record, its clause appears verbatim at `b8a91e85:.harness/harness/docs/DECISIONS.md:4543` (§DEC-174, :4509), and DECISIONS.md is unchanged from f0218da7 to the pin.

## Findings (all against T-01; none block)

1. **The fix-cycle fail-first log does not name its command, ref or exit status.**
   - kind: form. Exposure: routine / no_worse / harness.
   - What it holds: `notes/fail-first-fix-c1.log` contains only two `(fail)` lines and the counts 9 pass, 2 fail.
   - Failure scenario: an auditor cannot tell which ref the reds came from.
   - Why it does not block: mutants c, e and f reinstate the pre-fix forms and reproduce those reds independently.
2. **An echoed create command still renames.**
   - kind: substance. Exposure: contrived / regression / user.
   - Scenario: `echo python3 feature-worktree.py create --id FEAT-1-a-b` matches the create regex (measured `true`), so it renames to `FEAT-1: a b · plan`.
   - This is the echo clause of M1's summary. M1's stated remedy (create as the subcommand, plus a test for a `path` lookup) is met. This residual sits in the A1 class: presentation only, and controlled by the main session.
3. **A shell-variable value gets no rename.**
   - kind: substance. Exposure: plausible / no_worse / user.
   - Scenario: `--id "$FEAT"` or `--file "$PLAN"` extracts the literal `$FEAT`, which fails the id regex, so the session keeps its old label with no notice.
   - The documented invocations in `.omp/commands/harness.md:32` and `harness-plan.md:46` take literal values, so the routine path is covered.

**Advisories A1 to A3: unchanged.**
- A1: `create … || true` still matches (measured `true`).
- A2 and A3: the fix diff does not touch `renameSession` or the 5 s timer.

## Commands run

All on the pin archive:
- `bun test tests/unit/omp-hooks.test.ts -t FEAT-2688`: 11 pass, 0 fail. The whole file: 285 pass, 0 fail.
- `bun run typecheck`: exit 0.
- test-check-omp-port.py: 36/36, 0 FAIL lines.
- `mutants_c2.py`: 7 mutants, 7 killed.
- `check-state.py | grep FEAT-2688`: two notes (INV-32 and INV-17 exemptions), no INV-40.

## Principles applied

- P-06 (close a finding by re-measuring its premise): M1, M2, M3 and G1 are each closed by a mutant that reinstates the c1 code, not by the green suite.
- G-19 (bind evidence to the pin): the rebase was bound by an empty product diff, 453f31d6 versus d970aae4.

## Open questions

None.
