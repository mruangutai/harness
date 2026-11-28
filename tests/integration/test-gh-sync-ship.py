#!/usr/bin/env python3
"""`gh-sync.py ship` and `finalize` against a board: the done-station writes, the open-child
hold, the audit, ship's shipped gate (DEC-262), and finalize's commit on the feature branch.

Split out of test-gh-sync.py (issue #1527); the cases, their assertions and their
subprocess invocations are unchanged. Shared fixtures live in gh_sync_support.py.

    ./test-gh-sync-ship.py    -> exit 0 all pass, 1 otherwise
"""
import os as _anchor_os, sys as _anchor_sys
_anchor_tests = _anchor_os.path.dirname(_anchor_os.path.abspath(__file__))
_anchor_root = _anchor_os.path.abspath(_anchor_os.path.join(_anchor_tests, "..", ".."))
_anchor_bin = _anchor_os.path.join(_anchor_root, ".claude", "skills", "harness", "bin")
_anchor_sys.path.insert(0, _anchor_bin)
_anchor_sys.path.insert(0, _anchor_tests)
import json
import os
import re
import subprocess
import sys
import tempfile

from gh_sync_support import (
    FAKE_GH_SHIP, FAKE_GH_STATIONS, HERE, SYNC, calls, check, edits_to, head, install_gh,
    land_on_main, moved_to_done, on_feature_branch, read_feature_json, read_plan_station, report,
    run, ship_env, stage_ship, stage_station, write_validate_handoff)
from offline_gh_support import assert_sentinel_unused, offline_gh_env


def _snapshot(feat):
    return {n: open(os.path.join(feat, n), "rb").read()
            for n in ("plan.yaml", "feature.json", "backlog-issues.json")
            if os.path.isfile(os.path.join(feat, n))}


def _git_out(tmp, *args):
    return subprocess.run(["git", "-C", tmp, *args], capture_output=True, text=True).stdout.strip()


def _cause_first(text, cause):
    """CAUSE appears, and before every remedy phrase present."""
    remedies = [i for i in (text.find("Remedy"), text.find("Land the"),
                            text.find("Run finalize")) if i >= 0]
    return cause in text and (not remedies or text.index(cause) < min(remedies))


def _stage_finalize(tmp, name, station="review", validated=True):
    """A feature at STATION on its recorded feature branch, with an uncommitted
    backlog-issues.json, ready for finalize."""
    install_gh(tmp, FAKE_GH_STATIONS)
    feat = stage_station(tmp, name, [("T-01", "done")], issues={"T-01": 41}, plan_station=station)
    if validated:
        write_validate_handoff(feat)
    on_feature_branch(tmp, feat)
    open(os.path.join(feat, "backlog-issues.json"), "w").write("{}\n")
    return feat


# The branch carries one merged pull request, so the ship that recorded `pr` (before DEC-262)
# would have written feature.json: the byte-identity below is discriminating, not a no-op.
_MERGED_PR_STUB = FAKE_GH_STATIONS.replace(
    'case "$1 $2" in',
    'case "$*" in\n  *"pr list"*) echo \'[{"number": 99}]\'; exit 0 ;;\nesac\ncase "$1 $2" in', 1)


def _sc03_shipped_writes_nothing():
    with tempfile.TemporaryDirectory() as tmp:
        install_gh(tmp, _MERGED_PR_STUB)
        feat = stage_ship(tmp, "FEAT-50-writes-nothing", {"T-01": 41}, parent=40, milestone=7)
        open(os.path.join(feat, "backlog-issues.json"), "w").write("{}\n")
        fj = os.path.join(feat, "feature.json")
        doc = read_feature_json(fj)
        doc.update(branch="feat/FEAT-50-writes-nothing", pr=None)
        with open(fj, "w", encoding="utf-8") as target:
            json.dump(doc, target, indent=2)
        land_on_main(tmp)
        before, head_before = _snapshot(feat), head(tmp)
        r = run(["ship", feat], tmp, ship_env(tmp, "40=Review 41=Review"))
        check("SC-03: ship exits 0 on a shipped feature", r.returncode == 0, r.stdout + r.stderr)
        check("SC-03: plan.yaml, feature.json and backlog-issues.json are byte-identical and "
              "HEAD is unchanged after ship",
              _snapshot(feat) == before and len(before) == 3 and head(tmp) == head_before,
              r.stdout[-400:])


def _sc03_worktree_copy_proceeds():
    with tempfile.TemporaryDirectory() as tmp:
        install_gh(tmp, FAKE_GH_STATIONS)
        wt = os.path.join(tmp, ".claude", "worktrees", "harness", "FEAT-53-in-a-worktree")
        os.makedirs(wt)
        feat = stage_ship(wt, "FEAT-53-in-a-worktree", {"T-01": 41}, parent=40, milestone=7)
        r = run(["ship", feat], tmp, ship_env(wt, "40=Review 41=Review",
                                              FACTORY_GH=os.path.join(tmp, "gh")))
        check("SC-03: a worktree copy of a shipped feature proceeds (the #1986 refusal is gone)",
              r.returncode == 0 and moved_to_done(calls(tmp)) >= {40, 41},
              (r.stdout + r.stderr)[-400:])


def _sc03_never_merged_refused():
    with tempfile.TemporaryDirectory() as tmp:
        install_gh(tmp, FAKE_GH_STATIONS)
        feat = stage_station(tmp, "FEAT-54-never-merged", [("T-01", "done")],
                             issues={"T-01": 41}, plan_station="done")
        write_validate_handoff(feat)
        subprocess.run(["git", "-C", tmp, "init", "-q", "-b", "main"], capture_output=True)
        subprocess.run(["git", "-C", tmp, "-c", "user.email=f@e.invalid", "-c", "user.name=f",
                        "commit", "-q", "--allow-empty", "-m", "empty"], capture_output=True)
        r = run(["ship", feat], tmp, ship_env(tmp, "40=Review 41=Review"))
        check("SC-03: a done feature absent from main exits 1, names it not shipped, and makes "
              "no gh call",
              r.returncode == 1 and "not shipped" in r.stdout + r.stderr and calls(tmp) == [],
              f"exit {r.returncode}; calls={calls(tmp)!r}; out={(r.stdout + r.stderr)[-300:]!r}")


def _sc03_unshipped_without_auth():
    with tempfile.TemporaryDirectory() as tmp:
        feat = stage_station(tmp, "FEAT-55-unshipped-no-auth", [("T-01", "done")],
                             issues={"T-01": 41}, plan_station="review")
        write_validate_handoff(feat)
        install_gh(tmp, FAKE_GH_STATIONS.replace('"auth status") exit 0', '"auth status") exit 1'))
        r = run(["ship", feat], tmp, ship_env(tmp, "40=Review 41=Review"))
        both = r.stdout + r.stderr
        check("SC-03: an unshipped feature with gh unauthenticated exits 1 with the not-shipped "
              "cause and no SKIP line",
              r.returncode == 1 and "not shipped" in both and "gh-sync: SKIP" not in both,
              f"exit {r.returncode}; out={both[-300:]!r}")


def _sc01_finalize_commits():
    with tempfile.TemporaryDirectory() as tmp:
        feat = _stage_finalize(tmp, "FEAT-60-finalize")
        head_before = head(tmp)
        r = run(["finalize", feat], tmp)
        files = _git_out(tmp, "show", "--name-only", "--format=", "HEAD").split()
        check("SC-01: finalize exits 0 and plan.yaml reads done",
              r.returncode == 0 and read_plan_station(feat) == "done", r.stdout + r.stderr)
        names = {os.path.basename(f) for f in files}
        check("SC-01: exactly one new commit, holding plan.yaml and backlog-issues.json",
              _git_out(tmp, "rev-parse", "HEAD~1") == head_before
              and {"plan.yaml", "backlog-issues.json"} <= names, repr(files))
        check("SC-01: finalize makes no gh call", calls(tmp) == [], repr(calls(tmp)))
        head_after = head(tmp)
        r2 = run(["finalize", feat], tmp)
        check("SC-01: a second finalize prints already committed and leaves HEAD unchanged",
              r2.returncode == 0 and "already committed" in r2.stdout and head(tmp) == head_after,
              r2.stdout + r2.stderr)


_FINALIZE_REFUSALS = (
    ("validate handoff absent", dict(validated=False), None, "validation incomplete"),
    ("on main", {}, ["checkout", "-q", "main"], "default branch"),
    ("on a detached HEAD", {}, ["checkout", "-q", "--detach"], "detached HEAD"),
    ("at a station other than review or done", dict(station="building"), None, "'building'"),
    ("on a branch other than the recorded one", {},
     ["checkout", "-q", "-b", "feat/other-feature"], "not the branch feature.json records"),
)


def _sc02_finalize_refused(label, kwargs, git_args, cause):
    with tempfile.TemporaryDirectory() as tmp:
        feat = _stage_finalize(tmp, "FEAT-61-refused", **kwargs)
        if git_args:
            subprocess.run(["git", "-C", tmp, *git_args], capture_output=True)
        before, head_before = _snapshot(feat), head(tmp)
        r = run(["finalize", feat], tmp)
        both = r.stdout + r.stderr
        check(f"SC-02: finalize {label} exits 1, cause before remedy, files and HEAD unchanged",
              r.returncode == 1 and _cause_first(both, cause)
              and _snapshot(feat) == before and head(tmp) == head_before,
              f"exit {r.returncode}; out={both[-400:]!r}")


def _cases_ship_writes_nothing():
    """SC-03: ship writes no file and refuses an unshipped feature before any GitHub call."""
    for case in (_sc03_shipped_writes_nothing, _sc03_worktree_copy_proceeds,
                 _sc03_never_merged_refused, _sc03_unshipped_without_auth):
        case()


def _cases_finalize():
    """SC-01 and SC-02: finalize writes done and commits the records on the feature branch."""
    _sc01_finalize_commits()
    for refusal in _FINALIZE_REFUSALS:
        _sc02_finalize_refused(*refusal)


def main():
    # =============================================================================================
    # T-04 — ship writes the DONE STATION, closes nothing, and waits for open children.
    # =============================================================================================

    # --- every recorded card reaches Done, and NOTHING is closed --------------------------------
    with tempfile.TemporaryDirectory() as tmpS1:
        install_gh(tmpS1, FAKE_GH_SHIP)
        featS1 = stage_ship(tmpS1, "FEAT-40-ship-all", {"T-01": 41, "T-02": 42},
                             parent=40, source_issues=[50])
        r = run(["ship", featS1], tmpS1,
                ship_env(tmpS1, "40=Review 41=Review 42=Review 50=Review",
                         children={40: [41, 42, 50], 50: []}))
        logS1 = calls(tmpS1)
        doneS1 = moved_to_done(logS1)
        check("ship: exits 0", r.returncode == 0, r.stdout + r.stderr)
        for numS1 in (41, 42, 50, 40):
            check("ship: card #%d reaches the done station" % numS1,
                  numS1 in doneS1, "done=%s stdout=%r" % (sorted(doneS1), r.stdout))
        check("ship: closes NO issue - no `issue close` argv anywhere in the run",
              not any(l.startswith("issue close") for l in logS1), str(logS1))
        check("ship: closes NO issue - no state=closed PATCH against an ISSUE (the milestone "
              "PATCH is a milestone, not a card)",
              not any("state=closed" in l and re.search(r"\bissues/\d+\b", l) for l in logS1),
              str(logS1))
        check("ship: the milestone is still PATCHed closed",
              any("milestones/7" in l and "state=closed" in l for l in logS1), str(logS1))
        check("ship: prints the all-clear line when nothing was held and nothing failed",
              "gh-sync: every recorded card is at done" in r.stdout, repr(r.stdout))
        check("ship: prints NO HELD summary line when nothing was held",
              "gh-sync: HELD" not in r.stdout, repr(r.stdout))
        check("ship: prints NO FAILED line when nothing failed",
              "gh-sync: FAILED" not in r.stdout, repr(r.stdout))
        check("ship: no line contains 'gh-sync: SKIP' - post-merge-sweep.py's worktree gate greps "
              "that literal and a healthy run must not trip it",
              "gh-sync: SKIP" not in (r.stdout + r.stderr), repr(r.stdout + r.stderr))
        check("ship: records the terminal status",
              read_plan_station(featS1) == "done",
              read_feature_json(os.path.join(featS1, "feature.json")))

    # --- D-10: a task sub-issue is moved WITHOUT any child check --------------------------------
    with tempfile.TemporaryDirectory() as tmpS2:
        install_gh(tmpS2, FAKE_GH_SHIP)
        featS2 = stage_ship(tmpS2, "FEAT-40-ship-depth1", {"T-01": 41}, parent=40)
        # #41 is given a child that is NOT at Done. If ship tested the sub-issue group, #41 would
        # be held; it must not be.
        r = run(["ship", featS2], tmpS2,
                ship_env(tmpS2, "40=Review 41=Review 99=Backlog",
                         children={40: [41], 41: [99]}))
        logS2 = calls(tmpS2)
        check("ship D-10: a task sub-issue reaches Done regardless of what sub_issues would say "
              "about it",
              41 in moved_to_done(logS2), "done=%s" % sorted(moved_to_done(logS2)))
        check("ship D-10: ship makes NO sub_issues read for a task sub-issue - the depth-1 "
              "exemption is a saved call, not just a skipped branch",
              not any("issues/41/sub_issues" in l for l in logS2), str(logS2))

    # --- the open-child test holds a parent, and names ONE child ---------------------------------
    with tempfile.TemporaryDirectory() as tmpS3:
        install_gh(tmpS3, FAKE_GH_SHIP)
        featS3 = stage_ship(tmpS3, "FEAT-40-ship-held", {"T-01": 41}, parent=40)
        r = run(["ship", featS3], tmpS3,
                ship_env(tmpS3, "40=Review 41=Review 77=Review 78=Review",
                         children={40: [78, 77, 41]}))
        logS3 = calls(tmpS3)
        heldS3 = [l for l in r.stdout.splitlines() if l.startswith("gh-sync: HELD — ")]
        check("ship HELD: the parent is NOT moved to Done",
              40 not in moved_to_done(logS3), "done=%s" % sorted(moved_to_done(logS3)))
        check("ship HELD: exactly ONE held line, naming the LOWEST-numbered open child",
              len(heldS3) == 1 and "#40 waiting on open child #77" in heldS3[0],
              "%r stdout=%r" % (heldS3, r.stdout))
        check("ship HELD: the parenthetical distinguishes a stationed child from a missing one",
              bool(heldS3) and "(not at done)" in heldS3[0], repr(heldS3))
        check("ship HELD: the summary line lists the held card and its child",
              "gh-sync: HELD 1 of 2 — #40 (child #77)" in r.stdout, repr(r.stdout))
        check("ship HELD: a run with holds and no failures prints NO FAILED line",
              "gh-sync: FAILED" not in r.stdout, repr(r.stdout))
        check("ship HELD: exit status is still 0 - a hold is a healthy outcome",
              r.returncode == 0, r.stdout + r.stderr)

    # --- a child absent from the board is OPEN, and says so differently --------------------------
    with tempfile.TemporaryDirectory() as tmpS4:
        install_gh(tmpS4, FAKE_GH_SHIP)
        featS4 = stage_ship(tmpS4, "FEAT-40-ship-offboard", {"T-01": 41}, parent=40)
        r = run(["ship", featS4], tmpS4,
                ship_env(tmpS4, "40=Review 41=Review", children={40: [41, 88]}))
        check("ship HELD: a child that is not on the board at all counts as OPEN, with its own "
              "parenthetical",
              "#40 waiting on open child #88 (not on the board)" in r.stdout, repr(r.stdout))

    # --- a child present with a NULL station is OPEN too -----------------------------------------
    with tempfile.TemporaryDirectory() as tmpS5:
        install_gh(tmpS5, FAKE_GH_SHIP)
        featS5 = stage_ship(tmpS5, "FEAT-40-ship-nullstation", {"T-01": 41}, parent=40)
        r = run(["ship", featS5], tmpS5,
                ship_env(tmpS5, "40=Review 41=Review 89=", children={40: [41, 89]}))
        check("ship HELD: a child on the board with NO station set counts as OPEN, reported as "
              "not at Done rather than not on the board",
              "#40 waiting on open child #89 (not at done)" in r.stdout, repr(r.stdout))

    # --- THE ORDERING: children are written before the parent is evaluated -----------------------
    with tempfile.TemporaryDirectory() as tmpS6:
        install_gh(tmpS6, FAKE_GH_SHIP)
        featS6 = stage_ship(tmpS6, "FEAT-40-ship-ordering", {"T-01": 41, "T-02": 42}, parent=40)
        # Both children start at Review. A single-pass implementation reads them as open and holds
        # the parent; writing the children FIRST is what lets the parent land in the same run.
        r = run(["ship", featS6], tmpS6,
                ship_env(tmpS6, "40=Review 41=Review 42=Review", children={40: [41, 42]}))
        doneS6 = moved_to_done(calls(tmpS6))
        check("ship ORDERING: a parent whose only open children are cards THIS RUN lands reaches "
              "Done in that same run",
              40 in doneS6 and "gh-sync: HELD" not in r.stdout,
              "done=%s stdout=%r" % (sorted(doneS6), r.stdout))

    # --- THE REFRESH SCOPE: a source that is itself a child of the parent -------------------------
    with tempfile.TemporaryDirectory() as tmpS7:
        install_gh(tmpS7, FAKE_GH_SHIP)
        featS7 = stage_ship(tmpS7, "FEAT-40-ship-refresh", {"T-01": 41}, parent=40,
                             source_issues=[50])
        # #50 is a source AND a child of #40. It is written during step 5's own pass, not step 4's.
        # An implementation that refreshes the station map only after the sub-issue writes still
        # reads #50 as open and wrongly holds the parent.
        r = run(["ship", featS7], tmpS7,
                ship_env(tmpS7, "40=Review 41=Review 50=Review",
                         children={40: [41, 50], 50: []}))
        doneS7 = moved_to_done(calls(tmpS7))
        check("ship REFRESH: a source_issues entry that is itself a child of the parent, moved in "
              "step 5's own pass, still lets the parent land in the same run",
              50 in doneS7 and 40 in doneS7 and "gh-sync: HELD" not in r.stdout,
              "done=%s stdout=%r" % (sorted(doneS7), r.stdout))

    # --- an UNREADABLE child set is never treated as childless ------------------------------------
    with tempfile.TemporaryDirectory() as tmpS8:
        install_gh(tmpS8, FAKE_GH_SHIP)
        featS8 = stage_ship(tmpS8, "FEAT-40-ship-unknown", {"T-01": 41}, parent=40)
        r = run(["ship", featS8], tmpS8,
                ship_env(tmpS8, "40=Review 41=Review", children={40: [41]},
                         SHIP_SUBISSUES_FAIL="40"))
        check("ship UNKNOWN: a sub_issues read that fails leaves the card UNMOVED - unknown is "
              "never childless",
              40 not in moved_to_done(calls(tmpS8)),
              "done=%s" % sorted(moved_to_done(calls(tmpS8))))
        check("ship UNKNOWN: it prints one stderr line naming the issue",
              "#40" in r.stderr and "child list unreadable" in r.stderr, repr(r.stderr))
        # THE REPORT IS THE POINT, not the exit code. An earlier cut printed the stderr line and
        # continued WITHOUT recording the miss, so the run ended with no `FAILED` line at all --
        # and post-merge-sweep.py gates worktree removal on exactly three things: a non-zero exit,
        # `SKIP`, and `FAILED`. A card that silently missed done therefore had its evidence swept
        # away with the tree. An unreadable child list is a card that did not reach done, which is
        # what `FAILED` means, so it is reported like every other one.
        check("ship UNKNOWN: the miss is REPORTED on the FAILED line, so the sweep keeps the tree",
              "gh-sync: FAILED" in r.stdout and "#40" in r.stdout.split("gh-sync: FAILED")[1],
              repr(r.stdout))
        check("ship UNKNOWN: exit status is still 0", r.returncode == 0, r.stdout + r.stderr)

    # --- a BoardError on one card does not stop the rest, and IS reported -------------------------
    with tempfile.TemporaryDirectory() as tmpS9:
        install_gh(tmpS9, FAKE_GH_SHIP)
        featS9 = stage_ship(tmpS9, "FEAT-40-ship-failed", {"T-01": 41, "T-02": 42}, parent=40)
        # #41's write fails. It is deliberately NOT one of #40's children: if it were, the parent
        # would ALSO be held on it, and the run would print both lines for one cause -- which would
        # make "FAILED never covers a held card" untestable rather than true.
        r = run(["ship", featS9], tmpS9,
                ship_env(tmpS9, "40=Review 41=Review 42=Review", children={40: [42]},
                         SHIP_EDIT_FAIL="ITEM_41"))
        doneS9 = moved_to_done(calls(tmpS9))
        check("ship FAILED: one card's failure does not stop the remaining child writes",
              42 in doneS9, "done=%s" % sorted(doneS9))
        check("ship FAILED: the summary names exactly the card whose write failed",
              "gh-sync: FAILED 1 of 3 — #41 did not reach Done" in r.stdout, repr(r.stdout))
        check("ship FAILED: the FAILED line never covers a held card - this run held nothing",
              "gh-sync: HELD" not in r.stdout, repr(r.stdout))
        check("ship FAILED: exit status is still 0 - best-effort per card (DEC-146)",
              r.returncode == 0, r.stdout + r.stderr)
        check("ship FAILED: no line carries 'gh-sync: SKIP'",
              "gh-sync: SKIP" not in (r.stdout + r.stderr), repr(r.stdout + r.stderr))

    # --- the audit runs, AFTER the writes ----------------------------------------------------------
    with tempfile.TemporaryDirectory() as tmpSA:
        install_gh(tmpSA, FAKE_GH_SHIP)
        featSA = stage_ship(tmpSA, "FEAT-40-ship-audit", {"T-01": 41}, parent=40)
        # #90 is CLOSED and its card reads Review - exactly the state a close made outside the
        # harness leaves behind, and the only thing that detects it.
        closedSA = json.dumps([{"number": 90, "stateReason": "COMPLETED", "labels": []},
                                {"number": 41, "stateReason": "COMPLETED", "labels": []}])
        r = run(["ship", featSA], tmpSA,
                ship_env(tmpSA, "40=Review 41=Review 90=Review", children={40: [41]},
                         SHIP_CLOSED_JSON=closedSA))
        auditSA = [l for l in r.stdout.splitlines() if l.startswith("gh-sync: audit — ")]
        check("ship AUDIT: it runs, and every finding is printed under ship's own prefix",
              any("STATION" in l and "#90" in l for l in auditSA),
              "%r stdout=%r" % (auditSA, r.stdout))
        check("ship AUDIT ORDERING: a card THIS RUN moved to Done produces no STATION finding - "
              "the audit runs after the writes, not before",
              not any("#41" in l for l in auditSA), repr(auditSA))
        check("ship AUDIT: a summary line counts the findings",
              any(re.search(r"audit — \d+ finding\(s\)", l) for l in auditSA), repr(auditSA))
        check("ship AUDIT: no audit line carries 'gh-sync: SKIP' or 'gh-sync: FAILED'",
              not any("gh-sync: SKIP" in l or "gh-sync: FAILED" in l for l in auditSA),
              repr(auditSA))

    # --- an audit that cannot run does not take the ship down ---------------------------------------
    with tempfile.TemporaryDirectory() as tmpSB:
        install_gh(tmpSB, FAKE_GH_SHIP)
        featSB = stage_ship(tmpSB, "FEAT-40-ship-audit-fails", {"T-01": 41}, parent=40)
        r = run(["ship", featSB], tmpSB,
                ship_env(tmpSB, "40=Review 41=Review", children={40: [41]},
                         SHIP_CLOSED_JSON="not json at all"))
        check("ship AUDIT: an audit that cannot run leaves the exit status 0",
              r.returncode == 0, r.stdout + r.stderr)
        check("ship AUDIT: it prints one stderr line saying the audit could not run",
              "the board audit could not run" in r.stderr, repr(r.stderr))
        check("ship AUDIT: the cards were still written and the status still recorded",
              41 in moved_to_done(calls(tmpSB))
              and read_plan_station(featSB) == "done",
              r.stdout)

    # --- FEAT-64 (SC-03): an unrelated defect in the audit ESCAPES; a GhError still holds -----------
    # The `SHIP_CLOSED_JSON="not json at all"` case above is the documented class: the audit's
    # gh read decodes to nothing and factory_gh.GhError is what board_lifecycle raises for it.
    # A RuntimeError from inside the audit is not that class and must surface as itself.
    with tempfile.TemporaryDirectory() as tmpSC:
        install_gh(tmpSC, FAKE_GH_SHIP)
        featSC = stage_ship(tmpSC, "FEAT-40-ship-audit-defect", {"T-01": 41}, parent=40)
        shim = os.path.join(tmpSC, "feat64-shim.py")
        with open(shim, "w") as f:
            f.write("import sys, runpy\n"
                    f"sys.path.insert(0, {os.path.dirname(os.path.realpath(SYNC))!r})\n"
                    "import board_lifecycle\n"
                    "def boom(*a, **k): raise RuntimeError('unrelated defect')\n"
                    "board_lifecycle.audit_findings = boom\n"
                    f"runpy.run_path({os.path.realpath(SYNC)!r}, run_name='__main__')\n")
        env, sentinelSC = offline_gh_env(os.path.join(tmpSC, "gh"), tmpSC)
        env["FAKE_LOG"] = os.path.join(tmpSC, "calls.log")
        env.update(ship_env(tmpSC, "40=Review 41=Review", children={40: [41]}))
        rSC = subprocess.run([sys.executable, shim, "ship", featSC], capture_output=True,
                             text=True, env=env)
        assert_sentinel_unused(sentinelSC)
        check("FEAT-64: an unrelated RuntimeError inside the audit escapes ship (traceback, "
              "not 'the board audit could not run')",
              rSC.returncode != 0 and "RuntimeError: unrelated defect" in rSC.stderr
              and "the board audit could not run" not in rSC.stderr,
              f"rc={rSC.returncode} stderr={rSC.stderr[-300:]!r}")

    # --- REGRESSION GUARD, REQ-10: status Review still moves the parent and every sub-issue -------
    with tempfile.TemporaryDirectory() as tmpSC:
        install_gh(tmpSC, FAKE_GH_SHIP)
        featSC = stage_ship(tmpSC, "FEAT-40-ship-review-guard", {"T-01": 41, "T-02": 42}, parent=40)
        r = run(["status", featSC, "review"], tmpSC,
                ship_env(tmpSC, "40=Backlog 41=Backlog 42=Backlog"))
        reviewSC = set()
        for l in edits_to(calls(tmpSC), "OPT_REVIEW"):
            m = re.search(r"--id ITEM_(\d+)", l)
            if m:
                reviewSC.add(int(m.group(1)))
        for numSC in (40, 41, 42):
            check("REQ-10 guard: status Review still writes the review station for #%d" % numSC,
                  numSC in reviewSC, "review=%s stdout=%r" % (sorted(reviewSC), r.stdout))

    # --- REGRESSION GUARD, SC-12 second clause: BEHAVIOURAL, then a secondary grep ------------------
    for subSD, argsSD in (("status Ready", ["status", "@", "ready"]),
                           ("start-task", ["start-task", "@", "T-01"]),
                           ("abandon", ["abandon", "@", "--reason-file", "@REASON"])):
        with tempfile.TemporaryDirectory() as tmpSE:
            install_gh(tmpSE, FAKE_GH_SHIP)
            featSE = stage_ship(tmpSE, "FEAT-40-only-writer", {"T-01": 41}, parent=40)
            reasonSE = os.path.join(tmpSE, "reason.txt")
            open(reasonSE, "w").write("fixture reason")
            argvSE = [featSE if a == "@" else (reasonSE if a == "@REASON" else a) for a in argsSD]
            run(argvSE, tmpSE, ship_env(tmpSE, "40=Backlog 41=Backlog"))
            check("SC-12: `%s` writes NO done station - ship is the only writer" % subSD,
                  not edits_to(calls(tmpSE), "OPT_DONE"), str(calls(tmpSE)))

    # SECONDARY ONLY. A grep dies to a rename and cannot see a value passed through a local, so it
    # must never be the only evidence - the behavioural cases above are the real assertion.
    #
    # THE PATTERN CHANGED SHAPE, NOT INTENT (FEAT-41 T-16). It matched `done = board["stations"]["done"]`
    # back when a station name was looked up in the board declaration. T-02 deleted that indexing —
    # the declaration carries no column names to look up — so the binding is now the lowercase station
    # itself. What must stay unique is unchanged: the one BINDING a station write is made from.
    _srcSD = open(SYNC).read()

    # The value is also READ in `cmd_start_task`'s guard, which compares a card's current station
    # against it and refuses -- a read, never a write. What must be unique is the BINDING that a
    # station write is made from.
    _doneRefsSD = [ln.strip() for ln in _srcSD.splitlines()
                   if ln.strip() == 'done = "done"']

    check("SC-12 (secondary): exactly one place BINDS the done station for writing, and it is "
          "cmd_ship's own local",
          len(_doneRefsSD) == 1, repr(_doneRefsSD))

    _cases_ship_writes_nothing()
    _cases_finalize()

    # ---- THE SWEEP'S POSITIVE-SIGNAL GATE IS UNCHANGED --------------------------------------
    # post-merge-sweep.py gates worktree removal on the ABSENCE of `gh-sync: SKIP` and
    # `gh-sync: FAILED` from ship's combined output. The commit added by defect one must never
    # emit either word on a failure path, or a trivial bookkeeping miss would silently cancel a
    # worktree removal — a different subsystem entirely.
    with tempfile.TemporaryDirectory() as tmpS:
        install_gh(tmpS, FAKE_GH_STATIONS)
        featS = stage_ship(tmpS, "FEAT-54-no-milestone", {"T-01": 41}, parent=40, milestone=None)
        rS = run(["ship", featS], tmpS, ship_env(tmpS, "40=Review 41=Review"))
        check("T-10: ship still reports SKIP with its exact positive-signal wording when there is "
              "no recorded milestone",
              rS.returncode == 0 and "gh-sync: SKIP" in (rS.stdout + rS.stderr),
              f"exit {rS.returncode}; out={(rS.stdout + rS.stderr)[-400:]!r}")

    # ---- BUG-1129: SHIP REFUSES A FEATURE WITH NO VALIDATE HANDOFF ------------------------
    # The post-merge sweep fires on `git pull` the moment a PR merges, which can be while the
    # validate is still in flight. The cards it lands at Done and the milestone it closes are
    # irreversible, so the refusal sits in ship itself, before the first write.
    with tempfile.TemporaryDirectory() as tmpH:
        install_gh(tmpH, FAKE_GH_STATIONS)
        featH = stage_ship(tmpH, "FEAT-56-unvalidated", {"T-01": 41}, parent=40,
                           validated=False)
        check("BUG-1129 fixture: validated=False writes NO note (the case below is about "
              "its absence)",
              not os.path.isfile(os.path.join(featH, "notes", "handoff-validate.md")))
        stationH_before = read_plan_station(featH)
        planH_before = open(os.path.join(featH, "plan.yaml")).read()
        bodyH = os.path.join(tmpH, "body.md")
        open(bodyH, "w").write("a ship comment that must never be posted")
        rH = run(["ship", featH, "--body-file", bodyH], tmpH,
                 ship_env(tmpH, "40=Review 41=Review", children={40: [41]}))
        outH = rH.stdout + rH.stderr
        check("BUG-1129: ship REFUSES (exit 1) a feature with no notes/handoff-validate.md, "
              "saying `validation incomplete` and naming the missing note",
              rH.returncode == 1 and "validation incomplete" in outH
              and "handoff-validate.md" in outH,
              f"exit {rH.returncode}; out={outH[-500:]!r}")
        # THE WHOLE WRITE BOUNDARY: load_config's `gh auth status` is the only call ship makes
        # before the refusal, so every other gh invocation — card edit, milestone PATCH,
        # comment, issue close — is a write that leaked past it.
        writesH = [l for l in calls(tmpH) if l and not l.startswith("auth")]
        check("BUG-1129: the refusal made NO GitHub write of any kind — no card, milestone, "
              "comment or close", writesH == [], repr(writesH))
        check("BUG-1129: it is a REFUSAL, not a SKIP — the sweep must not read it as permission "
              "to remove the worktree",
              "gh-sync: SKIP" not in outH, f"out={outH[-300:]!r}")
        check("BUG-1129: plan.yaml is byte-identical after the refusal (station "
              f"{stationH_before!r} preserved, nothing else written)",
              open(os.path.join(featH, "plan.yaml")).read() == planH_before
              and read_plan_station(featH) == stationH_before,
              f"before={stationH_before!r} after={read_plan_station(featH)!r}")

    # AN UNREADABLE PLAN IS NOT EXEMPT (fail-closed through the verb, not only the predicate):
    # the note is absent AND the plan cannot be evaluated, so ship must refuse and say both.
    with tempfile.TemporaryDirectory() as tmpU:
        install_gh(tmpU, FAKE_GH_STATIONS)
        featU = stage_ship(tmpU, "FEAT-58-unparsable", {"T-01": 41}, parent=40,
                           validated=False)
        planU = os.path.join(featU, "plan.yaml")
        open(planU, "a").write("tasks: [\n  - broken\n")
        rU = run(["ship", featU], tmpU, ship_env(tmpU, "40=Review 41=Review",
                                                  children={40: [41]}))
        outU = rU.stdout + rU.stderr
        writesU = [l for l in calls(tmpU) if l and not l.startswith("auth")]
        check("BUG-1129: a plan that cannot be evaluated grants no exemption — ship refuses "
              "(exit 1) naming the note and the parse failure, with no GitHub write",
              rU.returncode == 1 and "handoff-validate.md" in outU
              and "does not parse" in outU and writesU == [],
              f"exit {rU.returncode}; writes={writesU!r}; out={outU[-500:]!r}")

    # SC-04, the fixture contract itself: the default `stage_ship` models a VALIDATED feature
    # and therefore carries the note ship now demands. Before the fixture migration this
    # assertion is red; it is what keeps every other ship case honest rather than incidentally
    # green.
    with tempfile.TemporaryDirectory() as tmpV:
        featV = stage_ship(tmpV, "FEAT-59-validated", {"T-01": 41}, parent=40)
        noteV = os.path.join(featV, "notes", "handoff-validate.md")
        check("BUG-1129 fixture: the default ship fixture writes notes/handoff-validate.md with "
              "every handoff section",
              os.path.isfile(noteV) and all(h in open(noteV).read() for h in
                                            ("## next", "## trust", "## dead ends",
                                             "## working set", "## done when")),
              f"exists={os.path.isfile(noteV)}")

    # A plan built entirely main-session-direct crossed no squad seam (DEC-174) and owes no
    # note: the same exemption INV-17 applies, so ship must not demand what INV-17 does not.
    with tempfile.TemporaryDirectory() as tmpX:
        install_gh(tmpX, FAKE_GH_STATIONS)
        featX = stage_ship(tmpX, "FEAT-57-all-direct", {"T-01": 41}, parent=40,
                           validated=False)
        planX = os.path.join(featX, "plan.yaml")
        textX = open(planX).read()
        assert "    execution_mode: team\n" in textX
        open(planX, "w").write(textX.replace("    execution_mode: team\n",
                                             "    execution_mode: main-session-direct\n"))
        rX = run(["ship", featX], tmpX, ship_env(tmpX, "40=Review 41=Review",
                                                  children={40: [41]}))
        check("BUG-1129: an all-main-session-direct plan ships WITHOUT the note (DEC-174 "
              "exemption shared with INV-17)",
              rX.returncode == 0 and read_plan_station(featX) == "done",
              f"exit {rX.returncode}; station={read_plan_station(featX)!r}; "
              f"out={(rX.stdout + rX.stderr)[-400:]!r}")

    return report()


if __name__ == "__main__":
    sys.exit(main())
