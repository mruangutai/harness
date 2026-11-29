#!/usr/bin/env python3
"""shipped.is_shipped derives "shipped" from the default branch (DEC-262, FEAT-2643 SC-05).

Every case builds a real git repository in a temp dir (git init -b main, real commits) holding one
feature directory, and calls `shipped.is_shipped` directly. A feature is shipped only when its own
plan.yaml reads done AND the default branch's snapshot reads done; every doubt is "not shipped".

    ./test-shipped.py    -> exit 0 all pass, 1 otherwise
"""
import os
import shutil
import stat
import subprocess
import sys
import tempfile

_TESTS = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.abspath(os.path.join(_TESTS, "..", ".."))
sys.path.insert(0, os.path.join(_ROOT, ".claude", "skills", "harness", "bin"))
import shipped  # noqa: E402

FAILURES = []
FEATURE = os.path.join(".harness", "harness", "features", "FEAT-1-probe")


def check(name, cond, detail=""):
    if cond:
        print(f"PASS  {name}")
    else:
        print(f"FAIL  {name}{(' — ' + detail) if detail else ''}")
        FAILURES.append(name)


def git(root, *args):
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def init(root, branch="main"):
    git(root, "init", "-q", "-b", branch)
    git(root, "config", "user.email", "fixture@example.invalid")
    git(root, "config", "user.name", "fixture")
    git(root, "config", "commit.gpgsign", "false")
    with open(os.path.join(root, "README"), "w") as fh:
        fh.write("base\n")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "base")


def commit_station(root, station, message):
    d = os.path.join(root, FEATURE)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "plan.yaml"), "w") as fh:
        fh.write(f"schema: plan/1\nfeature: FEAT-1-probe\nstatus: {station}\ntasks: []\n")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", message)


def probe(root):
    shipped.cache_clear()
    return shipped.is_shipped(os.path.join(root, FEATURE))


def case_landed_on_both_refs():
    with tempfile.TemporaryDirectory() as root:
        init(root)
        commit_station(root, "done", "landed")
        git(root, "update-ref", "refs/remotes/origin/main", "HEAD")
        check("landed done on both refs -> shipped", probe(root) is True)


def case_only_local_default_branch():
    with tempfile.TemporaryDirectory() as root:
        init(root)
        commit_station(root, "done", "landed")
        check("only refs/heads/main exists and reads done -> shipped", probe(root) is True)


def case_only_remote_tracking_ref():
    with tempfile.TemporaryDirectory() as root:
        init(root)
        commit_station(root, "done", "landed")
        git(root, "update-ref", "refs/remotes/origin/main", "HEAD")
        git(root, "checkout", "-q", "-b", "work")
        git(root, "branch", "-q", "-D", "main")
        check("only refs/remotes/origin/main exists and reads done -> shipped",
              probe(root) is True)


def case_merge_ref_shape():
    with tempfile.TemporaryDirectory() as root:
        init(root)
        git(root, "update-ref", "refs/remotes/origin/main", "HEAD")
        git(root, "checkout", "-q", "-b", "pull-merge")
        commit_station(root, "done", "the PR head at done")
        check("done and tracked at HEAD but absent from every default-branch ref -> not shipped",
              probe(root) is False)


def case_default_branch_reads_review():
    with tempfile.TemporaryDirectory() as root:
        init(root)
        commit_station(root, "review", "planning landed early")
        git(root, "update-ref", "refs/remotes/origin/main", "HEAD")
        git(root, "checkout", "-q", "-b", "feat")
        commit_station(root, "done", "finalize on the branch")
        check("done locally but review on the default branch -> not shipped",
              probe(root) is False)


def case_remote_done_local_branch_lacks_it():
    with tempfile.TemporaryDirectory() as root:
        init(root)
        git(root, "checkout", "-q", "-b", "landed")
        commit_station(root, "done", "landed")
        git(root, "update-ref", "refs/remotes/origin/main", "HEAD")
        check("origin/main reads done while refs/heads/main lacks the directory -> not shipped",
              probe(root) is False)


def case_local_done_remote_lacks_it():
    with tempfile.TemporaryDirectory() as root:
        init(root)
        git(root, "update-ref", "refs/remotes/origin/main", "HEAD")
        commit_station(root, "done", "landed locally only")
        check("refs/heads/main reads done while origin/main lacks the directory -> not shipped",
              probe(root) is False)


def case_not_a_git_repository():
    with tempfile.TemporaryDirectory() as root:
        d = os.path.join(root, FEATURE)
        os.makedirs(d)
        with open(os.path.join(d, "plan.yaml"), "w") as fh:
            fh.write("status: done\n")
        check("not a git repository -> not shipped", probe(root) is False)


def case_no_default_branch_ref():
    with tempfile.TemporaryDirectory() as root:
        init(root, branch="trunk")
        commit_station(root, "done", "landed on a branch that is not the default")
        check("no default-branch ref resolves -> not shipped", probe(root) is False)


def case_failing_git():
    with tempfile.TemporaryDirectory() as root:
        init(root)
        commit_station(root, "done", "landed")
        fake = os.path.join(root, "fakebin")
        os.makedirs(fake)
        script = os.path.join(fake, "git")
        with open(script, "w") as fh:
            fh.write("#!/bin/sh\nexit 1\n")
        os.chmod(script, os.stat(script).st_mode | stat.S_IEXEC)
        saved = os.environ["PATH"]
        os.environ["PATH"] = fake + os.pathsep + saved
        try:
            got = probe(root)
        finally:
            os.environ["PATH"] = saved
        check("a failing git call -> not shipped", got is False)


def case_local_station_not_done():
    with tempfile.TemporaryDirectory() as root:
        init(root)
        commit_station(root, "done", "landed")
        with open(os.path.join(root, FEATURE, "plan.yaml"), "w") as fh:
            fh.write("status: review\n")
        check("local station not done, default branch done -> not shipped",
              probe(root) is False)


def case_landed_commits_reads_committed_bytes():
    """MF-C5-1: landed_commits names the default-branch commits whose committed plan reads the
    station, and never reads the working tree."""
    with tempfile.TemporaryDirectory() as root:
        init(root)
        commit_station(root, "abandoned", "landed")
        git(root, "update-ref", "refs/remotes/origin/main", "HEAD")
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True,
                              text=True, check=True).stdout.strip()
        rel = FEATURE.replace(os.sep, "/") + "/plan.yaml"
        shipped.cache_clear()
        check("landed_commits: both refs read abandoned -> both commits",
              shipped.landed_commits(root, rel, "abandoned", "main") == [head, head])
        with open(os.path.join(root, FEATURE, "plan.yaml"), "w") as fh:
            fh.write("status: done\n")
        shipped.cache_clear()
        check("landed_commits: an uncommitted done is not landed",
              shipped.landed_commits(root, rel, "done", "main") == [])


def case_failed_origin_read_is_a_refusal():
    """OQ-C6-SHIPPED (a): a failure reading origin/main is a refusal, never an absent ref. With
    origin/main at review and main at done, an origin read that fails must not leave main alone
    to say done. Every git call naming origin/main fails."""
    with tempfile.TemporaryDirectory() as root:
        init(root)
        commit_station(root, "review", "review")
        git(root, "update-ref", "refs/remotes/origin/main", "HEAD")
        commit_station(root, "done", "landed")
        fake = os.path.join(root, "fakebin")
        os.makedirs(fake)
        script = os.path.join(fake, "git")
        real = shutil.which("git")
        with open(script, "w") as fh:
            fh.write("#!/bin/sh\n"
                     'for a in "$@"; do\n'
                     '  case "$a" in refs/remotes/origin/main*)\n'
                     '    echo "fatal: simulated read failure" >&2; exit 128;;\n  esac\ndone\n'
                     f'exec {real} "$@"\n')
        os.chmod(script, os.stat(script).st_mode | stat.S_IEXEC)
        rel = FEATURE.replace(os.sep, "/") + "/plan.yaml"
        saved = os.environ["PATH"]
        os.environ["PATH"] = fake + os.pathsep + saved
        try:
            shipped.cache_clear()
            commits = shipped.landed_commits(root, rel, "done", "main")
            got = probe(root)
        finally:
            os.environ["PATH"] = saved
        check("a failed origin/main read -> no landed commits (refusal, not an absent ref)",
              commits == [], f"commits={commits!r}")
        check("a failed origin/main read -> not shipped", got is False)


def dangle(root, ref):
    """Point the loose ref `ref` at an object the repository lacks."""
    path = subprocess.run(["git", "rev-parse", "--git-path", ref], cwd=root, capture_output=True,
                          text=True, check=True).stdout.strip()
    path = os.path.join(root, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        fh.write("1" * 40 + "\n")


PLAN_REL = FEATURE.replace(os.sep, "/") + "/plan.yaml"


def case_dangling_origin_refuses():
    """MF-C7-2 (i): an origin/main that exists but names a missing object refuses; it never
    reads as absent, which would leave main's done alone to authorise."""
    with tempfile.TemporaryDirectory() as root:
        init(root)
        commit_station(root, "done", "landed")
        dangle(root, "refs/remotes/origin/main")
        shipped.cache_clear()
        commits = shipped.landed_commits(root, PLAN_REL, "done", "main")
        check("a dangling origin/main with main at done -> no landed commits", commits == [],
              f"commits={commits!r}")
        check("a dangling origin/main with main at done -> not shipped", probe(root) is False)


def case_dangling_local_default_refuses():
    """MF-C7-2 (ii): a refs/heads/main that exists but names a missing object refuses."""
    with tempfile.TemporaryDirectory() as root:
        init(root)
        commit_station(root, "done", "landed")
        git(root, "update-ref", "refs/remotes/origin/main", "HEAD")
        git(root, "checkout", "-q", "--detach")
        dangle(root, "refs/heads/main")
        shipped.cache_clear()
        commits = shipped.landed_commits(root, PLAN_REL, "done", "main")
        check("a dangling refs/heads/main with origin/main at done -> no landed commits",
              commits == [], f"commits={commits!r}")
        check("a dangling refs/heads/main with origin/main at done -> not shipped",
              probe(root) is False)


def case_absent_origin_admits():
    """MF-C7-2 control: an origin/main with no exact entry is absent, and main alone decides."""
    with tempfile.TemporaryDirectory() as root:
        init(root)
        commit_station(root, "done", "landed")
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True,
                              text=True, check=True).stdout.strip()
        shipped.cache_clear()
        check("control: an absent origin/main with main at done -> main's commit alone",
              shipped.landed_commits(root, PLAN_REL, "done", "main") == [head])


def landed_done(root):
    shipped.cache_clear()
    return shipped.landed_commits(root, PLAN_REL, "done", "main")


def head_of(root):
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True,
                          check=True).stdout.strip()


def case_dangling_symbolic_origin_refuses():
    """MF-C8-1 (i): a symbolic origin/main whose target is missing exists in symbolic form, so it
    refuses; for-each-ref alone omits it and would read it as absent."""
    with tempfile.TemporaryDirectory() as root:
        init(root)
        commit_station(root, "done", "landed")
        git(root, "symbolic-ref", "refs/remotes/origin/main", "refs/remotes/origin/gone")
        commits = landed_done(root)
        check("a symbolic origin/main to a missing target, main at done -> no landed commits",
              commits == [], f"commits={commits!r}")
        check("a symbolic origin/main to a missing target, main at done -> not shipped",
              probe(root) is False)


def case_dangling_symbolic_local_refuses():
    """MF-C8-1 (ii): a symbolic refs/heads/main whose target is missing refuses."""
    with tempfile.TemporaryDirectory() as root:
        init(root)
        commit_station(root, "done", "landed")
        git(root, "update-ref", "refs/remotes/origin/main", "HEAD")
        git(root, "checkout", "-q", "--detach")
        git(root, "symbolic-ref", "refs/heads/main", "refs/heads/gone")
        commits = landed_done(root)
        check("a symbolic refs/heads/main to a missing target, origin/main at done -> no landed "
              "commits", commits == [], f"commits={commits!r}")


def case_symbolic_origin_admits():
    """MF-C8-1 control: a symbolic origin/main whose target resolves to the done commit admits."""
    with tempfile.TemporaryDirectory() as root:
        init(root)
        commit_station(root, "done", "landed")
        git(root, "symbolic-ref", "refs/remotes/origin/main", "refs/heads/main")
        head = head_of(root)
        check("control: a healthy symbolic origin/main, main at done -> both commits",
              landed_done(root) == [head, head])


def case_packed_dangling_origin_refuses():
    """A packed origin/main naming a missing object refuses, as a loose one does."""
    with tempfile.TemporaryDirectory() as root:
        init(root)
        commit_station(root, "done", "landed")
        with open(os.path.join(root, ".git", "packed-refs"), "a") as fh:
            fh.write("1" * 40 + " refs/remotes/origin/main\n")
        check("a packed dangling origin/main, main at done -> no landed commits",
              landed_done(root) == [])


def case_non_commit_origin_refuses():
    """An origin/main naming a tree, not a commit, refuses."""
    with tempfile.TemporaryDirectory() as root:
        init(root)
        commit_station(root, "done", "landed")
        tree = subprocess.run(["git", "rev-parse", "HEAD^{tree}"], cwd=root, capture_output=True,
                              text=True, check=True).stdout.strip()
        git(root, "update-ref", "refs/remotes/origin/main", tree)
        check("an origin/main naming a tree, main at done -> no landed commits",
              landed_done(root) == [])


def case_unreadable_origin_refuses():
    """An origin/main git cannot read, its loose file or its directory, refuses; it is never
    read as absent. Skipped when running as root, which no mode bit denies."""
    if os.geteuid() == 0:
        print("skip  unreadable refs: running as root")
        return
    for label, target in (("file", "main"), ("directory", "")):
        with tempfile.TemporaryDirectory() as root:
            init(root)
            commit_station(root, "done", "landed")
            git(root, "update-ref", "refs/remotes/origin/main", "HEAD")
            locked = os.path.join(root, ".git", "refs", "remotes", "origin", target)
            os.chmod(locked, 0)
            try:
                commits = landed_done(root)
            finally:
                os.chmod(locked, 0o755)
            check(f"an unreadable origin/main {label}, main at done -> no landed commits",
                  commits == [], f"commits={commits!r}")


def case_dwim_namespace_is_absent():
    """No DWIM: with refs/heads/main and origin/main absent, refs/tags/refs/heads/main at done is
    not the default branch."""
    with tempfile.TemporaryDirectory() as root:
        init(root)
        commit_station(root, "done", "landed")
        git(root, "checkout", "-q", "--detach")
        git(root, "update-ref", "refs/tags/refs/heads/main", "HEAD")
        git(root, "update-ref", "-d", "refs/heads/main")
        commits = landed_done(root)
        check("refs/tags/refs/heads/main at done with no exact default ref -> no landed commits",
              commits == [], f"commits={commits!r}")


def main():
    case_landed_on_both_refs()
    case_only_local_default_branch()
    case_only_remote_tracking_ref()
    case_merge_ref_shape()
    case_default_branch_reads_review()
    case_remote_done_local_branch_lacks_it()
    case_local_done_remote_lacks_it()
    case_not_a_git_repository()
    case_no_default_branch_ref()
    case_failing_git()
    case_local_station_not_done()
    case_landed_commits_reads_committed_bytes()
    case_failed_origin_read_is_a_refusal()
    case_dangling_origin_refuses()
    case_dangling_local_default_refuses()
    case_absent_origin_admits()
    case_dangling_symbolic_origin_refuses()
    case_dangling_symbolic_local_refuses()
    case_symbolic_origin_admits()
    case_packed_dangling_origin_refuses()
    case_non_commit_origin_refuses()
    case_unreadable_origin_refuses()
    case_dwim_namespace_is_absent()
    print(f"\n{len(FAILURES)} failure(s)")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
