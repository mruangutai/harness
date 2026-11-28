# Code review — FAIL — FEAT-2682, T-01

**Do not ship this pin.** A colon in an unrated reason can silently change the issue title, body and receipt key (SC-03); a bare known nature returns the wrong status (SC-04). The required mechanical grade also fails. No discretionary Stage 2 quality review followed the failed spec gate.

Range: `eb7f253bdf646d8ef9e6e1e078080949fb8b8302..446a5e2f1d36bbe635f4fe816761d659115a5289`. Base contains FEAT-2643; no `[harness:human]` commits or tracked worktree changes outside the feature. All findings bind to T-01; no scope change.

## Stage 1 — Spec compliance

- **High · substance · T-01 · plausible / regression / user — SC-03 mismatch, `.claude/skills/harness/bin/gh-sync.py:2153–2158,2169–2174`.** `bug:unrated=see: link:title`, intended as reason `see: link` and title `title`, exits 0, files title `link:title` with `Exposure (DEC-260): unrated - see`, and records `bug:link:title`. The signed reason constraint is non-blank, and the docs don't reserve or escape colons in a reason. The same bytes can intentionally encode a colon-bearing title, which works today (`...:Fix: title`). Preserve both fields unambiguously; a last-colon split would just corrupt titles instead. Keep receipt identity `nature:title` (D-01).
- **Med · substance · T-01 · plausible / regression / user — SC-04 mismatch, `.claude/skills/harness/bin/gh-sync.py:2150–2157`.** Bare `bug` exits 2 before `gh` at the pin; at base it reaches the empty-title `die` (exit 1, base lines 2144–2147). The retained `typo-no-colon` test (`tests/integration/test-gh-sync-open.py:529–530`) still exits 1 but exercises only the unknown-nature branch. Preserve exit 1 for colon-less items, not for `bug:a defect` (missing exposure still exits 2).

### Requested probes

Measured in a disposable pinned checkout with synthetic feature/config directories and a fake `gh` that logged JSON argv; no live GitHub or shipped-suite rerun. Valid controls produced 5 calls on the native path and 3 on the labels-only path, each with the expected body. Negative probes below had no receipt unless stated.

1. **Call order (SC-01/02).** `main()` does the local YAML precondition, flag handling and `isdir` before parsing all positional backlog items (`gh-sync.py:2539–2599`). None calls `gh`; the first possible backlog call is `load_config` → `_require_gh` → `auth status` (`:2617,336,297`). Missing directory exits 1, no calls. Missing exposure, two/four parts, bare `unrated`, blank reason, valid-then-malformed list, and sync-off malformed input exit 2, no calls. Remote issue-type validation necessarily occurs later, after the capability query.
2. **Closed values.** `bug: Plausible/regression/chance:t` and internal token padding exit 2 with enum faults. `.strip()` on the whole exposure accepts outer padding around an otherwise valid triple, but an outer-padded discounted triple is still refused. Case-variant and internally padded discounted triples fail validation rather than passing the discount check.
3. **Colon in reason.** See SC-03 finding. Filed as unrated (not discounted), not as a partial or malformed rated exposure.
4. **Flags / duplicates / unrated.** All three discounted non-adversary controls exit 2 before `gh`; the adversary control files. `--yes` and an unknown flag refuse without `gh`; same-key rated+discounted and duplicate discounted items refuse the whole batch. Existing global `--parent` can consume an item-looking operand; it does not file the operand (with a valid sibling and malformed operand, only the valid sibling files). `unrated=contrived/no_worse/chance` files with that literal reason as **unrated**: the explicit free-text variant is not a rated override. The CLI cannot attest that a caller's rating/reason faithfully represents the briefing; the briefing explicitly excludes struck rows.
5. **SC-05 — inspection PASS:** `.claude/skills/harness/bin/gh-sync.py:117` imports `panel_findings`; `.claude/skills/harness/bin/gh-sync.py:2180` calls `panel_findings.exposure_faults(exposure)` and `.claude/skills/harness/bin/gh-sync.py:2183` calls `panel_findings.is_discounted(exposure)`, all read with `git show 446a5e2f:.claude/skills/harness/bin/gh-sync.py`. The dict at line 2179 has exactly `trigger`, `vs_today`, `control` and string values from the split; faults refuse before the same dict reaches the predicate (`panel_findings.py:67–102`). No literal duplicate of the value sets.

### Pinned documentation inspection

SC-06 — inspection PASS: `.claude/skills/harness/references/briefing.md:21` instructs the exposure per row and the strike rule; `.omp/commands/harness.md:162` gives the shipped item form. Both were read with `git show` at the pin.

`.claude/skills/harness/references/briefing.md:20–30`:

> and a **proposed
> backlog** table with an `ID` column (`B-1`, `B-2`, …) — one row per residual finding that
> survived collation but does not gate, each with its nature (`bug`/`chore`/`enhancement`) and
> its exposure: `trigger/vs_today/control` in DEC-260's values (for example
> `plausible/regression/chance`), or `unrated=<one-line reason>` for a row that is not a defect,
> such as a post-ship measurement. A row the practicality rule discounts (`contrived`,
> `no_worse`, control other than `adversary`) is still listed, its exposure cell ending with the
> words struck by DEC-260, and is never passed to `gh-sync.py backlog`, which refuses it. The
> IDs let the user strike rows by name. Unstruck rows become backlog issues on ship acceptance
> (DEC-138), each passed as `nature:<exposure>:title`, and **anything not listed dies
> silently — list them all.**

`.omp/commands/harness.md:162`:

> | `shipped` / `PASS` | report it, log it, and run the ship sequence in `.omp/commands/harness-ship.md` — prune, `gh-sync.py backlog` for each residual the user accepts as backlog (one argument per row as `nature:<exposure>:title`, where `<exposure>` is `trigger/vs_today/control` in DEC-260's values or `unrated=<reason>`; labeled by nature, no milestone; DEC-138; a row struck by DEC-260 is never passed, and the verb refuses it), the feature-close distill (DEC-145), commit, `gh-sync.py finalize`, then the one PR. Merge remains the user's call — never automatic; the post-merge sweep runs `ship` |

Amended `.omp/commands/harness-ship.md:60–64` agrees on item form, variants and exclusion/refusal, with no ship-order change. The build receipt records 37/37 red-first assertions and the legacy integration/unit passes. Base for the bare-known-nature counterexample was inspected, not executed.

## Mechanical grade (DEC-209)

- **High · substance · T-01 · routine / regression / harness.** `code-grade.py --base eb7f253bdf646d8ef9e6e1e078080949fb8b8302 --head 446a5e2f1d36bbe635f4fe816761d659115a5289` exits 1: `.claude/skills/harness/bin/gh-sync.py:2269`, `cmd_backlog`, cyclomatic 6, cognitive 6, ABC 20.6 (driver); grade 3 below production bar 4. The pinned range fails the grade gate despite the build receipt reporting no failures.
- **Med · substance · T-01 · routine / regression / harness.** `tests/integration/test-gh-backlog-issue-types.py:371`, `case_m`, cyclomatic 5, cognitive 4, ABC 27.2 (driver); grade 2. The cost comes from owning two independent fixtures in one test to compare typed vs labels-only output while also inspecting the typed receipt. Nonblocking by itself; overall grade `fail`.

Open questions: none.
