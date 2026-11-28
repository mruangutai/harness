#!/usr/bin/env python3
"""check-state.py INV-26: the project board must agree with the plan.

Sliced out of tests/integration/test-check-state.py (issue #1527). Cases (v) and (w) —
the board/plan comparison and the ABANDONED terminal state — every `gh` call answered by
a stub on FACTORY_GH, never the network. Case (x) is fleet routing (#2180): a bound
feature's cards are read from its own repository and board, never the owner's, and a
failed read or an unresolvable binding is CANNOT VERIFY for that feature, never a crash.
"""
import os as _anchor_os, sys as _anchor_sys
_anchor_tests = _anchor_os.path.dirname(_anchor_os.path.abspath(__file__))
_anchor_root = _anchor_os.path.abspath(_anchor_os.path.join(_anchor_tests, "..", ".."))
_anchor_bin = _anchor_os.path.join(_anchor_root, ".claude", "skills", "harness", "bin")
_anchor_sys.path.insert(0, _anchor_bin)
_anchor_sys.path.insert(0, _anchor_tests)
import json
import os
import subprocess
import sys
import tempfile
from check_state_support import (SCRIPT, _root_env, _run_with_gh,
    _run_with_gh_streams, land_on_main)
from harness_config_support import build_config, write_config


_SENTINEL = object()


def _inv26_write_config(root, board_override):
    """A valid builder config with the complete board; `board_override` replaces it after the
    build, so a deliberately broken board is a visible corruption of a valid config."""
    h = os.path.join(root, ".harness")
    os.makedirs(h, exist_ok=True)
    config = build_config({"github": {"sync": True, "repo": "org/repo", "board": {
        "owner": "org", "number": 3, "station_field": "status",
        "stations": ["backlog", "plan", "ready", "building", "review", "done"]}}})
    if board_override is not _SENTINEL:
        config["github"]["board"] = board_override
    with open(os.path.join(h, "harness.json"), "w") as f:
        json.dump(config, f)
    return h


def _inv26_write_plan(fd, feat, task_status, feature_status, second_status, source_issues):
    with open(os.path.join(fd, "plan.yaml"), "w") as f:
        f.write("schema: plan/1\nfeature: %s\nstatus: %s\napproval:\n  status: approved\n"
                "tasks:\n  - id: T-01\n    title: t\n    change_type: logic\n"
                "    execution_mode: team\n    execution_agent: harness-backend-dev\n"
                "    depends_on: []\n"
                "    status: %s\n    files:\n      - a.py\n    verify: |\n      true\n"
                "    intent: |\n      x\n" % (feat, str(feature_status).lower(), task_status))
        if second_status is not None:
            f.write("  - id: T-02\n    title: t2\n    change_type: logic\n"
                    "    execution_mode: team\n    execution_agent: harness-backend-dev\n"
                    "    depends_on: []\n"
                    "    status: %s\n    files:\n      - b.py\n    verify: |\n      true\n"
                    "    intent: |\n      x\n" % second_status)
        if source_issues:
            f.write("source_issues: [%s]\n" % ", ".join(str(n) for n in source_issues))


def _inv26_write_feature(fd, h, feat, issues, source_issues, factory):
    doc = {"feature_id": feat, "branch": "b", "pr": None, "review_sha": "abc1234",
           "cycles_used": 0, "max_total_cycles": 10, "runs": [],
           "github": {"milestone": 1, "parent": 40, "issues": issues,
                      "source_issues": source_issues or []}}
    if factory is not None:
        doc["factory"] = factory
        os.makedirs(os.path.join(h, "factory"), exist_ok=True)
        with open(os.path.join(h, "factory", "fleet.yaml"), "w") as f:
            f.write("schema: factory-fleet/1\nrepos:\n  - name: %s\nworkspace_root: %s\n"
                    % (factory["repo"], os.path.dirname(h)))
    with open(os.path.join(fd, "feature.json"), "w") as f:
        json.dump(doc, f)


def _inv26_items(card_status, parent_status, second_status, second_card, source_issues, source_cards):
    items = [{"content": {"repository": "org/repo", "number": 41}, "status": card_status},
             {"content": {"repository": "org/repo", "number": 40}, "status": parent_status}]
    if second_status is not None:
        items.append({"content": {"repository": "org/repo", "number": 42},
                      "status": second_card if second_card is not None else "Backlog"})
    for number in source_issues or []:
        items.append({"content": {"repository": "org/repo", "number": number},
                      "status": (source_cards or {}).get(number, "Building")})
    return items


def _inv26_gql_node(item):
    return {"content": {"number": item["content"]["number"],
                        "repository": {"nameWithOwner": item["content"]["repository"]}},
            "fieldValueByName": ({"name": item["status"]} if item.get("status") is not None else None)}


def _inv26_byissue_entry(item):
    return {"number": item["content"]["number"],
            "projectItems": {"pageInfo": {"hasNextPage": False},
                             "nodes": [{"project": {"number": 3},
                                        "fieldValueByName": ({"name": item["status"]}
                                                             if item.get("status") is not None
                                                             else None)}]}}


def _inv26_responses(items):
    page = json.dumps({"totalCount": len(items), "items": items})
    gql = json.dumps({"data": {"user": {"projectV2": {"items": {
        "totalCount": len(items), "nodes": [_inv26_gql_node(item) for item in items],
        "pageInfo": {"hasNextPage": False, "endCursor": None}}}}}})
    byissue = json.dumps({"data": {"repository": {
        "i%d" % item["content"]["number"]: _inv26_byissue_entry(item) for item in items}}})
    return page, gql, byissue


def _inv26_write_fake(root, page, gql, byissue):
    fake = os.path.join(root, "fake-gh")
    with open(fake, "w") as f:
        f.write("#!/bin/bash\necho \"$*\" >> \"$(dirname \"$0\")/gh-calls.log\"\n"
                "case \"$1 $2\" in\n"
                "  \"auth status\") exit 0 ;;\n"
                "  \"api graphql\")\n"
                "    case \"$*\" in\n"
                "      *\"projectItems(first: 20)\"*) cat <<'BYISSUE'\n" + byissue + "\nBYISSUE\n"
                "        exit 0 ;;\n"
                "    esac\n"
                "    cat <<'GQL'\n" + gql + "\nGQL\n    exit 0 ;;\n"
                "esac\n"
                "cat <<'EOF'\n" + page + "\nEOF\n")
    os.chmod(fake, 0o755)
    return fake


def _inv26_fixture(root, feat, task_status, card_status, parent_status,
                   issues=None, feature_status="Building", second_status=None,
                   second_card=None, factory=None, board_override=_SENTINEL,
                   source_issues=None, source_cards=None):
    """One INV-26 fixture with a complete board, feature, plan, and fake gh response."""
    h = _inv26_write_config(root, board_override)
    fd = os.path.join(h, "harness", "features", feat)
    os.makedirs(fd, exist_ok=True)
    _inv26_write_plan(fd, feat, task_status, feature_status, second_status, source_issues)
    if issues is None:
        issues = {"T-01": 41} if second_status is None else {"T-01": 41, "T-02": 42}
    _inv26_write_feature(fd, h, feat, issues, source_issues, factory)
    items = _inv26_items(card_status, parent_status, second_status, second_card,
                         source_issues, source_cards)
    return _inv26_write_fake(root, *_inv26_responses(items))


def case_v():
    """INV-26 (issue #277): the board must agree with the plan.

    THE NON-VACUITY PAIR IS THE POINT. v.1 and v.2 differ in the fake page ONLY — one
    card's status and the parent's. If v.1 alone passed, it would be satisfied by an
    invariant that reports a violation for every feature it looks at, which is the same
    blindness facing the other way.
    """
    results = []

    def _lines(out):
        return [l for l in out.splitlines() if "INV-26" in l]

    # --- v.1 THE MIS-COLUMNED FIXTURE: T-01 done, its card in Backlog.
    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "done", "Backlog", "Review")
        _c, out = _run_with_gh(tmp, fake)
        ls = _lines(out)
        # The fixture feeds the BOARD's capitalised "Backlog"; board_stations lowercases it on
        # read, so the reported value is lowercase (FEAT-41 T-02).
        ok = (any("FEAT-X" in l and "T-01" in l and "done" in l and "backlog" in l
                  for l in ls))
        results.append(("(v.1) a mis-columned card is a VIOLATION naming feature, task, "
                        "plan status and column found", ok, "\n".join(ls) or "(no INV-26 line)"))

    # --- v.2 THE CORRECTED TWIN: the SAME fixture with every projected card at Building.
    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "done", "Building", "Building")
        _c, out = _run_with_gh(tmp, fake)
        ls = _lines(out)
        results.append(("(v.2) the corrected twin reports NOTHING", not ls,
                        "\n".join(ls)))

    # --- v.3 the shipped exemption: done on the branch AND landed on main, every card wrong,
    # silence (DEC-262: shipped is derived from the default branch).
    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "done", "Backlog", "Backlog",
                              feature_status="Done")
        land_on_main(tmp)
        _c, out = _run_with_gh(tmp, fake)
        ls = _lines(out)
        results.append(("(v.3) a feature whose status is Done is exempt even with every "
                        "card wrong", not ls, "\n".join(ls)))

    # --- v.4 an active feature whose mirror never ran is outside INV-26.
    # The projection compares recorded cards; it cannot require cards that feature.json does
    # not record. Mirror opening owns that separate lifecycle obligation.
    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "building", "Building", "Building", issues={})
        _c, out = _run_with_gh(tmp, fake)
        ls = _lines(out)
        results.append(("(v.4) tasks in flight with an EMPTY issues map are ineligible for "
                        "INV-26", not ls, "\n".join(ls)))

    # --- v.5 CANNOT VERIFY: the recorded issue is absent from the board page.
    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "done", "Done", "Review",
                              issues={"T-01": 9999})
        _c, out = _run_with_gh(tmp, fake)
        ls = _lines(out)
        ok = any("CANNOT VERIFY" in l and "9999" in l and "not on the board" in l
                 for l in ls)
        results.append(("(v.5) a recorded issue absent from the board is CANNOT VERIFY, "
                        "not a clean pass", ok, "\n".join(ls) or "(no INV-26 line)"))

    # --- v.6 the parent uses the same feature-phase projection as task cards.
    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "done", "Building", "Backlog")
        _c, out = _run_with_gh(tmp, fake)
        ls = _lines(out)
        ok = any("parent" in l and "#40" in l and "building" in l and "backlog" in l
                 for l in ls)
        results.append(("(v.6) the parent card disagreeing with feature phase is a violation",
                        ok, "\n".join(ls) or "(no INV-26 line)"))

    # --- v.6b source cards consume the same shared projection as parents and tasks.
    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "done", "Building", "Building",
                              source_issues=[90], source_cards={90: "Backlog"})
        _c, out = _run_with_gh(tmp, fake)
        ls = _lines(out)
        results.append(("(v.6b) a source card outside the active phase is a violation",
                        any("source" in l and "#90" in l and "building" in l and "backlog" in l
                            for l in ls), "\n".join(ls) or "(no INV-26 line)"))

    # --- v.7 gh absent contributes NOTHING. The environment is not the tree.
    with tempfile.TemporaryDirectory() as tmp:
        _inv26_fixture(tmp, "FEAT-X", "done", "Backlog", "Backlog")
        _c, out = _run_with_gh(tmp, os.path.join(tmp, "no-such-gh-binary"))
        ls = _lines(out)
        results.append(("(v.7) a gh binary that does not exist records NO INV-26 finding",
                        not ls, "\n".join(ls)))

    # --- v.8 THE CASE THE INVARIANT WAS BUILT FOR AND COULD NOT SEE.
    # T-01 done with its card still in Backlog, T-02 not started and correctly placed.
    # derive_station returns None for {done, ready}, and the old code skipped the whole
    # feature on None — so SC-05's own scenario went unreported in the ordinary window
    # between two tasks. The per-task comparison never needed the parent derivation.
    #
    # THE SECOND TASK'S CARD MOVED WITH ITS WORD (FEAT-41 T-06, D-11). It was `pending` with a
    # card at Backlog, which was CORRECT under the old exception; the not-started station is
    # `ready` now and its card belongs at Ready, so the fixture says Ready. Leaving it at
    # Backlog would have made this case pass for the wrong reason — on a second, unintended
    # violation rather than on T-01's.
    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "done", "Backlog", "Backlog",
                              second_status="ready", second_card="Ready")
        _c, out = _run_with_gh(tmp, fake)
        ls = _lines(out)
        ok = any("T-01" in l and "done" in l and "backlog" in l for l in ls)
        results.append(("(v.8) a mis-columned done card is reported even when the plan "
                        "derives NO parent station", ok,
                        "\n".join(ls) or "(no INV-26 line)"))

    # --- v.9 THE NON-VACUITY TWIN FOR v.8: every active card follows Building.
    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "done", "Building", "Building",
                              second_status="ready", second_card="Building")
        _c, out = _run_with_gh(tmp, fake)
        ls = _lines(out)
        results.append(("(v.9) the corrected twin of v.8 reports NOTHING",
                        not ls, "\n".join(ls)))

    # --- v.10 an active phase claims every card even before task-local work starts.
    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "ready", "Building", "Review",
                              second_status="ready", second_card="Done")
        _c, out = _run_with_gh(tmp, fake)
        ls = _lines(out)
        results.append(("(v.10) an all-ready plan still reports cards outside Building",
                        any("T-02" in line and "building" in line for line in ls),
                        "\n".join(ls)))
    # --- v.11/v.12 no-mirror records are outside the card-comparison invariant. Factory
    # records are already outside this board; an empty factory map cannot make a no-mirror
    # feature eligible either.
    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "building", "Building", "Building",
                              issues={},
                              factory={"repo": "org/prod", "issues": {"T-01": 7}})
        _c, out = _run_with_gh(tmp, fake)
        ls = _lines(out)
        results.append(("(v.11) a factory-published feature with no GitHub mirror is "
                        "ineligible for INV-26",
                        not ls, "\n".join(ls)))

    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "building", "Building", "Building",
                              issues={},
                              factory={"repo": "org/prod", "issues": {}})
        _c, out = _run_with_gh(tmp, fake)
        ls = _lines(out)
        results.append(("(v.12) an empty factory map does not make a no-mirror feature "
                        "eligible for INV-26",
                        not ls, "\n".join(ls)))

    # THE OK-LINE TEXT IS THE CONTRACT. T-05's approved verify matches these five with
    # `grep -qxF` — exact, whole line, after the `ok - ` prefix is stripped. Rewording one
    # breaks the gate silently, so the strings below are load-bearing and are not descriptions.

    # --- A BROKEN BOARD IS AN INVALID CONFIG (FEAT-2297). It once made load_board return None
    # and INV-26 vacuous; then INV-26 reported CANNOT RUN and the gate continued. Now the one
    # loader refuses the document, check-state reports that single config violation, and no
    # config-dependent invariant runs on top of a config it could not read — INV-26 and INV-37
    # stay silent rather than grading a board that does not validate.
    _broken = {"owner": "org", "number": 3, "station_field": "status"}
    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "done", "Backlog", "Review",
                              board_override=_broken)
        c, out, err = _run_with_gh_streams(tmp, fake)
        _tb = "Traceback" in out or "Traceback" in err
        _config = [l for l in out.splitlines() if "harness.json is invalid" in l]
        results.append(("an unusable board declaration is the config violation, with no "
                        "config-dependent invariant continuing",
                        c == 1 and not _tb and len(_config) == 1 and "board" in _config[0]
                        and not _lines(out) and "INV-37" not in out,
                        "exit=%s traceback=%s config=%r stdout_tail=%r"
                        % (c, _tb, _config, out[-300:])))

    # --- THE NULL TWIN. Load-bearing: without it the broken-board case above is satisfied by a
    # loader that refuses every board it sees, including the one shape that is a deliberate
    # declaration rather than a defect.
    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "done", "Backlog", "Review",
                              board_override=None)
        c, out = _run_with_gh(tmp, fake)
        results.append(("(v.14) an explicit null board records NOTHING — not a violation, "
                        "and no traceback",
                        not _lines(out) and "Traceback" not in out,
                        "\n".join(_lines(out)) or "(unexpected INV-26 line)"))

    # --- T-22 / D-24: THE REVIEW-PHASE WIDENING, AND THE BOUND ON IT.
    # Under D-23 a done task's sub-issue is deliberately left OPEN so it can hold its column
    # through Review. So a done task's card may read done, review OR building — but ONLY while
    # the feature's own feature.json status is Review. All four cases below exist because the
    # accept set has three members and the bound has two sides; three fixtures cannot see a
    # widening that leaked past its bound.
    #
    # THE PLAN ASKED FOR A CASE THAT CANNOT EXIST. Its wording was "the same feature at status
    # Done with the same card is still a VIOLATION". At status Done the TERMINAL EXEMPTION
    # `continue`s before the per-task comparison is ever reached (case v.3 asserts exactly that),
    # so no fixture at status Done can produce an INV-26 station finding at all. The honest test
    # of the bound is a NON-terminal status, so (v.T22b) uses Building.
    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "done", "Review", "Review",
                              feature_status="Review")
        _c, out = _run_with_gh(tmp, fake)
        ls = _lines(out)
        results.append(("(v.T22a) at status Review, a done task's card reading Review is "
                        "ACCEPTED", not ls, "\n".join(ls)))

    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "done", "Building", "Review",
                              feature_status="Review")
        _c, out = _run_with_gh(tmp, fake)
        ls = _lines(out)
        results.append(("(v.T22b) at status Review, a done task's card reading Building is "
                        "ACCEPTED", not ls, "\n".join(ls)))

    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "done", "Review", "Review",
                              feature_status="Building")
        _c, out = _run_with_gh(tmp, fake)
        ls = _lines(out)
        ok = any("FEAT-X" in l and "T-01" in l and "review" in l for l in ls)
        results.append(("(v.T22c) THE BOUND: at status Building, a done task's card reading "
                        "Review is still a VIOLATION", ok,
                        "\n".join(ls) or "(no INV-26 line)"))

    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "done", "Backlog", "Review",
                              feature_status="Review")
        _c, out = _run_with_gh(tmp, fake)
        ls = _lines(out)
        ok = any("FEAT-X" in l and "T-01" in l and "backlog" in l for l in ls)
        results.append(("(v.T22d) the widening does NOT reach Backlog: a done task's card "
                        "there is a VIOLATION even at status Review", ok,
                        "\n".join(ls) or "(no INV-26 line)"))

    # --- THE RENAMED-BOARD UNIT WAS DELETED HERE BY FEAT-41 T-11 ---------------------------
    # It declared the six columns under six DIFFERENT names and asserted INV-26 read those
    # names out of harness.json. The MANDATE removed the variability it exercised: the six
    # station names are fixed and every read lowercases them, so harness.json can only ever
    # hold those six strings and there is no rename left for a test to cover. Do not restore
    # it.
    #
    # THE RETIRED SPELLINGS ARE DESCRIBED HERE, NEVER QUOTED, and that is a rule this feature
    # learned the hard way — four times, including in the first draft of this very comment.
    # T-11's own verify greps this file for those six words and for the deleted helper's name,
    # so a comment that QUOTES what it retired is indistinguishable from the code that used
    # it, and reds the gate it was written to explain.
    #
    # IT WAS ALSO PASSING VACUOUSLY BY THE TIME IT DIED, measured rather than asserted: a
    # renamed declaration is a MAPPING, the loader refuses one, INV-26 emits CANNOT RUN, and
    # the unit's local helper filtered exactly that line out. Stop filtering CANNOT RUN and
    # all three cases go red while every case below stays green — that run is in T-11's
    # receipt. They tested the filter, not the lookup.
    #
    # The cases that DO cover the mandated vocabulary are T-04's, immediately below, and they
    # carry their own helper for the reason its comment gives.

    # --- FEAT-41 T-04: ONE CASE PER _EXPECT KEY, against the REAL declaration ------------
    # _EXPECT quantifies over three statuses, so a single fixture cannot see a key that was
    # never migrated — a `done` case is blind to a `pending` literal left behind in the `ready`
    # slot. Each key therefore gets a POSITIVE case (correctly placed card, no finding) AND a
    # NEGATIVE control (misplaced card, a finding naming the value), because a positive case
    # alone passes on a build where INV-26 reports nothing at all.
    #
    # ITS OWN HELPER, AND IT IS STRICTER THAN THE ONE IT REPLACES (FEAT-41 T-11). These cases
    # used to borrow a helper from the renamed-board unit deleted above, which filtered
    # CANNOT RUN out of the output — a filter these cases must NOT inherit. They run against
    # the REAL declaration, so CANNOT RUN here would mean the loader had rejected a legal
    # board, and filtering it would turn that into a silent pass. Measured when the unit was
    # deleted: the three renamed cases needed that filter and not one of these does.
    def _clean(out):
        return not _lines(out)

    _t04 = []

    # ready: a MIXED plan. An all-ready plan is skipped outright by the nothing-has-started
    # guard, so the ready card can only be judged beside a started one — which is also the
    # regression the guard rewrite in this task protects: were it still spelled against
    # `pending`, this fixture would stop being skipped and every all-ready feature with it.
    # ready: every card follows the feature phase, regardless of mixed task state.
    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "done", "Ready", "Ready",
                              feature_status="Ready", second_status="ready",
                              second_card="Ready")
        c, out = _run_with_gh(tmp, fake)
        _t04.append(("(v.T04-ready) active Ready cards are CLEAN",
                     _clean(out), "\n".join(_lines(out)) or "(unexpected line)"))

    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "done", "Ready", "Ready",
                              feature_status="Ready", second_status="ready",
                              second_card="Building")
        c, out = _run_with_gh(tmp, fake)
        ls = _lines(out)
        _t04.append(("(v.T04-ready-neg) a card outside the Ready phase is a VIOLATION",
                     any("T-02" in l and "ready" in l for l in ls),
                     "\n".join(ls) or "(no INV-26 line)"))

    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "building", "Building", "Building")
        c, out = _run_with_gh(tmp, fake)
        _t04.append(("(v.T04-building) a building task whose card reads Building is CLEAN",
                     _clean(out), "\n".join(_lines(out)) or "(unexpected line)"))

    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "building", "Ready", "Building")
        c, out = _run_with_gh(tmp, fake)
        ls = _lines(out)
        _t04.append(("(v.T04-building-neg) a building task whose card reads Ready is a "
                     "VIOLATION naming building",
                     any("T-01" in l and "building" in l for l in ls),
                     "\n".join(ls) or "(no INV-26 line)"))

    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "done", "Plan", "Plan",
                              feature_status="Plan")
        c, out = _run_with_gh(tmp, fake)
        _t04.append(("(v.T04-plan) active Plan cards are CLEAN",
                     _clean(out), "\n".join(_lines(out)) or "(unexpected line)"))

    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "done", "Backlog", "Plan",
                              feature_status="Plan")
        c, out = _run_with_gh(tmp, fake)
        ls = _lines(out)
        _t04.append(("(v.T04-plan-neg) a card outside the Plan phase is a VIOLATION",
                     any("T-01" in l and "plan" in l for l in ls),
                     "\n".join(ls) or "(no INV-26 line)"))

    # `pending` IS NOT A VALUE ANY MORE, AND A PLAN STILL CARRYING ONE IS NOW REPORTED.
    #
    # THIS CASE ASSERTED THE OPPOSITE AT T-04 AND WAS RIGHT TO, WHICH IS WHY IT IS REWRITTEN
    # RATHER THAN DELETED. At T-04 the per-task lookup had no key for `pending`, so the compare
    # SKIPPED it, and this case pinned that skip while pointing at check-plan-routes.py as the
    # thing that refuses the value at plan time. T-06 deletes that skip under D-11: it was the
    # fail-open direction, where an unrecognised station and an exempt one shared a code path.
    #
    # A vocabulary miss is the defect this whole feature exists to end, so it is the ONE case
    # that must not be silent. gh_board.project raises, and INV-26 reports it naming the value.
    # The plan-time refusal still exists and still runs first; this is the second half of the
    # pair, not a replacement for it.
    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "pending", "Backlog", "Review")
        c, out = _run_with_gh(tmp, fake)
        ls = [l for l in _lines(out) if "pending" in l]
        _t04.append(("(v.T06-pending) a leftover pending task IS reported by INV-26, naming the "
                     "value — the fail-open skip is gone (D-11)",
                     bool(ls), "\n".join(_lines(out)) or "(no INV-26 line at all)"))

    # THE NEGATIVE CONTROL FOR THE CASE ABOVE. Without it, "a line mentioning pending appears"
    # could be satisfied by any unrelated chatter; this proves the legal twin is silent.
    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "ready", "Ready", "Ready",
                              feature_status="Ready")
        c, out = _run_with_gh(tmp, fake)
        _t04.append(("(v.T06-pending-neg) the same fixture at a LEGAL station reports nothing",
                     _clean(out), "\n".join(_lines(out)) or "(unexpected line)"))

    # A RECORDED SUB-ISSUE THAT project DECLINES TO PLACE IS A VIOLATION, NOT A SKIP.
    # The terminal marker names no board column (D-05), so a task carrying it is absent from
    # project's mapping — and absence used to mean "no card to check", which is precisely the
    # fail-open D-11 removes. The line names the station the plan carries so the reader can see
    # WHY nothing could be placed.
    #
    # No live feature hits this today: FEAT-19 and FEAT-28 are the only ones with tasks at the
    # terminal marker and both record zero mirrored sub-issues (measured at T-04). The case is
    # here for the one that eventually does.
    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "abandoned", "Backlog", "Review")
        c, out = _run_with_gh(tmp, fake)
        ls = [l for l in _lines(out) if "T-01" in l and "abandoned" in l]
        _t04.append(("(v.T06-unplaced) a recorded sub-issue project declines to place is a "
                     "VIOLATION naming the station, not a silent skip",
                     bool(ls), "\n".join(_lines(out)) or "(no INV-26 line at all)"))

    results.extend(_t04)

    allok = True
    for name, ok, detail in results:
        print(f"{'ok' if ok else 'FAIL'} - {name}")
        if not ok and detail:
            print("      " + detail.replace("\n", "\n      "))
        allok = allok and ok
    return allok


def case_w():
    """ABANDONED: the terminal state for a feature planned and never built (2026-08-14).

    THE NON-VACUITY PAIR IS THE POINT. w.1 and w.2 differ in ONE byte-range — the status
    value — and nothing else. An abandoned feature's BRIEF is never approved BY DESIGN, so
    the exemption must silence that violation; but an exemption that silenced it for every
    feature would be the same blindness facing the other way, which w.2 is here to catch.

    FEAT-19 was the first: planned, reviewed through three engineering passes, retired
    unsigned when map #336 superseded its scope. Before this, the enum had no terminal
    state for that, and every one of the 18 features on disk was Done.
    """
    results = []

    def build(status):
        tmp = tempfile.mkdtemp()
        h = os.path.join(tmp, ".harness")
        fd = os.path.join(h, "harness", "features", "FEAT-Z")
        os.makedirs(fd, exist_ok=True)
        write_config(os.path.join(h, "harness.json"), {"github": {"sync": False}})
        with open(os.path.join(h, "team-config.yaml"), "w") as f:
            f.write("agents: {}\n")
        json.dump({"feature_id": "FEAT-Z", "branch": "b", "pr": None,
                   "review_sha": "abc1234",
                   "cycles_used": 0, "max_total_cycles": 10, "runs": []},
                  open(os.path.join(fd, "feature.json"), "w"))
        # The abandoned skip reads plan.yaml's station now (FEAT-41 T-07), so the fixture must
        # carry one — a feature.json status is no longer read by anything.
        with open(os.path.join(fd, "plan.yaml"), "w") as f:
            f.write(
                f"feature: FEAT-Z\nstatus: {str(status).lower()}\n"
                "station_only: true\ntasks: []\n")
        with open(os.path.join(fd, "BRIEF.md"), "w") as f:
            f.write("# BRIEF\n\n## Approval\n\nstatus: pending\n")
        return tmp

    def approval_lines(tmp):
        env = _root_env(tmp)
        r = subprocess.run([SCRIPT], cwd=tmp, capture_output=True, text=True, env=env)
        return [l for l in r.stdout.splitlines() if "NOT approved" in l]

    # w.1 ABANDONED: the unapproved brief must NOT be reported.
    ls = approval_lines(build("Abandoned"))
    results.append(("(w.1) an Abandoned feature's unapproved BRIEF raises NOTHING",
                    not ls, "\n".join(ls)))

    # w.2 THE TWIN: same fixture, status Plan. It MUST be reported, or w.1 proves nothing.
    ls = approval_lines(build("Plan"))
    results.append(("(w.2) the same fixture at status Plan IS reported",
                    any("FEAT-Z" in l for l in ls), "\n".join(ls) or "(no line)"))

    allok = True
    for name, ok, detail in results:
        print(f"{'ok' if ok else 'FAIL'} - {name}")
        if not ok and detail:
            print("      " + detail.replace("\n", "\n      "))
        allok = allok and ok
    return allok


_STATIONS = ["backlog", "plan", "ready", "building", "review", "done"]

# A python fake, unlike the bash one above, because routing is the property under test: it
# answers the by-issue query PER REPOSITORY, logs which repository was asked for which numbers,
# and answers a number the repository does not hold the way GitHub does — a GraphQL error and a
# non-zero exit — so a number sent to the wrong repository fails exactly as it did live (#2180).
_FLEET_FAKE = r'''#!%(python)s
import base64, json, os, re, sys
args = sys.argv[1:]
here = os.path.dirname(os.path.abspath(__file__))
world = json.load(open(os.path.join(here, "world.json")))
def flag(name):
    for i, arg in enumerate(args):
        if arg == "-F" and args[i + 1].startswith(name + "="):
            return args[i + 1].split("=", 1)[1]
if args[:2] == ["auth", "status"]:
    sys.exit(0)
if args[:1] == ["api"] and len(args) > 1 and "/contents/" in args[1]:
    m = re.fullmatch(r"repos/([^/]+/[^/]+)/contents/\.harness/harness\.json\?ref=(.+)", args[1])
    doc = world["contents"].get(m[1] + "@" + m[2]) if m else None
    if doc is None:
        print("gh: Not Found (HTTP 404)", file=sys.stderr)
        sys.exit(1)
    print(base64.b64encode(json.dumps(doc).encode()).decode())
    sys.exit(0)
if args[:2] == ["api", "graphql"] and flag("name") is not None:
    repo = flag("owner") + "/" + flag("name")
    query = [a for a in args if a.startswith("query=")][0]
    numbers = [int(n) for n in re.findall(r"i(\d+): issue\(number:", query)]
    with open(os.path.join(here, "calls.jsonl"), "a") as log:
        log.write(json.dumps({"repo": repo, "numbers": numbers}) + "\n")
    if repo in world["fail"]:
        print("gh: " + world["fail"][repo], file=sys.stderr)
        sys.exit(1)
    board = world["boards"].get(repo, {"project": 0, "cards": {}, "off_board": []})
    nodes = {}
    for n in numbers:
        if str(n) in board["cards"]:
            station = board["cards"][str(n)]
            items = [{"project": {"number": board["project"]},
                      "fieldValueByName": {"name": station} if station else None}]
        elif n in board["off_board"]:
            items = []
        else:
            print("gh: Could not resolve to an Issue with the number of %%d." %% n, file=sys.stderr)
            sys.exit(1)
        nodes["i%%d" %% n] = {"number": n, "projectItems": {"pageInfo": {"hasNextPage": False},
                                                         "nodes": items}}
    print(json.dumps({"data": {"repository": nodes}}))
    sys.exit(0)
print(json.dumps({"totalCount": 0, "items": []}))
'''


def _fleet_root(root, owner_sync=True, fleet=("org/prod", "org/broken")):
    """Owner harness.json (org/repo on project 3) and a fleet listing the bound products."""
    h = os.path.join(root, ".harness")
    os.makedirs(os.path.join(h, "factory"), exist_ok=True)
    write_config(os.path.join(h, "harness.json"), {"github": {
        "sync": owner_sync, "repo": "org/repo",
        "board": {"owner": "org", "number": 3, "station_field": "status", "stations": _STATIONS}}})
    with open(os.path.join(h, "factory", "fleet.yaml"), "w") as f:
        f.write("schema: factory-fleet/1\nrepos:\n")
        for name in fleet:
            f.write("  - name: %s\n    default_branch: main\n" % name)
        f.write("workspace_root: %s\n" % root)
    return h


def _fleet_feature(h, segment, feat, issues, parent, factory_repo=None, sources=()):
    """One building feature whose every card belongs at Building."""
    fd = os.path.join(h, segment, "features", feat)
    os.makedirs(fd, exist_ok=True)
    second = "building" if "T-02" in issues else None
    _inv26_write_plan(fd, feat, "building", "building", second, list(sources))
    doc = {"feature_id": feat, "branch": "b", "pr": None, "review_sha": "abc1234",
           "cycles_used": 0, "max_total_cycles": 10, "runs": [],
           "github": {"milestone": 1, "parent": parent, "issues": issues,
                      "source_issues": list(sources)}}
    if factory_repo:
        doc["factory"] = {"repo": factory_repo}
        doc["github"]["repo"] = factory_repo
    with open(os.path.join(fd, "feature.json"), "w") as f:
        json.dump(doc, f)


def _fleet_fake(root, boards, fail=None):
    """The fake gh plus its world: org/prod's remote harness.json binds it to project 9."""
    product = {"github": {"sync": True, "repo": "org/prod",
                          "board": {"owner": "org", "number": 9, "station_field": "status",
                                    "stations": _STATIONS}}}
    broken = dict(product, github=dict(product["github"], repo="org/broken"))
    with open(os.path.join(root, "world.json"), "w") as f:
        json.dump({"contents": {"org/prod@main": product, "org/broken@main": broken},
                   "boards": boards, "fail": fail or {}}, f)
    fake = os.path.join(root, "gh")
    with open(fake, "w") as f:
        f.write(_FLEET_FAKE % {"python": sys.executable})
    os.chmod(fake, 0o755)
    return fake


def _calls(root):
    path = os.path.join(root, "calls.jsonl")
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [json.loads(line) for line in f]


def _board(project, cards, off_board=()):
    return {"project": project, "cards": cards, "off_board": list(off_board)}


def _x_run(tmp, fake):
    """(exit, INV-26 lines, traceback seen, stderr tail) for one fixture."""
    c, out, err = _run_with_gh_streams(tmp, fake)
    lines = [l for l in out.splitlines() if "INV-26" in l]
    return c, lines, "Traceback" in out + err, err[-300:]


def _x_has(lines, *needles):
    return any(all(n in l for n in needles) for l in lines)


def _x_asked(tmp):
    """{repository: every issue number it was asked about}."""
    asked = {}
    for call in _calls(tmp):
        asked.setdefault(call["repo"], set()).update(call["numbers"])
    return asked


_PROD_OK = {"16": "Building", "17": "Building", "41": "Building", "14": "Building"}
_OWNER_OK = {"40": "Building", "41": "Building"}
_OWNER_MISPLACED = {"40": "Building", "41": "Backlog"}


def _x_bound_only(prod_cards):
    """FEAT-P bound to org/prod, its T-01 card judged against `prod_cards` on project 9."""
    with tempfile.TemporaryDirectory() as tmp:
        h = _fleet_root(tmp)
        _fleet_feature(h, "prod", "FEAT-P", {"T-01": 17}, 16, "org/prod", sources=[14])
        fake = _fleet_fake(tmp, {"org/repo": _board(3, _OWNER_OK),
                                 "org/prod": _board(9, prod_cards)})
        c, lines, tb, err = _x_run(tmp, fake)
        return lines, tb, _x_asked(tmp), err


def _x1_bound_feature_reads_its_own_repository():
    lines, tb, asked, err = _x_bound_only(_PROD_OK)
    ok = not tb and not lines and asked == {"org/prod": {14, 16, 17}}
    return ("(x.1) a bound feature's cards are read from its own repository; the owner "
            "repository is never asked for them", ok,
            "traceback=%s asked=%r lines=%r err=%r" % (tb, asked, lines, err))


def _x2_misplaced_bound_card_is_reported():
    lines, tb, _asked, err = _x_bound_only(dict(_PROD_OK, **{"17": "Backlog"}))
    ok = not tb and _x_has(lines, "FEAT-P", "T-01", "backlog")
    return ("(x.2) a misplaced bound card is a VIOLATION naming the feature, task and column "
            "found on the bound board", ok, "traceback=%s lines=%r err=%r" % (tb, lines, err))


def _x3_owner_sync_off_still_checks_bound():
    with tempfile.TemporaryDirectory() as tmp:
        h = _fleet_root(tmp, owner_sync=False)
        _fleet_feature(h, "prod", "FEAT-P", {"T-01": 17}, 16, "org/prod")
        fake = _fleet_fake(tmp, {"org/prod": _board(9, {"16": "Building", "17": "Backlog"})})
        c, lines, tb, err = _x_run(tmp, fake)
        asked = _x_asked(tmp)
    ok = not tb and _x_has(lines, "FEAT-P", "T-01", "backlog") and set(asked) == {"org/prod"}
    return ("(x.3) with owner sync off, a bound feature is still checked on its own board", ok,
            "traceback=%s lines=%r asked=%r" % (tb, lines, asked))


def _x4_mixed_features_share_a_number():
    # Both features record issue 41: each repository is asked only for its own numbers, and
    # only the bound card that is wrong ON ITS OWN BOARD is reported.
    with tempfile.TemporaryDirectory() as tmp:
        h = _fleet_root(tmp)
        _fleet_feature(h, "harness", "FEAT-O", {"T-01": 41}, 40)
        _fleet_feature(h, "prod", "FEAT-P", {"T-01": 41, "T-02": 17}, 16, "org/prod")
        prod = {"16": "Building", "17": "Building", "41": "Review"}
        fake = _fleet_fake(tmp, {"org/repo": _board(3, _OWNER_OK), "org/prod": _board(9, prod)})
        c, lines, tb, err = _x_run(tmp, fake)
        asked = _x_asked(tmp)
    ok = (not tb and asked == {"org/repo": {40, 41}, "org/prod": {16, 17, 41}}
          and _x_has(lines, "FEAT-P", "T-01", "review") and not _x_has(lines, "FEAT-O"))
    return ("(x.4) mixed owner and bound features: each repository is asked only for its own "
            "numbers and each feature is judged on its own board", ok,
            "traceback=%s asked=%r lines=%r" % (tb, asked, lines))


def _x5_failed_read_is_cannot_verify():
    with tempfile.TemporaryDirectory() as tmp:
        h = _fleet_root(tmp)
        _fleet_feature(h, "harness", "FEAT-O", {"T-01": 41}, 40)
        _fleet_feature(h, "broken", "FEAT-B", {"T-01": 17}, 16, "org/broken")
        fail = {"org/broken": "Could not resolve to an Issue with the number of 17."}
        fake = _fleet_fake(tmp, {"org/repo": _board(3, _OWNER_MISPLACED)}, fail=fail)
        c, lines, tb, err = _x_run(tmp, fake)
    ok = (not tb and c == 1 and _x_has(lines, "CANNOT VERIFY", "FEAT-B", "Could not resolve")
          and _x_has(lines, "FEAT-O", "T-01", "backlog"))
    return ("(x.5) a failed board read is CANNOT VERIFY naming the feature and the error, and "
            "the other feature is still compared", ok,
            "exit=%s traceback=%s lines=%r err=%r" % (c, tb, lines, err))


def _x6_unresolvable_binding_never_falls_back():
    with tempfile.TemporaryDirectory() as tmp:
        h = _fleet_root(tmp, fleet=("org/prod",))
        _fleet_feature(h, "harness", "FEAT-O", {"T-01": 41}, 40)
        _fleet_feature(h, "gone", "FEAT-M", {"T-01": 17}, 16, "org/gone")
        fake = _fleet_fake(tmp, {"org/repo": _board(3, _OWNER_MISPLACED)})
        c, lines, tb, err = _x_run(tmp, fake)
        asked = _x_asked(tmp)
    ok = (not tb and _x_has(lines, "CANNOT VERIFY", "FEAT-M", "org/gone")
          and _x_has(lines, "FEAT-O", "T-01", "backlog") and asked == {"org/repo": {40, 41}})
    return ("(x.6) an unresolvable binding is CANNOT VERIFY for that feature alone, never an "
            "owner-board fallback", ok,
            "traceback=%s lines=%r asked=%r err=%r" % (tb, lines, asked, err))


def case_x():
    """FLEET ROUTING (#2180): INV-26 reads each feature's cards from its own binding.

    THE LIVE FAILURE IS REPRODUCED, NOT PARAPHRASED. The bound feature's numbers (16, 17) exist
    only in org/prod. The owner repository answers them the way GitHub answered for Kaya: a
    GraphQL "Could not resolve to an Issue" and a non-zero exit. Before the fix, that error
    escaped INV-26 and aborted the whole checker.
    """
    scenarios = (_x1_bound_feature_reads_its_own_repository,
                 _x2_misplaced_bound_card_is_reported,
                 _x3_owner_sync_off_still_checks_bound,
                 _x4_mixed_features_share_a_number,
                 _x5_failed_read_is_cannot_verify,
                 _x6_unresolvable_binding_never_falls_back)
    allok = True
    for name, ok, detail in (scenario() for scenario in scenarios):
        print(f"{'ok' if ok else 'FAIL'} - {name}")
        if not ok:
            print("      " + detail.replace("\n", "\n      "))
        allok = allok and ok
    return allok


def _board_calls(root):
    """The stub gh's logged calls that read the board (anything but `auth status`)."""
    path = os.path.join(root, "gh-calls.log")
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [l for l in f.read().splitlines() if l and not l.startswith("auth status")]


def _window(task_card, parent_card, land=False):
    """INV-26 lines and board calls for FEAT-X at done; `land` commits it on main (shipped)."""
    with tempfile.TemporaryDirectory() as tmp:
        fake = _inv26_fixture(tmp, "FEAT-X", "done", task_card, parent_card,
                              feature_status="Done")
        if land:
            land_on_main(tmp)
        _c, out = _run_with_gh(tmp, fake)
        return [l for l in out.splitlines() if "INV-26" in l], _board_calls(tmp)


def _clean_after_board_read(ls, calls):
    return not ls and bool(calls)


def _backlog_reported(ls, calls):
    return bool(calls) and any("FEAT-X" in l and "backlog" in l for l in ls)


def _not_examined(ls, calls):
    return not ls and not calls


_WINDOW_CASES = (
    ("(window) a PR-window feature with cards at review gives no INV-26 finding, and its "
     "board was read", ("Review", "Review"), _clean_after_board_read),
    ("(window) a PR-window feature with the task card at building gives no INV-26 finding, "
     "and its board was read", ("Building", "Review"), _clean_after_board_read),
    ("(window) a PR-window feature with cards at done gives no INV-26 finding, and its board "
     "was read", ("Done", "Done"), _clean_after_board_read),
    ("(window) a PR-window feature with one card at backlog is a finding naming the feature",
     ("Backlog", "Review"), _backlog_reported),
    ("(window) a landed done feature gives no INV-26 line and no board read",
     ("Backlog", "Backlog", True), _not_examined),
)


def case_window():
    """SC-10: INV-26 during the PR window (DEC-262). A feature at done whose default branch
    does not read done yet has not shipped: its board is read and checked as at review, and a
    card already at done is accepted too. A landed done feature is not examined at all."""
    allok = True
    for name, args, holds in _WINDOW_CASES:
        ls, calls = _window(*args)
        ok = holds(ls, calls)
        print(f"{'ok' if ok else 'FAIL'} - {name}")
        if not ok:
            print("      " + "\n      ".join(ls) + f" board calls: {calls}")
        allok = allok and ok
    return allok


def main():
    results = []
    results.append(case_v())
    results.append(case_w())
    results.append(case_x())
    results.append(case_window())
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
