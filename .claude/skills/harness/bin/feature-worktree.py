#!/usr/bin/env python3
"""feature-worktree.py — the CLI that manages one git worktree per feature (FEAT-30 T-01/T-02).

Every worktree criterion in the BRIEF is verify-automated evidence integration, and prose
cannot be asserted (D-01) — so the worktree lifecycle ships as one CLI here, with `create`,
`list`, `path`, `remove`, `discard`, `behind` and `clean` subcommands. `discard` (FEAT-2643 D-06)
deletes the worktree AND its branch of a feature whose records will never land — an abandon before
signature — and has no landed-artifact gate; it removes only the checkout and branch its caller
names, so it can never delete a different one. `clean` removes a feature's local working files
(notes/, runs/, observations/, scratch/ and its listed project notes, DEC-263) through
bin/working_files.py once a committed record reads a terminal station: `done` or `abandoned` on
the default branch, or `abandoned` on the feature branch. It never reads a working tree for that
authority or for the project-note claims, which come from the same committed record.

--repo accepts exactly two forms:

  harness            the harness repository itself. owner_root is harness_boundary.resolve_root.
                      The repository path segment is the literal "harness". The default branch
                      is "main".
  owner/repo         a repository declared in .harness/factory/fleet.yaml's repos list. The
                      declaration is loaded with artifact_accessors.load_fleet(), the entry found
                      with factory_config.repo_entry(), owner_root taken from
                      factory_config.workspace_path(fleet, name), the repository path segment
                      from the part of the name after the slash, and the default branch from
                      that entry's default_branch field.

owner_root is ONE checkout. workspace_root is the CONTAINER that holds every served repository's
checkout. WORKTREES_SEGMENT is never joined to workspace_root directly — only to a resolved
owner_root — or every served repository's worktrees would land in one directory, destroying the
per-repository isolation this CLI exists to build.

A FLEET FEATURE HAS TWO WORKTREES (#2056, operator ruling A). Its planning artifacts — BRIEF,
plan.yaml, feature.json under `.harness/<segment>/features/<id>/` — live in the HARNESS repository
and are written on a harness branch reviewed by PR, so `--repo owner/repo` manages a PLANNING
worktree at `<harness>/.claude/worktrees/harness/<id>` beside the repository's CODE worktree at
`<owner_root>/.claude/worktrees/<segment>/<id>`. inflight_registry.feature_root resolves the
feature to the planning worktree by basename, which is where every governed write and claim goes.
`--repo harness` has one worktree, which is both.

The segment string itself (".claude/worktrees") is read from harness_boundary.WORKTREES_SEGMENT
and is not spelled a second time anywhere in this file.
"""
import argparse
import os
import re
import subprocess
import sys
import artifact_accessors
import feature_corpus
import harness_boundary
import working_files

_BIN_DIR = os.path.dirname(os.path.abspath(__file__))

# The flow-id form this CLI accepts: FEAT or BUG, a number, and an optional kebab slug — the same
# vocabulary branch-create-gate.py already accepts (see its `flow=$(printf ... FEAT|BUG ...)`).
_ID_RE = re.compile(r"^(FEAT|BUG)-[0-9]+[a-z0-9-]*$")


def dest_for(owner_root, segment, id):
    """The one function that computes a worktree's destination. Never reimplemented elsewhere."""
    return os.path.join(owner_root, harness_boundary.WORKTREES_SEGMENT, segment, id)


def resolve_repo(repo):
    """Return (owner_root, segment, default_branch) for --repo's two accepted forms. Exits 2 on
    every failure to resolve, per the CLI's contract."""
    if repo == "harness":
        return harness_boundary.resolve_root(_BIN_DIR), "harness", "main"

    if "/" not in repo:
        sys.stderr.write(
            f"feature-worktree: --repo {repo!r} is neither 'harness' nor an owner/repo name\n"
        )
        sys.exit(2)

    import factory_config
    try:
        fleet = artifact_accessors.load_fleet(factory_config.FLEET_PATH)
        entry = factory_config.repo_entry(fleet, repo)
    except artifact_accessors.FleetError as exc:
        sys.stderr.write(f"feature-worktree: {exc}\n")
        sys.exit(2)

    owner_root = factory_config.workspace_path(fleet, repo)
    segment = factory_config.segment_of(repo)
    return owner_root, segment, entry["default_branch"]


def targets(repo):
    """[(role, owner_root, worktree_segment, artifact_segment, default_branch)] for --repo, in
    creation order. `artifact_segment` names the `.harness/<segment>/features/` directory the
    worktree holds, or None for a code worktree, which holds no harness artifacts."""
    if repo == "harness":
        owner_root, segment, branch = resolve_repo(repo)
        return [("harness", owner_root, segment, segment, branch)]
    control_root, control_segment, control_branch = resolve_repo("harness")
    owner_root, segment, branch = resolve_repo(repo)
    return [("planning", control_root, control_segment, segment, control_branch),
            ("code", owner_root, segment, None, branch)]


def _run_git(args, cwd, stdin=None):
    return subprocess.run(["git"] + args, cwd=cwd, input=stdin, capture_output=True, text=True)


def _git_or_exit(args, cwd, stdin=None):
    """stdout of a git command that must succeed; its stderr and exit 4 otherwise."""
    r = _run_git(args, cwd, stdin)
    if r.returncode != 0:
        sys.stderr.write(r.stderr)
        sys.exit(4)
    return r.stdout


def _z(text):
    """The non-empty fields of git's NUL-separated (-z) output."""
    return [f for f in text.split("\0") if f]


def _ref_exists(cwd, ref):
    return _run_git(["rev-parse", "--verify", "--quiet", ref], cwd).returncode == 0


def _cut_point(owner_root, default_branch):
    """The ref a NEW feature branch is cut from: `origin/<default>` after one fetch (#2056).

    A local default branch can carry commits nobody has pushed — FEAT-01-kaya-platform's planning
    branch was cut from a local `main` holding an unpushed ship commit. A repository with no
    reachable origin falls back to the local branch and SAYS SO, the same named-fallback voice
    `behind` uses (#1850)."""
    if not _fetch_default(owner_root, default_branch,
                          f"cutting from LOCAL {default_branch} instead (#2056)."):
        return default_branch
    if _ref_exists(owner_root, f"refs/remotes/origin/{default_branch}"):
        return f"origin/{default_branch}"
    return "FETCH_HEAD"


def _fetch_default(cwd, default_branch, fallback):
    """Fetch origin/<default> once. A failed fetch is said aloud, naming the fallback."""
    fetch = _run_git(["fetch", "-q", "origin", default_branch], cwd)
    if fetch.returncode != 0:
        print(f"feature-worktree: COULD NOT FETCH origin/{default_branch} in {cwd}; {fallback}",
              file=sys.stderr)
        print(f"  {fetch.stderr.strip()}", file=sys.stderr)
    return fetch.returncode == 0


def _add_worktree(owner_root, dest, branch, default_branch):
    """(result, branch_was_new). A reused branch keeps its own history; a new one is cut from
    _cut_point."""
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if _ref_exists(owner_root, f"refs/heads/{branch}"):
        return _run_git(["worktree", "add", dest, branch], owner_root), False
    base = _cut_point(owner_root, default_branch)
    return _run_git(["worktree", "add", "-b", branch, dest, base], owner_root), True


def _undo_worktree(owner_root, dest, branch, branch_was_new):
    """Roll back a worktree this invocation just added, so a half-made pair is never left."""
    _run_git(["worktree", "remove", "--force", dest], owner_root)
    if branch_was_new:
        _run_git(["branch", "-D", branch], owner_root)


def cmd_create(args):
    # Refuse a malformed id before touching anything.
    if not _ID_RE.match(args.id):
        sys.stderr.write(
            f"feature-worktree: create: --id {args.id!r} does not match the flow-id form "
            f"FEAT-<n> or BUG-<n>, with an optional kebab slug\n"
        )
        sys.exit(2)

    plan = [(role, owner_root, default_branch, dest_for(owner_root, wt_segment, args.id))
            for role, owner_root, wt_segment, _artifact, default_branch in targets(args.repo)]

    # Refuse when ANY destination already exists: the pair is made whole or not at all.
    for _role, _owner_root, _default_branch, dest in plan:
        if os.path.exists(dest):
            sys.stderr.write(f"feature-worktree: create: destination already exists: {dest}\n")
            sys.exit(3)

    branch = f"feat/{args.id}"
    made = []
    for role, owner_root, default_branch, dest in plan:
        r, branch_was_new = _add_worktree(owner_root, dest, branch, default_branch)
        if r.returncode != 0:
            sys.stderr.write(r.stderr)
            for owner, made_dest, was_new in reversed(made):
                _undo_worktree(owner, made_dest, branch, was_new)
            sys.exit(4)
        made.append((owner_root, dest, branch_was_new))
        if not branch_was_new:
            print(f"REUSED BRANCH {branch}" if len(plan) == 1 else f"REUSED BRANCH {branch} ({role})")

    # A fleet feature names both trees by role. The LAST line of stdout is still the one
    # absolute destination callers have always parsed: the repository's own worktree.
    if len(plan) > 1:
        for role, _owner_root, _default_branch, dest in plan:
            print(f"{role.upper()} {dest}")
    print(plan[-1][3])


def _parse_worktree_porcelain(text):
    """[(path, branch)] for every entry in `git worktree list --porcelain` output. `branch` is
    None for a detached HEAD entry."""
    entries = []
    path = None
    branch = None
    for line in text.splitlines():
        if line.startswith("worktree "):
            if path is not None:
                entries.append((path, branch))
            path = line[len("worktree "):]
            branch = None
        elif line.startswith("branch "):
            ref = line[len("branch "):]
            branch = ref[len("refs/heads/"):] if ref.startswith("refs/heads/") else ref
    if path is not None:
        entries.append((path, branch))
    return entries


def cmd_list(args):
    owner_root, _segment, _default_branch = resolve_repo(args.repo)
    worktrees_root = os.path.realpath(os.path.join(owner_root, harness_boundary.WORKTREES_SEGMENT))

    listing = _git_or_exit(["worktree", "list", "--porcelain"], owner_root)
    for path, branch in _parse_worktree_porcelain(listing):
        real_path = os.path.realpath(path)
        try:
            common = os.path.commonpath([real_path, worktrees_root])
        except ValueError:
            continue
        if common != worktrees_root:
            continue
        wid = os.path.basename(path)
        print(f"{wid} {branch} {path}")


def cmd_path(args):
    """The worktree path(s). A fleet feature prints `PLANNING <path>` first; the LAST line is
    always the repository's own worktree, the line callers have always parsed."""
    plan = targets(args.repo)
    if len(plan) > 1:
        for role, owner_root, wt_segment, _artifact, _branch in plan:
            print(f"{role.upper()} {dest_for(owner_root, wt_segment, args.id)}")
    _role, owner_root, wt_segment, _artifact, _branch = plan[-1]
    print(dest_for(owner_root, wt_segment, args.id))


def _linked_worktree_paths(owner_root):
    """Realpaths of every linked worktree `git worktree list --porcelain` reports for owner_root;
    None when git cannot list them, which every caller reads as a refusal, never as "none"."""
    r = _run_git(["worktree", "list", "--porcelain"], owner_root)
    if r.returncode != 0:
        return None
    return {os.path.realpath(path) for path, _branch in _parse_worktree_porcelain(r.stdout)}


def cmd_remove(args):
    """Every gate for every worktree of the feature runs before ANY is removed, so a fleet
    feature is never left with one half of its pair. The landed-artifact gate applies to the
    worktree that HOLDS the artifacts (the planning worktree for a fleet feature); a code
    worktree is gated on being linked and clean."""
    plan = [(owner_root, artifact_segment, default_branch, dest_for(owner_root, wt_segment, args.id))
            for _role, owner_root, wt_segment, artifact_segment, default_branch
            in targets(args.repo)]
    for owner_root, artifact_segment, default_branch, dest in plan:
        _gate_removal(args.id, owner_root, artifact_segment, default_branch, dest)
    for owner_root, _artifact_segment, _default_branch, dest in plan:
        _remove_worktree(owner_root, dest)


def _gate_removal(fid, owner_root, segment, default_branch, dest):
    """Exit with the gate's code unless `dest` may be removed."""

    # GATE 1 - the destination exists and is a linked worktree of owner_root.
    linked = _linked_worktree_paths(owner_root) or set()
    if not os.path.exists(dest) or os.path.realpath(dest) not in linked:
        sys.stderr.write(
            f"feature-worktree: remove: not a linked worktree of {owner_root}: {dest}\n"
        )
        sys.exit(3)

    # GATE 2 - a dirty tree would lose its changes. The feature's untracked working files are
    # GATE 2b's whether ignored or not, so a checkout still missing the ignore rules gets the same
    # per-directory counts and clean command (SC-09).
    paths = _dirty_paths(fid, segment, dest)
    if paths:
        for p in paths:
            print(f"WOULD DISCARD {p}")
        print(f"{len(paths)} change(s) would be discarded in {dest}")
        sys.exit(4)

    # GATE 2b - ignored working files (notes/, runs/, observations/, scratch/) are invisible to
    # GATE 2 and `git worktree remove` deletes them silently (DEC-263 D-08). Tracked files are
    # GATE 3's.
    if segment is not None:
        _gate_working_files(fid, segment, dest)

    # GATE 3 - every tracked artifact file has landed on the default branch. A code worktree
    # holds no artifacts.
    if segment is not None:
        _gate_landed(fid, segment, default_branch, dest)


def _artifact_rel(fid, segment, dest):
    """The feature directory `fid` names in dest, relative to dest."""
    features_rel = os.path.join(".harness", segment, "features")
    return os.path.join(features_rel, _artifact_id(fid, os.path.join(dest, features_rel)))


def _untracked_under(entry, prefixes):
    """True when a porcelain `git status` entry is an untracked path under one of prefixes."""
    return entry.startswith("?? ") and entry[3:].startswith(prefixes)


def _dirty_paths(fid, segment, dest):
    """GATE 2's paths: `git status` entries less the untracked entries under the feature's
    notes/, runs/, observations/ and scratch/, which GATE 2b reports per directory."""
    entries = _z(_git_or_exit(["status", "--porcelain=v1", "-z", "--no-renames"], dest))
    if segment is None or not any(_untracked_under(e, "") for e in entries):
        return [e[3:] for e in entries]
    rel = _artifact_rel(fid, segment, dest)
    working = tuple(f"{rel}/{d}/" for d in working_files.WORKING_DIRS)
    return [e[3:] for e in entries if not _untracked_under(e, working)]


def _gate_working_files(fid, segment, dest):
    artifact_rel = _artifact_rel(fid, segment, dest)
    try:
        counts = working_files.untracked_counts(dest, artifact_rel)
    except working_files.WorkingFilesError as exc:
        print(f"feature-worktree: remove: {exc}", file=sys.stderr)
        sys.exit(4)
    if not counts:
        return
    for d, count in counts.items():
        print(f"WOULD DISCARD WORKING FILES {artifact_rel}/{d}/ ({count} files)")
    retry = working_files.retry_command(os.path.join(dest, artifact_rel))
    print(f"working files remain for {fid}: the post-merge sweep removes them once the feature's "
          f"record has landed and gh-sync.py ship has run; a landed feature whose sweep kept them "
          f"is cleaned with {retry}")
    sys.exit(4)


def _artifact_id(fid, features_abs):
    """The feature directory `fid` names. A worktree is named by the short id (`FEAT-32`) while
    its feature directory carries the slug (#727), so a short id resolves to the one directory it
    prefixes. Two candidates refuse: this deletes a checkout, so it never guesses."""
    if os.path.isdir(os.path.join(features_abs, fid)) or not os.path.isdir(features_abs):
        return fid
    cands = sorted(d for d in os.listdir(features_abs)
                   if d.startswith(fid + "-") and os.path.isdir(os.path.join(features_abs, d)))
    if len(cands) > 1:
        print(f"AMBIGUOUS FLOW ID {fid} matches {len(cands)} feature directories:")
        for c in cands:
            print(f"  {c}")
        print("Pass the full flow id. Nothing was removed.")
        sys.exit(5)
    return cands[0] if cands else fid


def _gate_landed(fid, segment, default_branch, dest):
    artifact_rel = _artifact_rel(fid, segment, dest)
    if not os.path.isdir(os.path.join(dest, artifact_rel)):
        print(f"MISSING ARTIFACT DIRECTORY {artifact_rel}")
        sys.exit(5)

    # Tracked files only: an ignored file (run UI under runs/*/ui/) can never land (#726), and
    # gates 2 and 2b already refused every untracked file.
    tracked = _z(_git_or_exit(["ls-files", "-z", "--", artifact_rel], dest))
    # A = absent from the default branch, anything else = its content differs there.
    diff = _z(_git_or_exit(["diff", "--name-status", "-z", "--no-renames", "--diff-filter=AMT",
                            default_branch, "--", artifact_rel], dest))
    changed = dict(zip(diff[1::2], diff[0::2]))
    for rel in tracked:
        status = changed.get(rel)
        print(f"{'VERIFIED' if status is None else 'MISSING' if status == 'A' else 'DIFFERS'} {rel}")
    if changed:
        sys.exit(5)


def _remove_worktree(owner_root, dest):
    """THE REMOVAL, once every gate of every worktree has passed."""
    _git_or_exit(["worktree", "remove", dest], owner_root)
    _git_or_exit(["worktree", "prune"], owner_root)

    print(f"REMOVED {dest}")


def cmd_discard(args):
    """Delete every worktree of the feature and its branch (FEAT-2643 D-06): for a feature whose
    records will never land. Every gate for every target runs before ANY is touched. Exit 3 for an
    ineligible target (not a linked worktree, not the expected checkout, not on the expected
    branch, or a git failure), exit 4 for uncommitted work and nothing else."""
    plan = [(owner_root, artifact_segment, default_branch, dest_for(owner_root, wt_segment, args.id))
            for _role, owner_root, wt_segment, artifact_segment, default_branch
            in targets(args.repo)]
    for owner_root, artifact_segment, default_branch, dest in plan:
        _gate_discard(args, owner_root, artifact_segment, default_branch, dest)
    for owner_root, _artifact_segment, _default_branch, dest in plan:
        _discard_one(args, owner_root, dest)


def _discard_refuse(cause):
    sys.stderr.write(f"feature-worktree: discard: {cause}\n")
    sys.exit(3)


def _gate_discard(args, owner_root, segment, default_branch, dest):
    """Exit 3 or 4 unless `dest` is the caller's own linked worktree on its expected branch."""
    if not os.path.exists(dest) or os.path.realpath(dest) not in _linked_worktree_paths(owner_root):
        _discard_refuse(f"not a linked worktree of {owner_root}: {dest}")
    if segment is not None and os.path.realpath(dest) != os.path.realpath(args.expect_worktree):
        _discard_refuse(f"the feature's worktree is {os.path.realpath(dest)}, not the expected "
                        f"{os.path.realpath(args.expect_worktree)}")
    _gate_branch(args, default_branch, dest)
    _gate_uncommitted(args, dest)


def _gate_branch(args, default_branch, dest):
    """Exit 3 unless `dest` is on --expect-branch, which is never the default branch."""
    branch = _run_git(["symbolic-ref", "--short", "-q", "HEAD"], dest).stdout.strip()
    if branch != args.expect_branch or branch == default_branch:
        _discard_refuse(f"{dest} is on {branch or 'a detached HEAD'}, not the expected feature "
                        f"branch {args.expect_branch} (the default branch {default_branch} is "
                        f"never discarded)")


def _gate_uncommitted(args, dest):
    """Every uncommitted or untracked path, whatever status.showUntrackedFiles says. A git
    failure exits 3 with git's stderr, so exit 4 means uncommitted work and nothing else."""
    r = _run_git(["status", "--porcelain=v1", "-z", "--no-renames", "--untracked-files=all"], dest)
    if r.returncode != 0:
        sys.stderr.write(r.stderr)
        sys.exit(3)
    paths = [entry[3:] for entry in _z(r.stdout)]
    word = "DISCARDING" if args.discard_uncommitted else "WOULD DISCARD"
    for p in paths:
        print(f"{word} {p}")
    if paths and not args.discard_uncommitted:
        print(f"{len(paths)} change(s) would be discarded in {dest}")
        sys.exit(4)


def _discard_one(args, owner_root, dest):
    """THE DELETION, once every gate of every target has passed; `--dry-run` only names it."""
    if args.dry_run:
        print(f"WOULD DISCARD WORKTREE {dest}")
        print(f"WOULD DELETE BRANCH {args.expect_branch}")
        return
    force = ["--force"] if args.discard_uncommitted else []
    _git_or_exit(["worktree", "remove", *force, dest], owner_root)
    _git_or_exit(["worktree", "prune"], owner_root)
    _git_or_exit(["branch", "-D", args.expect_branch], owner_root)
    print(f"DISCARDED {dest}")
    print(f"DELETED BRANCH {args.expect_branch}")


def cmd_behind(args):
    """REFUSE a ship whose worktree is behind the repository's default branch. Exit 6.

    The target is `origin/<default>` after one fetch: a stale local default branch once let a
    PR open CONFLICTING with no CI run (#1850). A failed fetch falls back to the local branch and
    says so. Any commit behind refuses; the check runs at the ship door, not during a build.
    """
    codes = [_behind_one(owner_root, dest_for(owner_root, wt_segment, args.id), default_branch)
             for _role, owner_root, wt_segment, _artifact, default_branch in targets(args.repo)]
    sys.exit(max(codes))


def _behind_one(owner_root, dest, default_branch):
    """The exit code for one worktree: 0 current (or not comparable, said loudly), 3 absent,
    6 behind. A fleet feature's planning and code worktrees are each held to their own
    repository's default branch, and the worst answer is the command's."""
    if not os.path.isdir(dest):
        print(f"feature-worktree: no worktree at {dest}", file=sys.stderr)
        return 3

    if _fetch_default(dest, default_branch,
                      f"comparing against LOCAL {default_branch} instead (#1850); if that ref "
                      f"is itself stale this check under-reports."):
        target, label = "FETCH_HEAD", f"origin/{default_branch}"
        remedy = f"git -C {dest} fetch origin {default_branch} && git -C {dest} merge FETCH_HEAD"
    else:
        target, label = default_branch, f"LOCAL {default_branch}"
        remedy = f"git -C {dest} merge {default_branch}"

    r = _run_git(["rev-list", "--count", f"HEAD..{target}"], dest)
    if r.returncode != 0:
        # FAIL OPEN, and say so loudly. A ship must not be blocked because git could not
        # answer; but a silent pass here would be a gate that examined nothing, so the
        # operator is told the check did not run rather than told it passed.
        print(f"feature-worktree: COULD NOT CHECK — `git rev-list HEAD..{target}` "
              f"failed in {dest}", file=sys.stderr)
        print(f"  {r.stderr.strip()}", file=sys.stderr)
        print("  This is not a pass. Nothing was compared.", file=sys.stderr)
        return 0

    behind = int(r.stdout.strip() or "0")
    if behind == 0:
        print(f"current with {label}: {dest}")
        return 0

    print(f"feature-worktree: REFUSED — {dest} is {behind} commit(s) behind "
          f"{label}.", file=sys.stderr)
    log = _run_git(["log", "--oneline", f"HEAD..{target}"], dest)
    if log.returncode == 0 and log.stdout.strip():
        for line in log.stdout.strip().splitlines():
            print(f"  missing: {line}", file=sys.stderr)
    print(f"  Building here tests a tree that does not contain the above. Bring it "
          f"current first:", file=sys.stderr)
    print(f"    {remedy}", file=sys.stderr)
    print(f"  Compared against {label}. If that ref is itself stale this "
          f"count is a floor, never a ceiling.", file=sys.stderr)
    return 6


def _id_matches(name, fid):
    return name == fid or name.startswith(fid + "-") or fid.startswith(name + "-")


def _refuse_clean(message):
    print(f"REFUSED clean: {message}")
    sys.exit(7)


def _contained(copy):
    """working_files.contained, refusing clean (exit 7) on a symlinked copy or ancestor."""
    try:
        return working_files.contained(copy)
    except working_files.WorkingFilesError as exc:
        _refuse_clean(exc)


def _held_copies(owner, wt_segment, features_rel, fid):
    """(worktree, feature copy) for each linked worktree named for fid that holds a contained
    copy. A failed `git worktree list` refuses: an unknown worktree population is never "none"."""
    linked = _linked_worktree_paths(owner)
    if linked is None:
        _refuse_clean(f"git worktree list failed in {owner}, so the worktrees holding {fid} are "
                      f"unknown; nothing was removed")
    wt_parent = os.path.realpath(os.path.join(owner, harness_boundary.WORKTREES_SEGMENT, wt_segment))
    held = []
    for path in sorted(linked):
        if os.path.dirname(path) != wt_parent or not _id_matches(os.path.basename(path), fid):
            continue
        wt_features = os.path.join(path, features_rel)
        copy = os.path.join(wt_features, _artifact_id(fid, wt_features))
        if _contained(copy):
            held.append((path, copy))
    return held


def _owner_copy(owner, features_rel, fid):
    """The owner checkout's (landed) copy of fid's feature directory, contained."""
    owner_features = os.path.join(owner, features_rel)
    copy = os.path.join(owner_features, _artifact_id(fid, owner_features))
    _contained(copy)
    return copy


def _held_copy(owner, wt_segment, features_rel, fid):
    """The one (worktree, copy) _held_copies finds, or None; exit 5 when two hold it."""
    held = _held_copies(owner, wt_segment, features_rel, fid)
    if len(held) > 1:
        print(f"REFUSED clean: {fid} is held by {len(held)} linked worktrees: "
              f"{', '.join(copy for _wt, copy in held)}; nothing was removed")
        sys.exit(5)
    return held[0] if held else None


def _clean_copies(args):
    """(owner, default branch, feature_rel, owner copy, (worktree, copy) or None) for clean,
    resolved at the worktree seam; feature_rel is the "/"-separated repo-relative feature
    directory. Both copies are physically contained: no symlinked feature directory or ancestor
    below a checkout."""
    _role, owner_root, wt_segment, segment, branch = next(
        t for t in targets(args.repo) if t[3] is not None)
    try:
        owner = feature_corpus.owner_root(owner_root)
    except feature_corpus.CorpusError as exc:
        _refuse_clean(exc)
    features_rel = os.path.join(".harness", segment, "features")
    owner_copy = _owner_copy(owner, features_rel, args.id)
    held = _held_copy(owner, wt_segment, features_rel, args.id)
    name = os.path.basename(held[1] if held else owner_copy)
    return owner, branch, f".harness/{segment}/features/{name}", owner_copy, held


def _authorising_commits(owner, branch, feature_rel, resolved):
    """The commits whose committed record authorises clean, from committed bytes only (DEC-263):
    every resolving default-branch ref reading `done` or `abandoned`, derived as shipped.py
    derives "shipped"; else, when the feature directory `resolved` on disk, the feature's own
    branch `feat/<feature directory name>` when its commit reads `abandoned`, which a
    post-signature abandon commits before any merge; else []. The working tree, HEAD and the
    index of either checkout are never read."""
    import shipped
    plan_rel = f"{feature_rel}/plan.yaml"
    for station in ("done", "abandoned"):
        commits = shipped.landed_commits(owner, plan_rel, station, branch)
        if commits:
            return commits
    if not resolved:
        return []
    # The feature's recorded branch is feat/<its resolved directory name>: gh-sync.py's
    # _identity_cause refuses any other, so abandon commits `abandoned` only there. Never the
    # worktree directory's or the --id spelling, which a stale feat/<short> could answer (MF-C6-1).
    own = f"feat/{feature_rel.rsplit('/', 1)[1]}"
    r = _run_git(["rev-parse", "--verify", "-q", f"refs/heads/{own}^{{commit}}"], owner)
    if r.returncode != 0:
        return []
    commit = r.stdout.strip()
    text = shipped.committed_text(owner, commit, plan_rel)
    return [commit] if text is not None and shipped.station_of_text(text) == "abandoned" else []


def _committed_claims(owner, commits, feature_rel):
    """The project notes every authorising commit's own feature.json claims, in the first
    commit's order; refuses clean (exit 7) on an invalid claim list."""
    import shipped
    claims = None
    for commit in commits:
        where = f"{commit}:{feature_rel}/feature.json"
        text = shipped.committed_text(owner, commit, f"{feature_rel}/feature.json")
        try:
            notes = [] if text is None else working_files.project_notes(text=text, context=where)
        except working_files.WorkingFilesError as exc:
            _refuse_clean(exc)
        claims = notes if claims is None else [n for n in claims if n in notes]
    return claims


def _clean_now(feature_dir, owner, notes):
    """Run working_files.clean, printing REMOVED per path; exit 7 on a refusal, 1 on an OSError
    after naming what was already removed."""
    removed = []

    def emit(line):
        path = line[len("removed "):]
        removed.append(path)
        print(f"REMOVED {path}")

    try:
        working_files.clean(feature_dir, owner, emit=emit, notes=notes)
    except working_files.WorkingFilesError as exc:
        _refuse_clean(exc)
    except OSError as exc:
        print(f"feature-worktree: clean failed: {exc}", file=sys.stderr)
        for p in removed:
            print(f"already removed: {p}", file=sys.stderr)
        sys.exit(1)


def _clean_authority(args):
    """(owner, feature directory to clean, claimed project notes), or exit 7 when no committed
    terminal record authorises the cleanup."""
    owner, branch, feature_rel, owner_copy, held = _clean_copies(args)
    copy = held[1] if held else owner_copy
    commits = _authorising_commits(owner, branch, feature_rel, os.path.isdir(copy))
    if not commits:
        _refuse_clean(f"{args.id} has no committed terminal record: {branch} does not read done "
                      f"or abandoned and its feature branch's commit does not read abandoned; "
                      f"working files are cleaned only once a terminal record is committed")
    return owner, copy, _committed_claims(owner, commits, feature_rel)


def cmd_clean(args):
    """Remove a feature's working files once a committed record is terminal: the files of the
    worktree copy when one exists (else the owner copy), and the project notes that committed
    record claims."""
    if not _ID_RE.match(args.id):
        sys.stderr.write(
            f"feature-worktree: clean: --id {args.id!r} does not match the flow-id form "
            f"FEAT-<n> or BUG-<n>, with an optional kebab slug\n"
        )
        sys.exit(2)
    owner, feature_dir, notes = _clean_authority(args)
    try:
        paths = working_files.targets(feature_dir, owner, notes=notes)
    except working_files.WorkingFilesError as exc:
        _refuse_clean(exc)
    if not paths:
        print(f"nothing to clean for {args.id}")
        return
    if not args.yes:
        for p in paths:
            print(f"WOULD REMOVE {p}")
        print("re-run with --yes to remove them")
        return
    _clean_now(feature_dir, owner, notes)


def _build_parser():
    parser = argparse.ArgumentParser(prog="feature-worktree.py")
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name, func, takes_id in (("create", cmd_create, True), ("list", cmd_list, False),
                                 ("path", cmd_path, True), ("remove", cmd_remove, True),
                                 ("behind", cmd_behind, True), ("clean", cmd_clean, True)):
        p = sub.add_parser(name)
        p.add_argument("--repo", required=True)
        if takes_id:
            p.add_argument("--id", required=True)
        if name == "clean":
            p.add_argument("--yes", action="store_true", help="remove; without it, list only")
        p.set_defaults(func=func)
    p = sub.add_parser("discard")
    p.add_argument("--repo", required=True)
    p.add_argument("--id", required=True)
    p.add_argument("--expect-worktree", required=True)
    p.add_argument("--expect-branch", required=True)
    p.add_argument("--discard-uncommitted", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(func=cmd_discard)
    return parser


def main():
    args = _build_parser().parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
