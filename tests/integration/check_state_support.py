"""Fixture vocabulary shared by the test-check-state-*.py files.

Split out of tests/integration/test-check-state.py (issue #1527): that one file ran the
whole check-state.py corpus serially and set the integration pool's wall clock on its
own. The cases moved into six sibling files by invariant family; every builder more than
one of those files uses lives here, unchanged, so the fixture shape stays defined once.

NOT NAMED test-*.py ON PURPOSE: suite_layout refuses a test-shaped file the runner's
tests/{unit,integration}/test-*.py glob would not select, so a shared module under
tests/integration/ has to carry a name outside that vocabulary.
"""
import os as _anchor_os, sys as _anchor_sys
_anchor_tests = _anchor_os.path.dirname(_anchor_os.path.abspath(__file__))
_anchor_root = _anchor_os.path.abspath(_anchor_os.path.join(_anchor_tests, "..", ".."))
_anchor_bin = _anchor_os.path.join(_anchor_root, ".claude", "skills", "harness", "bin")
_anchor_sys.path.insert(0, _anchor_bin)
_anchor_sys.path.insert(0, _anchor_os.path.dirname(_anchor_tests))
from harness_config_support import build_config, write_config  # noqa: E402
import artifact_accessors  # noqa: E402
import json
import os
import shutil
import subprocess
import sys

# Overridable so a fix can be proven RED against a reverted copy — the same
# VALIDATE_DIGEST_BIN escape test-validate-digest.py uses.
SCRIPT = os.environ.get("CHECK_STATE_BIN") or os.path.join(
    os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", ".claude", "skills", "harness", "bin"), "check-state.py"
)

# THE MARKER IS READ FROM THE RESOLVER ITSELF, never spelled again here: a fixture that
# writes its own copy of the filename stops being a fixture for the rule the moment the
# rule moves (FEAT-42 T-21). Imported from THIS file's directory, not SCRIPT's, so a
# reverted CHECK_STATE_BIN still grades against the live rule.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", ".claude", "skills", "harness", "bin"))
from isolated_bin import isolated_bin        # re-exported to the two mutation cases
import harness_boundary as _hb

# FEAT-69: check-state.py is a thin entry over the check_state/ package beside it. A source
# read or a mutant targets the package file that OWNS the text, never the entry; a scratch
# bin copies both. All three resolve from SCRIPT so a CHECK_STATE_BIN override still points
# every case at the same tree.
PACKAGE_DIR = os.path.join(os.path.dirname(os.path.realpath(SCRIPT)), "check_state")


def check_state_files():
    """The entry plus every check_state/*.py beside it, entry first, then sorted."""
    return [SCRIPT] + sorted(os.path.join(PACKAGE_DIR, f) for f in os.listdir(PACKAGE_DIR)
                             if f.endswith(".py"))


def check_state_source():
    """Every check-state source file's text, concatenated in check_state_files() order — the
    unit a literal-agreement case reads."""
    return "".join(open(p, encoding="utf-8").read() for p in check_state_files())


def check_state_owner(needle):
    """The one source file whose text contains `needle`, or None when none or several do."""
    hits = [p for p in check_state_files() if needle in open(p, encoding="utf-8").read()]
    return hits[0] if len(hits) == 1 else None


def check_state_mutant(iso_bin, owner, mutant_text):
    """Overwrite `owner`'s copy under the isolated bin `iso_bin` with `mutant_text` and return
    the entry to fork there. `owner` is a path from check_state_files()."""
    rel = os.path.relpath(os.path.realpath(owner), os.path.dirname(os.path.realpath(SCRIPT)))
    with open(os.path.join(iso_bin, rel), "w", encoding="utf-8") as file:
        file.write(mutant_text)
    return os.path.join(iso_bin, "check-state.py")


def copy_executable_package(entry, package_name, dst_bin):
    """Copy a forked entry script (executable, under its own basename) and the package that
    sits beside it into `dst_bin`, `__pycache__` excluded. The one implementation of that copy
    for the two entry-plus-package tools under test (check-state.py, plan-merge.py); a proof that
    mutates a copied tree edits the owner module in the copy, never a lone entry file. (FEAT-70)"""
    package_dir = os.path.join(os.path.dirname(os.path.realpath(entry)), package_name)
    target = os.path.join(dst_bin, os.path.basename(entry))
    shutil.copy(entry, target)
    os.chmod(target, 0o755)
    shutil.copytree(package_dir, os.path.join(dst_bin, package_name),
                    ignore=shutil.ignore_patterns("__pycache__"))


def copy_check_state(dst_bin):
    """Copy the entry (executable) and the package into `dst_bin`."""
    copy_executable_package(SCRIPT, "check_state", dst_bin)

# Serialized builder output, so a caller that writes one directly still writes a valid config.
HARNESS_JSON_SYNC_ON = json.dumps(build_config({"github": {"sync": True, "repo": "org/repo"}}), indent=2) + "\n"
HARNESS_JSON_SYNC_OFF = json.dumps(build_config({"github": {"sync": False, "repo": None}}), indent=2) + "\n"


def feature_json(parent_line, line_count=None):
    raw_parent = parent_line.partition(":")[2].strip()
    parent = int(raw_parent) if raw_parent.isdigit() else None
    document = {
        "feature_id": "FEAT-TEST",
        "branch": "none",
        "pr": None,
        "review_sha": "none",
        "cycles_used": 0,
        "max_total_cycles": 10,
        "runs": [],
        "github": {"parent": parent, "issues": {"T-01": 41}},
    }
    lines = json.dumps(document, indent=2).splitlines()
    if line_count is not None:
        if line_count < len(lines):
            raise ValueError("feature.json line_count is smaller than the fixture")
        lines[-1:-1] = [""] * (line_count - len(lines))
    return "\n".join(lines) + "\n"


def _root_env(tmp, env=None, **extra):
    """The environment that points check-state.py at the fixture `tmp` — and the MARKER
    without which the pointer is discarded (FEAT-42 T-12).

    HARNESS_PROJECT_DIR ONLY. check-state.py resolves through harness_boundary.resolve_root,
    which reads HARNESS_PROJECT_DIR and no other name; the reverted sha-3952814 copy this
    suite is diffed against reads HARNESS first, so that one name resolves the same root in
    both copies.

    AND THE MARKER. resolve_root honours the override only when .harness/team-config.yaml is
    readable underneath it. No builder in this file wrote one, so after the cutover every
    fixture fell back to the derived root and each case scanned the LIVE repository — wrong
    answers, and seconds per case instead of milliseconds.

    Written only when .harness ALREADY exists and only when it is not already there: the
    "no .harness/ — project not onboarded" case builds no directory at all and must keep
    reaching that branch, and INV-29's (e) and (f) write their own marker first.
    """
    env = dict(os.environ) if env is None else env
    env["HARNESS_PROJECT_DIR"] = tmp
    _m = os.path.join(tmp, _hb.MARKER)
    if os.path.isdir(os.path.join(tmp, ".harness")) and not os.path.exists(_m):
        os.makedirs(os.path.dirname(_m), exist_ok=True)
        with open(_m, "w") as _f:
            _f.write("agents: {}\n")
    env.update(extra)
    return env


def make_fixture(tmp, harness_json, parent_line):
    """Fixtures sit at .harness/harness/features/FEAT-TEST/ — one segment name,
    used consistently across every builder in this file (FEAT-21 T-06).

    `harness_json` is the JSON text of builder overrides (a full config is its own override).
    Only a valid config can be built: a test of a broken one corrupts the written file itself."""
    h = os.path.join(tmp, ".harness")
    os.makedirs(os.path.join(h, "harness", "features", "FEAT-TEST"), exist_ok=True)
    write_config(os.path.join(h, "harness.json"),
                 artifact_accessors.load_json_mapping(text=harness_json, context="make_fixture harness_json"))
    with open(os.path.join(h, "harness", "features", "FEAT-TEST", "feature.json"), "w") as f:
        f.write(feature_json(parent_line))
    return h


def land_on_main(root):
    """Commit the whole fixture tree at `root` on `main`. Shipped is derived (DEC-262): a done
    feature is shipped only when the default branch's snapshot reads done too, so a fixture that
    expects a done feature to be skipped as shipped must have landed it."""
    for args in (["init", "-q", "-b", "main"], ["config", "user.email", "fixture@example.invalid"],
                 ["config", "user.name", "fixture"], ["config", "commit.gpgsign", "false"],
                 ["add", "-A"], ["commit", "-q", "--allow-empty", "-m", "fixture"]):
        subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def run(tmp):
    env = _root_env(tmp)
    r = subprocess.run([SCRIPT], cwd=tmp, capture_output=True, text=True, env=env)
    return r.returncode, r.stdout


def _run_with_gh(tmp, fake):
    env = dict(os.environ)
    env = _root_env(tmp, env)
    env["FACTORY_GH"] = fake
    r = subprocess.run([SCRIPT], cwd=tmp, capture_output=True, text=True, env=env)
    return r.returncode, r.stdout


def _run_with_gh_streams(tmp, fake):
    """Both streams. A TRACEBACK GOES TO STDERR, so a case asserting the gate did not abort
    is blind if it reads stdout alone — measured: removing INV-26's try/except reddened the
    reports case and left the completes case green, because the traceback was never in the
    text it searched. The whole file being one python3 heredoc is what makes an abort total,
    and that is the property this second reader exists to see."""
    env = dict(os.environ)
    env = _root_env(tmp, env)
    env["FACTORY_GH"] = fake
    r = subprocess.run([SCRIPT], cwd=tmp, capture_output=True, text=True, env=env)
    return r.returncode, r.stdout, r.stderr


# The hooks directory both INV-31's fixtures (test-check-state-worktrees.py) and
# BUG-1305's scaffold (test-check-state-records.py) plant a post-merge hook under.
_HOOKS_REL_T = os.path.join(".claude", "skills", "harness", "hooks")
