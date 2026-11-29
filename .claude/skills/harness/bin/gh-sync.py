#!/usr/bin/env python3
"""Mirror a feature to GitHub Issues — outbound but for one read, never a gate (DEC-138).

  gh-sync.py open  <feature-dir>          plan approved -> milestone + parent + one issue per T-NN
  gh-sync.py start-task <feature-dir> T-NN    task moved to building -> sub-issue's station
                                           -> Building, then the parent's derived station (FEAT-18)
  gh-sync.py abandon <feature-dir> --reason-file <path> [--close-sources]
                     [--superseded-by <n|none>] [--discard-uncommitted] [--yes]  feature
                                           abandoned -> WITHOUT --yes it prints every write it
                                           would make and makes none; WITH --yes, on the branch
                                           feature.json records, it closes every sub-issue AND
                                           the parent not_planned, labels them abandoned, closes
                                           the milestone and posts the reason (prefixed with the
                                           successor under --superseded-by). Only
                                           --close-sources WITH --yes also disposes of every
                                           plan.yaml source_issues ticket the same way. Before
                                           signature it then removes the feature's local working
                                           files and discards the worktree and branch; after
                                           signature it records abandoned and commits plan.yaml
                                           on the feature branch (D-06), and the post-merge
                                           sweep removes the working files (DEC-263)
  gh-sync.py finalize <feature-dir>        at review, on the feature branch -> records done and
                                           commits plan.yaml, feature.json and
                                           backlog-issues.json there, so the merge carries them
                                           (FEAT-2643 D-04). Refuses a feature whose feature.json
                                           records no validator PASS (DEC-263 D-07). No gh call;
                                           never pushes; removes no working file
  gh-sync.py ship  <feature-dir> [--body-file <path>]  shipped (done here AND on the default
                                           branch, DEC-262) -> writes the board's done station
                                           on every recorded card (children first, skipping any
                                           card with an open child), closes the milestone,
                                           posts --body-file on any recorded parent if given.
                                           Writes no file. It closes NO issue: GitHub's
                                           Auto-close issue workflow does that (DEC-203)
  gh-sync.py skip-distill <feature-dir> --reason-file <path> [--yes]  a shipped feature's
                                           distill declined (FEAT-2641 D-11) -> WITHOUT --yes
                                           prints the judgement it would record and the
                                           working files it would remove; WITH --yes appends
                                           one feature.json `distill: declined` judgement,
                                           commits feature.json alone, then runs
                                           feature-worktree.py clean --yes. Makes no GitHub
                                           write and reads no GitHub config, so it never SKIPs
  gh-sync.py recover-terminal <feature-dir> [--parent <n>] [--yes]  operator-approved
                                           recovery for an already-merged feature whose
                                           mirror was never opened, or opened only in
                                           part -> adopts whatever milestone/parent is
                                           already recorded, creates only what is
                                           missing, mirrors source_issues from
                                           plan.yaml, creates ZERO task sub-issues, and
                                           records build_entry "recovered-terminal"
                                           (T-03, BUG-1309). Requires compatible mirror
                                           provenance; --parent cannot contradict the
                                           recorded parent. Without --yes, reports
                                           every write it would make and makes none
  gh-sync.py status <feature-dir> <station>  phase transition -> records plan.yaml's
                                         station FIRST, then performs exactly the
                                         station writes THAT event implies (ready moves
                                         every recorded sub-issue; review moves the
                                         parent AND every sub-issue; plan/done/abandoned
                                         write no station) (T-13, D-16)

TRUTH DIRECTION IS THE POINT. PLAN.md is approval-gated and is the only source; this
script projects it outward. It reads GitHub state back only for DEC-203's named read-back
purposes, and no read-back ever reaches an approval-gated artifact: a wiki-editable UI
feeding one is an unenforced write path around a guarded surface, and that stays refused.
DEC-138 refuses a discovery read for the PARENT number because the parent has a local
receipt and a second source would contradict it.

NEVER A GATE, and since FEAT-18 that is a FOUR-WAY split, not two (D-02, and FEAT-24
adds the fourth). An ENVIRONMENTAL PRECONDITION — sync off, no repo pinned, gh missing,
gh unauthenticated, network down, or `github.board` declared as an EXPLICIT null —
prints one loud line and exits 0 for the WHOLE invocation, because a flow that fails on
its *mirror* has inverted its priorities (SPEC §12 precedent for branch/PR ops). An
explicit null board (FEAT-24 D-07) prints one plain line, station writes are not
attempted, and the issue lifecycle (open, abandon, ship) runs
unchanged — the whole invocation is never abandoned for it. An UNUSABLE board
declaration — `github.board` absent, present but not a mapping, or malformed in any
field `factory_config.validate_board` checks — is NOT an environmental precondition
(FEAT-24 T-04): it is a loud failure of the WHOLE invocation, one line on stderr and
exit 2, because a misconfiguration a human must fix is not the same state as a project
that has declared it has no board. A failure of a STATION WRITE while gh itself works —
an unknown project, a station name the board does not carry, a network blip mid-call —
prints one line to STDERR beginning `gh-sync: ERROR -`, naming the issue, the station
attempted and the underlying message, and the run CONTINUES to its remaining writes;
the exit status stays 0. Nothing on that path is ever re-attempted. An issue close
that fails stays on `gh()`, which SKIPs (exits 0) on the spot rather than continuing —
the parent's station write is ordered before the close specifically so that
termination can never swallow it (T-03 step 4). Exit 1 is reserved for caller errors
(bad args, missing files): those are bugs in the dispatch, not the environment, and
must be visible.

REPO IS PINNED, NEVER INFERRED. Every gh call passes --repo/-R from harness.json's
`github.repo`, recorded once at init under the user's eyes. Inferring from the cwd's
origin remote works right up until a fork or renamed remote publishes issues to the
wrong org silently — the one failure here that is both outward-facing and quiet.

LABELS DERIVE, MECHANICALLY (DEC-138), AS THE COMPATIBILITY PATH: change_type
config/scaffolding/infra/ci -> `chore`; bugfix -> `bug`; anything else unlabeled.
`harness` marks provenance on every issue. No agent judgment at sync time. Where the
target repository declares native GitHub Issue Types instead (FEAT-55), every issue
this file creates is typed from the mapping in `github/issue_types.py` and the bug/chore
labels above are not applied — the label derivation above is what runs when it does not.

IDEMPOTENT. `open` records issue numbers into feature.json (`github:` block) as it
creates; a re-run (resume after interruption — DEC-131 taught us flows die mid-step)
skips anything already recorded rather than duplicating.

Testable offline: every gh call goes through github.transport.try_gh/run_gh, so FACTORY_GH, read at
call time, is the only binary override (tests point it at a fake that logs calls).
"""
import json
import os
import re
import shlex
import subprocess
import tempfile
import sys

_BIN_DIR = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, _BIN_DIR)
from github.issue_args import (internal_id_args, attach_sub_issue_args, sub_issues_args,
                       detach_sub_issue_args)
import github.issue_types

import artifact_accessors
from feature_record import binding as record_binding, read as record_read, schema as record_schema
from feature_record import write as record_write
import harness_merge
import panel_findings
import factory_config
import github.issues
import github.transport
import board_lifecycle
import github.board
import harness_yaml
import handoff_policy
import harness_boundary
import feature_corpus
import working_files
import shipped
import worktree_terminal


CHORE_TYPES = {"config", "scaffolding", "infra", "ci"}

# T-13: the closed set the `status` subcommand accepts. A value outside this set is a caller
# error (exit 2), never silently accepted under another spelling.
#
# LOWERCASE AS OF FEAT-41 T-07, AND THAT IS A CLI CONTRACT CHANGE, recorded here because it is
# the only user-visible one in this task. The set was derived through `station_column` and the
# marker was `.capitalize()`d, because this subcommand's argument was feature.json's vocabulary
# and that file held capitals. It no longer holds anything: the station lives in plan.yaml,
# lowercase, and `set-feature-station` validates against exactly this vocabulary. So
# `gh-sync.py status <dir> Review` is now `... review`, and the two documentation sites that
# taught the old spelling move with it (D-14).
#
# DERIVED, NEVER SPELLED. The marker is included directly rather than through station_column,
# which refuses it on purpose: the terminal marker names no board column (D-05), so there is no
# column name to ask for.
STATION_VALUES = tuple(factory_config.MANDATED_STATIONS) + factory_config.TERMINAL_STATIONS


def _place(board, repo, num, station, note="", failed=None, stations=None):
    """Write ONE card to ONE station — the single `github.board.set_station` call in this file.

    THE FAILURE POSTURE IS UNCHANGED AND IS THE REASON THIS EXISTS: a `BoardError` from one card
    prints exactly one stderr line and returns False, so a bulk write never stops at the first
    failure and the exit status is untouched. Seven sites each carried their own copy of that
    try/except; one copy cannot drift from another.

    `failed` collects the numbers that did not land, for the one caller that summarises them.
    `stations`, when given, is REFRESHED IN PLACE on success — ship's held-parent rule reads it,
    and a `source_issues` entry can itself be a child of a parent evaluated later in the same
    pass, so a map refreshed only at the loop would read such a card as open and skip a parent
    that should have landed.
    """
    try:
        github.board.set_station(board, repo, num, station)
    except github.board.BoardError as exc:
        print(f"gh-sync: ERROR - {exc}", file=sys.stderr)
        if failed is not None:
            failed.append(num)
        return False
    if stations is not None:
        stations[int(num)] = station
    print(f"gh-sync: issue #{num} -> {station}{note}")
    return True


def skip(msg, build_entry=None):
    """Environmental no-go: one loud line, exit 0. The mirror never gates.

    T-02: when `open` has armed `_BUILD_ENTRY` (main() does this before config
    resolution, only for the `open` command) and no remote-mutating call has yet
    succeeded this run, record the Build-entry outcome before exiting: `build_entry`
    if given, else "recovery-required" (D-04 — a run that stopped before any
    remote write). Once a remote create has already succeeded this run, a later
    skip is a partial mirror (D-04) and records nothing here, regardless of
    `build_entry` — the field must stay absent, not be overwritten.

    A feature.json that does not exist yet (an un-onboarded tree, or a feature
    dir the orchestrator has not instantiated) is not a run any Build entry could
    attach to — `save_recorded` REFUSES an absent file (T-02/FEAT-26), so this
    checks for it first rather than letting that refusal replace the SKIP message
    below with an unrelated one.
    """
    feat_dir = _BUILD_ENTRY["feat_dir"]
    if (feat_dir is not None and not _BUILD_ENTRY["remote_written"]
            and os.path.isfile(os.path.join(feat_dir, "feature.json"))):
        record_build_entry(feat_dir, build_entry or "recovery-required")
    print(f"gh-sync: SKIP — {msg}")
    sys.exit(0)


_BUILD_ENTRY = {"feat_dir": None, "remote_written": False}


def die(msg):
    """Caller error: the dispatch itself is wrong. Visible, exit 1."""
    print(f"gh-sync: ERROR — {msg}")
    sys.exit(1)


def refuse(msg, stream=None):
    """T-13's `status` subcommand refusals: a value or precondition failed validation,
    distinct from `die`'s exit 1 (a malformed dispatch) and from `skip`'s exit 0 (an
    environmental precondition). Exit 2, one line, naming the offending value.

    `stream` defaults to stdout (unchanged) so every existing caller keeps writing there;
    BUG-201's _projected_for is the one caller that needs the line on stderr instead, and
    passes `stream=sys.stderr` rather than duplicating this shape inline. Resolved to
    `sys.stdout` INSIDE the call, not as the parameter default — a default bound at def
    time would capture whatever stdout was at import, not at the moment of the refusal."""
    if stream is None:
        stream = sys.stdout
    print(f"gh-sync: REFUSED — {msg}", file=stream)
    sys.exit(2)


def post_body_path(path, flag):
    """Validate a --body-file-style path argument (DEC-138: the mirror never composes
    text — the path itself is passed to gh, never its contents). Every failure here is a
    caller error, never environmental: an empty or unreadable file would otherwise reach
    gh(), get rejected, and be reported as a SKIP that silently posts no reason at all."""
    if path is None:
        die(f"{flag} is required")
    if not os.path.isfile(path):
        die(f"{path} is not a file")
    if os.path.getsize(path) == 0:
        die(f"{path} is empty")
    try:
        open(path, encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as e:
        # UnicodeDecodeError is a ValueError, NOT an OSError, so a binary or
        # mis-encoded file escaped this handler and surfaced as a traceback instead
        # of a clean caller error (FEAT-03 B-1). It was ranked first in that
        # briefing on irreversibility, not severity: this path feeds `gh issue
        # comment`, and a wrong file posted to a tracker cannot be un-posted.
        die(f"{path} is unreadable ({e})")
    return path


def _gh_failure(result):
    """A failed GhResult's diagnostic, at most 200 chars: the captured stderr, else stdout, else
    the typed error (a launch failure captures neither stream)."""
    return ((result.stderr or result.stdout).strip() or str(result.error))[:200]


def gh(args, capture=True):
    result = github.transport.try_gh(args)
    if not result.ok:
        # Mid-flight environmental failure (network, auth expiry, launch). Still not a gate.
        skip(f"gh {' '.join(args[:3])}… failed: {_gh_failure(result)}")
    return result.value if capture else ""


def gh_try(args):
    """`gh` WITHOUT `skip()`. Returns `(ok, stdout)`; on failure returns `(False, stderr)`.

    `gh()` turns any non-zero exit into `skip()`, which prints the literal `gh-sync: SKIP` and
    calls `sys.exit(0)`. That is right for a mid-flight environmental failure of the whole
    invocation, and WRONG for `cmd_ship`'s per-card child read: it would abandon a ship that
    had already written most of its cards, and `post-merge-sweep.py` greps that exact literal
    to decide whether to keep the worktree, so a single unreadable child list would silently
    change worktree behaviour on an otherwise healthy run."""
    result = github.transport.try_gh(args)
    if not result.ok:
        return (False, _gh_failure(result))
    return (True, result.value)


# ---------- config ----------

def _provenance_preflight(doc, repo, feat_dir):
    problem = record_binding.mirror_provenance_problem(doc, repo)
    if problem:
        refuse(f"mirror provenance: {problem}. To recover, "
               f"{record_schema.recovery_command_line(feat_dir, doc, repo)}")


def _unbound_project_config(root):
    """The owner's validated harness.json. Missing or invalid is a refusal naming the
    diagnosis (FEAT-2297) — never "project not onboarded"."""
    try:
        return artifact_accessors.load_harness_json(os.path.join(root, ".harness", "harness.json"))
    except artifact_accessors.ArtifactAccessError as error:
        refuse(f"harness.json could not be read: {error}")


def _require_gh():
    """The mirror's gh precondition: a launchable, authenticated gh, else the mirror SKIP."""
    auth = github.transport.try_gh(["auth", "status"])
    if auth.status is None:
        skip(f"gh could not be launched: {auth.error}")
    if not auth.ok:
        skip("gh is not authenticated")


def _feature_doc(feat_dir):
    """feature.json as a mapping ({} when empty); an unreadable one refuses."""
    try:
        return record_read.load_feature_json(os.path.join(feat_dir, "feature.json")) or {}
    except record_read.FeatureJsonError as error:
        refuse(str(error))


def _sync_off(gh_config, local_status):
    """For an unbound feature: False when github.sync is on. When it is off, True for a local
    `status` (which still records locally), else the not-applicable mirror SKIP."""
    if gh_config.get("sync"):
        return False
    if local_status:
        return True
    skip("github.sync is not enabled for this project", build_entry="not-applicable")


def load_config(root, feat_dir, command):
    """Resolve the feature before environmental skips, remote writes or local station writes."""
    doc = _feature_doc(feat_dir)
    bound = record_binding.has_repository_binding(doc)
    local_status = command == "status"
    if not bound:
        gh_config = _unbound_project_config(root)["github"]
    repo, board, issue_types = record_binding.resolve_binding(doc, root)
    _BUILD_ENTRY["repo"] = repo
    _provenance_preflight(doc, repo, feat_dir)
    if not bound and _sync_off(gh_config, local_status):
        return repo, board, issue_types
    if local_status and board is None:
        return repo, board, issue_types
    _require_gh()
    if board is None:
        print("gh-sync: no github.board configured — station writes are not attempted")
    return repo, board, issue_types


def _feature_station(feat_dir):
    """plan.yaml's top-level station, or None if absent/unreadable/not a string.

    RENAMED FROM `_feature_status` WITH THE FILE IT READS (FEAT-41 T-07). It fed exactly one
    comparison then and does now — the terminal exemption in `_apply_parent_rule`. The name
    moved because the old one described feature.json's key, and keeping it would have left the
    only remaining reader of that key named after a field that no longer exists.
    """
    path = os.path.join(feat_dir, "plan.yaml")
    try:
        doc = artifact_accessors.load_plan(path)
    except harness_yaml.YamlParseError:
        return None
    if not isinstance(doc, dict):
        return None
    station = doc.get("status")
    return station if isinstance(station, str) else None


def _finished_or_refuse(station):
    """`factory_config.is_finished(station)`, with a vocabulary miss turned into this tool's one
    refusal shape (FEAT-61 T-02). The predicate is STRICT (D-03) and raises FleetError on a name
    it does not know; a stack trace is the one posture gh-sync must never take (FEAT-41 T-16),
    so the miss refuses exactly as `_projected_for` refuses the same miss from `project` —
    exit 2, one line naming the value."""
    try:
        return factory_config.is_finished(station)
    except artifact_accessors.FleetError as exc:
        refuse(f"the plan carries a station outside the vocabulary, so no card can be "
               f"placed from it — {exc}")


def _apply_parent_rule(feat_dir, repo, board):
    """THE PARENT RULE (T-03, D-03/D-04) — called at the end of `start-task`, which is now
    its ONLY caller. The per-commit subcommand that used to be the second one was deleted
    under DEC-203 item 8: it closed an issue while writing no station. This stays a separate
    function rather than being folded into its one caller, because the derivation is
    deliberately caller-independent and the next caller must inherit that, not re-derive it.

    THE DERIVATION PRESUPPOSES THE PLAN IS ALREADY UPDATED. The caller reads plan.yaml from
    disk, so the CALLER (the orchestrator) must have recorded the task's new status in
    plan.yaml BEFORE invoking this subcommand — this function never infers the transition
    from which subcommand called it, because that would make the subcommand a second status
    record, which is exactly the drift D-03 removes.
    """
    station = _feature_station(feat_dir)
    if station is not None and _finished_or_refuse(station):
        # Terminal exemption: `ship` wrote the parent's card to the done station and
        # recorded the terminal station, while the plan-derived station would still say
        # review. Without this exemption every shipped feature is a permanent false
        # violation. THE CONDITION NOW KEYS ON plan.yaml's STATION (FEAT-41 T-07) — the same
        # file the derivation below reads, so this function consults one file, not two.
        return
    rec = load_recorded(feat_dir)
    # THE PLACEMENT COMES FROM project (FEAT-41 T-06), which carries the derivation AND the
    # terminal-first rule in one place. An absent or unparseable plan yields an empty mapping,
    # which is the same silence the two early returns here produced.
    station = _projected_for(feat_dir, rec).get(rec["parent"])
    if station is None:
        return
    if rec["parent"] is None:
        # INV-21 already warns on this shape (a recorded task issue with no parent) —
        # this must not become a second report of it.
        print(f"gh-sync: no parent recorded for {os.path.basename(os.path.abspath(feat_dir))} "
              f"— parent station not written", file=sys.stderr)
        return
    _place(board, repo, rec["parent"], station, note=" (parent)")


# ---------- parsing (same hand-rolled discipline as the rest of bin/ — stdlib only) ----------

def read(p):
    if not os.path.isfile(p):
        die(f"{p} does not exist")
    return open(p, encoding="utf-8").read()


def section(text, heading):
    m = re.search(rf"^## {re.escape(heading)}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1).strip() if m else ""


def parse_brief(feat_dir):
    t = read(os.path.join(feat_dir, "BRIEF.md"))
    feat = os.path.basename(os.path.abspath(feat_dir))
    scs = re.findall(r"^- (SC-\d+):\s*(.+?)(?=^- SC-\d+:|\Z)", section(t, "Success Criteria"),
                     re.M | re.S)
    h1 = t.split("\n", 1)[0]
    parts = h1.split("—", 2)
    phrase = parts[2].strip() if len(parts) >= 3 else ""
    return {
        "feat": feat,
        "phrase": phrase,
        "problem": section(t, "Problem"),
        "goal": section(t, "Goal"),
        "scs": [(sid, " ".join(body.split())[:200]) for sid, body in scs],
    }


def parse_tasks(feat_dir):
    """Tasks from plan.yaml if present, else PLAN.md's two markdown shapes (DEC-129/182).

    plan.yaml FIRST and by the loader, not a regex. The issue body becomes the task's
    `intent:` rather than its whole raw block — a deliberate behaviour change: intent is the
    dispatch prompt, and it is the half of a task a human reading a GitHub issue actually
    wants. Issues already opened from a PLAN.md carry the old whole-body text; they are not
    rewritten, so the corpus is mixed. Stated here rather than discovered later.
    """
    yml = os.path.join(feat_dir, "plan.yaml")
    if os.path.isfile(yml):
        try:
            doc = artifact_accessors.load_plan(yml)
        except harness_yaml.YamlParseError as e:
            die(f"{yml} does not load: {e}")
        out = []
        for t_ in doc["tasks"]:
            traces = t_.get("traces") or []
            out.append({
                "id": str(t_["id"]),
                "title": t_.get("title") or str(t_["id"]),
                "body": (t_.get("intent") or "").strip(),
                "change_type": t_.get("change_type", ""),
                # A LIST, joined for the issue body. The old field was a raw string, so a
                # caller expecting text still gets text.
                "traces": ", ".join(str(x) for x in traces) if isinstance(traces, list)
                          else str(traces),
                "absorbs": [str(a).lstrip("#") for a in (t_.get("absorbs") or [])],
                # THE NOT-STARTED STATION, NOT THE DEAD WORD (FEAT-41 T-07). This read
                # `or "pending"` — the third live default of that kind in this file, after the
                # one T-16 fixed in cmd_status. `pending` left the vocabulary in T-04 and is
                # not a value in any file. An absent status reads as `ready`, exactly as
                # github.board.derive_station and project treat it.
                "status": t_.get("status") or "ready",
            })
        return out

    t = read(os.path.join(feat_dir, "PLAN.md"))
    tasks = []
    for m in re.finditer(r"^(?:###\s*|-\s*)(T-\d+)\b[ —:-]*(.*?)$(.*?)(?=^(?:###\s*|-\s*)T-\d+\b|^## |\Z)",
                         t, re.M | re.S):
        tid, title, body = m.group(1), m.group(2).strip(" —:-"), m.group(3)
        def field(name):
            f = re.search(rf"^\s*-?\s*{name}:\s*(.+)$", body, re.M)
            return f.group(1).strip() if f else ""
        absorbs = re.findall(r"#(\d+)", field("absorbs"))
        # This corpus predates the status field entirely — there is nothing to read here, so
        # every PLAN.md task is unconditionally at the not-started station. `ready`, not the
        # dead `pending` this carried until FEAT-41 T-07.
        tasks.append({"id": tid, "title": title or tid, "body": body.strip(),
                      "change_type": field("change_type"), "traces": field("traces"),
                      "absorbs": absorbs, "status": "ready"})
    if not tasks:
        die(f"no T-NN tasks parse from {feat_dir}/PLAN.md")
    return tasks


def parse_source_issues(feat_dir):
    """plan.yaml's own top-level `source_issues` — the tickets a plan traces back to,
    made machine-readable (T-02, FEAT-26). The plan is the truth; feature.json's
    `github.source_issues` is only ever a mirror of what this function returns, refreshed
    by `cmd_open` on every run so a re-plan that changes the tickets is picked up by a
    re-run.

    Returns `[]` — never raises — when plan.yaml is absent, when it carries no
    `source_issues` key, when the value is not a list, or when the feature is still on
    the PLAN.md format (no plan.yaml at all, same absence check). Members that are not
    real integers (bool excluded — an int subclass in Python, same exclusion
    feature_record.read.opt_int documents) are dropped silently, in the order plan.yaml
    wrote them; a malformed
    field here must not block issue creation, which is the whole reason this reader is
    tolerant rather than loud.

    A plan.yaml that does not PARSE is a different failure: `harness_yaml.load_file`
    raises loudly and this function does not catch it — that failure already exists
    everywhere else this module reads plan.yaml, and is left unchanged here."""
    path = os.path.join(feat_dir, "plan.yaml")
    if not os.path.isfile(path):
        return []
    doc = artifact_accessors.load_plan(path)
    if not isinstance(doc, dict):
        return []
    si = doc.get("source_issues")
    if not isinstance(si, list):
        return []
    return [n for n in si if isinstance(n, int) and not isinstance(n, bool)]


def type_label(change_type):
    if change_type in CHORE_TYPES:
        return "chore"
    if change_type == "bugfix":
        return "bug"
    return None


# ---------- feature.json github block ----------
# The header used to read "text ops — no yaml dependency", which T-06 made false and
# F-04 caught still standing: load_recorded PARSES with harness_yaml (DEC-171).
# T-05 (FEAT-14) moved the writer off text splicing too: JSON has no comments to
# preserve, so save_recorded is a read-modify-write over the whole document.
#
# FEAT-14 fix1 (panel HIGH): two more defects, found composing. `save_recorded` opened
# feature.json with a truncating `open(p, "w")` — the file was OBSERVABLY ZERO BYTES the
# instant that call returned, before any data was written, on EVERY call, and `:394`
# calls it inside the per-issue create loop. `load_recorded` then read that zero-byte
# window as "nothing is mirrored", which re-creates GitHub issues that already exist.
# Fixed by converging on json.load/json.dump (B-5, matching factory_decompose.py's
# reader) and matching factory_decompose.py:142-186's write_factory shape exactly:
# same-directory tempfile.mkstemp + fsync + os.replace, so feature.json is never
# observable partial or empty. And by making an empty/unparseable/non-mapping document a
# loud SystemExit rather than "nothing recorded" — three states stay distinct: file
# absent (or present with no `github` key) is a legitimate first sync; file present but
# empty/non-mapping/unparseable is an error; file present with a `github` mapping loads
# as today. A `github` key that IS present but is not itself a mapping is treated as the
# error case too — refusing to sync beats guessing what is mirrored.
#
# BUG-285: the public feature.json read boundary is feature_record.read.load_feature_json.
# feature_record.write remains the inward locked writer; opt_int, the shared numeric coercion
# used after the boundary validates recorded fields, sits beside the loader in feature_record.read.


def load_recorded(feat_dir):
    """Read the `github:` block from feature.json through
    feature_record.read.load_feature_json. This function converts the validated record into
    its caller-facing GitHub shape but no longer validates recorded parent or issue fields.

    Three states stay distinct on purpose (fix1 Part B) — collapsing either pair
    reproduces a real bug:

    - file ABSENT, or present as a mapping with no `github` key -> a legitimate FIRST
      SYNC. Return the all-None default; nothing is mirrored yet because nothing has
      run yet.
    - file present but empty, unparseable, or not a JSON mapping -> ERROR, loud,
      SystemExit. This is what a truncating `open(p, "w")` produced for an
      OBSERVABLE INSTANT on every past call (the defect this fix exists for): reading
      that window as "nothing recorded" re-creates issues, milestones and the parent
      that already exist on GitHub.
    - file present with a `github` mapping -> load it, as today.

    A fourth state the spec's three-row table does not name: `github` IS present but is
    NOT itself a mapping (a string or a list). Treated as the error case, not as
    "nothing recorded" — the point is refusing to sync when what is mirrored cannot be
    known, and a non-mapping `github:` value cannot be read as an empty record without
    reproducing the exact bug shape this fix removes. (Non-blocking open_question filed
    for the operator — this state was not in the spec's own table.)
    """
    path = os.path.join(feat_dir, "feature.json")
    rec = {"milestone": None, "parent": None, "attached": [], "issues": {},
           "source_issues": [], "build_entry": None}
    try:
        doc = record_read.load_feature_json(path)
    except record_read.FeatureJsonError as e:
        # Absent (returned as None below, never raised) and malformed (this branch) stay
        # distinct on purpose — see the docstring above.
        raise SystemExit(f"gh-sync: {e}. Refusing to sync rather than risk duplicate issues.")
    if doc is None or "github" not in doc:
        # File absent, or present as a mapping with no `github` key yet — a legitimate
        # first sync; nothing is mirrored because nothing has run yet.
        return rec
    gh = doc.get("github")
    if not isinstance(gh, dict):
        # The fourth state: present but not a mapping. Same refusal as an unparseable
        # document — see the docstring above.
        raise SystemExit(f"gh-sync: {path}'s github: key is present but is not a "
                         f"mapping (got {type(gh).__name__}), so what is already "
                         f"mirrored cannot be known. Refusing to sync rather than risk "
                         f"duplicate issues.")

    parent = record_read.opt_int(gh.get("parent"))
    rec["milestone"] = record_read.opt_int(gh.get("milestone"))
    rec["parent"] = parent
    # THE PARENT'S ORIGIN IS NOT RECORDED (DEC-203 item 4). A github block written before
    # this feature may still carry that key; it is read without complaint and never
    # surfaced, because the record has no such field any more. Where a parent came from is
    # not part of any decision the mirror makes.

    attached = gh.get("attached")
    if isinstance(attached, list):
        rec["attached"] = [str(x).strip() for x in attached if str(x).strip()]
    elif isinstance(attached, str) and attached.strip():
        rec["attached"] = [x.strip() for x in attached.split(",") if x.strip()]

    issues = gh.get("issues")
    if isinstance(issues, dict):
        for k, v in issues.items():
            n = record_read.opt_int(v)
            if re.fullmatch(r"T-\d+", str(k).strip()):
                rec["issues"][str(k).strip()] = n

    # PROVENANCE READS THE SAME WAY "issues" DOES, AND ABSENCE MEANS UNKNOWN (D-20): a
    # `typed` key missing from a pre-FEAT-55 receipt is NOT a backfill candidate — it
    # is unknown provenance, and stays that way forever.
    typed = gh.get("typed")
    rec["typed"] = dict(typed) if isinstance(typed, dict) else {}

    # T-02 (FEAT-26): source_issues is a MIRROR of plan.yaml's own top-level field (D-01 of
    # that task — the plan is truth, feature.json just reflects it), so a malformed value
    # here does not put issue creation at risk: a non-list value, or a non-integer member,
    # is dropped silently rather than raising, the same tolerance feature_record.read.opt_int
    # already documents for bool (an int subclass in Python).
    si = gh.get("source_issues")
    if isinstance(si, list):
        rec["source_issues"] = [n for n in si if isinstance(n, int) and not isinstance(n, bool)]

    # T-02 (BUG-1309): the Build-entry outcome, a closed enum plus ABSENCE as a fifth
    # state — anything outside the enum reads as absent, never raises.
    be = gh.get("build_entry")
    rec["build_entry"] = be if be in ("opened", "recovery-required",
                                       "not-applicable", "recovered-terminal") else None
    if "repo" in gh:
        rec["repo"] = gh["repo"]
    return rec


def _record_station(feat_dir, station):
    """Record the feature's station in plan.yaml, through `plan-merge.py set-feature-station`.

    A SUBPROCESS CALL TO THE VERB, NOT A WRITE (FEAT-41 T-07, D-13). This function used to set
    feature.json's `status` through feature_record.write.write_feature_json. The field is gone, and
    the file that replaced it has exactly one legal write route: plan.yaml is only ever written
    by plan-merge.py's verbs, which take the merge lock, validate the station against the
    vocabulary BEFORE opening the file, and parse the spliced result before replacing it. Doing
    the write here — even correctly, even under the same lock — would be a second writer of a
    file whose whole invariant is that it has one.

    THE TOLERANCE IS PRESERVED EXACTLY, and it is deliberate rather than inherited: a plan that
    is absent or unwritable is not an error here. `cmd_abandon` is idempotent and the mirror
    never gates, so this prints one plain line and returns rather than raising. `cmd_finalize`
    is a gate and exits 1 on a False return itself.
    That is the same posture the feature.json writer had for an absent document, and changing
    it would make the MIRROR able to block a ship — which is precisely the coupling D-03 removes.

    THE EXIT CODE IS NOT INTERPRETED BEYOND ZERO/NON-ZERO. plan-merge.py's codes (3 unknown
    task, 4 illegal station, 5 unparseable result) are its contract with its own callers; this
    one reports the tool's own message rather than re-deriving a reason from the number, so a
    new code cannot silently become "recorded".

    RETURNS True ONLY WHEN THE STATION REACHED DISK (FEAT-41 T-10). Every path still prints and
    none raises. `cmd_finalize` and `cmd_abandon` need it: each commits the file this wrote,
    and a commit attempted after an absent-plan or non-zero-exit path would either find nothing
    staged or commit somebody else's edit.

    AND BOTH FAILURE LINES SAY `gh-sync: FAILED` (FEAT-41 F-01): a station that reached disk
    nowhere must never read as a clean run to anything that greps this output.
    """
    plan_path = os.path.join(feat_dir, "plan.yaml")
    if not os.path.isfile(plan_path):
        print(f"gh-sync: FAILED — station not recorded, {plan_path} is absent")
        return False
    r = subprocess.run(
        [sys.executable, os.path.join(_BIN_DIR, "plan-merge.py"), "set-feature-station",
         "--file", plan_path, "--station", station],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        detail = (r.stderr or r.stdout).strip().splitlines()
        print(f"gh-sync: FAILED — station not recorded, plan-merge.py set-feature-station "
              f"exited {r.returncode}: {detail[-1] if detail else '(no output)'} ({plan_path})")
        return False
    print(f"gh-sync: plan.yaml station -> {station}")
    return True


def _git_detail(r):
    """The last line of a git result's output, for a one-line failure report.

    FIXED A RENDERING DEFECT WHILE EXTRACTING THIS (FEAT-41 F-05). The commit-failure branch
    interpolated `...splitlines()[-1:] or ['(no output)']` — a LIST SLICE — directly into an
    f-string, so the operator saw `['fatal: cannot commit']`, brackets and quotes included.
    Verified by rendering it before changing it. This returns the string.

    stderr and stdout are concatenated because git splits its diagnostics across both and a
    reader does not care which one carried the line.
    """
    lines = ((r.stderr or "") + (r.stdout or "")).strip().splitlines()
    return lines[-1] if lines else "(no output)"


def _feature_git(feat_dir, args):
    """One git call in the checkout FEAT_DIR belongs to, with an absolute `-C` (BUG-1114)."""
    return subprocess.run(["git", "-C", os.path.abspath(feat_dir)] + args,
                          capture_output=True, text=True)


_BRANCH_REMEDY = {
    "finalize": "run finalize in the feature's worktree on its recorded branch",
    "abandon": "run abandon in the feature's worktree on the branch feature.json records, so the "
               "record lands with that branch's merge; if the feature has no live worktree "
               "because it already landed on the default branch, first create that recorded "
               "branch from the default branch in a checkout and run abandon there",
}


def _branch_refusal(verb, cause):
    die(f"{verb} refused: {cause}. Remedy: {_BRANCH_REMEDY[verb]}. Nothing was written.")


def _require_feature_branch(feat_dir, verb):
    """Refuse unless FEAT_DIR's checkout is on the branch feature.json records (FEAT-2643
    D-04/D-06): the final records are committed there so that branch's merge carries them. The
    ownership read is merge-gate.py's: feature.json's top-level `branch`. Exits 1 before any
    write; returns the branch."""
    branch = _checkout_branch(feat_dir, verb)
    recorded = _feature_doc(feat_dir).get("branch")
    if not isinstance(recorded, str) or recorded in ("", "none"):
        _branch_refusal(verb, "feature.json records no branch, so this checkout cannot be shown "
                        "to own the feature")
    if branch != recorded:
        _branch_refusal(verb, f"{feat_dir} is on {branch}, not the branch feature.json records "
                        f"({recorded})")
    return branch


def _checkout_branch(feat_dir, verb):
    """The named, non-default branch FEAT_DIR's checkout is on; refuses otherwise."""
    if _feature_git(feat_dir, ["rev-parse", "--show-toplevel"]).returncode != 0:
        _branch_refusal(verb, f"{feat_dir} is not inside a git checkout")
    r = _feature_git(feat_dir, ["symbolic-ref", "--short", "-q", "HEAD"])
    branch = r.stdout.strip()
    if r.returncode != 0 or not branch:
        _branch_refusal(verb, f"{feat_dir} is on a detached HEAD, not the feature branch")
    default = shipped.default_branch()
    if default is None or branch == default:
        _branch_refusal(verb, f"{feat_dir} is on the default branch {default or '(unresolved)'}; "
                        f"{verb} writes the final records on the feature branch so they land "
                        f"with its merge, and running it on the default branch would make that "
                        f"branch a second writer")
    return branch


_VALIDATE_RUN_ID = re.compile(r"(?:^|-)(?:validate|fix)-")


def _validate_pass_recorded(feat_dir):
    """True when feature.json's runs hold a validator-squad validate or fix run at PASS
    (case-insensitive) - the precondition read from the committed ledger (DEC-263 D-07)."""
    try:
        doc = record_read.load_feature_json(os.path.join(feat_dir, "feature.json")) or {}
    except record_read.FeatureJsonError as exc:
        die(f"validation incomplete: feature.json could not be read ({exc}). No GitHub state "
            f"was changed.")
    return any(isinstance(run, dict) and run.get("squad") == "validator"
               and _VALIDATE_RUN_ID.search(str(run.get("id", "")))
               and str(run.get("verdict", "")).upper() == "PASS"
               for run in doc.get("runs") or [])


def _require_validate_pass(feat_dir, verb):
    """BUG-1129: refuse a terminal write for work never validated. It reads feature.json's
    committed ledger, never a notes/ file (DEC-263 D-07): the validate handoff is a local
    working file, absent from the main checkout and any clone where ship runs after the merge.
    The DEC-174 main-session-direct exemption is the shared handoff_policy predicate."""
    if _validate_pass_recorded(feat_dir) or handoff_policy.exempt_reason(feat_dir)[0]:
        return
    die(f"validation incomplete: feature.json records no validator validate or fix run at "
        f"PASS, so {verb} would record a terminal station for work never validated. No GitHub "
        f"state was changed. Close the validate run PASS (or, for a plan built entirely "
        f"main-session-direct, mark every task execution_mode: main-session-direct) and run "
        f"{verb} again.")


def _commit_feature_records(feat_dir, names, message):
    """Commit exactly the feature's NAMES (files or directories) on the current branch.

    A name is kept when it exists or still has tracked files under it, so a deletion is
    committed too. `git add -A -- PATHS` then `git commit -- PATHS`
    (--only): a dirty index elsewhere is never swept in. Absolute pathspecs (BUG-1114). It
    never pushes. Returns (short sha, kept names), or None when nothing was staged. A git
    failure prints `gh-sync: FAILED —` and exits 1."""
    kept = [n for n in names if _record_path_present(feat_dir, n)]
    paths = [os.path.join(os.path.abspath(feat_dir), n) for n in kept]
    if paths:
        _git_or_fail(feat_dir, ["add", "-A", "--"] + paths, kept)
    if not paths or _feature_git(feat_dir, ["diff", "--cached", "--quiet", "--"]
                                 + paths).returncode == 0:
        print(f"gh-sync: final records already committed — {os.path.basename(os.path.abspath(feat_dir))}")
        return None
    _git_or_fail(feat_dir, ["commit", "-q", "-m", message, "--"] + paths, kept)
    sha = _feature_git(feat_dir, ["rev-parse", "--short", "HEAD"]).stdout.strip() or "(unknown)"
    print(f"gh-sync: committed {sha} ({', '.join(kept)})")
    return sha, kept


def _record_path_present(feat_dir, name):
    """NAME exists under FEAT_DIR, or still has tracked files there (a pruned directory)."""
    path = os.path.join(os.path.abspath(feat_dir), name)
    return os.path.exists(path) or bool(_feature_git(feat_dir, ["ls-files", "--", path]).stdout.strip())


def _git_or_fail(feat_dir, args, kept):
    r = _feature_git(feat_dir, args)
    if r.returncode != 0:
        print(f"gh-sync: FAILED — {', '.join(kept)} recorded but not committed on the branch: "
              f"{_git_detail(r)}")
        sys.exit(1)


def cmd_finalize(feat_dir):
    """Write and commit the final records ON THE FEATURE BRANCH, before the merge (FEAT-2643
    D-04). The merge carries `done` to the default branch, which is what makes it shipped
    (DEC-262); nothing is written after the merge. Local only: no GitHub call, never pushes.
    Idempotent: a second run, or a run at done, finds the records committed."""
    _require_feature_branch(feat_dir, "finalize")
    station = shipped.lenient_station(feat_dir)
    if station not in ("review", "done"):
        die(f"finalize refused: the feature station is {station!r}, not review or done. Run "
            f"finalize after the validate seam, at review. Nothing was written.")
    _require_validate_pass(feat_dir, "finalize")
    if station == "review" and not _record_station(feat_dir, "done"):
        sys.exit(1)
    feat_id = os.path.basename(os.path.abspath(feat_dir))
    done = _commit_feature_records(feat_dir, ("plan.yaml", "feature.json", "backlog-issues.json"),
                                   f"{feat_id}: final records at ship")
    if done:
        print(f"gh-sync: finalized {feat_id} as {done[0]} ({', '.join(done[1])}) — push the "
              f"branch and open the pull request next")


def _recorded_github(rec):
    """The github block save_recorded writes from REC."""
    gh_record = {
        "milestone": rec["milestone"], "parent": rec["parent"],
        "attached": rec["attached"], "issues": dict(sorted(rec["issues"].items())),
        "source_issues": list(rec["source_issues"]),
    }
    if rec.get("typed"):
        gh_record["typed"] = dict(sorted(rec["typed"].items()))
    if rec.get("build_entry"):
        gh_record["build_entry"] = rec["build_entry"]
    if "repo" in rec:
        gh_record["repo"] = rec["repo"]
    return gh_record


def save_recorded(feat_dir, rec):
    """Read-modify-write the `github:` key into feature.json through
    feature_record.write.write_feature_json (DEC-199): the same lock, same-directory
    tempfile, fsync and os.replace `_atomic_write` gave it, matching factory_decompose.py's
    write_factory (`:142-186`) in shape for the file that exists — load the document,
    tolerating a not-a-JSON-mapping document by starting from `{}` (B-5's
    exists->load-else-{} form) -> set `github` -> replace the WHOLE document atomically.
    A genuinely ABSENT feature.json is REFUSED (T-02, FEAT-26), not started from `{}` — see
    the inline comment below for why. feature.json itself is opened only for reading, never
    in a truncating mode: every observer sees either the previous complete file or the next
    one, never a partial or zero-byte one — the truncating `open(p, "w")` fix1 replaced made
    a zero-byte window OBSERVABLE on every call, which `load_recorded` then read as "nothing
    recorded", re-creating issues that already exist.

    The absent-file refusal is raised TWICE, verbatim: once here on a plain existence check
    (before write_feature_json's require_destination can fire and substitute its own,
    differently-worded destination refusal for this one), and again inside the locked
    transform if the file vanishes between that check and the lock acquire — the same
    narrow race `save_recorded`'s locked writes close the same way.
    """
    p = os.path.join(feat_dir, "feature.json")
    absent_message = (
        f"gh-sync: {p} is absent. The orchestrator instantiates feature.json from "
        f".agents/skills/harness/templates/feature.json on its first cycle; writing "
        f"one here would produce a document missing the schema's eight required "
        f"keys. Run this feature through the orchestrator's normal cycle first."
    )
    # T-02 (FEAT-26), absorbs #289: an absent feature.json is REFUSED, not silently
    # started from `{}`. A document started here from `{}` would carry only the
    # `github` key this function sets, missing every one of schemas/feature.json's eight
    # required keys.
    #
    # Accepted ordering gap: on a hand-run of `open` against a directory with no
    # feature.json, this refusal fires AFTER the milestone create (cmd_open calls
    # save_recorded immediately after creating the milestone), so the milestone is
    # orphaned by this exit. The existing 422 title-lookup recovery in cmd_open
    # resolves it on the next run once the file exists — accepted rather than moved
    # earlier, because checking for feature.json before the milestone create would be
    # a SECOND first-sync policy in a file that has already been bitten by having two.
    if not os.path.exists(p):
        raise SystemExit(absent_message)

    def transform(base):
        if base is None:
            raise SystemExit(absent_message)
        doc = json.loads(base.decode("utf-8"))
        if not isinstance(doc, dict):
            # A file that exists and is already being replaced wholesale — same
            # tolerance load_recorded applies to a non-mapping document, kept here
            # because this branch is a real file, not the absent-file path above.
            doc = {}
        doc["github"] = _recorded_github(rec)
        return json.dumps(doc, indent=2) + "\n"

    record_write.write_feature_json(p, transform)


def record_build_entry(feat_dir, value):
    """Persist the Build-entry outcome (D-04/D-09) through `save_recorded` — never a
    second write path to feature.json, so this inherits the lock, the same-directory
    tempfile and the atomic replace. Never downgrades an already-"opened" receipt
    within its bound repository."""
    rec = load_recorded(feat_dir)
    repo = _BUILD_ENTRY.get("repo") or rec.get("repo")
    doc = record_read.load_feature_json(os.path.join(feat_dir, "feature.json")) or {}
    same_repo = record_binding.effective_recorded_repo(doc, repo) == repo
    if rec.get("build_entry") == "opened" and value != "opened" and same_repo:
        return
    if repo:
        rec["repo"] = repo
    rec["build_entry"] = value
    save_recorded(feat_dir, rec)



# ---------- commands ----------

def ensure_labels(repo, labels):
    """Create any missing labels first; return None when all exist, else the first failure line.
    LIVE SMOKE FINDING #1: GitHub rejects an issue create naming a label the repo does not
    define — new repos ship `bug` but not `harness`/`chore`. Without --force, gh refuses an
    existing label with a nonzero exit whose text says `label with name … already exists`; only
    that result is the idempotent case. Any other failure, a launch failure included, stops here
    and is returned, so no label attachment runs against a repo missing the label; the CALLER
    owns what follows (H1, FEAT-2452 c1): the mirror flows SKIP (`mirror_labels`) and abandon
    continues per item and reports the gap."""
    # "abandoned": b60205 is THIS function's colour for the label. github.issues.ensure_labels
    # (a separate implementation, D-04 — three stay three) creates the same label name with
    # `--force` and its own single _LABEL_COLOR, so a run that goes through THAT function
    # after this one has run would silently overwrite this colour. Named here so a later
    # reader finds the collision rather than rediscovering it.
    colors = {"harness": "5319e7", "chore": "cccccc", "bug": "d73a4a", "enhancement": "a2eeef",
              "abandoned": "b60205"}
    for l in labels:
        result = github.transport.try_gh(["label", "create", l, "--repo", repo,
                                    "--color", colors.get(l, "ededed"),
                                    "--description", "created by harness gh-sync"])
        text = f"{result.stdout}{result.stderr}".lower()
        exists = (isinstance(result.status, int) and result.status != 0
                  and "label with name" in text and "already exists" in text)
        if not (result.ok or exists):
            return f"label {l} could not be created on {repo}: {_gh_failure(result)}"
    return None


def mirror_labels(repo, labels):
    """`ensure_labels` for the mirror flows (open, recover-terminal): a failed create is the
    mirror SKIP, so no dependent issue write runs against a repo missing the label."""
    failure = ensure_labels(repo, labels)
    if failure:
        skip(failure)


def detect_issue_types(repo):
    """Detect ONCE PER INVOCATION, unconditionally, whether `repo` declares native
    GitHub Issue Types (FEAT-55, REQ-05). Prints exactly one line when the state is
    not "available" and NEVER calls `skip()` or exits — the absence of issue types
    must not fail a run."""
    result = github.transport.try_gh(github.issue_types.capability_query_args(repo))
    state, declared, message = github.issue_types.classify_capability(result.status, result.stdout)
    if state == "absent":
        print(f"gh-sync: issue types unavailable on {repo} - labels only")
    elif state == "query_failed":
        print(f"gh-sync: issue types could not be determined on {repo} ({message}) - labels only")
    return state, declared, message


def _parent_needs_type(rec, parent_arg):
    """True when the parent will be CREATED this run, or is an already-recorded
    "created" remnant section 6's backfill must still type (D-18, D-20). False when
    the parent is already recorded or is being adopted through --parent — an adopted
    parent is never typed (section 7)."""
    if rec["parent"] is None and parent_arg is None:
        return True
    return rec.get("typed", {}).get("parent") == "created"


def _task_needs_type(task, rec):
    """True when this task sub-issue will be CREATED this run, or is an already-recorded
    "created" remnant the backfill must still type."""
    tid = task["id"]
    if tid not in rec["issues"] and task.get("status") not in factory_config.TERMINAL_STATIONS:
        return True
    return rec.get("typed", {}).get(tid) == "created"


def _required_issue_types(tasks, rec, parent_arg, issue_types):
    """The native type NAMES this invocation needs declared, mapped to the CANONICAL
    override key ("Bug"/"Feature"/"Task"/"parent") that produced each — every type
    this run will CREATE, plus every already-recorded key section 6's backfill will
    type. Raises `github.issue_types.UnknownWorkNature` for an unmapped change_type."""
    required = {}
    if _parent_needs_type(rec, parent_arg):
        required[github.issue_types.type_for_parent(issue_types)] = github.issue_types.PARENT_KEY
    for task in tasks:
        if not _task_needs_type(task, rec):
            continue
        name = github.issue_types.type_for_change_type(task["change_type"], issue_types)
        required[name] = github.issue_types.DEFAULT_TYPE_BY_CHANGE_TYPE[task["change_type"]]
    return required


def _refuse_undeclared_issue_types(repo, tasks, rec, parent_arg, issue_types, declared):
    """REQ-07: refuse before ANY issue create or type-apply when a required type name
    is not declared by `repo`. An unmapped change_type is a caller error and refuses
    the same way — exit 2, before any create."""
    try:
        required = _required_issue_types(tasks, rec, parent_arg, issue_types)
    except github.issue_types.UnknownWorkNature as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
    missing = github.issue_types.missing_types(set(required), declared)
    if not missing:
        return
    for name in missing:
        print(github.issue_types.refusal_text(repo, name, required[name]), file=sys.stderr)
    sys.exit(2)


def apply_issue_type(repo, number, type_id):
    """Apply a native Issue Type to an already-created issue (D-14): read its node id,
    then `updateIssue` it through the GraphQL mutation. Both calls go through `gh()`,
    so a failure here is the same environmental SKIP as any other gh() call in this
    file — never a gate."""
    node_id = gh(github.issue_types.node_id_args(repo, number))
    gh(github.issue_types.apply_type_args(node_id, type_id), capture=False)


def _backfill_issue_types(feat_dir, repo, tasks, rec, issue_types, declared):
    """Apply the type for every key whose recorded provenance is EXACTLY "created" —
    freshly created this run, or a remnant from a crashed prior one — then promote it
    to True. NEVER creates, deletes, closes or searches for anything: every number
    comes from the local receipt only (D-10, D-20). Runs only after the refusal check
    in `_refuse_undeclared_issue_types` has passed."""
    typed = rec["typed"]
    if typed.get("parent") == "created":
        type_id = declared[github.issue_types.type_for_parent(issue_types)]
        apply_issue_type(repo, rec["parent"], type_id)
        typed["parent"] = True
        save_recorded(feat_dir, rec)
    for task in tasks:
        tid = task["id"]
        if tid in rec["issues"] and typed.get(tid) == "created":
            type_id = declared[github.issue_types.type_for_change_type(task["change_type"], issue_types)]
            apply_issue_type(repo, rec["issues"][tid], type_id)
            typed[tid] = True
            save_recorded(feat_dir, rec)



def _created_issue_number(args, url):
    """The issue number in an ordinary create's URL (#1542). An unreadable URL is the mirror
    SKIP: the create may have landed, so nothing is recorded and nothing is created again."""
    try:
        return github.issues.issue_number_from_url(args, url)
    except github.transport.GhError as error:
        skip(f"{error}; the create may have succeeded — find it on GitHub and record it "
             "before re-running, or a re-run creates a duplicate")



def _milestone_create_args(repo, brief):
    desc = (f"{brief['problem']}\n\n**Goal:** {brief['goal']}\n\n## Definition of done\n"
            + "\n".join(f"- [ ] {sid}: {txt}" for sid, txt in brief["scs"]))
    return ["api", "-X", "POST", f"repos/{repo}/milestones",
            "-f", f"title={brief['feat']}", "-f", f"description={desc}"]


def _open_ensure_milestone(feat_dir, repo, brief, rec):
    """The milestone half of `cmd_open`: create-or-recover, recording immediately."""
    if rec["milestone"] is not None:
        print(f"gh-sync: milestone #{rec['milestone']} already recorded — skipping")
        return
    args = _milestone_create_args(repo, brief)
    result = github.transport.try_gh(args)
    if result.ok:
        rec["milestone"] = artifact_accessors.parse_gh_json(
            result.stdout, "milestone create response")["number"]
        print(f"gh-sync: milestone #{rec['milestone']} created for {brief['feat']}")
        _BUILD_ENTRY["remote_written"] = True
    else:
        # LIVE SMOKE FINDING #3: 422 when the title already exists — a previous run
        # created it and died before recording (or a human made one). Resolve by
        # lookup instead of failing; anything else is a real environmental skip.
        out = gh(["api", f"repos/{repo}/milestones", "-q",
                  f'[.[] | select(.title == "{brief["feat"]}") | .number] | first'])
        if not out or out == "null":
            skip(f"milestone create failed and no existing one matches: "
                 f"{_gh_failure(result)}")
        rec["milestone"] = int(out)
        print(f"gh-sync: milestone #{rec['milestone']} recovered by title lookup")
    # LIVE SMOKE FINDING #2: record the milestone IMMEDIATELY. The first live run
    # created it, hit a downstream failure, exited before saving — and the re-run
    # 422'd on the orphan. The record-after-every-create rule applies to the
    # milestone too, not just issues (DEC-131, applied fully this time).
    save_recorded(feat_dir, rec)


def _open_ensure_parent(feat_dir, repo, brief, rec, parent_arg, state):
    """The parent half of `cmd_open`: adopted-or-created, its number recorded, never
    discovered (D-01). An adopted parent is marked "adopted" and never typed (section 7)."""
    if rec["parent"] is not None:
        print(f"gh-sync: parent #{rec['parent']} already recorded — skipping")
    elif parent_arg is not None:
        rec["parent"] = int(parent_arg)
        if state == "available":
            rec["typed"]["parent"] = "adopted"
        save_recorded(feat_dir, rec)   # DEC-131: record immediately, same call as the number
        print(f"gh-sync: parent #{rec['parent']} adopted")
    else:
        title = f"{brief['feat']} — {brief['phrase']}" if brief["phrase"] else brief["feat"]
        body = f"{brief['problem']}\n\n**Goal:** {brief['goal']}"
        args = ["issue", "create", "--repo", repo, "--title", title,
                "--body", body, "--label", "harness"]
        url = gh(args)
        _BUILD_ENTRY["remote_written"] = True
        rec["parent"] = _created_issue_number(args, url)
        if state == "available":
            rec["typed"]["parent"] = "created"
        save_recorded(feat_dir, rec)
        print(f"gh-sync: parent #{rec['parent']} created")


def _open_create_task(feat_dir, repo, brief, rec, task, state):
    """Create TASK's sub-issue when it is not yet recorded (section 5's label rule)."""
    body = task["body"]
    if task["absorbs"]:
        body += "\n\nabsorbs: " + ", ".join(f"#{n}" for n in task["absorbs"])
    if state == "available":
        labels = ["harness"]
    else:
        labels = ["harness"] + ([type_label(task["change_type"])] if type_label(task["change_type"]) else [])
    args = ["issue", "create", "--repo", repo,
            "--title", f"{brief['feat']} — {task['id']} — {task['title']}", "--body", body,
            "--milestone", brief["feat"]]
    for l in labels:
        args += ["--label", l]
    url = gh(args)
    _BUILD_ENTRY["remote_written"] = True
    num = _created_issue_number(args, url)
    rec["issues"][task["id"]] = num
    if state == "available":
        rec["typed"][task["id"]] = "created"
    save_recorded(feat_dir, rec)   # after EVERY create — a crash mid-loop must not orphan issues
    print(f"gh-sync: {task['id']} -> issue #{num} [{', '.join(labels)}]")


def _open_attach_task(feat_dir, repo, rec, task):
    """Attach TASK's already-recorded sub-issue to the parent — a separate receipt from
    the create, so a crash between recording the issue and attaching it is resumed
    rather than repeated or lost."""
    if task["id"] in rec["attached"]:
        return
    child_num = rec["issues"][task["id"]]
    child_id = gh(internal_id_args(repo, child_num))
    gh(attach_sub_issue_args(repo, rec["parent"], child_id), capture=False)
    rec["attached"].append(task["id"])
    save_recorded(feat_dir, rec)
    print(f"gh-sync: {task['id']} (issue #{child_num}) attached to parent #{rec['parent']}")


def _open_sync_task(feat_dir, repo, brief, rec, task, state):
    """One task's whole sync step: skip abandoned, create-or-skip, then attach."""
    if task.get("status") in factory_config.TERMINAL_STATIONS:
        print(f"gh-sync: {task['id']} is terminal — no sub-issue created")
        return
    if task["id"] in rec["issues"]:
        print(f"gh-sync: {task['id']} already issue #{rec['issues'][task['id']]} — skipping")
    else:
        _open_create_task(feat_dir, repo, brief, rec, task, state)
    _open_attach_task(feat_dir, repo, rec, task)


def _open_ensure_labels(repo, tasks, rec, parent_arg, issue_types, state, declared):
    """ISSUE-TYPES concern (BUG-1309 grade fix): keeps `cmd_open`'s labels correct
    regardless of whether this repo has GitHub's typed-issues feature — refuse an
    undeclared type then label `harness` when it's available, or sweep every task's
    change-type label when it isn't. Split out because typed-issue support is an
    orthogonal reason to change from creating the milestone, the parent and the
    sub-issues."""
    if state == "available":
        _refuse_undeclared_issue_types(repo, tasks, rec, parent_arg, issue_types, declared)
        mirror_labels(repo, {"harness"})
    else:
        mirror_labels(repo, {"harness"} | {l for tk in tasks if (l := type_label(tk["change_type"]))})


def _open_apply(feat_dir, repo, rec, parent_arg=None, issue_types=None):
    issue_types = issue_types or {}
    state, declared, _message = detect_issue_types(repo)
    brief, tasks = parse_brief(feat_dir), parse_tasks(feat_dir)
    rec["repo"] = repo
    # T-02 (FEAT-26): refreshed from the plan on EVERY run — a re-plan that changes the
    # source tickets is picked up by a re-run, because the plan is the truth and
    # feature.json's github.source_issues is only ever the mirror.
    rec["source_issues"] = parse_source_issues(feat_dir)
    rec.setdefault("typed", {})

    _open_ensure_labels(repo, tasks, rec, parent_arg, issue_types, state, declared)

    _open_ensure_milestone(feat_dir, repo, brief, rec)
    _open_ensure_parent(feat_dir, repo, brief, rec, parent_arg, state)
    for task in tasks:
        _open_sync_task(feat_dir, repo, brief, rec, task, state)
    save_recorded(feat_dir, rec)

    if state == "available":
        _backfill_issue_types(feat_dir, repo, tasks, rec, issue_types, declared)


def cmd_open(feat_dir, repo, parent_arg=None, issue_types=None):
    rec = load_recorded(feat_dir)
    _open_apply(feat_dir, repo, rec, parent_arg, issue_types)

    # T-02 (BUG-1309): the LAST statement of the successful path. Reaching it is itself
    # the proof no skip branch fired (the same structural argument cmd_ship's docstring
    # already makes for its own terminal station write).
    record_build_entry(feat_dir, "opened")


def _recover_terminal_conflict(rec, parent_arg):
    """Check only an explicit parent contradiction; binding/provenance gate separately."""
    if parent_arg is None or rec["parent"] is None:
        return None
    if int(parent_arg) == rec["parent"]:
        return None
    return (f"--parent {parent_arg} contradicts feature.json's recorded parent "
            f"#{rec['parent']} — adopting either would silently strand the other")


def _recover_terminal_report(rec, parent_arg):
    """Every write `recover-terminal` would make against the CURRENT record, in
    `cmd_abandon`'s report-and-ask shape (`_abandon_plan`): `creates` is what the
    `--yes` path performs remotely; `adoptions` is the line for every part already
    recorded, printed by BOTH paths so the operator sees what was not created either
    way."""
    creates = []
    adoptions = []
    if rec["milestone"] is None:
        creates.append("create the milestone")
    else:
        adoptions.append(f"gh-sync: adopting recorded milestone {rec['milestone']}")
    if rec["parent"] is not None:
        adoptions.append(f"gh-sync: adopting recorded parent #{rec['parent']}")
    elif parent_arg is not None:
        creates.append(f"adopt parent #{parent_arg} (given via --parent)")
    else:
        creates.append("create the parent")
    return creates, adoptions


def _recover_terminal_apply(feat_dir, repo, rec, parent_arg):
    """The `--yes` path's remote writes: create only what `rec` does not already
    carry, by the SAME routes `cmd_open` uses (`_open_ensure_milestone`,
    `_open_ensure_parent`, including the milestone's 422 title-lookup recovery), then
    mirror `source_issues` from the plan and persist. Creates ZERO task sub-issues —
    those are `_open_sync_task`'s job, and this never calls it; `rec["issues"]` round-
    trips through `save_recorded` completely unexamined."""
    brief = parse_brief(feat_dir)
    if rec["milestone"] is None:
        _open_ensure_milestone(feat_dir, repo, brief, rec)
    if rec["parent"] is None:
        _open_ensure_parent(feat_dir, repo, brief, rec, parent_arg, None)
    rec["source_issues"] = parse_source_issues(feat_dir)
    save_recorded(feat_dir, rec)


def cmd_recover_terminal(feat_dir, repo, parent_arg=None, yes=False):
    """`recover-terminal <feature-dir> [--parent <n>] [--yes]` (T-03, BUG-1309) — the
    operator-approved recovery for an already-merged sync-enabled feature whose mirror
    was never opened, or was opened only in part. This is the remedy `cmd_ship`'s own
    "no recorded milestone" skip now names.

    ADOPTS WHAT IS RECORDED, CREATES ONLY WHAT IS MISSING, AND THAT IS THE POINT.
    FEAT-55, this bug's own subject, already records a milestone, a parent and twelve
    task sub-issues with no `build_entry` — a remedy that refuses on the only feature
    it exists for is a deadlock. All four states (both recorded, either alone,
    neither) reach exit 0, creating only what is missing.

    CREATES ZERO TASK SUB-ISSUES, EVER — see `_recover_terminal_apply`.

    THE ONE REFUSAL IS A CONTRACT ERROR, NOT A CATEGORY — see
    `_recover_terminal_conflict`. Everything else recorded already is adopted.

    REPORT AND ASK, `cmd_abandon`'s shape: without `--yes`, prints every write it
    would make plus the adoption line for every already-recorded part (from
    `_recover_terminal_report`), makes none, and exits 0.

    `record_build_entry(feat_dir, "recovered-terminal")` is the LAST STATEMENT of the
    successful path — reaching it is itself the proof no `skip()` branch fired, the
    same structural argument `cmd_open`'s own tail already makes. `main()` arms
    `_BUILD_ENTRY` only for `open`, so a `gh` failure reached from here runs `skip()`
    UNARMED: nothing is recorded, the field stays absent, and the feature stays
    non-terminal — the same funnel `open` uses, never special-cased for this command.
    """
    rec = load_recorded(feat_dir)
    rec["repo"] = repo
    conflict = _recover_terminal_conflict(rec, parent_arg)
    if conflict is not None:
        refuse(conflict)

    creates, adoptions = _recover_terminal_report(rec, parent_arg)
    if not yes:
        for line in creates:
            print(f"gh-sync: would {line}")
        for line in adoptions:
            print(line)
        print("gh-sync: recover-terminal is a decision the operator makes — re-run "
              "with --yes to create the terminal receipt")
        return

    for line in adoptions:
        print(line)
    _recover_terminal_apply(feat_dir, repo, rec, parent_arg)
    record_build_entry(feat_dir, "recovered-terminal")


def _projected_for(feat_dir, rec):
    """{issue number: station} for this feature, from github.board.project — or {} when there is no
    plan.yaml at all.

    ONE PLACE ASKS THE QUESTION, so no caller re-derives a station. An ABSENT plan yields an
    EMPTY mapping rather than raising: every caller already treats "no station follows from
    the plan" as one printed line and no write, and the mirror never gates (DEC-138). A plan
    that EXISTS but fails to load is a different case (BUG-201, D-05): DEC-138's never-gates
    is about not blocking a flow, not about dying in it, and a locally malformed signed
    artifact is not "gh absent or unauthenticated" — it refuses loudly instead, the same
    posture the FleetError branch below already takes for a vocabulary miss. A plan carrying
    a station outside the vocabulary is the other exception — project raises, and that
    reaches the caller, because a vocabulary miss must not be silent.
    """
    plan_path = os.path.join(feat_dir, "plan.yaml")
    if not os.path.isfile(plan_path):
        return {}
    try:
        plan_doc = artifact_accessors.load_plan(plan_path)
    except harness_yaml.YamlParseError as exc:
        # BUG-201 (D-05): a plan.yaml that PARSES but fails referential integrity (a dangling
        # depends_on) reached this except identically to an absent or unreadable file and was
        # swallowed to {} the same way — the operator was told "no station follows from the
        # plan" about a plan that never validated. refuse()'s own shape is exit 2/one line/no
        # traceback (the sibling FleetError branch below); the line still needs to land on
        # stderr rather than refuse()'s stdout default, so it is passed explicitly.
        refuse(f"the plan at {plan_path} failed to load — {exc}", stream=sys.stderr)
    try:
        return github.board.project(plan_doc, rec)
    except artifact_accessors.FleetError as exc:
        # A VOCABULARY MISS REFUSES LOUDLY; IT NEVER TRACEBACKS (FEAT-41 T-16). project raises
        # FleetError naming the task and the value, and T-06 left that exception to escape —
        # measured, it crashed `status Ready` with a stack trace through main(). A stack trace is
        # the one posture this tool must never take: it tells the operator nothing actionable and
        # DEC-138's "the mirror never gates" is about not blocking a flow, not about dying in it.
        # exit 2, one line, naming the offending value — the same shape `status` already uses for
        # a bad status argument.
        refuse(f"the plan carries a station outside the vocabulary, so no card can be "
               f"placed from it — {exc}")


def _build_entry_preflight(feat_dir, rec):
    """Print the recovery-required notice or refuse a Build start with no receipt."""
    entry = rec.get("build_entry")
    doc = record_read.load_feature_json(os.path.join(feat_dir, "feature.json")) or {}
    recovery = record_schema.recovery_command_line(feat_dir, doc, _BUILD_ENTRY.get("repo"))
    if entry is None:
        refuse(f"this feature has no recorded build entry, so Build must not start. "
               f"First {recovery}.")
    if entry == "recovery-required":
        _build_entry_recovery_notice(feat_dir)


def _build_entry_recovery_notice(feat_dir):
    doc = record_read.load_feature_json(os.path.join(feat_dir, "feature.json")) or {}
    recovery = record_schema.recovery_command_line(feat_dir, doc, _BUILD_ENTRY.get("repo"))
    print(f"gh-sync: build entry is recovery-required for {os.path.realpath(feat_dir)}; "
          f"Build proceeds, the MERGE is refused until explicit recovery: {recovery}.",
          file=sys.stderr)


def _record_task_building(feat_dir, tid):
    plan_path = os.path.join(feat_dir, "plan.yaml")
    if not os.path.isfile(plan_path):
        return
    written = subprocess.run(
        [sys.executable, os.path.join(_BIN_DIR, "plan-merge.py"), "set-task-station",
         "--file", plan_path, "--task", tid, "--station", "building"],
        capture_output=True, text=True)
    if written.returncode != 0:
        refuse(f"could not record {tid} as building in {plan_path} — "
               f"plan-merge.py set-task-station exited {written.returncode}: "
               f"{(written.stderr or written.stdout).strip()}")


def _closed_task_guard(repo, board, issue_num, tid):
    if board is None:
        return False
    try:
        # ONE ISSUE, not the whole board (issue #1541). This guard has exactly one subject and
        # used to download every card the board has ever held to look it up.
        stations = github.board.board_stations_for(board, repo, [issue_num])
        current_station, _ = github.board.read_station(stations, issue_num)
        state = (github.issues.issue_view(repo, issue_num, ["state"]) or {}).get("state")
    except github.transport.GhError as exc:
        print(f"gh-sync: ERROR - guard read failed for #{issue_num} ({tid}): {exc} "
              f"— proceeding without the guard", file=sys.stderr)
        return False
    if state != "CLOSED" and current_station != "done":
        return False
    reason = "issue is CLOSED" if state == "CLOSED" else "card is already Done"
    print(f"gh-sync: refusing #{issue_num} ({tid}) -> building: "
          f"current station is {current_station!r}, {reason}")
    return True


def cmd_start_task(feat_dir, tid, repo, board):
    """`start-task <feature-dir> T-NN` — the orchestrator fires this in the same act it
    records the task's status as `building` in plan.yaml (D-04). Sets T-NN's OWN sub-issue
    station to the lowercase `"building"`, then applies the parent rule (step 3) — never
    routed through gh(), since a failed station write must not terminate the process (D-02).

    GUARDS AGAINST DRIVING A CLOSED CARD BACKWARDS (T-07). Measured on #642 and #643: the
    card closed, github-project-automation[bot] set it to Done a second later, and this
    command — invoked afterward on a stale "was it open when the run started" assumption —
    set it back to Building. The guard reads the issue's CURRENT state, not what it was when
    the run started: refuse the station write when EITHER `gh issue view` reports the issue
    CLOSED, or the card's CURRENT station already reads the lowercase `"done"`. On
    refusal, print one line and return without calling `set_station` or `_apply_parent_rule`
    — the parent rule would otherwise write a Building parent for a task this guard just
    refused. A refusal is NOT a failure: exit code and control flow are unchanged (DEC-146
    keeps the station flip best-effort; DEC-138 forbids the mirror from gating a flow).

    ADDED COST: start-task performs ONE board read (`github.board.board_stations_for` for the single
    issue it is about to move — issue #1541 replaced the whole-board read that stood here, which
    downloaded every card the board has ever held to answer one lookup) and ONE issue read
    (`github.issues.issue_view` for `state`) before its writes, where before it performed none.
    Squarely inside DEC-203's second sanctioned purpose — learning which station an item is at.

    A gh or network failure during EITHER read must not gate either: caught, printed as one
    line, and control falls through to the ORIGINAL behaviour (attempt the write) rather than
    refusing — a guard that cannot see the board must not silently stop moving cards.
    """
    rec = load_recorded(feat_dir)
    _build_entry_preflight(feat_dir, rec)
    if tid not in rec["issues"]:
        skip(f"{tid} has no recorded issue — nothing to start (was `open` run?)")
    _record_task_building(feat_dir, tid)
    if board is None:
        return
    issue_num = rec["issues"][tid]
    if _closed_task_guard(repo, board, issue_num, tid):
        return
    _place(board, repo, issue_num, "building", note=f" ({tid})")
    _apply_parent_rule(feat_dir, repo, board)


def _status_plan_doc(feat_dir):
    """plan.yaml, loaded and validated, or None on any failure (absent file, unparseable, or
    schema-invalid) — the failure is REPORTED, one stderr line, before it is returned.
    `status`'s two guarded transitions (Ready, Review) both need this and both treat a
    failure to load as "the precondition is not met" rather than raising — an unreadable
    plan cannot prove a signature or prove every task is done. BUG-201 (D-05): a plan.yaml
    that EXISTS but fails to load (a dangling depends_on, say) was swallowed identically to
    an absent file, so the "station ready refused" line the guards below already print named
    the wrong cause; this posture stays a decline rather than a gate (DEC-138) — no new exit
    path, only the printed cause is new."""
    path = os.path.join(feat_dir, "plan.yaml")
    if not os.path.isfile(path):
        return None
    try:
        return artifact_accessors.load_plan(path)
    except harness_yaml.YamlParseError as exc:
        print(f"gh-sync: the plan at {path} failed to load — {exc}", file=sys.stderr)
        return None


def cmd_status(feat_dir, station, repo, board):
    """`status <feature-dir> <Status>` (T-13, D-16) — couples recording a feature's phase
    status to the station writes THAT EVENT implies, so a station write cannot be forgotten
    separately from the phase record.

    ORDER IS FIXED: the status write to feature.json happens FIRST and is never conditional
    on any board write (step 4) — a failed board write must never leave the recorded status
    behind, because the recorded status is what the audit grades the card against. Every
    refusal below (step 5) therefore runs BEFORE `_record_station`, since a refusal must leave
    NOTHING recorded.

    STATION WRITES use `github.board.project`'s one policy. Plan, Ready, Building, and Review
    attempt every projected source, parent, and non-abandoned task card after the local record
    succeeds. Done remains ship-only and terminal abandonment has no status write here.

    A `BoardError` from one card prints one stderr line and later cards still get attempted.
    `board is None` skips remote writes while preserving the local station update.
    """
    if station not in STATION_VALUES:
        refuse(f"unknown station {station!r} — must be one of {', '.join(STATION_VALUES)}")

    if station == "ready":
        plan_doc = _status_plan_doc(feat_dir)
        approval = (plan_doc or {}).get("approval") or {}
        if approval.get("status") != "approved":
            refuse("station ready refused — plan.yaml's approval.status is not 'approved'")

    if station == "review":
        plan_doc = _status_plan_doc(feat_dir)
        tasks = (plan_doc or {}).get("tasks") or []
        # THE NOT-STARTED STATION, NOT THE DEAD WORD (FEAT-41 T-16). This read `or "pending"`,
        # a live default T-04's migration missed because T-04 grepped check-state.py and the
        # plan corpus, never this file. An absent status reads as `ready`, exactly as
        # github.board.derive_station and project treat it.
        # EVERY status crosses the strict predicate (FEAT-61 T-02, D-03) — a list, not a
        # short-circuiting generator, so a status outside the vocabulary refuses naming the value
        # whichever task carries it, instead of being blamed on "not every task is done". Tasks
        # share the feature vocabulary, so a task is finished when factory_config says so.
        try:
            finished = [factory_config.is_finished(t.get("status") or "ready") for t in tasks]
        except artifact_accessors.FleetError as exc:
            refuse(f"station review refused — {exc}")
        if not (finished and all(finished)):
            refuse("station review refused — not every task in plan.yaml is done or abandoned")

    _record_station(feat_dir, station)

    # `backlog` and every FINISHED station stop here: done is ship-only and terminal names have
    # no board column. `station` passed STATION_VALUES above, so the strict predicate cannot raise.
    if board is None or not factory_config.is_active(station):
        return

    rec = load_recorded(feat_dir)
    for num, projected_station in sorted(_projected_for(feat_dir, rec).items()):
        _place(board, repo, num, projected_station)


def _detach_from_parent(repo, parent, num):
    """Break the sub-issue link so an abandoned ticket stops holding its parent open.

    Best-effort, like every other write here: a failure prints one stderr line and the close
    still runs. An attached-but-closed ticket is a worse outcome than a detached one, but it
    is far better than not closing it at all."""
    ok, out = gh_try(internal_id_args(repo, num))
    if not ok:
        print(f"gh-sync: ERROR - could not read #{num}'s internal id, left attached to "
              f"#{parent}: {out}", file=sys.stderr)
        return
    ok, out = gh_try(detach_sub_issue_args(repo, parent, out.strip()))
    if not ok:
        print(f"gh-sync: ERROR - could not detach #{num} from #{parent}: {out}",
              file=sys.stderr)
        return
    print(f"gh-sync: detached #{num} from parent #{parent}")


def _to_backlog(board, repo, num):
    """Return an abandoned card to the backlog station, AFTER its close.

    THE ORDER IS THE WHOLE POINT and is measured, not assumed. Probe #860, 2026-08-25:
    `gh api -X PATCH ... state=closed state_reason=not_planned` moved the card to the done
    station at t+0s, and a `Backlog` write made after that stuck. A write made BEFORE the
    close would be overwritten by GitHub's own workflow, silently.

    Abandoned work is not done work, and the board is the surface the operator reads.

    THIS IS NOT A project CONSULT, AND THAT IS DELIBERATE (FEAT-41 T-06). project answers
    "where does the plan say this card belongs", and for a terminal feature the answer is
    NOWHERE: D-05 gives the marker no board column, so project places no card at all. Routing
    this through it would therefore write nothing and leave the card where GitHub's own close
    workflow put it — the DONE column — which is the exact misrepresentation probe #860 was run
    to prevent. Parking a closed card is a different question from placing a planned one.
    """
    if board is None:
        return
    _place(board, repo, num, "backlog", note=" (abandoned, not done)")


# Plan kinds whose write is the reason comment, mapped to the target word the reporters print.
_ABANDON_COMMENT_TARGET = {"comment": "parent", "source_comment": "source"}


def _abandon_plan(rec, sources=()):
    """Every write `abandon` would make, in the order `cmd_abandon` performs them, as a list
    of (kind, number, line).

    ONE renderer, called by BOTH paths. The dry run prints these lines prefixed
    `gh-sync: would `; the real run walks the SAME list to decide what it closes. Two
    renderers drift, and the drift here is invisible until it destroys the wrong ticket --
    the operator confirms a list and a different list executes.

    THE PARENT IS LABELLED AS THE PARENT, never as one more number. Under DEC-203 it closes
    UNCONDITIONALLY where it previously turned on where the parent came from, so a reader
    skimming a column of issue numbers has no way to see that the epic is in the list.

    `sources` is the opt-in `--close-sources` list (plan.yaml's `source_issues`), empty by
    default so every other caller is unchanged; `_source_plan` plans each one, LAST."""
    plan = []
    if rec["parent"] is not None:
        plan.append(("comment", rec["parent"],
                     f"post the abandon reason on parent #{rec['parent']}"))
    for tid, num in sorted(rec["issues"].items()):
        plan.append(("issue", num,
                     f"detach issue #{num} for {tid} from parent "
                     f"#{rec['parent']}, close it (not_planned), label it abandoned and "
                     f"return its card to the backlog"
                     if rec["parent"] is not None else
                     f"close issue #{num} for {tid} (not_planned), label it abandoned and "
                     f"return its card to the backlog"))
    if rec["milestone"] is not None:
        plan.append(("milestone", rec["milestone"],
                     f"close milestone #{rec['milestone']}"))
    if rec["parent"] is not None:
        plan.append(("parent", rec["parent"],
                     f"close parent #{rec['parent']} (not_planned), label it abandoned and "
                     f"return its card to the backlog"))
    plan.extend(_source_plan(rec, sources))
    return plan


def _source_plan(rec, sources):
    """The `--close-sources` entries of the abandon plan, in plan order, as (kind, number, line).

    Each source is labelled as a source: a reason comment and a close. A source that is also a
    task issue still gets its own reason comment but is closed once, by the task entry; one
    that is the parent already has the parent's comment and close and is not planned again."""
    plan = []
    task_issues = set(rec["issues"].values())
    for num in dict.fromkeys(sources):
        if num == rec["parent"]:
            continue
        plan.append(("source_comment", num, f"post the abandon reason on source #{num}"))
        if num not in task_issues:
            plan.append(("source", num,
                         f"close source #{num} (not_planned), label it abandoned and "
                         f"return its card to the backlog"))
    return plan


def _hold_back_sources(rec, protected):
    """Split `rec` into the record `abandon` may act on and the (number, role) pairs it must not.

    `protected` is the plan.yaml sources nobody opted in to disposing. A protected number that is
    the parent or a task issue is dropped from the returned record, so no planner entry, detach or
    close can name it; every other entry and its order are unchanged."""
    protected = set(protected)
    held = []
    acting = dict(rec)
    if rec["parent"] in protected:
        held.append((rec["parent"], "parent"))
        acting["parent"] = None
    acting["issues"] = {}
    for tid, num in sorted(rec["issues"].items()):
        if num in protected:
            held.append((num, f"task issue for {tid}"))
        else:
            acting["issues"][tid] = num
    return acting, held


def _report_held_sources(held):
    for num, role in held:
        print(f"gh-sync: GAP - #{num} is a plan.yaml source and also the {role}; left untouched "
              f"(no comment, close, label or board write) — re-run with --close-sources to "
              f"dispose it")


# Plan kinds whose write is a close that labels the ticket.
_ABANDON_CLOSE_KINDS = ("issue", "parent", "source")


class _AbandonRun:
    """One abandon invocation's settings, shared by its two paths."""

    def __init__(self, feat_dir, repo, board, body, successor_arg, yes, discard_uncommitted):
        self.feat_dir, self.repo, self.board, self.body = feat_dir, repo, board, body
        self.successor_arg = successor_arg
        self.successor = _successor_arg(successor_arg) if successor_arg is not None else None
        self.yes, self.discard_uncommitted = yes, discard_uncommitted


def _report_abandon_writes(run, plan):
    """The GitHub-write lines of an abandon dry run, shared by both paths."""
    superseded = run.successor is not None
    if plan:
        print("gh-sync: would ensure the abandoned label exists")
    if plan and superseded:
        print("gh-sync: would ensure the superseded label exists")
    if run.successor_arg is not None:
        print(f"gh-sync: would post every reason comment prefixed "
              f"`{_successor_prefix(run.successor)}`")
    for kind, num, line in plan:
        print(f"gh-sync: would {line}")
        _report_superseded_label(superseded, kind, num)


def _report_superseded_label(superseded, kind, num):
    if superseded and kind in _ABANDON_CLOSE_KINDS:
        print(f"gh-sync: would label #{num} superseded")


def _report_abandon_dry_run(run, plan, already_abandoned):
    """Print every write the post-signature path would make and make none of them."""
    _report_abandon_writes(run, plan)
    if not already_abandoned:
        print("gh-sync: would record the feature station abandoned")
    print(f"gh-sync: would commit plan.yaml on the feature branch as "
          f"{os.path.basename(os.path.abspath(run.feat_dir))}: station abandoned")
    print("gh-sync: the feature's local working files stay until that commit merges; the "
          "post-merge sweep removes them before it removes the worktree (DEC-263)")
    print("gh-sync: abandon is a decision the operator makes — re-run with --yes to "
          "close the issues listed above")


def cmd_abandon(feat_dir, repo, board, reason_file, yes=False, close_sources=False,
                successor_arg=None, discard_uncommitted=False):
    """Terminal state: closes every recorded sub-issue and the PARENT `not_planned`, closes
    the milestone, posts the signed reason, and labels everything it closed `abandoned`.

    ABANDON REPORTS AND ASKS. Without `--yes` it prints every write it WOULD make and makes
    none of them, and does not record the status. `--yes` is what executes it.

    SOURCES ARE OPT-IN AND DOUBLY CONFIRMED (BUG-2161, D-01). Only `--close-sources` together
    with `--yes` writes to a `source_issues` ticket; `--yes` alone leaves every source
    untouched, and `--close-sources` alone is a dry run that lists them. They are read from
    plan.yaml (`parse_source_issues`), the authority, never from feature.json's mirror, and
    neither is written back. Each gets the SAME reason comment the parent gets (DEC-138).
    There is no check that another active feature cites the same ticket: the operator read
    the complete dry run, and that confirmation is the guard.

    TWO PATHS, SPLIT ON THE BUILD-ENTRY RECEIPT (FEAT-2643 D-06). Under `--yes` both first
    refuse unless the checkout is on the branch feature.json records (`_require_feature_branch`);
    the dry run is never refused.
    - BEFORE SIGNATURE (no `build_entry`): GitHub is the only record. A preflight refuses,
      before any GitHub write, when this script lies inside the worktree to delete, when no
      reason comment is planned, or when the discard target is ineligible or holds
      uncommitted work (unless `--discard-uncommitted`). The GitHub writes run, and only when
      every required write landed are the feature's local working files and listed project
      notes removed (DEC-263) and then the worktree and branch discarded through
      `feature-worktree.py discard`; otherwise FAILED, exit 1, all kept. No station or commit.
    - AFTER SIGNATURE: the station is recorded abandoned (an unopened or already-abandoned
      record still finalizes locally, BUG-2161 D-02) and plan.yaml committed on the feature
      branch, so the record lands with its merge; the post-merge sweep then removes the local
      working files and the worktree (DEC-263). Nothing is removed before the merge.

    `--superseded-by N|none` prefixes every reason comment (`Superseded by #N: ` or `No
    successor was named: `), the reason file's bytes unchanged, and for a number labels every
    closed ticket `superseded` as well. A failed superseded label is a reported gap, never a
    halt.

    THE CONFIRMATION IS THE FLAG AND NOTHING ELSE (DESIGN.md Contract 3). No `isatty()`
    branch, no default-on-no-TTY, no stdin read.

    THE PARENT CLOSES WHATEVER ITS HISTORY (DEC-203 item 4). The operator's confirmation
    replaces the old origin gate.

    AN ABANDONED CARD GOES BACK TO THE BACKLOG, NOT TO DONE (operator correction,
    2026-08-25). Measured on probe #860: closing an issue moves its card to the done station
    IMMEDIATELY, `not_planned` included, so the backlog write runs AFTER the close.

    IT ALSO DETACHES EACH SUB-ISSUE FROM THE PARENT, so one abandoned child cannot hold its
    parent open forever under DEC-203.

    WITHOUT `--close-sources`, A plan.yaml SOURCE GETS ZERO WRITES EVEN WHEN IT IS ALSO A TASK ISSUE
    OR THE PARENT (GC-01): `_hold_back_sources` removes it from the acting record and the skip is
    printed as a gap, dry run included. With the flag, the overlap handling in `_source_plan`."""
    body = (_successor_comment_file(reason_file, _successor_arg(successor_arg))
            if successor_arg is not None else post_body_path(reason_file, "--reason-file"))
    try:
        run = _AbandonRun(feat_dir, repo, board, body, successor_arg, yes, discard_uncommitted)
        sources = parse_source_issues(feat_dir)
        # GC-01 (BUG-2161 c1): without --close-sources a plan.yaml source gets ZERO writes.
        rec, held = _hold_back_sources(load_recorded(feat_dir), () if close_sources else sources)
        _report_held_sources(held)
        plan = _abandon_plan(rec, sources if close_sources else ())
        if rec.get("build_entry") is None:
            _abandon_before_signature(run, plan, rec, held)
        else:
            _abandon_after_signature(run, plan, rec, held)
    finally:
        if successor_arg is not None:
            os.unlink(body)


def _abandon_after_signature(run, plan, rec, held):
    """Post-signature abandon: GitHub writes best-effort, then the station and its commit on the
    feature branch. Nothing is cleaned: the post-merge sweep does that once the record lands."""
    already_abandoned = _feature_station(run.feat_dir) == "abandoned"
    if not run.yes:
        _report_abandon_dry_run(run, plan, already_abandoned)
        return
    _require_feature_branch(run.feat_dir, "abandon")
    unlanded = _abandon_github_writes(run, plan, rec)
    _report_abandon_gaps([n for k, n in unlanded if k in _ABANDON_CLOSE_KINDS], plan, rec, held)

    # LAST DECISION of the successful path (T-01/FEAT-23). The only guard is a read of the
    # station itself: a re-entry at abandoned must not rewrite it. SPELLED, NOT DERIVED, on
    # purpose (FEAT-1714 T-03): this is the ONE abandoned-specific write. TERMINAL_STATIONS is
    # for generic consumers. F1 (BUG-2161 c1): commit ONLY when the station reads abandoned; a
    # refused write commits nothing. The working files are not touched here: the record is
    # durable only once this commit merges, and the post-merge sweep removes them (DEC-263).
    if already_abandoned or _record_station(run.feat_dir, "abandoned"):
        feat_id = os.path.basename(os.path.abspath(run.feat_dir))
        _commit_feature_records(run.feat_dir, ["plan.yaml"], f"{feat_id}: station abandoned")
    else:
        print("gh-sync: FAILED — the station was not recorded abandoned, so nothing was "
              "committed")


def _abandon_before_signature(run, plan, rec, held):
    """Pre-signature abandon (D-06): preflight, GitHub writes, then - only when every required
    write landed - the working-file cleanup and the discard of the worktree and branch. Records
    and commits nothing."""
    if not run.yes:
        _report_unsigned_dry_run(run, plan)
        return
    _require_feature_branch(run.feat_dir, "abandon")
    target = _unsigned_preflight(run, plan)
    unlanded = _abandon_github_writes(run, plan, rec)
    _report_abandon_gaps([n for k, n in unlanded if k in _ABANDON_CLOSE_KINDS], plan, rec, held)
    if unlanded:
        names = ", ".join(f"{kind} #{num}" for kind, num in unlanded)
        print(f"gh-sync: FAILED — {len(unlanded)} required GitHub write(s) did not land "
              f"({names}), so the worktree and branch are kept; fix the cause and re-run abandon")
        sys.exit(1)
    _clean_before_discard(run.feat_dir, target, run.discard_uncommitted)
    code = _discard_worktree(target, run.discard_uncommitted, dry_run=False)
    if code == 0:
        print(f"gh-sync: abandoned {os.path.basename(os.path.abspath(run.feat_dir))} before "
              f"signature — GitHub is the record; worktree and branch deleted")
    sys.exit(code)


def _report_unsigned_dry_run(run, plan):
    """The pre-signature dry run: never refused; it names what --yes would refuse, or the
    worktree and branch it would discard."""
    _report_abandon_writes(run, plan)
    target, cause = _unsigned_refusal(run.feat_dir, plan)
    if cause:
        print(f"gh-sync: would refuse — {cause}")
        return
    _discard_worktree(target, run.discard_uncommitted, dry_run=True)
    for path in _working_targets(run.feat_dir):
        print(f"gh-sync: would remove {path}")
    print("gh-sync: abandon is a decision the operator makes — re-run with --yes to "
          "close the issues listed above")


def _unsigned_refusal(feat_dir, plan):
    """(target, None), or (None, cause) for refusals (i)-(iii) of the pre-signature path."""
    top = _feature_git(feat_dir, ["rev-parse", "--show-toplevel"]).stdout.strip()
    me = os.path.realpath(__file__)
    if top and me.startswith(os.path.realpath(top) + os.sep):
        return None, (f"this gh-sync.py ({me}) lies inside the worktree abandon would delete; "
                      f"run the main checkout's gh-sync.py by its absolute path")
    if not any(kind in _ABANDON_COMMENT_TARGET for kind, _num, _line in plan):
        return None, ("nothing would record this abandon on GitHub (no reason comment is "
                      "planned), so deleting the worktree would leave no record; name the "
                      "feature's ticket in plan.yaml source_issues and re-run with "
                      "--close-sources")
    target, cause = _discard_target(feat_dir)
    if cause:
        return None, f"{cause}; run abandon in the feature's own linked worktree"
    return target, None


def _unsigned_preflight(run, plan):
    """Refusals (i)-(iv), each before any GitHub write; returns the validated discard target."""
    target, cause = _unsigned_refusal(run.feat_dir, plan)
    if cause:
        die(f"abandon refused: {cause}. No GitHub write was made.")
    # A working-file lookup that fails refuses here, before any GitHub write (DEC-263).
    _working_targets(run.feat_dir)
    code = _discard_worktree(target, run.discard_uncommitted, dry_run=True)
    if code == 4:
        die("abandon refused: discarding would destroy the uncommitted or untracked work listed "
            "above. No GitHub write was made. Save what must be kept outside this worktree or on "
            "another branch (abandon deletes this one), or re-run with --discard-uncommitted.")
    if code != 0:
        die("abandon refused: the discard target is not eligible, as the lines above name (not "
            "a linked worktree, not the checkout abandon runs in, a detached HEAD, the default "
            "branch, or a branch other than the one feature.json records). No GitHub write was "
            "made. Run abandon in the feature's own linked worktree on that branch.")
    return target


def _discard_target(feat_dir):
    """(target, None) or (None, cause); target is (REPO, ID, TOP, BRANCH) for
    feature-worktree.py discard, resolved once so the deletion names only what abandon
    validated. The id is the feature directory's own name as given, never a link's target, and
    the checkout and branch must both be that feature's: worktree <id>, branch feat/<id>."""
    r = _feature_git(feat_dir, ["rev-parse", "--show-toplevel"])
    if r.returncode != 0:
        return None, f"git could not resolve the checkout of {feat_dir}: {_git_detail(r)}"
    top = os.path.realpath(r.stdout.strip())
    repo, real_id = _discard_repo(feat_dir)
    if repo is None:
        return None, f"no feature-worktree.py repository resolves for {feat_dir}"
    fid = os.path.basename(os.path.normpath(os.path.abspath(feat_dir)))
    branch = _feature_doc(feat_dir).get("branch")
    cause = _identity_cause(feat_dir, fid, real_id, top, branch)
    return (None, cause) if cause else ((repo, fid, top, branch), None)


def _discard_repo(feat_dir):
    """(feature-worktree.py --repo for FEAT_DIR's segment or None, the resolved directory name)."""
    parts = os.path.realpath(os.path.abspath(feat_dir)).split(os.sep)
    segment = parts[-3] if len(parts) >= 4 and parts[-4] == ".harness" and parts[-2] == "features" else None
    return (worktree_terminal.repo_arg_for_segment(segment) if segment else None), parts[-1]


def _identity_cause(feat_dir, fid, real_id, top, branch):
    """Why the discard target is not feature FID's own, or None."""
    if os.path.islink(os.path.normpath(os.path.abspath(feat_dir))) or real_id != fid:
        return (f"the feature directory {feat_dir} is a link (to {real_id}), not feature "
                f"{fid} itself")
    if os.path.basename(top) != fid:
        return (f"the checkout {top} is not feature {fid}'s own worktree (its id is "
                f"{os.path.basename(top)})")
    if branch != f"feat/{fid}":
        return f"feature.json records branch {branch!r}, not feature {fid}'s own feat/{fid}"
    return None


def _discard_args(target, discard_uncommitted):
    """feature-worktree.py discard's arguments for TARGET, with the force flag abandon was
    authorised with: what the discard runs and what a failed cleanup tells the operator to run."""
    repo, fid, top, branch = target
    return (["discard", "--repo", repo, "--id", fid, "--expect-worktree", top, "--expect-branch",
             branch] + (["--discard-uncommitted"] if discard_uncommitted else []))


def _discard_worktree(target, discard_uncommitted, dry_run):
    """Run feature-worktree.py discard on TARGET; echo its output and return its exit code."""
    cmd = ([sys.executable, os.path.join(_BIN_DIR, "feature-worktree.py")]
           + _discard_args(target, discard_uncommitted) + (["--dry-run"] if dry_run else []))
    r = subprocess.run(cmd, cwd=_BIN_DIR, capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    sys.stderr.write(r.stderr)
    return r.returncode


def _abandon_github_writes(run, plan, rec):
    """Every GitHub write of the plan; returns the required writes that did not land as
    [(kind, number)] (reason comments, milestone, closes). Detach, reseat and labels stay
    best-effort and are not counted."""
    # H1 (FEAT-2452 c1): a failed label create is a reported gap, never the mirror SKIP.
    label_gap = ensure_labels(run.repo, {"abandoned"}) if plan else None
    superseded = plan and run.successor is not None
    superseded_gap = ensure_labels(run.repo, {"superseded"}) if superseded else None
    if superseded_gap:
        print(f"gh-sync: ERROR - the superseded label could not be created, so no ticket is "
              f"labelled superseded: {superseded_gap}", file=sys.stderr)

    # NOTHING IN THIS LOOP MAY EXIT: `gh()` would skip() mid-batch and strand a closed card at
    # Done (probe #860). `gh_try` returns instead.
    unlanded = []

    def _close_and_reseat(num, what):
        """Close one ticket not_planned, then reseat its card to the backlog BEFORE the
        cosmetic labels, so no label failure can leave a card at Done."""
        ok, out = gh_try(["api", "-X", "PATCH", f"repos/{run.repo}/issues/{num}",
                          "-f", "state=closed", "-f", "state_reason=not_planned"])
        if not ok:
            print(f"gh-sync: ERROR - could not close {what} #{num}: {out}", file=sys.stderr)
            unlanded.append((what, num))
            return
        print(f"gh-sync: {what} #{num} closed (not_planned)")
        _to_backlog(run.board, run.repo, num)
        _label_abandoned(run.repo, num, label_gap)
        if superseded and not superseded_gap:
            _label_superseded(run.repo, num)

    _apply_abandon_plan(plan, rec, run.repo, run.body, _close_and_reseat, unlanded)
    return unlanded


def _label_abandoned(repo, num, label_gap):
    """Attach the cosmetic `abandoned` label to a closed ticket, only when its create succeeded.
    Either failure -- the create (`label_gap`) or the attachment -- is a reported gap."""
    ok, out = (False, label_gap) if label_gap else gh_try(
        ["issue", "edit", str(num), "--repo", repo, "--add-label", "abandoned"])
    if not ok:
        print(f"gh-sync: ERROR - #{num} closed but not labelled `abandoned`: {out}",
              file=sys.stderr)


def _label_superseded(repo, num):
    """Attach `superseded` to a closed ticket; a failure is a reported gap, never a halt."""
    ok, out = gh_try(["issue", "edit", str(num), "--repo", repo, "--add-label", "superseded"])
    if not ok:
        print(f"gh-sync: ERROR - #{num} closed but not labelled `superseded`: {out}",
              file=sys.stderr)


def _apply_abandon_plan(plan, rec, repo, reason_file, close_and_reseat, unlanded):
    """Every write in the plan, in plan order; one failure never stops the next (see cmd_abandon).
    A failed reason comment or milestone close is appended to UNLANDED."""
    for kind, num, _line in plan:
        if not _apply_abandon_step(kind, num, rec, repo, reason_file, close_and_reseat):
            unlanded.append((kind, num))


def _apply_abandon_step(kind, num, rec, repo, reason_file, close_and_reseat):
    """One plan entry. False only for a failed reason comment or milestone close; a failed close
    reports through CLOSE_AND_RESEAT."""
    if kind in _ABANDON_COMMENT_TARGET:
        return _post_abandon_reason(repo, num, reason_file, _ABANDON_COMMENT_TARGET[kind])
    if kind == "milestone":
        return _close_milestone(repo, num)
    if kind == "issue" and rec["parent"] is not None:
        _detach_from_parent(repo, rec["parent"], num)
    close_and_reseat(num, kind)
    return True


def _post_abandon_reason(repo, num, reason_file, what="parent"):
    ok, out = gh_try(["issue", "comment", str(num), "--repo", repo, "--body-file", reason_file])
    if ok:
        print(f"gh-sync: reason posted on {what} #{num}")
    else:
        print(f"gh-sync: ERROR - reason not posted on {what} #{num}: {out}", file=sys.stderr)
    return ok


def _close_milestone(repo, num):
    ok, out = gh_try(["api", "-X", "PATCH", f"repos/{repo}/milestones/{num}", "-f", "state=closed"])
    if ok:
        print(f"gh-sync: milestone #{num} closed")
    else:
        print(f"gh-sync: ERROR - milestone #{num} not closed: {out}", file=sys.stderr)
    return ok


def _report_abandon_gaps(failed, plan, rec, held=()):
    if failed:
        nums = ", ".join(f"#{n}" for n in failed)
        print(f"gh-sync: FAILED {len(failed)} of {len(plan)} — {nums} did not close and "
              f"nothing downstream reports it")
    parent_held = any(role == "parent" for _num, role in held)
    if not parent_held and not any(kind in _ABANDON_COMMENT_TARGET for kind, _num, _line in plan):
        print("gh-sync: no parent recorded — reason not posted")
    if rec["milestone"] is None:
        print("gh-sync: no milestone recorded — nothing to close")


def _retry_command(feat_dir):
    """working_files.retry_command, or a sentence naming why none resolves - a report printed
    after a station landed must never become a traceback."""
    try:
        return working_files.retry_command(feat_dir)
    except working_files.WorkingFilesError as exc:
        return f"feature-worktree.py clean (no command resolves: {exc})"


def _working_targets(feat_dir):
    """The working files cleanup would remove (working_files.targets), resolving the owner root
    only when feature.json lists a project note. A lookup failure is a caller-visible refusal:
    nothing has been written when this runs."""
    try:
        owner_root = (feature_corpus.owner_root(feat_dir)
                      if working_files.project_notes(feat_dir) else None)
        return working_files.targets(feat_dir, owner_root)
    except (working_files.WorkingFilesError, feature_corpus.CorpusError) as exc:
        die(f"the feature's working files could not be listed: {exc}")


def _clean_before_discard(feat_dir, target, discard_uncommitted):
    """Remove a pre-signature abandon's local working files and listed project notes (DEC-263).

    Runs only once every required GitHub write has landed, so GitHub holds the record, and
    before the discard deletes the worktree, so the project notes feature.json lists can still
    be read. Any failure - a refused layout, an owner root that does not resolve, an OSError
    mid-removal - is reported with what was already removed, keeps the worktree and branch and
    exits 4: no landed record exists for `feature-worktree.py clean` to accept, so the operator
    removes the rest by hand and runs the discard alone, never abandon again. That discard is
    printed on its own line, shell-quoted, with the force flag abandon was authorised with."""
    removed = []

    def emit(line):
        print(f"gh-sync: {line}")
        if line.startswith("removed "):
            removed.append(line[len("removed "):])

    try:
        owner_root = (feature_corpus.owner_root(feat_dir)
                      if working_files.project_notes(feat_dir) else None)
        working_files.clean(feat_dir, owner_root, emit=emit)
    except (working_files.WorkingFilesError, feature_corpus.CorpusError, OSError) as exc:
        print(f"gh-sync: the GitHub writes landed, but working-file cleanup failed: {exc}",
              file=sys.stderr)
        for path in removed:
            print(f"gh-sync: removed before the failure: {path}", file=sys.stderr)
        print("gh-sync: the worktree and branch are kept - do not re-run abandon; its GitHub "
              "writes have landed. Remove the remaining working files by hand, then delete both "
              "with:", file=sys.stderr)
        print("    " + shlex.join(["python3", os.path.join(_BIN_DIR, "feature-worktree.py")]
                                  + _discard_args(target, discard_uncommitted)), file=sys.stderr)
        sys.exit(4)


def _successor_arg(value):
    if value == "none":
        return None
    if value is None or not value.isdigit() or int(value) <= 0:
        die("--superseded-by needs a positive integer or literal 'none'")
    return int(value)


def _successor_prefix(successor):
    return (f"Superseded by #{successor}: " if successor is not None
            else "No successor was named: ")


def _successor_comment_file(reason_file, successor):
    """A temp file holding the UTF-8 prefix then the reason file's bytes unchanged: binary both
    ways, so no newline is translated and a CRLF reason stays CRLF."""
    reason_file = post_body_path(reason_file, "--reason-file")
    with open(reason_file, "rb") as f:
        reason = f.read()
    handle = tempfile.NamedTemporaryFile("wb", delete=False)
    try:
        handle.write(_successor_prefix(successor).encode("utf-8") + reason)
        return handle.name
    finally:
        handle.close()

def _backlog_receipt_path(feat_dir):
    return os.path.join(feat_dir, "backlog-issues.json")


def _load_backlog_receipt(feat_dir):
    """backlog-issues.json (T-06, REQ-08): net-new, present ONLY on the available path
    (D-13 as amended — compatibility mode never creates or reads it). Absent, empty or
    non-mapping content reads as {}: this file has no legacy caller and no schema of its
    own to enforce a louder refusal against, unlike load_recorded's feature.json."""
    path = _backlog_receipt_path(feat_dir)
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        text = f.read()
    if not text.strip():
        return {}
    try:
        doc = json.loads(text)
    except ValueError:
        return {}
    return doc if isinstance(doc, dict) else {}


def _save_backlog_entry(feat_dir, key, entry):
    """Merge one item's entry into backlog-issues.json through harness_merge.locked_update
    DIRECTLY (T-06 intent section 5) — the same fcntl lock, same-directory tempfile, fsync
    and os.replace load_recorded/save_recorded already use in this file for feature.json,
    never a second lock or rename primitive and never a truncating open(path, "w"). A
    crash mid-write leaves the receipt byte-identical to its previous content or
    completely written — never truncated, because a reader that observes an empty receipt
    re-creates issues that already exist (the exact defect gh-sync.py:441-449 documents)."""
    path = _backlog_receipt_path(feat_dir)

    def transform(base):
        doc = {}
        if base:
            try:
                loaded = json.loads(base.decode("utf-8"))
            except ValueError:
                loaded = None
            if isinstance(loaded, dict):
                doc = loaded
        doc[key] = entry
        return (json.dumps(doc, indent=2) + "\n").encode("utf-8")

    harness_merge.locked_update(path, transform)


_BACKLOG_NATURES = ("bug", "chore", "enhancement")


def _parse_backlog_items(items):
    """Validate every item BEFORE any gh call (main runs this ahead of load_config) and over
    the WHOLE list, stopping at the first bad item. Each item is nature:<exposure>:title
    (FEAT-2682, DEC-260). A bad nature or empty title dies (exit 1) as before; a missing,
    malformed or discounted exposure refuses (exit 2). Returns (nature, title, key,
    exposure_line) per item; the receipt key stays nature:title (no exposure in it)."""
    parsed = []
    for item in items:
        nature, _, rest = item.partition(":")
        if nature not in _BACKLOG_NATURES or not rest:
            die(f"backlog item must be nature:<exposure>:title (bug|chore|enhancement), got {item!r}")
        exposure_text, sep, raw_title = rest.partition(":")
        if not sep:
            refuse(f"backlog item {item!r} carries no exposure - write "
                   f"nature:trigger/vs_today/control:title or nature:unrated=<reason>:title (DEC-260)")
        exposure_line = _backlog_exposure_line(item, exposure_text.strip())
        title = _backlog_title(item, raw_title)
        parsed.append((nature, title, f"{nature}:{title}", exposure_line))
    return parsed


def _backlog_title(item, raw_title):
    """One item's title, or a refusal. A title that starts with whitespace means the
    exposure was cut at a ':' inside an unrated reason ('unrated=see: link:title'), which
    would otherwise file a wrong title and reason; an empty title dies as before."""
    if raw_title[:1].isspace():
        refuse(f"backlog item {item!r}: the title starts with whitespace, so the exposure "
               f"was probably cut at a ':' inside an unrated reason - an unrated reason may "
               f"not contain ':', and the title follows the exposure's ':' directly (DEC-260)")
    title = raw_title.strip()
    if not title:
        die(f"backlog item must be nature:<exposure>:title (bug|chore|enhancement), got {item!r}")
    return title


def _backlog_exposure_line(item, text):
    """The issue-body line stating one item's DEC-260 exposure, or refuse(): an unrated item
    needs a reason; a rated one needs three parts in the closed values; a discounted one is
    never filed, and no flag, argument or environment variable admits it."""
    unrated = panel_findings.EXPOSURE_UNRATED + "="
    if text.startswith(unrated):
        reason = text[len(unrated):].strip()
        if not reason:
            refuse(f"backlog item {item!r}: unrated needs a one-line reason, unrated=<reason> (DEC-260)")
        return f"Exposure (DEC-260): unrated - {reason}"
    parts = text.split("/")
    if len(parts) != 3:
        refuse(f"backlog item {item!r}: exposure {text!r} must be trigger/vs_today/control "
               f"or unrated=<reason> (DEC-260)")
    exposure = dict(zip(("trigger", "vs_today", "control"), parts))
    faults = panel_findings.exposure_faults(exposure)
    if faults:
        refuse(f"backlog item {item!r}: {'; '.join(faults)} (DEC-260)")
    if panel_findings.is_discounted(exposure):
        refuse(f"backlog item {item!r} is discounted by the practicality rule (DEC-260): a "
               f"contrived trigger no worse than today and not adversary-controlled never "
               f"becomes a backlog issue")
    return f"Exposure (DEC-260): trigger {parts[0]}, vs_today {parts[1]}, control {parts[2]}"


def _required_backlog_issue_types(parsed, rec, issue_types):
    """The native type NAMES this backlog invocation needs declared, mapped to the
    canonical override key ("Bug"/"Feature"/"Task") that produced each — every item this
    run will CREATE, plus every already-recorded item whose typed value is not yet True
    (a crashed prior run's remnant — case H is the discriminating test). Raises
    github.issue_types.UnknownWorkNature for an unmapped nature."""
    required = {}
    for nature, _title, key, _exposure in parsed:
        entry = rec.get(key)
        if isinstance(entry, dict) and entry.get("typed") is True:
            continue
        name = github.issue_types.type_for_nature(nature, issue_types)
        required[name] = github.issue_types.DEFAULT_TYPE_BY_NATURE[nature]
    return required


def _refuse_undeclared_backlog_types(repo, parsed, rec, issue_types, declared):
    """REQ-07 on the backlog route: refuse before ANY issue create or type-apply when a
    required type name is not declared by `repo` — computed over the WHOLE item list,
    already-recorded remnants included, before any create and before any type-apply."""
    try:
        required = _required_backlog_issue_types(parsed, rec, issue_types)
    except github.issue_types.UnknownWorkNature as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
    missing = github.issue_types.missing_types(set(required), declared)
    if not missing:
        return
    for name in missing:
        print(github.issue_types.refusal_text(repo, name, required[name]), file=sys.stderr)
    sys.exit(2)


def _backlog_create(feat_dir, repo, feat, nature, title, key, state, exposure_line):
    """Create one backlog item's issue (section 4's label rule) and, on the available
    path only, record it immediately with typed false (DEC-131's record-after-every-
    create rule) — never on the compatibility path, which has no receipt at all."""
    if state == "available":
        labels = ["harness"]
    else:
        labels = ["harness"] + ([nature] if nature != "enhancement" else [])
    args = ["issue", "create", "--repo", repo, "--title", title,
            "--body", f"Residual finding from {feat}, accepted at the ship briefing. {exposure_line}"]
    for l in labels:
        args += ["--label", l]
    url = gh(args)
    number = _created_issue_number(args, url)
    if state == "available":
        _save_backlog_entry(feat_dir, key, {"number": number, "typed": False})
    print(f"gh-sync: backlog issue #{number} [{', '.join(labels)}] — {title}")


def _backlog_create_or_skip(feat_dir, repo, feat, nature, title, key, exposure_line):
    """Available-path create-or-skip (section 5): read the receipt fresh at the top of
    this item's step; an item already recorded with a number is never re-created and
    never re-read from GitHub — the local receipt is the only key."""
    rec = _load_backlog_receipt(feat_dir)
    entry = rec.get(key)
    if isinstance(entry, dict) and "number" in entry:
        print(f"gh-sync: backlog item {key!r} already issue #{entry['number']} — skipping")
        return
    _backlog_create(feat_dir, repo, feat, nature, title, key, "available", exposure_line)


def _backlog_apply_type(feat_dir, repo, key, nature, issue_types, declared):
    """Available-path backfill (section 5), run AFTER every item has had its create-or-
    skip step: apply the type for every item whose recorded typed value is not exactly
    True — freshly created this run, or a remnant from a crashed prior one — then promote
    it to True. Reads fresh so a create just recorded above is what this sees."""
    rec = _load_backlog_receipt(feat_dir)
    entry = rec.get(key)
    if not isinstance(entry, dict) or entry.get("typed") is True:
        return
    type_id = declared[github.issue_types.type_for_nature(nature, issue_types)]
    apply_issue_type(repo, entry["number"], type_id)
    entry["typed"] = True
    _save_backlog_entry(feat_dir, key, entry)


def cmd_backlog(feat_dir, repo, parsed, issue_types=None):
    """User-accepted residual findings -> plain backlog issues (DEC-138, FEAT-55 T-06).

    Called by the MAIN SESSION after the briefing decision, with one arg per accepted
    residual as `nature:<exposure>:title` (nature: bug|chore|enhancement; exposure:
    trigger/vs_today/control in DEC-260's values, or unrated=<reason>). main validates
    every item before config resolution and before any gh call, refusing a missing,
    malformed or discounted exposure with exit 2 (FEAT-2682); `parsed` is that validated
    list. No milestone — these belong to no feature yet; a later plan cycle may absorb
    them. This is the only entry point for findings: digests never write to GitHub directly.

    Detection runs ONCE PER INVOCATION, unconditionally, as the FIRST statement of this
    function — before the item loop (section 2). Where the repo does not declare
    native Issue Types, this behaves byte for byte as it always has: no receipt is read
    or written, no item is ever skipped, and a rerun duplicates exactly as it does today
    (D-13, section 5) — a net-new file plus duplicate suppression on that path was never
    granted. Creation happens for every item BEFORE any type is applied (a two-phase
    split, matching cmd_open/_backfill_issue_types): a type-apply failure aborts the
    whole invocation the same way any other gh() failure does, and must not orphan a
    later item's create.
    """
    state, declared, _message = detect_issue_types(repo)
    feat = os.path.basename(os.path.abspath(feat_dir))
    if state != "available":
        for nature, title, key, exposure_line in parsed:
            _backlog_create(feat_dir, repo, feat, nature, title, key, state, exposure_line)
        return
    _backlog_typed(feat_dir, repo, feat, parsed, issue_types or {}, declared)


def _backlog_typed(feat_dir, repo, feat, parsed, issue_types, declared):
    """The native-Issue-Type path of cmd_backlog: refuse undeclared types over the whole
    list, create or skip each item by its receipt entry, then apply every pending type."""
    rec = _load_backlog_receipt(feat_dir)
    _refuse_undeclared_backlog_types(repo, parsed, rec, issue_types, declared)
    for nature, title, key, exposure_line in parsed:
        _backlog_create_or_skip(feat_dir, repo, feat, nature, title, key, exposure_line)
    for nature, _title, key, _exposure in parsed:
        _backlog_apply_type(feat_dir, repo, key, nature, issue_types, declared)


def _refuse_worktree_feature_dir(feat_dir, verb):
    """Exit 1 when feat_dir resolves under .claude/worktrees/: a decline recorded there would not
    survive the worktree's removal. skip-distill's (D-11) landed-record refusal."""
    # DEFECT TWO OF FEAT-41 T-10: A FEATURE DIR INSIDE A WORKTREE THAT IS ABOUT TO BE DELETED.
    # post-merge-sweep.py removes a landed feature's worktree, so a record written to a feature
    # dir under .claude/worktrees/ after its merge is written to a directory with minutes to live.
    #
    # THE REASON COMES FIRST, THEN THE PATH. A refusal that says only what to use instead is
    # indistinguishable from a stuck gate, and an agent that reads it as one retries from
    # somewhere else rather than moving the write. Same convention as T-09's denial.
    _resolved = os.path.realpath(os.path.abspath(feat_dir))
    if harness_boundary.WORKTREES_SEGMENT in _resolved.replace(os.sep, "/"):
        _owner = harness_boundary.worktree_owner(_resolved)
        _hint = ""
        if _owner and _owner[1]:
            # The same path under the OWNER root: everything up to the worktree root is
            # replaced, so the tail below WORKTREES_SEGMENT is dropped rather than reused.
            _tail = _resolved.replace(os.sep, "/").split(harness_boundary.WORKTREES_SEGMENT, 1)[1]
            _tail = "/".join(_tail.strip("/").split("/")[2:])
            _hint = f" The same feature directory in the main checkout is {os.path.join(_owner[1], _tail)}."
        die(f"this feature directory resolves inside a worktree which is about to be deleted, "
            f"so a record written here would not survive: {_resolved}.{_hint} "
            f"Run {verb} against the main checkout's copy — or, when the main checkout is busy "
            f"(another session, detached or dirty), against a plain `git clone` of the merged "
            f"default branch OUTSIDE .claude/worktrees/, then commit and push the record (#1986).")


_DECLINE_REASON_MAX = 240


def _skip_distill_refuse(msg):
    print(f"skip-distill: {msg}", file=sys.stderr)
    sys.exit(1)


def _skip_distill_reason(reason_file):
    """The reason file's text, whitespace runs collapsed and stripped; exit 1 when it is empty,
    unreadable or longer than the judgement ledger's 240 characters."""
    if reason_file is None:
        _skip_distill_refuse("--reason-file is required. Nothing was written or removed.")
    try:
        with open(reason_file, encoding="utf-8") as source:
            reason = " ".join(source.read().split())
    except (OSError, UnicodeDecodeError) as exc:
        _skip_distill_refuse(f"{reason_file} is unreadable ({exc}). Nothing was written or removed.")
    if not reason or len(reason) > _DECLINE_REASON_MAX:
        _skip_distill_refuse(f"the reason must be 1 to {_DECLINE_REASON_MAX} characters once "
                             f"whitespace is collapsed, got {len(reason)}. Nothing was written "
                             f"or removed.")
    return reason


def _decline_recorded(feature_json):
    try:
        doc = record_read.load_feature_json(feature_json) or {}
    except record_read.FeatureJsonError as exc:
        _skip_distill_refuse(f"{exc}. Nothing was written or removed.")
    return any(isinstance(e, dict) and str(e.get("kind", "")).strip() == "distill"
               and str(e.get("decision", "")).strip() == "declined"
               for e in doc.get("judgements") or [])


def _feature_worktree(argv, owner):
    """feature-worktree.py through the absolute bin path, bound to the owner checkout: its cwd and
    the resolver's override (harness_boundary.PROJECT_DIR_ENV, set through the resolver's own
    constant as check-plan-routes.py does) both name it, so a stale override in the caller's
    environment cannot point the child at another checkout's copy of the feature. Its lines are
    relayed prefixed `gh-sync: `. Returns its exit code, or None after reporting that it could
    not be launched."""
    env = dict(os.environ)
    env[harness_boundary.PROJECT_DIR_ENV] = owner
    try:
        r = subprocess.run([sys.executable, os.path.join(_BIN_DIR, "feature-worktree.py")] + argv,
                           cwd=owner, env=env, capture_output=True, text=True)
    except OSError as exc:
        print(f"gh-sync: feature-worktree.py could not be launched: {exc}", file=sys.stderr)
        return None
    for line in (r.stdout + r.stderr).splitlines():
        print(f"gh-sync: {line}")
    return r.returncode


def _record_decline(feat_abs, feat_id, feature_json, reason):
    """Append the distill declined judgement through feature-record.py, the one feature.json
    write route, after refusing a feature.json that carries uncommitted changes."""
    st = subprocess.run(["git", "-C", feat_abs, "status", "--porcelain", "--", feature_json],
                        capture_output=True, text=True)
    if st.returncode != 0:
        _skip_distill_refuse(f"git status failed for {feat_id}'s feature.json: {_git_detail(st)}. "
                             f"Nothing was written or removed.")
    if st.stdout.strip():
        _skip_distill_refuse(f"{feat_id}'s feature.json has uncommitted changes; commit or "
                             f"discard them first. Nothing was written or removed.")
    r = subprocess.run([sys.executable, os.path.join(_BIN_DIR, "feature-record.py"), "judgement",
                        "--file", feature_json, "--by", "operator", "--kind", "distill",
                        "--decision", "declined", "--reason", reason],
                       capture_output=True, text=True)
    if r.returncode != 0:
        lines = (r.stderr + r.stdout).strip().splitlines()
        print(f"gh-sync: FAILED - decline not recorded: {lines[-1] if lines else '(no output)'}; "
              f"nothing was removed", file=sys.stderr)
        sys.exit(1)
    for line in r.stdout.splitlines():
        print(f"gh-sync: {line}")


def _skip_distill_inputs(feat_dir, reason_file):
    """(absolute feature dir, reason, decline already recorded, owner root, clean argv) once
    every refusal has passed: the worktree refusal, the shipped check, the reason, a readable
    feature.json and a resolvable owner and clean command. Nothing has been written."""
    _refuse_worktree_feature_dir(feat_dir, "skip-distill")
    feat_abs = os.path.abspath(feat_dir)
    # SHIPPED, NOT MERELY `done` (DEC-262 D-01): a branch writes `done` before its merge, and a
    # decline whose cleanup ran then would delete the evidence of a record that has not landed.
    if not shipped.is_shipped(feat_abs):
        station = shipped.lenient_station(feat_abs)
        _skip_distill_refuse(f"{os.path.basename(feat_abs)} has not shipped (its plan.yaml reads "
                             f"{station or 'no station'}; shipped needs done there and on the "
                             f"default branch {shipped.default_branch() or '(unresolved)'}); a "
                             f"distill is declined only after ship. Nothing was written or "
                             f"removed.")
    reason = _skip_distill_reason(reason_file)
    declined = _decline_recorded(os.path.join(feat_abs, "feature.json"))
    try:
        owner = feature_corpus.owner_root(feat_abs)
        clean_argv = working_files.clean_argv(feat_abs)
    except (feature_corpus.CorpusError, working_files.WorkingFilesError) as exc:
        _skip_distill_refuse(f"{exc}. Nothing was written or removed.")
    return feat_abs, reason, declined, owner, clean_argv


def _commit_decline(feat_abs, reason, declined):
    """Record the decline unless one already is, then commit feature.json alone; a failed
    commit exits 1 (`gh-sync: FAILED —`) with nothing removed, and a re-run commits the
    recorded decline without recording a second."""
    feat_id = os.path.basename(feat_abs)
    feature_json = os.path.join(feat_abs, "feature.json")
    if declined:
        print("gh-sync: decline already recorded")
    else:
        _record_decline(feat_abs, feat_id, feature_json, reason)
    _commit_feature_records(feat_abs, ["feature.json"], f"{feat_id}: distill declined")


def cmd_skip_distill(feat_dir, reason_file, yes=False):
    """Record a declined distill on a shipped feature, commit it, then clean (FEAT-2641 D-11).

    Each step runs only after the one before succeeded: the worktree refusal and the shipped
    check (DEC-262 D-01); the reason; then, under --yes, one feature.json `distill: declined`
    judgement (none when one is already recorded), a commit of feature.json alone in its own
    checkout (never pushed), and only then feature-worktree.py clean --yes, bound to that
    checkout, which removes the retained worktree's copy when one exists. A failed commit exits
    1 with nothing removed and a re-run commits the recorded decline; a clean that fails or
    cannot be launched exits 4 naming the clean command. Without --yes it prints what it would
    record and remove and changes nothing. No GitHub write, ever."""
    feat_abs, reason, declined, owner, clean_argv = _skip_distill_inputs(feat_dir, reason_file)
    if not yes:
        print("gh-sync: decline already recorded" if declined else
              f"gh-sync: would record judgement distill: declined ({reason})")
        _feature_worktree([a for a in clean_argv if a != "--yes"], owner)
        print("gh-sync: re-run with --yes to record the decline and remove them")
        return
    _commit_decline(feat_abs, reason, declined)
    code = _feature_worktree(clean_argv, owner)
    if code != 0:
        failure = "could not be launched" if code is None else f"exited {code}"
        print(f"gh-sync: distill decline was recorded, but working-file cleanup failed "
              f"(feature-worktree.py clean {failure}) - retry the cleanup alone with: "
              f"{_retry_command(feat_abs)} - do not re-run skip-distill", file=sys.stderr)
        sys.exit(4)


def cmd_ship(feat_dir, repo, board, body_file=None):
    """Terminal state: lands every recorded card at the board's DONE STATION, and closes no
    issue at all. GitHub's own `Auto-close issue` workflow turns each station write into a
    close (DEC-203 items 1-4). Measured on board 3 on 2026-08-25: probe #847 moved to `Done`
    at 19:06:14Z and read CLOSED at 19:06:20Z.

    THE OPEN-CHILD TEST APPLIES TO `source_issues` AND THE PARENT ONLY, and the exemption for
    the task sub-issues is DECIDED, not omitted (D-10). REQ-03 states the rule unconditionally,
    so a later reader has to be able to see why this group is out of it. `cmd_open` is the only
    writer of `rec["issues"]`, and it creates each sub-issue FLAT, with no sub-issue of its own,
    so that group's recursion has depth 1 BY CONSTRUCTION. Checking each would add one
    `sub_issues` read per task sub-issue -- thirteen extra network calls on FEAT-34's
    acceptance run -- to prove a set that is empty by construction.

    THE MILESTONE PATCH STAYS. A milestone is not a card and has no station, so closing it is
    still the only way to record it finished.

    FAILURE POSTURE, unchanged (DEC-146): best-effort per card. A `BoardError` on one card
    prints one stderr line and the loop continues, the exit status stays 0, and there is no
    transaction across N `project_field_set` calls. git ignores a post-merge hook's exit status
    anyway, which is why `post-merge-sweep.py` greps this function's OUTPUT rather than its exit
    code.

    SHIP WRITES NO LOCAL RECORD (FEAT-2643 D-04). `finalize` committed `done` on the feature
    branch before the merge, and `main` refuses a ship for a feature that is not shipped
    (DEC-262) before any GitHub call, so ship runs after the merge from any checkout, the
    worktree included, and only mirrors what the default branch already says."""
    # BUG-1129: the validate PASS is still checked here, before the first irreversible GitHub
    # write, from feature.json's committed ledger (DEC-263 D-07). A refusal (exit 1), never a
    # SKIP: the sweep reads a SKIP as a clean no-op.
    _require_validate_pass(feat_dir, "ship")
    if body_file is not None:
        body_file = post_body_path(body_file, "--body-file")
    rec = load_recorded(feat_dir)
    if rec["milestone"] is None:
        doc = record_read.load_feature_json(os.path.join(feat_dir, "feature.json")) or {}
        recovery = record_schema.recovery_command_line(feat_dir, doc, repo)
        skip(f"no recorded milestone — there is nothing to close. "
             f"To create the receipt, {recovery}, then ship again.")

    # The comment is UNCONDITIONAL: posts on any recorded parent whatever its origin.
    if body_file is not None and rec["parent"] is not None:
        gh(["issue", "comment", str(rec["parent"]), "--repo", repo,
            "--body-file", body_file], capture=False)
        print(f"gh-sync: ship review posted on parent #{rec['parent']}")

    if board is None:
        print("gh-sync: no board configured — no card was moved")
        _ship_close_milestone(repo, rec)
        return

    done = "done"

    # Step 2 — the three groups, in the order they are written.
    children = sorted(rec["issues"].values())
    sources = list(rec["source_issues"])
    parents = [rec["parent"]] if rec["parent"] is not None else []

    # Step 3 — ONE board read for the cards this ship already knows about. It is NOT the whole
    # set: `first_open_child` discovers a parent's children from a `sub_issues` read during the
    # pass, and those numbers are fetched there, when they are known (issue #1541). The first
    # draft of this change asked only for the three groups below and reported every discovered
    # child as "not on the board" — the ship suite caught it, and the lesson is written here
    # rather than left for the next person: a targeted read must follow every number the code
    # can reach, not only the ones on disk.
    try:
        stations = github.board.board_stations_for(
            board, repo, list(children) + list(sources) + list(parents),
        )
    except (github.transport.GhError, github.board.BoardError) as e:
        print(f"gh-sync: ERROR - board read failed, no card moved: {e}", file=sys.stderr)
        stations = None

    held = []      # (card number, the child that held it)
    failed = []    # card numbers whose station write failed
    asked = set(children) | set(sources) | set(parents)  # numbers step 3 already requested

    def write_done(num):
        """Write one card's done station and, ON SUCCESS, REFRESH THE MAP IN PLACE.

        The refresh lives HERE, in the one helper every write site goes through, rather than
        after step 4's loop, so no future write site can forget it. It is not a tidiness
        point: a `source_issues` entry can itself be a child of the parent, or of a source
        evaluated later in the same pass. A map refreshed only for step 4's writes would still
        read such a card as open and skip a parent that should have landed.

        AN EXPLICIT STATION, NOT A project CONSULT (FEAT-41 T-06). DEC-203 makes `ship` the
        SOLE writer of the done station — project reports where a plan says a card belongs, and
        it is this pass that establishes the fact project will later report. Measured at this
        pin, routing it through project would also be wrong on its own terms: all 31 shipped
        features carry NO top-level station in plan.yaml, so project derives `review` for every
        one of them and this pass would write review where done belongs, 31 times over. T-07 is
        what populates that key; the consult belongs after it, not here.

        The map refresh and the failure list live in `_place`, which every write site in this
        file now shares."""
        return _place(board, repo, num, done, failed=failed, stations=stations)

    # Step 4 — the task sub-issues. No child check: see the docstring's D-10 paragraph.
    for num in children:
        write_done(num)

    def first_open_child(num):
        """(child number, parenthetical) for the LOWEST-numbered open child, or None.

        Raises on a failed `sub_issues` read: an UNKNOWN child set is never treated as
        childless, because that is the one error that would close someone else's live epic.

        A child counts as OPEN when its card is not at the done station. Both of
        `github.board.read_station`'s failure reasons count as open, and they are DISTINGUISHED in
        the parenthetical so the operator can tell an unstationed child from a missing one
        without running a second command."""
        ok, raw = gh_try(sub_issues_args(repo, num))
        if not ok:
            # FEAT-64: typed as the gh failure it is (was RuntimeError(raw)). str() now
            # carries factory_cli's canonical grammar with gh's captured stderr as the value,
            # so the operator line below reads `… card not moved: sub-issue list unreadable:
            # <gh stderr> — re-run ship once gh is reachable`.
            raise github.transport.GhError(sub_issues_args(repo, num), None, "", raw,
                                     "sub-issue list unreadable", raw,
                                     "re-run ship once gh is reachable")
        kids = artifact_accessors.parse_gh_json(
            raw, "sub-issues response") if raw and raw.strip() else []
        numbers = sorted(int(k["number"]) for k in kids
                         if isinstance(k, dict) and k.get("number") is not None)
        # THE DISCOVERED CHILDREN ARE FETCHED HERE, because here is the first moment they are
        # known. `asked` keeps a number that is genuinely off the board from being re-requested
        # on a later parent: absent-after-asking and never-asked look identical in `stations`,
        # and only one of them warrants another round trip.
        missing = [n for n in numbers if n not in stations and n not in asked]
        if missing:
            asked.update(missing)
            stations.update(github.board.board_stations_for(board, repo, missing))
        for kid in numbers:
            station, reason = github.board.read_station(stations or {}, kid)
            if station == done:
                continue
            note = "not on the board" if reason == "not on the board" else f"not at {done}"
            return (kid, note)
        return None

    # Step 5 — the source issues, then the parent. Only after step 4, so a parent whose only
    # open children are cards THIS RUN lands can still reach done in this run.
    for num in sources + parents:
        if stations is None:
            print(f"gh-sync: ERROR - #{num} not evaluated, the board read failed",
                  file=sys.stderr)
            failed.append(num)
            continue
        try:
            blocker = first_open_child(num)
        except (github.transport.GhError, artifact_accessors.ArtifactAccessError) as e:
            # SAME BUCKET as the board-read failure four lines above, and for the same
            # reason: this card did not reach done, and nothing downstream reports it. An
            # earlier cut printed and continued WITHOUT recording it, so the run exited 0
            # with no `FAILED` line -- which post-merge-sweep.py reads as a clean ship and
            # removes the worktree on. A network blip on one child list would have left the
            # ticket open and said nothing.
            print(f"gh-sync: ERROR - #{num} child list unreadable, card not moved: {e}",
                  file=sys.stderr)
            failed.append(num)
            continue
        if blocker is not None:
            kid, note = blocker
            print(f"gh-sync: HELD — #{num} waiting on open child #{kid} ({note})")
            held.append((num, kid))
            continue
        write_done(num)

    # Step 7 — the batch summary. TWO LINES, never one merged list.
    total = len(children) + len(sources) + len(parents)
    if held:
        pairs = ", ".join(f"#{n} (child #{c})" for n, c in held)
        print(f"gh-sync: HELD {len(held)} of {total} — {pairs}")
    if failed:
        names = ", ".join(f"#{n}" for n in failed)
        print(f"gh-sync: FAILED {len(failed)} of {total} — {names} did not reach Done and "
              f"nothing downstream reports it")
    if not held and not failed:
        print(f"gh-sync: every recorded card is at {done}")

    # Step 7c — REQ-06's compensating control (D-13). Runs ONCE per feature, HERE and nowhere
    # else, and AFTER every station write of this run, so a card this run moved to done does
    # not report itself as a STATION finding.
    #
    # WHY HERE. The Bash gate cannot see a close typed in another terminal or made in the web
    # UI, and this audit's STATION class is the only detector of what such a close leaves
    # behind. Running it at each station write was rejected: the leak happens when the harness
    # is NOT writing a station, so a station-change trigger catches it no sooner in practice,
    # at several times the cost.
    #
    # SHIP NEVER GATES ON THE AUDIT. A read failure means the audit COULD NOT RUN, which is
    # not a failed write: one stderr line, and the ship carries on at exit 0.
    _ship_audit(repo)

    _ship_close_milestone(repo, rec)


def _ship_audit(repo):
    """Run the board audit and print each finding under ship's own prefix.

    No audit line may carry the substring `gh-sync: SKIP` or `gh-sync: FAILED`.
    `post-merge-sweep.py` greps ship's combined output for both, and an audit finding is
    neither an environmental no-go nor a failed write -- a line carrying either literal would
    silently change worktree behaviour on a healthy run."""
    try:
        findings = board_lifecycle.audit_findings(repo)
    except (github.transport.GhError, github.board.BoardError, artifact_accessors.ArtifactAccessError,
            artifact_accessors.FleetError) as e:
        print(f"gh-sync: ERROR - the board audit could not run: {e}", file=sys.stderr)
        return
    for f in findings:
        print(f"gh-sync: audit — {f.message}")
    print(f"gh-sync: audit — {len(findings)} finding(s)")


def _ship_close_milestone(repo, rec):
    """The tail every ship path shares: the milestone PATCH. A milestone is not a card, so it
    is closed rather than stationed. Ship writes no station, pr or commit (FEAT-2643 D-04)."""
    gh(["api", "-X", "PATCH", f"repos/{repo}/milestones/{rec['milestone']}",
        "-f", "state=closed"])
    print(f"gh-sync: milestone #{rec['milestone']} closed")


def _refuse_unshipped_ship(feat_dir):
    """DEC-262: ship mirrors a feature the default branch already reads done. Refused before
    load_config, so an unshipped feature makes no GitHub call at all."""
    if not shipped.is_shipped(feat_dir):
        die(f"ship refused: {feat_dir} is not shipped — its station is not done both locally "
            f"and on the default branch {shipped.default_branch()}. Run `gh-sync.py finalize` "
            f"on the feature branch, merge it, then ship. No GitHub state was changed.")


def main():
    harness_yaml.require_or_die()
    argv = sys.argv[1:]
    parent_arg = None
    if "--parent" in argv:
        i = argv.index("--parent")
        if i + 1 >= len(argv):
            die("--parent needs a value")
        parent_arg = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    successor_arg = None
    if "--superseded-by" in argv:
        i = argv.index("--superseded-by")
        if i + 1 >= len(argv):
            die("--superseded-by needs a value")
        successor_arg = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    reason_file = None
    if "--reason-file" in argv:
        i = argv.index("--reason-file")
        if i + 1 >= len(argv):
            die("--reason-file needs a value")
        reason_file = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    body_file = None
    if "--body-file" in argv:
        i = argv.index("--body-file")
        if i + 1 >= len(argv):
            die("--body-file needs a value")
        body_file = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    discard_uncommitted = "--discard-uncommitted" in argv
    if discard_uncommitted:
        argv.remove("--discard-uncommitted")
    yes_flag = False
    if "--yes" in argv:
        i = argv.index("--yes")
        yes_flag = True
        argv = argv[:i] + argv[i + 1:]
    close_sources_flag = False
    if "--close-sources" in argv:
        i = argv.index("--close-sources")
        close_sources_flag = True
        argv = argv[:i] + argv[i + 1:]
    if len(argv) < 2:
        die("usage: gh-sync.py open|start-task|abandon|finalize|ship|skip-distill|backlog|"
            "status|recover-terminal "
            "<feature-dir> [T-NN | nature:<exposure>:title ... | <Status>] [--parent <n>] "
            "[--superseded-by <positive integer|none>] [--reason-file <path>] "
            "[--body-file <path>] [--close-sources] [--discard-uncommitted] [--yes]")
    cmd, feat_dir = argv[0], argv[1]
    _check_flag_scope(cmd, {"--yes": yes_flag, "--close-sources": close_sources_flag,
                            "--superseded-by": successor_arg is not None,
                            "--discard-uncommitted": discard_uncommitted})
    if not os.path.isdir(feat_dir):
        die(f"{feat_dir} is not a directory")
    backlog_items = None
    if cmd == "backlog":
        if len(argv) < 3:
            die("backlog needs at least one nature:<exposure>:title item")
        backlog_items = _parse_backlog_items(argv[2:])
    if successor_arg is not None:
        _successor_arg(successor_arg)  # D-06: a bad value exits 1 before any gh call
    if cmd == "finalize":
        cmd_finalize(feat_dir)
        return
    if cmd == "ship":
        _refuse_unshipped_ship(feat_dir)
    _abs = os.path.abspath(feat_dir)
    _d = _abs
    while (not os.path.isfile(os.path.join(_d, ".harness", "team-config.yaml"))
           and _d != os.path.dirname(_d)):
        _d = os.path.dirname(_d)
    root = _d if os.path.isfile(os.path.join(_d, ".harness", "team-config.yaml")) else (
        os.path.dirname(os.path.dirname(os.path.dirname(_abs))))
    if cmd == "skip-distill":
        # D-11: DISPATCHED BEFORE load_config. skip-distill makes no GitHub write, so github
        # config, github.sync and gh auth are never read and can never turn it into a SKIP.
        cmd_skip_distill(feat_dir, reason_file, yes_flag)
        return
    if cmd == "open":
        _BUILD_ENTRY["feat_dir"] = feat_dir
    try:
        repo, board, issue_types = load_config(root, feat_dir, cmd)
    except artifact_accessors.FleetError as e:
        print(f"gh-sync: {e}", file=sys.stderr)
        sys.exit(2)
    if cmd == "open":
        cmd_open(feat_dir, repo, parent_arg, issue_types)
    elif cmd == "start-task":
        if len(argv) < 3:
            die("start-task needs a T-NN")
        cmd_start_task(feat_dir, argv[2], repo, board)
    elif cmd == "abandon":
        cmd_abandon(feat_dir, repo, board, reason_file, yes_flag, close_sources_flag,
                    successor_arg, discard_uncommitted)
    elif cmd == "ship":
        cmd_ship(feat_dir, repo, board, body_file)
    elif cmd == "recover-terminal":
        cmd_recover_terminal(feat_dir, repo, parent_arg, yes_flag)
    elif cmd == "backlog":
        cmd_backlog(feat_dir, repo, backlog_items, issue_types)
    elif cmd == "status":
        if len(argv) < 3:
            die("status needs a Status value")
        cmd_status(feat_dir, argv[2], repo, board)
    else:
        die(f"unknown command {cmd!r}")


# Flags accepted by one command family only; any other command refuses them.
_FLAG_SCOPE = {"--yes": ("abandon", "recover-terminal", "skip-distill"),
               "--close-sources": ("abandon",), "--superseded-by": ("abandon",),
               "--discard-uncommitted": ("abandon",)}


def _check_flag_scope(cmd, given):
    for flag, present in given.items():
        if present and cmd not in _FLAG_SCOPE[flag]:
            die(f"{flag} is only accepted by {' and '.join(_FLAG_SCOPE[flag])}, not {cmd!r}")


if __name__ == "__main__":
    main()
