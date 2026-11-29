"""shipped.py — whether a feature has shipped, derived from the default branch (DEC-262, FEAT-2643 D-01).

A feature is shipped when its own plan.yaml station is `done` AND the default branch's snapshot of
the same repo-relative plan.yaml reads `done`. Shipped is never stored: a branch writes `done`
before its merge (`gh-sync.py finalize`), so `done` alone means "finished on this branch", and only
the default branch can say the work landed. The directory being present on the default branch is
not enough, because a feature's planning record can land there long before it ships.

The snapshot is `refs/remotes/origin/<default>` when that ref resolves, else `refs/heads/<default>`.
When both resolve, both must read `done`: a stale or diverged ref only ever causes more checking.
Every doubt — no git checkout, no default branch, no ref, no blob, a git error, undecodable bytes —
is "not shipped", and the feature keeps every check. HEAD and the index are never read: a pull
request's merge-ref checkout tracks the feature at `done` before it merges.

`landed_commits` is that default-branch half alone, from committed bytes only, for any station:
`feature-worktree.py clean` authorises cleanup from it and reads the same commits' feature.json
through `committed_text` (DEC-263).

No json, yaml or harness_yaml load happens here: the station is one line of text.
"""
import os
import re
import subprocess
import sys

_BIN_DIR = os.path.dirname(os.path.abspath(__file__))
_GIT_TIMEOUT = 60

# SHIPPED IS ONE LINE OF TEXT, NEVER A PARSE (FEAT-2206). A shipped feature is checked for
# nothing, so deciding that a feature shipped must not depend on anything that can change after
# it shipped: not the strict plan loader, not the plan schema, not the YAML library. The decision
# reads exactly one column-zero `status:` line. Anything else -- no plan, unreadable bytes, no such
# line, two status keys whatever their values, a status nested under another key -- is "not
# shipped", and the feature keeps every check (fail closed: a plan nobody can read is never
# silently excused). Keys are counted before any value is read, so a second declaration whose
# value is a list, empty or a number still makes the plan ambiguous rather than invisible.
_STATUS_KEY = re.compile(r"""^(['"]?)status\1[ \t]*:""", re.M)
_STATUS_LINE = re.compile(r"^status:[ \t]*(['\"]?)([A-Za-z][\w-]*)\1[ \t]*(?:#.*)?$", re.M)

_PLAN_PATH = re.compile(r"^\.harness/(?:[^/]+/)?features/[^/]+/plan\.yaml$")

# (top level, ref) -> (commit, {repo-relative plan.yaml path: station}), or None when the ref
# exists in no form, loose, packed or symbolic. A ref that exists but does not resolve to a
# commit (dangling, a symbolic ref to a missing target, unreadable, not a commit), or whose read
# FAILED, is (None, {}): it resolves and reads no station, so it can never be mistaken for an
# absent ref (OQ-C6-SHIPPED, MF-C7-2, MF-C8-1). One ls-tree and one cat-file --batch per entry,
# whatever the feature count.
_SNAPSHOTS = {}
# directory holding feature directories -> its git top level (realpath), or None.
_TOPS = {}
_BRANCH = []


def station_of_text(text):
    """The single top-level `status:` token of plan text, or "" on any doubt."""
    if len(_STATUS_KEY.findall(text)) != 1:
        return ""
    found = _STATUS_LINE.findall(text)
    return found[0][1] if len(found) == 1 else ""


def lenient_station(feature_dir):
    """The station on plan.yaml's single top-level `status:` line, or "" when the plan does not
    declare exactly one top-level status key, or that one key's value is not a plain token."""
    try:
        with open(os.path.join(feature_dir, "plan.yaml"), encoding="utf-8") as fh:
            text = fh.read()
    except (OSError, UnicodeDecodeError):
        return ""
    return station_of_text(text)


def default_branch():
    """The Harness repository's default branch name, from feature-worktree.py's resolve_repo, or
    None when it cannot be resolved. Resolved once per process."""
    if not _BRANCH:
        _BRANCH.append(_resolve_default_branch())
    return _BRANCH[0]


def _resolve_default_branch():
    if _BIN_DIR not in sys.path:
        sys.path.insert(0, _BIN_DIR)
    import artifact_accessors
    import harness_boundary
    try:
        feature_worktree = harness_boundary.load_repo_module(
            "_shipped_feature_worktree", os.path.join(_BIN_DIR, "feature-worktree.py"))
        return feature_worktree.resolve_repo("harness")[2]
    except (SystemExit, artifact_accessors.FleetError):
        return None


def cache_clear():
    """Forget every resolved ref, snapshot, top level and default branch (tests move refs)."""
    _SNAPSHOTS.clear()
    _TOPS.clear()
    _BRANCH.clear()


def _run(cwd, args, stdin=None):
    """git's CompletedProcess (bytes), or None on a launch failure or a timeout."""
    try:
        return subprocess.run(["git", *args], cwd=cwd, input=stdin, capture_output=True,
                              timeout=_GIT_TIMEOUT)
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def _git(cwd, args, stdin=None):
    """git's stdout bytes, or None on a non-zero exit, a launch failure or a timeout."""
    r = _run(cwd, args, stdin)
    return r.stdout if r is not None and r.returncode == 0 else None


# git's own bound on a chain of symbolic refs.
_SYMREF_DEPTH = 5


def _symbolic_target(top, ref):
    """The ref `ref` names symbolically; None when it is not symbolic, direct or absent
    (`symbolic-ref -q` exits 1 and says nothing); "" when reading it failed: an unreadable ref
    or ref directory, a malformed or looping ref."""
    r = _run(top, ["symbolic-ref", "-q", ref])
    if r is None or r.stderr.strip() or r.returncode not in (0, 1):
        return ""
    return r.stdout.decode("utf-8", "replace").strip() if r.returncode == 0 else None


def _direct_commit(top, ref):
    """The commit the direct (loose or packed) ref `ref` names; None when none of exactly that
    name exists; "" when its object is not a commit or a read failed. for-each-ref names a
    dangling direct ref and warns on an unreadable one; it omits a symbolic ref whose target is
    missing, which is why _ref_commit asks symbolic-ref first."""
    r = _run(top, ["for-each-ref", "--format=%(refname)%00%(objectname)", ref])
    if r is None or r.returncode != 0 or r.stderr.strip():
        return ""
    want = ref.encode("utf-8") + b"\0"
    found = [line[len(want):] for line in r.stdout.splitlines() if line.startswith(want)]
    if not found:
        return None
    out = _git(top, ["rev-parse", "--verify", "-q", found[0].decode("ascii", "replace")
                     + "^{commit}"])
    return out.decode("ascii", "replace").strip() if out else ""


def _ref_commit(top, ref, depth=0):
    """The commit the full ref name `ref` names; None only when no ref of exactly that name
    exists in any form; "" when it exists but does not resolve to a commit, or a read failed. A
    symbolic ref resolves through its target by the same exact lookup, and a missing target
    refuses. Never rev-parse's DWIM, which reads a missing ref and a dangling one alike and
    falls back to other namespaces (MF-C7-2, MF-C8-1)."""
    target = _symbolic_target(top, ref)
    if target is None:
        return _direct_commit(top, ref)
    if not target.startswith("refs/") or depth >= _SYMREF_DEPTH:
        return ""
    return _ref_commit(top, target, depth + 1) or ""


def _top_level(feature_dir):
    """The realpath of the git top level holding `feature_dir`, or None. Cached per parent
    directory, so a corpus of N features under one `features/` costs one call."""
    parent = os.path.dirname(os.path.abspath(feature_dir))
    if parent not in _TOPS:
        out = _git(parent, ["rev-parse", "--show-toplevel"]) if os.path.isdir(parent) else None
        _TOPS[parent] = os.path.realpath(out.decode("utf-8", "replace").strip()) if out else None
    return _TOPS[parent]


def _blob_station(blob):
    """The one-line station of a blob's bytes, or "" when they are not UTF-8."""
    try:
        return station_of_text(blob.decode("utf-8"))
    except UnicodeDecodeError:
        return ""


def _parse_batch(out, paths):
    """{path: station} from `git cat-file --batch` output for `paths`, in order. A missing blob
    is left out, an undecodable one reads "", and a malformed stream yields {} (nothing reads
    done)."""
    stations, pos = {}, 0
    try:
        for path in paths:
            nl = out.index(b"\n", pos)
            header = out[pos:nl].split()
            pos = nl + 1
            if len(header) != 3:
                continue
            size = int(header[2])
            stations[path] = _blob_station(out[pos:pos + size])
            pos += size + 1
    except ValueError:
        return {}
    return stations


def _load_snapshot(top, ref):
    """(commit, {plan path: station}) at `ref`; None when the ref does not resolve; (None, {})
    when reading it failed."""
    commit = _ref_commit(top, ref)
    if not commit:
        return None if commit is None else (None, {})
    listing = _git(top, ["ls-tree", "-r", "--name-only", "-z", commit, "--", ".harness"])
    if listing is None:
        return commit, {}
    paths = [p for p in listing.decode("utf-8", "replace").split("\0") if _PLAN_PATH.match(p)]
    if not paths:
        return commit, {}
    request = "".join(f"{commit}:{p}\n" for p in paths).encode("utf-8")
    out = _git(top, ["cat-file", "--batch"], stdin=request)
    return commit, ({} if out is None else _parse_batch(out, paths))


def _snapshot(top, ref):
    key = (top, ref)
    if key not in _SNAPSHOTS:
        _SNAPSHOTS[key] = _load_snapshot(top, ref)
    return _SNAPSHOTS[key]


def _default_refs(branch):
    """The default branch's refs, the remote-tracking ref then the local branch."""
    return (f"refs/remotes/origin/{branch}", f"refs/heads/{branch}")


def landed_commits(top, rel, station, branch):
    """The default-branch commits whose committed plan.yaml at `rel` (repo-relative, "/"-separated)
    reads `station`: one per existing ref, the remote-tracking ref then the local branch, when
    every existing ref resolves and reads it; [] otherwise, and when neither exists. Committed
    bytes only: the working tree, HEAD and the index are never read."""
    present = [s for s in (_snapshot(top, ref) for ref in _default_refs(branch)) if s is not None]
    if not present or any(stations.get(rel) != station for _commit, stations in present):
        return []
    return [commit for commit, _stations in present]


def ref_readings(top, rel, branch):
    """[(ref, what it says)] for each default-branch ref, from the snapshots landed_commits
    reads, so a refusal names its cause: "is absent", "does not resolve to a commit", "lacks
    <rel>" or "reads <station>"."""
    readings = []
    for ref in _default_refs(branch):
        snap = _snapshot(top, ref)
        if snap is None:
            says = "is absent"
        elif snap[0] is None:
            says = "does not resolve to a commit"
        elif rel not in snap[1]:
            says = f"lacks {rel}"
        else:
            says = f"reads {snap[1][rel] or 'no single status line'}"
        readings.append((ref, says))
    return readings


def committed_text(top, commit, rel):
    """The UTF-8 text of the blob at `rel` in `commit`, or None when it is absent or undecodable."""
    blob = _git(top, ["cat-file", "blob", f"{commit}:{rel}"])
    try:
        return None if blob is None else blob.decode("utf-8")
    except UnicodeDecodeError:
        return None


def is_shipped(feature_dir):
    """True only when `feature_dir`'s plan.yaml reads `done` and so does the default branch's
    snapshot of it (DEC-262). Never raises; every doubt is False."""
    if lenient_station(feature_dir) != "done":
        return False
    top, branch = _top_level(feature_dir), default_branch()
    if top is None or branch is None:
        return False
    plan = os.path.realpath(os.path.join(feature_dir, "plan.yaml"))
    return bool(landed_commits(top, os.path.relpath(plan, top).replace(os.sep, "/"), "done",
                               branch))
