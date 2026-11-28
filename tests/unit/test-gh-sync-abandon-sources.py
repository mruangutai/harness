#!/usr/bin/env python3
"""Unit floor for `gh-sync.py abandon --close-sources` (BUG-2161 T-01).

Drives the REAL planner (`_abandon_plan`), executor (`_apply_abandon_plan`) and `cmd_abandon`
in-process. Every external write is intercepted at the module's own seams — `gh_try`, `_place`,
`ensure_labels`, `_record_station`, FEAT-2643's `_require_feature_branch`,
`_commit_feature_records`, `_discard_target`, `_discard_worktree`, and FEAT-2641's `_clean_before_discard` —
and appended to ONE ordered event list, so a case asserts what was written, in what order, with
which arguments. No corpus lookup is modelled: confirmation, not discovery, is the guard
(BUG-2161 D-01).

python3 stdlib only. gh-sync.py loads through unit_support.load_script.
End-to-end subprocess coverage with the fake gh lives in tests/integration/test-gh-sync-abandon.py.

    ./test-gh-sync-abandon-sources.py    -> exit 0 all pass, 1 otherwise
"""
from unit_support import load_script

import contextlib
import io
import json
import os
import re
import shlex
import sys
import tempfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
BIN = ROOT / ".claude" / "skills" / "harness" / "bin"
sys.path.insert(0, str(BIN))

gh_sync = load_script("gh-sync.py")

failures = []
REPO = "implentio/fake"
BOARD = {"intercepted": "every card write goes through the patched _place"}


def check(name, ok, detail=""):
    print("PASS" if ok else "FAIL", name, detail if not ok else "")
    if not ok:
        failures.append(name)


def feat_dir(tmp, name):
    d = os.path.join(tmp, ".harness", "harness", "features", name)
    os.makedirs(d, exist_ok=True)
    return d


def write_plan(d, name, station="building", sources=()):
    with open(os.path.join(d, "plan.yaml"), "w", encoding="utf-8") as f:
        f.write(f"schema: plan/1\nfeature: {name}\nstatus: {station}\n"
                f"source_issues: [{', '.join(str(n) for n in sources)}]\n"
                "station_only: true\ntasks: []\n")


def write_feature(d, name, github):
    doc = {"feature_id": name, "branch": "none", "pr": None, "review_sha": "none",
           "cycles_used": 0, "max_total_cycles": 1, "runs": [], "github": github}
    with open(os.path.join(d, "feature.json"), "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2)


def opened_github(mirror=()):
    """A signed, opened record (FEAT-2643 D-06: the post-signature path)."""
    return {"milestone": 7, "parent": 40, "attached": ["T-01"], "issues": {"T-01": 41},
            "source_issues": list(mirror), "build_entry": "opened"}


def unopened_github(mirror=()):
    """A signed record whose open failed: nothing on GitHub, still post-signature."""
    return {"milestone": None, "parent": None, "attached": [], "issues": {},
            "source_issues": list(mirror), "build_entry": "recovery-required"}


def unsigned_github(mirror=(), parent=40):
    """A record with no Build-entry receipt: the pre-signature path."""
    return {"milestone": 7 if parent else None, "parent": parent,
            "attached": ["T-01"] if parent else [], "issues": {"T-01": 41} if parent else {},
            "source_issues": list(mirror)}


def reason_file(tmp):
    p = os.path.join(tmp, "reason.txt")
    open(p, "w", encoding="utf-8").write("the operator's signed reason")
    return p


class Seams:
    """Replace the module's external seams with recorders; restore on exit.

    `fail` is a list of substrings: a `gh_try` call whose joined argv contains one returns
    (False, 'boom'), so a write failure is observable without a subprocess."""

    NAMES = ("gh_try", "_place", "ensure_labels", "_record_station", "_clean_before_discard",
             "_require_feature_branch", "_commit_feature_records", "_discard_target",
             "_discard_worktree")

    def __init__(self, fail=(), station_ok=True):
        self.events = []
        self.fail = list(fail)
        self.station_ok = station_ok

    def __enter__(self):
        self._saved = {n: getattr(gh_sync, n) for n in self.NAMES}

        def gh_try(args):
            self.events.append(("gh", list(args)))
            if any(s in " ".join(args) for s in self.fail):
                return (False, "boom")
            return (True, "")

        gh_sync.gh_try = gh_try
        gh_sync._place = lambda board, repo, num, station, **kw: (
            self.events.append(("place", num, station)) or True)
        gh_sync.ensure_labels = lambda repo, labels: self.events.append(("labels", sorted(labels)))
        gh_sync._record_station = lambda d, station: (
            self.events.append(("station", station)) or self.station_ok)
        gh_sync._clean_before_discard = lambda d, target, uncommitted: self.events.append(
            ("clean", target[1]))
        gh_sync._require_feature_branch = lambda d, verb: self.events.append(("branch", verb))
        gh_sync._commit_feature_records = lambda d, names, message: self.events.append(
            ("commit", list(names)))
        gh_sync._discard_target = lambda d: (("harness", "FEAT-X", "/wt", "feat/FEAT-X"), None)
        gh_sync._discard_worktree = lambda target, uncommitted, dry_run: (
            self.events.append(("discard", dry_run)) or 0)
        return self

    def __exit__(self, *exc):
        for n, fn in self._saved.items():
            setattr(gh_sync, n, fn)
        return False

    # --- views over the ordered event list -------------------------------------------------
    def gh(self):
        return [e[1] for e in self.events if e[0] == "gh"]

    def targets(self, verb):
        """Issue numbers a `gh issue <verb>` / close PATCH was made against."""
        out = []
        for args in self.gh():
            if verb == "close" and args[:3] == ["api", "-X", "PATCH"] and "state=closed" in args \
                    and "/issues/" in args[3]:
                out.append(int(args[3].rsplit("/", 1)[1]))
            elif verb in ("comment", "edit") and args[:2] == ["issue", verb]:
                out.append(int(args[2]))
        return out

    def index(self, pred):
        return next((i for i, e in enumerate(self.events) if pred(e)), None)

    def writes(self):
        return [e for e in self.events if e[0] in ("place", "station")] + [
            ("gh", a) for a in self.gh()]


def call_abandon(d, reason, **kw):
    """cmd_abandon with stdout/stderr captured. Returns (out, err, exit_code, TypeError-or-None).

    TypeError is reported separately so an UNSUPPORTED OPTION (the pre-change shape of a
    `close_sources=` call) is never confused with missing source/unopened behaviour."""
    out, err = io.StringIO(), io.StringIO()
    code, type_error = None, None
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            gh_sync.cmd_abandon(d, REPO, BOARD, reason, **kw)
        except SystemExit as e:
            code = e.code
        except TypeError as e:
            type_error = e
    return out.getvalue(), err.getvalue(), code, type_error


def legacy(s):
    """The events minus FEAT-2643's branch, commit and discard seams, which the D-06 cases
    below assert directly; the BUG-2161 cases keep their original expected lists."""
    return [e for e in s.events if e[0] not in ("branch", "commit", "discard")]


def opt_note(type_error):
    return f"UNSUPPORTED-OPTION: {type_error}" if type_error else ""


# --- planner ------------------------------------------------------------------------------------
REC = {"milestone": 7, "parent": 40, "attached": ["T-01"], "issues": {"T-01": 41},
       "source_issues": [], "build_entry": None}

base_plan = gh_sync._abandon_plan(REC)
try:
    with_sources = gh_sync._abandon_plan(REC, [51, 52])
    planner_err = None
except TypeError as e:
    with_sources, planner_err = [], e
src_lines = [line for kind, num, line in with_sources if num in (51, 52)]
check("AS-01 planner: opted-in sources join the SAME plan list, a comment and a close line each; "
      "the default plan has no source entry",
      len(src_lines) == 4 and not any(n in (51, 52) for _k, n, _l in base_plan)
      and [e for e in with_sources if e[1] not in (51, 52)] == base_plan,
      opt_note(planner_err) or repr(with_sources))
check("AS-02 planner: each source close line names not_planned, abandoned and the backlog",
      [n for kind, n, _l in with_sources if kind == "source"] == [51, 52]
      and all(all(w in line for w in ("not_planned", "abandoned", "backlog"))
              for kind, num, line in with_sources if kind == "source"),
      opt_note(planner_err) or repr(with_sources))

# A source that IS a task issue still gets the reason once but closes once; one that IS the
# parent is already commented and closed as the parent.
try:
    overlap = gh_sync._abandon_plan(REC, [40, 41, 51])
except TypeError as e:
    overlap = []
check("AS-03 planner: a source that is a task issue gets its own reason comment and is closed "
      "once; a source that is the parent is not planned twice",
      [(k, n) for k, n, _l in overlap if k in ("source", "source_comment")]
      == [("source_comment", 41), ("source_comment", 51), ("source", 51)]
      and sum(1 for k, n, _l in overlap if n == 41 and k == "issue") == 1
      and sum(1 for _k, n, _l in overlap if n == 40) == 2,
      repr(overlap))

# --- executor: the same list the dry run printed is the list applied -----------------------------
with tempfile.TemporaryDirectory() as tmp:
    reason = reason_file(tmp)
    with Seams() as s:
        try:
            plan = gh_sync._abandon_plan(REC, [51, 52])
            gh_sync._apply_abandon_plan(plan, REC, REPO, reason, lambda n, w: s.events.append(
                ("close", n, w)), [])
            exec_err = None
        except TypeError as e:
            exec_err = e
    comments = [a for a in s.gh() if a[:2] == ["issue", "comment"]]
    check("AS-04 executor: every comment, parent and both sources, passes the unchanged original "
          "reason-file argument",
          [int(a[2]) for a in comments] == [40, 51, 52]
          and all(a[-2:] == ["--body-file", reason] for a in comments),
          opt_note(exec_err) or repr(comments))
    check("AS-05 executor: sources close with the target label 'source', in plan order",
          [e for e in s.events if e[0] == "close"]
          == [("close", 41, "issue"), ("close", 40, "parent"), ("close", 51, "source"),
              ("close", 52, "source")],
          opt_note(exec_err) or repr(s.events))

# --- cmd_abandon: dry run -------------------------------------------------------------------------
with tempfile.TemporaryDirectory() as tmp:
    d = feat_dir(tmp, "FEAT-9201-dry")
    write_plan(d, "FEAT-9201-dry", sources=[51, 52])
    write_feature(d, "FEAT-9201-dry", opened_github())
    reason = reason_file(tmp)
    with Seams() as s:
        out, err, code, te = call_abandon(d, reason, yes=False, close_sources=True)
    check("AS-06 dry run with --close-sources lists both sources and writes nothing",
          te is None and "source #51" in out and "source #52" in out
          and "would ensure the abandoned label exists" in out
          and s.writes() == [] and ("station", "abandoned") not in s.events,
          opt_note(te) or out + repr(s.events))

# --- cmd_abandon: the flag decides, and a positive pairs every absence ----------------------------
for label, kw, expect_sources in (
        ("--yes without --close-sources", {"yes": True}, False),
        ("--yes with --close-sources", {"yes": True, "close_sources": True}, True)):
    with tempfile.TemporaryDirectory() as tmp:
        d = feat_dir(tmp, "FEAT-9202-flags")
        write_plan(d, "FEAT-9202-flags", sources=[51, 52])
        write_feature(d, "FEAT-9202-flags", opened_github())
        reason = reason_file(tmp)
        with Seams() as s:
            out, err, code, te = call_abandon(d, reason, **kw)
        closed = s.targets("close")
        if expect_sources:
            check(f"AS-07 {label}: both sources closed, commented and labelled with the original "
                  "reason-file argument",
                  te is None and {51, 52} <= set(closed)
                  and s.targets("comment").count(51) == 1 and s.targets("edit").count(52) == 1
                  and [a for a in s.gh() if a[:3] == ["issue", "comment", "51"]][0][-2:]
                  == ["--body-file", reason], opt_note(te) or repr(s.gh()))
            check("AS-08 close-sources: each source's backlog write follows its own close",
                  all(s.index(lambda e, n=n: e == ("place", n, "backlog")) is not None
                      and s.index(lambda e, n=n: e[0] == "gh" and f"issues/{n}" in " ".join(e[1])
                                  and "state=closed" in e[1])
                      < s.index(lambda e, n=n: e == ("place", n, "backlog")) for n in (51, 52)),
                  repr(s.events))
        else:
            check(f"AS-09 {label}: ZERO source comment, close, label or board write, while the "
                  "parent and task ARE disposed",
                  te is None and {40, 41} <= set(closed) and not ({51, 52} & set(closed))
                  and not ({51, 52} & set(s.targets("comment")))
                  and not ({51, 52} & set(s.targets("edit")))
                  and not any(e[0] == "place" and e[1] in (51, 52) for e in s.events),
                  opt_note(te) or repr(s.events))

# --- GC-01: a plan.yaml source that is ALSO the task issue or the parent gets ZERO writes without
# --- --close-sources, whatever else it is recorded as; the rest of the feature is still disposed --
def touches(s, n):
    """True when ANY intercepted write names issue #n: a gh call, or a board placement."""
    pat = re.compile(r"\bissues/%d\b" % n)
    for e in s.events:
        if e[0] == "place" and e[1] == n:
            return True
        if e[0] == "gh" and ((e[1][:2] in (["issue", "comment"], ["issue", "edit"])
                              and e[1][2] == str(n)) or any(pat.search(a) for a in e[1])):
            return True
    return False


for alias_label, alias, other in (("source/task alias", 41, 40), ("source/parent alias", 40, 41)):
    for run_label, kw in (("--yes", {"yes": True}), ("dry run", {"yes": False})):
        with tempfile.TemporaryDirectory() as tmp:
            d = feat_dir(tmp, "FEAT-9220-alias")
            write_plan(d, "FEAT-9220-alias", sources=[alias, 52])
            write_feature(d, "FEAT-9220-alias", opened_github())
            reason = reason_file(tmp)
            with Seams() as s:
                out, err, code, te = call_abandon(d, reason, **kw)
        gap = [l for l in out.splitlines() if f"#{alias}" in l and "--close-sources" in l
               and not l.startswith("gh-sync: would ")]
        check(f"GC-01 {alias_label}, {run_label}, no --close-sources: ZERO writes name #{alias}, "
              "and the skip is reported as a gap naming the flag",
              te is None and not touches(s, alias) and not touches(s, 52) and len(gap) == 1,
              opt_note(te) or out + repr(s.events))
        if kw["yes"]:
            check(f"GC-01 {alias_label}, --yes: the non-aliased entry #{other} IS still disposed "
                  "and the station is recorded",
                  other in s.targets("close") and ("station", "abandoned") in s.events,
                  repr(s.events))

    with tempfile.TemporaryDirectory() as tmp:
        d = feat_dir(tmp, "FEAT-9221-alias-pos")
        write_plan(d, "FEAT-9221-alias-pos", sources=[alias, 52])
        write_feature(d, "FEAT-9221-alias-pos", opened_github())
        reason = reason_file(tmp)
        with Seams() as s:
            out, err, code, te = call_abandon(d, reason, yes=True, close_sources=True)
    check(f"GC-01 {alias_label}, --close-sources --yes: #{alias} is commented once, closed once "
          "and reseated once, and no gap is reported",
          te is None and s.targets("comment").count(alias) == 1
          and s.targets("close").count(alias) == 1
          and s.events.count(("place", alias, "backlog")) == 1
          and not any(f"#{alias}" in l and "--close-sources" in l for l in out.splitlines()),
          opt_note(te) or repr(s.events))

# --- F1: a refused station write must not commit the record ---------------------------------------
for label, station_ok, plan_station, commits in (
        ("station write refused", False, "building", False),
        ("station write recorded", True, "building", True),
        ("station already abandoned", False, "abandoned", True)):
    with tempfile.TemporaryDirectory() as tmp:
        d = feat_dir(tmp, "FEAT-9222-commit")
        write_plan(d, "FEAT-9222-commit", station=plan_station)
        write_feature(d, "FEAT-9222-commit", unopened_github())
        reason = reason_file(tmp)
        with Seams(station_ok=station_ok) as s:
            out, err, code, te = call_abandon(d, reason, yes=True)
    check(f"F1 {label}: plan.yaml committed = {commits}, nothing cleaned" + ("" if commits else
          ", and the gap is reported"),
          te is None and (("commit", ["plan.yaml"]) in s.events) == commits
          and "clean" not in [e[0] for e in s.events]
          and (commits or "the station was not recorded abandoned" in out),
          opt_note(te) or out + repr(s.events))

# --- a second ACTIVE feature citing the same source does not change the target set ----------------
with tempfile.TemporaryDirectory() as tmp:
    d = feat_dir(tmp, "FEAT-9203-mine")
    write_plan(d, "FEAT-9203-mine", sources=[51, 52])
    write_feature(d, "FEAT-9203-mine", opened_github(mirror=[51, 52]))
    other = feat_dir(tmp, "FEAT-9204-other-active")
    write_plan(other, "FEAT-9204-other-active", sources=[52, 77])
    write_feature(other, "FEAT-9204-other-active", opened_github(mirror=[52, 77]))
    mine_plan = open(os.path.join(d, "plan.yaml"), "rb").read()
    mine_json = open(os.path.join(d, "feature.json"), "rb").read()
    other_before = (open(os.path.join(other, "plan.yaml"), "rb").read(),
                    open(os.path.join(other, "feature.json"), "rb").read())
    reason = reason_file(tmp)
    with Seams() as s:
        out, err, code, te = call_abandon(d, reason, yes=True, close_sources=True)
    sources_closed = {n for n in s.targets("close") if n not in (40, 41)}
    check("AS-10 a source cited by another active feature is still disposed, and only THIS "
          "plan's sources are targeted — never the other feature's #77",
          te is None and sources_closed == {51, 52} and 77 not in s.targets("comment")
          and not any(e[0] == "place" and e[1] == 77 for e in s.events),
          opt_note(te) or repr(sorted(sources_closed)))
    check("AS-11 neither feature's plan.yaml source list nor feature.json mirror is mutated",
          open(os.path.join(d, "plan.yaml"), "rb").read() == mine_plan
          and open(os.path.join(d, "feature.json"), "rb").read() == mine_json
          and (open(os.path.join(other, "plan.yaml"), "rb").read(),
               open(os.path.join(other, "feature.json"), "rb").read()) == other_before,
          "bytes differ")

# --- plan.yaml is authoritative over a stale mirror ----------------------------------------------
with tempfile.TemporaryDirectory() as tmp:
    d = feat_dir(tmp, "FEAT-9205-stale")
    write_plan(d, "FEAT-9205-stale", sources=[51])
    write_feature(d, "FEAT-9205-stale", opened_github(mirror=[99]))
    reason = reason_file(tmp)
    with Seams() as s:
        out, err, code, te = call_abandon(d, reason, yes=True, close_sources=True)
    check("AS-12 plan.yaml's source list wins over a stale feature.json mirror",
          te is None and 51 in s.targets("close") and 99 not in s.targets("close")
          and 99 not in s.targets("comment"), opt_note(te) or repr(s.gh()))

# --- unopened record ------------------------------------------------------------------------------
with tempfile.TemporaryDirectory() as tmp:
    d = feat_dir(tmp, "FEAT-9206-unopened")
    write_plan(d, "FEAT-9206-unopened", sources=[])
    write_feature(d, "FEAT-9206-unopened", unopened_github())
    reason = reason_file(tmp)
    with Seams() as s:
        out, err, code, te = call_abandon(d, reason, yes=True)
    check("AS-13 unopened, no sources, --yes: no SKIP; records abandoned THEN commits plan.yaml, "
          "with no remote write and no label creation",
          te is None and code is None and "SKIP" not in out
          and legacy(s) == [("station", "abandoned")]
          and s.events[-1] == ("commit", ["plan.yaml"]),
          opt_note(te) or f"code={code} out={out!r} events={s.events}")

with tempfile.TemporaryDirectory() as tmp:
    d = feat_dir(tmp, "FEAT-9207-unopened-src")
    write_plan(d, "FEAT-9207-unopened-src", sources=[51, 52])
    write_feature(d, "FEAT-9207-unopened-src", unopened_github())
    reason = reason_file(tmp)
    with Seams() as s:
        out, err, code, te = call_abandon(d, reason, yes=True, close_sources=True)
    check("AS-14 unopened with plan-only sources: both disposed, then station, then commit",
          te is None and {51, 52} <= set(s.targets("close"))
          and s.index(lambda e: e == ("station", "abandoned")) is not None
          and s.index(lambda e: e == ("station", "abandoned"))
          < s.index(lambda e: e == ("commit", ["plan.yaml"]))
          and s.index(lambda e: e[0] == "gh" and "issues/52" in " ".join(e[1])
                      and "state=closed" in e[1]) < s.index(lambda e: e[0] == "station"),
          opt_note(te) or repr(s.events))

# --- already abandoned ------------------------------------------------------------------------------
with tempfile.TemporaryDirectory() as tmp:
    d = feat_dir(tmp, "FEAT-9208-reentry")
    write_plan(d, "FEAT-9208-reentry", station="abandoned", sources=[51])
    write_feature(d, "FEAT-9208-reentry", unopened_github())
    reason = reason_file(tmp)
    with Seams() as s:
        out, err, code, te = call_abandon(d, reason, yes=True, close_sources=True)
    check("AS-15 re-entry at abandoned: the station is NOT rewritten, the source IS disposed, "
          "and plan.yaml is still committed",
          te is None and ("station", "abandoned") not in s.events
          and 51 in s.targets("close") and ("commit", ["plan.yaml"]) in s.events,
          opt_note(te) or repr(s.events))

# --- failure continuation -------------------------------------------------------------------------
with tempfile.TemporaryDirectory() as tmp:
    d = feat_dir(tmp, "FEAT-9209-fail")
    write_plan(d, "FEAT-9209-fail", sources=[51, 52])
    write_feature(d, "FEAT-9209-fail", unopened_github())
    reason = reason_file(tmp)
    with Seams(fail=["issues/51 "]) as s:
        out, err, code, te = call_abandon(d, reason, yes=True, close_sources=True)
    check("AS-16 a failed source close is reported and never stops the next source or the "
          "station and commit",
          te is None and "could not close source #51" in err and "#51 did not close" in out
          and 52 in s.targets("close") and ("place", 52, "backlog") in s.events
          and ("place", 51, "backlog") not in s.events
          and legacy(s)[-1] == ("station", "abandoned")
          and s.events[-1] == ("commit", ["plan.yaml"]),
          opt_note(te) or f"err={err!r} out={out!r}")

with tempfile.TemporaryDirectory() as tmp:
    d = feat_dir(tmp, "FEAT-9210-fail2")
    write_plan(d, "FEAT-9210-fail2", sources=[51, 52])
    write_feature(d, "FEAT-9210-fail2", unopened_github())
    reason = reason_file(tmp)
    with Seams(fail=["issue comment 51", "issue edit 51 "]) as s:
        out, err, code, te = call_abandon(d, reason, yes=True, close_sources=True)
    check("AS-17 a failed source comment and label are each named, and the card is still "
          "reseated and the later source disposed",
          te is None and "reason not posted on source #51" in err
          and "#51 closed but not labelled" in err and ("place", 51, "backlog") in s.events
          and 52 in s.targets("edit") and ("station", "abandoned") in s.events,
          opt_note(te) or f"err={err!r}")

# --- reporter honesty: sources received the reason although no parent is recorded -------------------
with tempfile.TemporaryDirectory() as tmp:
    d = feat_dir(tmp, "FEAT-9211-report")
    write_plan(d, "FEAT-9211-report", sources=[51])
    write_feature(d, "FEAT-9211-report", unopened_github())
    reason = reason_file(tmp)
    with Seams() as s:
        out, err, code, te = call_abandon(d, reason, yes=True, close_sources=True)
    check("AS-18 the reporters say 'reason posted on source #51' and never claim the reason went "
          "unposted when a source received it",
          te is None and "reason posted on source #51" in out
          and "reason not posted" not in out, opt_note(te) or out)

with tempfile.TemporaryDirectory() as tmp:
    d = feat_dir(tmp, "FEAT-9212-report-none")
    write_plan(d, "FEAT-9212-report-none", sources=[])
    write_feature(d, "FEAT-9212-report-none", unopened_github())
    reason = reason_file(tmp)
    with Seams() as s:
        out, err, code, te = call_abandon(d, reason, yes=True)
    check("AS-19 with no comment target at all, the gap line still says the reason was not posted",
          te is None and "no parent recorded — reason not posted" in out, opt_note(te) or out)

# --- direct callers keep the old signature -----------------------------------------------------------
with tempfile.TemporaryDirectory() as tmp:
    d = feat_dir(tmp, "FEAT-9213-legacy")
    write_plan(d, "FEAT-9213-legacy", sources=[51])
    write_feature(d, "FEAT-9213-legacy", opened_github())
    reason = reason_file(tmp)
    with Seams() as s:
        out, err, code, te = call_abandon(d, reason, yes=True)
    check("AS-20 an existing direct caller (no close_sources argument) still disposes parent and "
          "task and touches no source",
          te is None and {40, 41} <= set(s.targets("close")) and 51 not in s.targets("close"),
          repr(s.events))


def kinds(s):
    return [e[0] for e in s.events]


# --- FEAT-2643 D-06: the post-signature tail, and the pre-signature discard -----------------------
with tempfile.TemporaryDirectory() as tmp:
    d = feat_dir(tmp, "FEAT-2643-signed")
    write_plan(d, "FEAT-2643-signed")
    write_feature(d, "FEAT-2643-signed", opened_github())
    with Seams() as s:
        call_abandon(d, reason_file(tmp), yes=True)
    check("D-06 signed --yes: the events end with the station, then the plan.yaml commit; "
          "nothing is cleaned (the post-merge sweep cleans, DEC-263)",
          kinds(s)[-2:] == ["station", "commit"]
          and s.events[-1] == ("commit", ["plan.yaml"]) and "clean" not in kinds(s),
          repr(s.events))
    with Seams(station_ok=False) as s:
        call_abandon(d, reason_file(tmp), yes=True)
    check("D-06 signed --yes, station refused: no commit event", "commit" not in kinds(s),
          repr(s.events))

with tempfile.TemporaryDirectory() as tmp:
    d = feat_dir(tmp, "FEAT-2643-unsigned")
    write_plan(d, "FEAT-2643-unsigned", sources=[51])
    write_feature(d, "FEAT-2643-unsigned", unsigned_github())
    with Seams() as s:
        out, err, code, te = call_abandon(d, reason_file(tmp), yes=True, close_sources=True)
    k = kinds(s)
    gh_at = [i for i, x in enumerate(k) if x == "gh"]
    check("D-06 unsigned --yes --close-sources: branch check, discard dry run, GitHub writes, "
          "the working-file cleanup, then one discard; no station or commit",
          code == 0 and k[0] == "branch" and s.events[1] == ("discard", True)
          and gh_at and gh_at[0] > 1 and s.events[-2:] == [("clean", "FEAT-X"), ("discard", False)]
          and k.count("discard") == 2 and k.count("clean") == 1
          and not {"station", "commit"} & set(k),
          f"code={code} {s.events!r} {out}{err}")

with tempfile.TemporaryDirectory() as tmp:
    d = feat_dir(tmp, "FEAT-2643-unsigned-silent")
    write_plan(d, "FEAT-2643-unsigned-silent")
    write_feature(d, "FEAT-2643-unsigned-silent", unsigned_github(parent=None))
    with Seams() as s:
        out, err, code, te = call_abandon(d, reason_file(tmp), yes=True)
    check("D-06 unsigned --yes with no reason comment planned: no discard, no gh event, exit 1",
          code == 1 and not {"discard", "gh", "clean"} & set(kinds(s)),
          f"code={code} {s.events!r}")

for label, fail in (("comment", "issue comment"), ("source close", "issues/51")):
    with tempfile.TemporaryDirectory() as tmp:
        d = feat_dir(tmp, "FEAT-2643-unsigned-fails")
        write_plan(d, "FEAT-2643-unsigned-fails", sources=[51])
        write_feature(d, "FEAT-2643-unsigned-fails", unsigned_github())
        with Seams(fail=[fail]) as s:
            out, err, code, te = call_abandon(d, reason_file(tmp), yes=True, close_sources=True)
        check(f"D-06 unsigned --yes, {label} fails: the dry-run discard only, no cleanup, and "
              "exit 1",
              code == 1 and [e for e in s.events if e[0] == "discard"] == [("discard", True)]
              and "clean" not in kinds(s),
              f"code={code} {s.events!r} {out}")


# --- DEC-263: _clean_before_discard exits 4 on a failed cleanup and keeps the worktree ------------
def call_in(fn, *args):
    out, err = io.StringIO(), io.StringIO()
    code = None
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            fn(*args)
        except SystemExit as e:
            code = e.code
    return out.getvalue(), err.getvalue(), code


def probe_dir(tmp, notes=()):
    d = feat_dir(tmp, "FEAT-0-probe")
    write_plan(d, "FEAT-0-probe")
    write_feature(d, "FEAT-0-probe", unsigned_github())
    if notes:
        doc = json.loads(Path(d, "feature.json").read_text(encoding="utf-8"))
        doc["project_notes"] = list(notes)
        Path(d, "feature.json").write_text(json.dumps(doc, indent=2), encoding="utf-8")
    return d


def failing_clean(exc, emitted=None):
    def fake(feature_dir, owner_root, dry_run=False, emit=print):
        if emitted:
            emit(f"removed {emitted}")
        raise exc
    return fake


TARGET = ("harness", "FEAT-0-probe", "/wt/FEAT-0-probe", "feat/FEAT-0-probe")
DISCARD = ("discard --repo harness --id FEAT-0-probe --expect-worktree /wt/FEAT-0-probe "
           "--expect-branch feat/FEAT-0-probe")
WF = gh_sync.working_files
for label, fake, removed in (
        ("OSError after one removal", failing_clean(OSError("disk gone"), "/tmp/a"), "/tmp/a"),
        ("WorkingFilesError", failing_clean(WF.WorkingFilesError("symlinked notes parent")), None)):
    with tempfile.TemporaryDirectory() as tmp:
        d = probe_dir(tmp)
        with mock.patch.object(gh_sync.working_files, "clean", fake):
            out, err, code = call_in(gh_sync._clean_before_discard, d, TARGET, False)
    check(f"CL-01 {label}: _clean_before_discard exits 4 naming the landed GitHub writes, the "
          "discard to run and 'do not re-run abandon'",
          code == 4 and "the GitHub writes landed, but working-file cleanup failed" in err
          and DISCARD in err and "do not re-run abandon" in err
          and (removed is None or f"removed before the failure: {removed}" in err),
          f"code={code} err={err!r}")

with tempfile.TemporaryDirectory() as tmp:
    d = probe_dir(tmp, notes=[".harness/notes/grill.md"])

    def no_owner(start):
        raise gh_sync.feature_corpus.CorpusError("not a checkout")

    with mock.patch.object(gh_sync.feature_corpus, "owner_root", no_owner):
        out, err, code = call_in(gh_sync._clean_before_discard, d, TARGET, False)
    check("CL-02 an owner-root lookup failure exits 4 the same way, never a traceback",
          code == 4 and "not a checkout" in err and DISCARD in err
          and "do not re-run abandon" in err, f"code={code} err={err!r}")


# --- MF-C5-4 (SC-17): the printed discard retry is the authorised command, shell-quoted ---------
def printed_discard(err):
    """The argv of the discard command printed on its own line after 'delete both with:'."""
    lines = err.splitlines()
    at = next(i for i, line in enumerate(lines) if line.rstrip().endswith("delete both with:"))
    return shlex.split(lines[at + 1])


SPACED = ("harness", "FEAT-0-probe", "/wt/with space/FEAT-0-probe", "feat/FEAT-0-probe")
for label, target, forced in (("a forced abandon", TARGET, True),
                              ("a worktree path with a space", SPACED, False)):
    with tempfile.TemporaryDirectory() as tmp:
        d = probe_dir(tmp)
        with mock.patch.object(gh_sync.working_files, "clean", failing_clean(OSError("disk gone"))):
            out, err, code = call_in(gh_sync._clean_before_discard, d, target, forced)
    try:
        argv = printed_discard(err)
    except (StopIteration, IndexError, ValueError) as exc:
        argv = repr(exc)
    want = (["python3", os.path.join(gh_sync._BIN_DIR, "feature-worktree.py"), "discard",
             "--repo", target[0], "--id", target[1], "--expect-worktree", target[2],
             "--expect-branch", target[3]] + (["--discard-uncommitted"] if forced else []))
    check(f"CL-05 {label}: the printed discard retry shlex-parses to the authorised discard argv",
          code == 4 and argv == want, f"argv={argv!r} err={err!r}")

# --- MF-C5-3 (SC-17): skip-distill's cleanup child fails after the committed decline ------------
with tempfile.TemporaryDirectory() as tmp:
    d = probe_dir(tmp)
    argv = ["clean", "--repo", "harness", "--id", "FEAT-0-probe", "--yes"]
    events = []
    with mock.patch.object(gh_sync, "_skip_distill_inputs",
                           lambda fd, rf: (d, "declined on purpose", False, tmp, argv)), \
            mock.patch.object(gh_sync, "_record_decline",
                              lambda *a: events.append(("judgement",))), \
            mock.patch.object(gh_sync, "_commit_feature_records",
                              lambda fd, names, msg: events.append(("commit", list(names)))), \
            mock.patch.object(gh_sync, "_feature_worktree",
                              lambda a, owner: events.append(("clean", list(a))) or 1):
        out, err, code = call_in(gh_sync.cmd_skip_distill, d, "reason", True)
    check("CL-04 skip-distill --yes whose cleanup child exits 1 exits 4 naming the clean retry and "
          "'do not re-run skip-distill', the decline recorded and committed once",
          code == 4 and "distill decline was recorded" in err and "exited 1" in err
          and WF.retry_command(d) in err and "do not re-run skip-distill" in err
          and events == [("judgement",), ("commit", ["feature.json"]), ("clean", argv)],
          f"code={code} err={err!r} events={events!r}")

print(f"\n{len(failures)} FAILED" if failures else "\nALL PASSED")
sys.exit(1 if failures else 0)
