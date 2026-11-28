# Security review — FEAT-2682, cycle 2

**PASS — T-01 adds no new security surface in the fix round.** No item with a missing, malformed, or discounted exposure reached fake GitHub, and no GitHub call moved ahead of batch validation. Reviewed `eb7f253b..79ba3e93fb39d75583e08fe4c70acc7cb53c12cd`, focusing on `446a5e2f..79ba3e93`. No new findings or must-fix items.

**Offline evidence.** 24 cases against `gh-sync.py` byte-matched to the pin, with a fake `gh` logging exact argv; no live GitHub call. In 19 negative cases, including invalid items after a valid sibling, `gh` was never invoked and no receipt was written. Missing exposure (`bug:a defect`), off-enum values in all three fields, wrong field counts, bare/blank unrated reasons and all three discounted controls exited 2. The spaced-colon reason and leading-whitespace rated titles also exited 2; colon-less `bug` exited 1. Valid adversary-controlled and unrated items carried the exact expected title and body on both typed and labels-only paths. The advisor-accepted no-space colon ambiguity still misfiles a syntactically valid unrated item; it did not admit a malformed or discounted rating.

**Trust boundaries (OWASP/STRIDE).** CLI → batch gate (tampering): `gh-sync.py:2142–2200,2608–2632` validates before config or auth, using the shared `panel_findings` validators (SC-05); `_backlog_typed` only consumes the validated tuples, after type detection (`gh-sync.py:2302–2319`). CLI → GitHub (tampering, disclosure, elevation): title and rendered exposure travel as separate values for `--title` and `--body` (`gh-sync.py:2243–2247`; `github/transport.py:150–161`), without shell interpolation. Repo binding, auth and the publication destination are unchanged. An unrated reason is deliberately published as issue text; the gate checks format and eligibility, not whether the caller’s rating is true.

**Census and closure.** `gh-sync.py` is the runtime surface. `references/briefing.md:22–29` and `.omp/commands/harness.md:162` state the exposure and struck-row rule (SC-06); `.omp/commands/harness-ship.md:60–64` and the briefing document the no-colon rule. The two integration paths are fixtures, and feature records are evidence, not execution paths. K7/K8 and P cover the new refusals; the build receipt records the mutation results. The independent pinned code grader exited 0 (`PASSING: 9`).

- T-01 option-operand concealment (substance, med; plausible/no_worse/adversary): unchanged.
- T-01 repr echo (substance, low; plausible/regression/user): unchanged on existing refusal paths; the new title refusal also uses it.

**Open questions:** None.
