# FEAT-2643 · fix-c3 · code review

**FAIL at `bf54a858`.** D-06 is resolved. SC-04 still misses the all-path fd-closure requirement and can ship without a review when note-directory metadata is unreadable. DEC-209 passes.

## 1 · Spec compliance (`f2d3a09c..bf54a858`)

| Must-fix | Status | Evidence at the pin |
|---|---|---|
| 1 · T-02 / SC-04 | **Open** | `post-merge-sweep.py:220–231` opens nonblocking/no-follow and checks the raw fd first, but loses ownership of the duplicate if `fdopen` fails before taking it. `:202–207` also turns a `notes/` stat error into absence before `_ship` can refuse. `test-post-merge-sweep.py:1328–1359` covers directory-skip and regular-open refusal, but neither fixture has a later record. `:1362–1376` records parent 40 and checks the real `gh-sync.py:2306–2309` call at the `gh` stub; `:1638–1669` adds the requested SC-29 2d/2e witnesses. |
| 2 · T-03 / D-06 (form) | **Resolved** | SC-13 / SC-23 inspection: `DECISIONS.md:8933–8936` now records `feature.json`'s branch first, then writes the station-only plan if missing, matching `.agents/skills/harness/SKILL.md:57–62`. `DECISIONS-INDEX.md:245` points to DEC-262 at line 8900 and matches read-only regeneration byte-for-byte. |

The executable/test delta serves SC-04 and SC-29; the document delta serves SC-13/D-06. Remaining paths are the feature's own prior-run receipts and extension record. No scope creep found.

## 2 · Code quality

- **High · substance · T-02 / SC-04 · plausible / no_worse / chance.** A transient `stat` EIO on landed `notes/`, with the other ship and receipt inputs readable, makes `os.path.isdir(notes)` return false (`post-merge-sweep.py:203–204`). The only newest-note selector returns `None` without trying a candidate; `_ship:237–250` then launches bodyless ship, and `:340–344` can remove the worktree. This prefilter is unchanged from c2 but leaves the explicit no-note fail-open closure incomplete. Distinguish genuine absence/ineligibility from metadata failures and let the latter reach the per-record refusal. A standalone stdlib probe confirmed `isdir` returns false on injected stat EIO.
- **Med · substance · T-02 / SC-04 · plausible / regression / chance.** On regular-file wrapper construction failure before ownership transfers, `os.fdopen(os.dup(fd), "rb")` (`:228`) has already allocated a second descriptor; `finally` closes the original only. A standalone stdlib probe injected EIO at wrapper construction and verified the duplicate was still live after closing the original. Keep one descriptor under the `finally` and use a non-owning wrapper (`closefd=False`).
- **Med · substance · T-02 / SC-04 · routine / no_worse / harness.** The directory case proves the same record reaches removal, and the unreadable-note case proves its refusal, but neither detects a loop that stops before the next valid record (`test-post-merge-sweep.py:1328–1359`). Add the required later actionable record and assert that it is handled in the same sweep.
- **Low · substance · T-02 / SC-04 · routine / regression / harness.** The parent case does observe the comment body at `gh`, but its log is not byte-exact: `"$(cat "$a")"` strips trailing newlines (`test-post-merge-sweep.py:241–242`). The fixture's `ship review\n` and a newline-stripping mutation both yield `BODY<<ship review>>`; a standalone shell probe confirmed the normalization. This is not a missing parent-comment witness.

For candidate reads, only open-time `ELOOP` and a nonregular `fstat` result skip to an older entry; `listdir` and the other candidate `OSError`s abort selection, reach `_ship`'s `SKIP removal` diagnostic, and return before ship/removal. The prefix accurately reports the refusal (the exception supplies detail); “would post no review or an older one” describes the fallback risk, not an action taken. `_handle_record` returns to the FEAT-64 loop (`:340–344,376–382`), so these exceptions cannot abort later records. Scratch creation/write/cleanup occurs outside this catch, as in c2; that is distinct from note-read refusal. Direct `gh-sync.py ship --body-file` validates caller-supplied paths; it does not select the newest note.

**Verification:** DEC-209 grader exit 0, 198 passing, `99e623b730c90365e710f5393a40cf455b5a3b9b..bf54a8583fd98e894f6fecc88b99f9443f85e819`. Pinned source, read-only index regeneration, and isolated stdlib/shell probes only; no integration suite or changed enforcement path executed. No new open questions.

## Structured-return addendum

**Exposure revision:** The `notes/` prefilter finding is **Med, advisory (contrived / no_worse / chance)**, superseding its High rating above. In a non-root filesystem probe, `chmod 000` left `isdir(notes)` true and the sibling `feature.json` readable, while `listdir(notes)` raised `EACCES`. That exception reaches the existing `_ship` refusal (`post-merge-sweep.py:237–242`). I found no realistic ordinary permission case for the prefilter bypass; isolated `stat` EIO reproduces the mechanism, not its practical frequency. This unchanged prefilter is not a must-fix. The descriptor-ownership and later-record evidence gaps still leave SC-04 open.

### Inspection evidence carried forward

The c2-to-c3 diff leaves the following inspection surfaces unchanged. The earlier checks were not rerun.

- SC-06 — `.claude/skills/harness/bin/shipped.py:174`, `.claude/skills/harness/bin/check-plan-routes.py:720`; shared predicate and caller coverage in `review-harness-code-reviewer-fix-c2.md:13`.
- SC-08 — `plan.yaml:555`; the earlier pinned census reported `CENSUS OK 48 compared 47 done` (`review-harness-code-reviewer-c1.md:17`).
- SC-09 — `.github/workflows/tests.yml:68` and `.github/workflows/tests.yml:392`; default-branch fetches precede both sets of checks.
- SC-11 — `.claude/skills/harness/schemas/feature.json:128`; the PR field is history only; prior writer-removal inspection in `review-harness-code-reviewer-c1.md:19`.
- SC-12 — `.omp/commands/harness-ship.md:74`; corrected ship order and cross-document checks carried from `review-harness-code-reviewer-fix-c2.md:13`.
- SC-14 — `.claude/skills/harness/bin/factory_config.py:69`; only the `rejected` row was removed; mandated stations and board were unchanged (`review-harness-code-reviewer-c1.md:22`).
- SC-24 — `plan.yaml:782`; prior pinned deletion/reference check found the report absent and no references outside feature directories (`review-harness-code-reviewer-c1.md:24`).
- SC-28 — `.claude/skills/harness/bin/check_state/table.py:238`; prior pinned deleted-outcome grep and census are recorded in `review-harness-code-reviewer-c1.md:25`.
