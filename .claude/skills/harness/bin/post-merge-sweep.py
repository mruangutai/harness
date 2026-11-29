#!/usr/bin/env python3
"""Post-merge worktree sweep — run ship's GitHub steps, then remove landed worktrees.

The tracked `.claude/skills/harness/hooks/post-merge` shim execs this file. Git's
post-merge squash flag is deliberately ignored; `--dry-run` reports every action
without changing a worktree (FEAT-34). Ship writes no file (FEAT-2643 D-04): the final
records landed with the merge, so a worktree holds nothing ship would add. A landed
abandoned feature has no GitHub-side ship step and is not shipped. The sweep also removes
the per-feature shape-sweep stamps (`.harness/.shape-sweep-stamp.<FEAT>`) of features
finished on the default branch, decided by `worktree_terminal.classify_feature` (#2458).

WAS A .sh (issue #1674). The Python policy previously lived in an isolated
heredoc behind a shell argument parser. This native entry point preserves that
import boundary and makes the lifecycle policy visible to Python tooling.
"""
import os as _bootstrap_os
import site as _bootstrap_site
import sys as _bootstrap_sys
_bootstrap_original_path = list(_bootstrap_sys.path)

_bootstrap_bin = _bootstrap_os.path.dirname(
    _bootstrap_os.path.abspath(__file__))
_bootstrap_dry_run = any(
    argument == "--dry-run" for argument in _bootstrap_sys.argv[1:])
_bootstrap_os.environ["POST_MERGE_SWEEP_BIN_DIR"] = _bootstrap_bin
_bootstrap_os.environ["POST_MERGE_SWEEP_DRY_RUN"] = (
    "1" if _bootstrap_dry_run else "0")

# The heredoc interpreter used `python3 -I`. Remove the invoking directory,
# PYTHONPATH and user-site entries before the unchanged body performs imports,
# then let that body insert the trusted bin directory at its original boundary.
_bootstrap_pythonpath = {
    _bootstrap_os.path.realpath(entry)
    for entry in (_bootstrap_os.environ.get("PYTHONPATH") or "").split(
        _bootstrap_os.pathsep)
    if entry
}
_bootstrap_user_sites = _bootstrap_site.getusersitepackages()
if isinstance(_bootstrap_user_sites, str):
    _bootstrap_user_sites = [_bootstrap_user_sites]
_bootstrap_unsafe = _bootstrap_pythonpath | {
    _bootstrap_os.path.realpath(_bootstrap_bin),
    _bootstrap_os.path.realpath(_bootstrap_os.getcwd()),
    *(_bootstrap_os.path.realpath(entry) for entry in _bootstrap_user_sites),
}
_bootstrap_sys.path[:] = [
    entry for entry in _bootstrap_sys.path
    if entry and _bootstrap_os.path.realpath(entry) not in _bootstrap_unsafe
]
import errno
import os
import shutil
import stat
import subprocess
import sys
import tempfile

BIN_DIR = os.environ["POST_MERGE_SWEEP_BIN_DIR"]
DRY_RUN = os.environ.get("POST_MERGE_SWEEP_DRY_RUN") == "1"

sys.path.insert(0, BIN_DIR)
import harness_boundary    # noqa: E402  (FEAT-42 T-09: the one root resolver)
import worktree_terminal   # noqa: E402  (D-02: the one shared eligibility predicate)
import artifact_accessors    # noqa: E402
import factory_config    # noqa: E402
import shipped    # noqa: E402
from feature_record import read as record_read  # noqa: E402
# The hardened path served the first-party imports above. feature_record.schema holds jsonschema's
# one guard, and the validated harness.json read needs it, so it imports on the interpreter's own
# path (user site included), as in branch-create-gate and gh-close-gate. BIN_DIR stays first, so
# feature_record itself still loads from bin; only third-party resolution widens.
sys.path[:] = [BIN_DIR] + [entry for entry in _bootstrap_original_path if entry != BIN_DIR]
from feature_record import binding as record_binding, schema as record_schema  # noqa: E402


# THE REPOSITORY ROOT COMES FROM harness_boundary.root_from_script(BIN_DIR), and main() below
# keeps the isdir guard that decides whether there is anything to sweep (FEAT-42 T-09). What
# stood here was a fourth copy of the same four-levels-up arithmetic, wrapped in a docstring;
# the arithmetic moved to one implementation and the docstring's claims stay true of it.
#
# root_from_script, not resolve_root: this is a post-merge hook body that must never abort the
# hook, the contract stated at _resolve_main_checkout_root's docstring below and again in
# main(), and a strict raise would break it.
#
# MEASURED DEFECT this ORIGINALLY replaced, kept on the record because it is the reason any of
# this is derived rather than asked of the environment: an earlier implementation ran
# `git worktree list --porcelain` with `cwd=os.getcwd()`, which discarded the root the shim
# derived from `$0` and substituted the CALLER's cwd. Invoked from outside the repository, that
# command failed and the sweep did nothing, defeating the shim's own $0-based resolution.
#
# BIN_DIR is set by the bash wrapper's `cd "$(dirname "${BASH_SOURCE[0]}")" && pwd`, so it is
# always `<root>/.claude/skills/harness/bin` — the same four segments the post-merge shim walks
# up from its own location. The caller's cwd, inside the repository or outside any git
# repository at all, can never change what this resolves to.


def _resolve_main_checkout_root(root):
    """The repository's MAIN checkout root — porcelain index 0, run with `cwd=root` (the
    BIN_DIR-derived root from `harness_boundary.root_from_script(BIN_DIR)`, NEVER
    `os.getcwd()`). `root` answers "where
    do the bin scripts live" and can itself BE a linked worktree (a relative core.hooksPath
    resolves per-worktree — harness-init SKILL.md, the per-clone step section — so each worktree
    gets its own hooks
    dir and its own copy of this script). This function answers a SEPARATE question — "which
    checkout holds the feature directory that actually landed" — and the two must never be fused
    into one value again (the measured defect this replaces: a linked worktree's OWN, possibly
    divergent, copy of `.harness/<repo>/features/<FEAT>/` could exist and get shipped instead of
    the landed one — FEAT-35's `Review / pr:null` vs `Done / pr:812` divergence).

    `root` is always a valid checkout of the repository (main or linked) — INV-25's own
    precedent (check-state.py:1138-1143, `worktree_terminal.classify`'s docstring): the first
    porcelain entry is always the main checkout, even queried from inside a linked worktree, and
    a repository with no linked worktrees returns itself. Running `git worktree list` with
    `cwd=root` therefore stays exactly as cwd-independent as
    `harness_boundary.root_from_script(BIN_DIR)` itself — never `os.getcwd()`, which would
    reintroduce the original defect this module's docstring already warns about.

    None only if the subprocess cannot be run, times out, exits non-zero, or produces no
    parseable `worktree <path>` line at all — the caller treats that as nothing to sweep, the
    same "never abort the hook" contract main()'s own root resolution follows."""
    try:
        proc = subprocess.run(["git", "worktree", "list", "--porcelain"], cwd=root,
                               capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0 or not proc.stdout:
        return None
    for line in proc.stdout.splitlines():
        if line.startswith("worktree "):
            return line[len("worktree "):].strip()
    return None


def _print_proc_output(proc):
    for stream in (proc.stdout, proc.stderr):
        if stream:
            sys.stdout.write(stream if stream.endswith("\n") else stream + "\n")


def _record_is_actionable(rec, cwd_real):
    """Reject records the sweep must leave untouched, reporting only named refusals."""
    path = rec["path"]
    if rec["klass"] == "unresolved":
        print(f"post-merge-sweep: SKIP {path} — unresolved: {rec['reason']}")
        return False
    if rec["klass"] != "terminal":
        # exempt_absent: never landed under this name at all.
        return False

    # SELF-EXCLUSION, REQ-08. Compared by realpath so a symlinked ancestor cannot
    # let the sweep delete its own working directory mid-run.
    path_real = os.path.realpath(path)
    if cwd_real == path_real or cwd_real.startswith(path_real + os.sep):
        print(f"post-merge-sweep: SKIP {path} — the sweep declined to act on this record "
              f"because it is running inside it")
        return False
    return True


def _feature_context(rec, main_checkout_root):
    """Resolve the removal command and landed feature directory for one record."""
    path = rec["path"]
    feature_id = rec["feature_id"]
    repo_segment = rec["repo"]
    wt_id = os.path.basename(path.rstrip(os.sep))

    repo_arg = worktree_terminal.repo_arg_for_segment(repo_segment)
    if repo_arg is None:
        print(f"post-merge-sweep: SKIP {path} — could not resolve --repo for segment "
              f"{repo_segment!r}")
        return None

    # This is the feature dir on the LOCAL DEFAULT BRANCH, never the worktree's
    # divergent copy and never origin/<default_branch>.
    feat_dir = os.path.join(
        main_checkout_root, ".harness", repo_segment, "features", feature_id)
    if not os.path.isdir(feat_dir):
        print(f"post-merge-sweep: SKIP {path} — landed feature dir not found at {feat_dir} "
              f"on the local default branch")
        return None
    return feature_id, repo_arg, wt_id, feat_dir


def _run_step(path, argv):
    """One child process of the sweep. FEAT-64: the process failures that used to reach the
    per-record broad catch -- the interpreter missing or unspawnable (OSError), a subprocess
    error -- are converted HERE, where the process is owned, into the same per-record line that
    catch printed, and None is returned so the record is left standing. Any other exception is
    a defect and propagates."""
    try:
        return subprocess.run(argv, capture_output=True, text=True)
    except (OSError, subprocess.SubprocessError) as e:
        print(f"post-merge-sweep: ERROR handling {path}: {e}")
        return None


def _ship_review_body(feat_dir):
    """The bytes of the newest notes/ship-review-*.md by name sort that is a regular file, or
    None. Ship posts what it is handed, so nothing reached through a link is ever read: not a
    linked note, not a linked notes/ or feature directory, and each note is opened without
    following a link and checked as regular on the open descriptor."""
    notes = os.path.join(feat_dir, "notes")
    if os.path.islink(feat_dir) or os.path.islink(notes) or not os.path.isdir(notes):
        return None
    names = sorted(filter(_is_ship_review, os.listdir(notes)), reverse=True)
    bodies = (_read_regular(os.path.join(notes, n)) for n in names)
    return next((b for b in bodies if b is not None), None)


def _is_ship_review(name):
    return name.startswith("ship-review-") and name.endswith(".md")


def _read_regular(path):
    """PATH's bytes when it is a regular file; None when it is a link or not regular (a
    directory, a FIFO), which the caller skips. Any other OSError propagates: an unreadable
    note must never be mistaken for an absent one. Opened non-blocking so a FIFO cannot hang
    the sweep, and checked on the raw descriptor before anything reads it."""
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError as e:
        if e.errno == errno.ELOOP:
            return None
        raise
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            return None
        with os.fdopen(fd, "rb", closefd=False) as f:
            return f.read()
    finally:
        os.close(fd)


def _ship(path, feat_dir, review_dir):
    """Run gh-sync ship with a private copy of the verified ship-review bytes; the completed
    process, or None when the note could not be read or the step could not run. The note is a
    local working file (DEC-263), so it is read from REVIEW_DIR, the worktree's own copy of the
    feature directory, never from the landed copy, which carries no notes/."""
    try:
        body = _ship_review_body(review_dir)
    except OSError as e:
        print(f"post-merge-sweep: SKIP removal of {path} — the ship-review note could not be "
              f"read ({e}); ship would post no review or an older one")
        return None
    argv = ["python3", os.path.join(BIN_DIR, "gh-sync.py"), "ship", feat_dir]
    with tempfile.TemporaryDirectory() as scratch:
        if body is not None:
            copy = os.path.join(scratch, "ship-review.md")
            with open(copy, "wb") as f:
                f.write(body)
            argv += ["--body-file", copy]
        return _run_step(path, argv)


def _ship_allows_removal(path, feat_dir, review_dir):
    """Ship first; require its positive output contract before removing evidence."""
    ship = _ship(path, feat_dir, review_dir)
    if ship is None:
        return False
    _print_proc_output(ship)
    combined = (ship.stdout or "") + (ship.stderr or "")
    if ship.returncode != 0:
        print(f"post-merge-sweep: SKIP removal of {path} — gh-sync ship exited "
              f"{ship.returncode}")
        return False
    if "gh-sync: SKIP" in combined:
        print(f"post-merge-sweep: SKIP removal of {path} — gh-sync ship reported SKIP, "
              f"which is not proof the GitHub-side ship steps ran")
        return False
    # FAILED means at least one card never reached Done. HELD deliberately remains
    # healthy: keeping a worktree for every open child would accumulate normal residue.
    if "gh-sync: FAILED" in combined:
        print(f"post-merge-sweep: SKIP removal of {path} — gh-sync ship reported FAILED, so at "
              f"least one card never reached the done station")
        return False
    return True


def _read_build_receipt(main_checkout_root, feat_dir):
    """Return mirror enablement and the feature receipt document."""
    feature_doc = record_read.load_feature_json(
        os.path.join(feat_dir, "feature.json"))
    if record_binding.has_repository_binding(feature_doc):
        return True, feature_doc
    config_path = os.path.join(main_checkout_root, ".harness", "harness.json")
    sync_enabled = bool((
        artifact_accessors.load_harness_json(config_path).get("github") or {}).get("sync"))
    return sync_enabled, feature_doc


def _receipt_allows_removal(path, main_checkout_root, feat_dir, feature_id):
    """Require the local Build-entry receipt when the GitHub mirror is enabled."""
    try:
        sync_enabled, feature_doc = _read_build_receipt(
            main_checkout_root, feat_dir)
        repo, _board, _types = record_binding.resolve_binding(feature_doc, main_checkout_root)
        provenance = record_binding.mirror_provenance_problem(feature_doc, repo)
    except (artifact_accessors.ArtifactAccessError, record_read.FeatureJsonError,
            artifact_accessors.FleetError) as exc:
        print(f"post-merge-sweep: SKIP removal of {path} — could not read Build entry receipt: {exc}")
        return False
    receipt_missing = sync_enabled and not record_binding.receipt_allows_merge(feature_doc, repo)
    if provenance or receipt_missing:
        detail = provenance or "Build-entry receipt absent or incomplete"
        print(f"post-merge-sweep: SKIP removal of {path} — {feature_id}: {detail}. "
              f"The worktree stays until recovery and ship succeed. To recover, "
              f"{record_schema.recovery_command_line(feat_dir, feature_doc, repo)}")
        return False
    return True


def _remove_worktree(path, repo_arg, wt_id):
    """Run the existing non-force removal and report whether it preserved evidence."""
    remove = _run_step(path, ["python3", os.path.join(BIN_DIR, "feature-worktree.py"), "remove",
                              "--repo", repo_arg, "--id", wt_id])
    if remove is None:
        return
    _print_proc_output(remove)
    if remove.returncode != 0:
        print(f"post-merge-sweep: removal declined for {path} (exit {remove.returncode}) — "
              f"the standing checkout is the evidence")
    else:
        print(f"post-merge-sweep: removed {path}")


def _clean_allows_removal(path, repo_arg, feature_id):
    """Remove the landed feature's local working files (DEC-263) through feature-worktree.py
    clean, which accepts only a terminal landed record. Runs after ship and the receipt check,
    so ship's ship-review note is read before it goes and a kept worktree keeps its files."""
    clean = _run_step(path, ["python3", os.path.join(BIN_DIR, "feature-worktree.py"), "clean",
                             "--repo", repo_arg, "--id", feature_id, "--yes"])
    if clean is None:
        return False
    _print_proc_output(clean)
    if clean.returncode != 0:
        print(f"post-merge-sweep: SKIP removal of {path} — working-file cleanup exited "
              f"{clean.returncode}; the worktree keeps them until "
              f"`feature-worktree.py clean --repo {repo_arg} --id {feature_id} --yes` succeeds")
        return False
    return True


def _handle_record(rec, main_checkout_root, cwd_real):
    path = rec["path"]
    if not _record_is_actionable(rec, cwd_real):
        return
    context = _feature_context(rec, main_checkout_root)
    if context is None:
        return
    feature_id, repo_arg, wt_id, feat_dir = context
    review_dir = os.path.join(path, ".harness", rec["repo"], "features", feature_id)

    if DRY_RUN:
        print(f"post-merge-sweep: DRY-RUN would ship {feature_id}, remove its working files, "
              f"then remove {wt_id} ({path})")
        return
    station = shipped.lenient_station(feat_dir)
    if station in factory_config.TERMINAL_STATIONS:
        print(f"post-merge-sweep: {feature_id}'s landed station is {station}, so there is no "
              f"GitHub-side ship step — ship is not run")
    elif not _ship_allows_removal(path, feat_dir, review_dir):
        return
    if not _receipt_allows_removal(path, main_checkout_root, feat_dir, feature_id):
        return
    # AFTER SHIP, NEVER BEFORE (DEC-263): the merge made the record durable, and ship's
    # ship-review note is the last reader of the working files; the distill ran before finalize.
    if not _clean_allows_removal(path, repo_arg, feature_id):
        return
    _remove_worktree(path, repo_arg, wt_id)


def main():
    # THE isdir GUARD STAYS AND IS NOW EXPLICIT. root_from_script is pure path arithmetic and
    # always returns a string; the deleted wrapper returned None when that string was not a
    # directory, and this branch is that behaviour, unchanged. A broken installation is
    # nothing to sweep, never an error that aborts the hook.
    root = harness_boundary.root_from_script(BIN_DIR)
    if not os.path.isdir(root):
        print("post-merge-sweep: could not resolve the repository root from this script's own "
              "on-disk location — nothing to sweep")
        return 0
    print(f"post-merge-sweep: resolved repository root: {root}")

    # `root` (above) answers "where do the bin scripts live" — BIN_DIR-derived, and can itself BE
    # a linked worktree. `main_checkout_root` answers a SEPARATE question — "which checkout holds
    # the feature directory that actually landed" — resolved from `git worktree list`'s porcelain
    # index 0, run with cwd=root (never os.getcwd()). classify() still receives `root`: its own
    # contract already handles `root` being a linked worktree correctly (skips it at index 0,
    # classifies it as a genuine record otherwise) — only feat_dir resolution needed splitting
    # out. See `_resolve_main_checkout_root`'s docstring for the full rationale.
    main_checkout_root = _resolve_main_checkout_root(root)
    if main_checkout_root is None:
        print("post-merge-sweep: could not resolve the main checkout root via `git worktree "
              "list` — nothing to sweep")
        return 0
    print(f"post-merge-sweep: resolved main checkout root: {main_checkout_root}")

    records = worktree_terminal.classify(root)
    cwd_real = os.path.realpath(os.getcwd())

    # FEAT-64: no per-record or module-level catch. Every expected failure is converted where
    # it arises (_run_step, _receipt_allows_removal, _resolve_main_checkout_root); anything
    # else is a defect in the sweep and must be seen as
    # a traceback rather than as `ERROR … ` followed by exit 0, which post-merge hooks read
    # as a clean run.
    for rec in records:
        _handle_record(rec, main_checkout_root, cwd_real)
    _sweep_pinned_checkouts(main_checkout_root)
    _sweep_prototype_node_modules(main_checkout_root)
    _sweep_shape_stamps(main_checkout_root)
    return 0


def _sweep_prototype_node_modules(main_checkout_root):
    """#1995: a prototype under `.harness/**` never gets its own `npm install`; the ignore rule
    keeps a leaked one out of git, and this removes it so it does not stay on disk unseen
    (FEAT-53's 131 MB). Dry-run stays dry."""
    harness_dir = os.path.join(main_checkout_root, ".harness")
    for dirpath, dirnames, _files in os.walk(harness_dir):
        if "node_modules" not in dirnames:
            continue
        target = os.path.join(dirpath, "node_modules")
        dirnames.remove("node_modules")
        if DRY_RUN:
            print(f"post-merge-sweep: node_modules: would remove {os.path.relpath(target, main_checkout_root)}")
            continue
        shutil.rmtree(target, ignore_errors=True)
        outcome = "could not remove" if os.path.lexists(target) else "removed"
        print(f"post-merge-sweep: node_modules: {outcome} {os.path.relpath(target, main_checkout_root)}")


def _sweep_shape_stamps(main_checkout_root):
    """#2458: check-domain.py writes one high-water mark per feature run
    (`.harness/.shape-sweep-stamp.<FEAT>`, DEC-180) and nothing removed one. A stamp goes when
    its feature is finished on the default branch, decided by worktree_terminal.classify_feature
    alone (D-02); a kept unresolved stamp is named once, a live one is silent. The plain
    `.harness/.shape-sweep-stamp` has no feature suffix and is never examined. A missing stamp
    is safe: check-domain.py falls back to its window. Dry-run stays dry."""
    harness_dir = os.path.join(main_checkout_root, ".harness")
    prefix = ".shape-sweep-stamp."
    try:
        names = os.listdir(harness_dir)
    except OSError as exc:
        print(f"post-merge-sweep: stamps: could not list .harness: {exc}")
        return
    for name in sorted(names):
        if not name.startswith(prefix) or len(name) == len(prefix):
            continue
        path = os.path.join(harness_dir, name)
        if not os.path.isfile(path) or os.path.islink(path):
            continue
        klass, reason = worktree_terminal.classify_feature(main_checkout_root, name[len(prefix):])
        if klass == "unresolved":
            print(f"post-merge-sweep: stamps: kept .harness/{name} — unresolved: {reason}")
            continue
        if klass != "terminal":
            continue
        if DRY_RUN:
            print(f"post-merge-sweep: stamps: would remove .harness/{name}")
            continue
        try:
            os.remove(path)
        except OSError as exc:
            print(f"post-merge-sweep: stamps: could not remove .harness/{name}: {exc}")
            continue
        print(f"post-merge-sweep: stamps: removed .harness/{name}")


def _sweep_pinned_checkouts(main_checkout_root):
    """#1994: a validator's detached checkout at a pin lives under `.claude/worktrees/.pins/` and
    is removed on the reader's return; a dead run leaves it behind. Sweep what is older than a
    day. Dry-run stays dry."""
    argv = ["python3", os.path.join(BIN_DIR, "pinned-checkout.py"), "sweep", "--older-than-hours", "24"]
    if DRY_RUN:
        argv.append("--dry-run")
    proc = subprocess.run(argv, cwd=main_checkout_root, capture_output=True, text=True)
    for line in proc.stdout.splitlines():
        print(f"post-merge-sweep: pins: {line}")
    if proc.returncode != 0:
        print(f"post-merge-sweep: pins sweep exited {proc.returncode}: {proc.stderr.strip()}")


sys.exit(main())
