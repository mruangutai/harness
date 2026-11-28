#!/usr/bin/env python3
"""FEAT-62: the invariant table and its four verbs.

Byte-identity of the eight sibling suites is the bar for the MOVE; this suite is the bar for
what the move ADDED — the ordered `INVARIANTS` table, `--list`, `--only`, `--feature`,
`--changed`, and their intersection. Every case here was proven RED against the baseline
checker (CHECK_STATE_BIN pointed at the pre-FEAT-62 copy): a file with no table has no
verbs, so each one either tracebacks, prints the full report, or exits with the baseline's
own contract instead of the verb's.

Fixtures are the two-feature tree below so that ORDER is observable: the baseline iterated
features in filesystem order, which on this machine is not sorted; the runner iterates
sorted, and a case asserts that rather than leaving it to the platform.
"""
import integration_support  # noqa: F401  sys.path seam: bin/ and tests/
import json
import hashlib
import os
import re
import subprocess
import sys
import tempfile

from check_state_support import SCRIPT, _HOOKS_REL_T, _root_env  # noqa: E402
from check_support import Checks  # noqa: E402
from git_support import checked_git, commit_all, git, init_repo  # noqa: E402
from harness_config_support import write_config  # noqa: E402

C = Checks()
check = C.check


def run(tmp, *args):
    r = subprocess.run([sys.executable, SCRIPT, *args], cwd=tmp, capture_output=True,
                       text=True, env=_root_env(tmp))
    return r.returncode, r.stdout, r.stderr


def feature_dir(tmp, feat):
    return os.path.join(tmp, ".harness", "harness", "features", feat)


def patch_feature(tmp, feat, **fields):
    """Read-modify-write one feature's feature.json, setting each of `fields`."""
    path = os.path.join(feature_dir(tmp, feat), "feature.json")
    with open(path, encoding="utf-8") as source:
        doc = json.load(source)
    doc.update(fields)
    with open(path, "w", encoding="utf-8") as target:
        json.dump(doc, target)


PLAN_PENDING = """schema: plan/1
feature: {feat}
status: ready
approval:
  status: pending
tasks:
  - id: T-01
    title: t
    change_type: test
    execution_mode: main-session-direct
    files: [a.py]
    verify: true
    intent: x
"""


NO_APPROVAL = "has no '## Approval' section"


def two_feature_tree(tmp):
    """FEAT-B and FEAT-A, created in REVERSE name order so a filesystem-order walk and a
    sorted walk can disagree; each has a pending plan (INV-3 notes it) and a BRIEF.md with no
    '## Approval' section (INV-1 violation)."""
    h = os.path.join(tmp, ".harness")
    for feat in ("FEAT-B-second", "FEAT-A-first"):
        d = feature_dir(tmp, feat)
        os.makedirs(d)
        with open(os.path.join(d, "plan.yaml"), "w") as f:
            f.write(PLAN_PENDING.format(feat=feat))
        with open(os.path.join(d, "BRIEF.md"), "w") as f:
            f.write(f"# {feat}\n\n## Problem\n\nx\n")
        with open(os.path.join(d, "feature.json"), "w") as f:
            json.dump({"feature_id": feat, "branch": "none", "pr": None, "review_sha": "none",
                       "cycles_used": 0, "max_total_cycles": 10, "runs": [], "mission": "plan",
                       "judgements": [{"at": "2026-01-01T00:00:00+00:00", "by": "harness-pm",
                                       "kind": "mission", "decision": "plan", "reason": "r"}]},
                      f, indent=2)
    os.makedirs(os.path.join(h, "factory"))
    with open(os.path.join(h, "factory", "fleet.yaml"), "w") as f:
        f.write("schema: factory-fleet/1\nrepos:\n  - name: org/x\n    default_branch: main\nworkspace_root: /nonexistent\n")
    write_config(os.path.join(h, "harness.json"), {"github": {"sync": False}})


# --- --list ------------------------------------------------------------------------------------
with tempfile.TemporaryDirectory() as tmp:
    two_feature_tree(tmp)
    code, out, err = run(tmp, "--list")
    rows = [l.split()[0] for l in out.splitlines() if re.match(r"^(INV-\d+|[A-Z-]+)\s", l)]
    check("--list exits 0 and executes nothing (no VIOLATION or note rows)",
          code == 0 and "VIOLATION" not in out and "note " not in out and not err.strip(),
          f"code={code} err={err[-200:]!r}")
    check("--list names every active row once, in table order, INV-35 first and INV-51 the last "
          "active row (eight retired rows follow the active ones)",
          rows and rows[0] == "INV-35" and rows[-9] == "INV-51" and len(rows) == len(set(rows)),
          f"rows={rows}")
    check("every row is an INV-N identity — the OMP port check is INV-45, the digest-verdict "
          "cross-check INV-46 (ruling 2026-09-21)",
          all(re.match(r"^INV-\d+$", r) for r in rows) and "INV-45" in rows and "INV-46" in rows
          and rows.index("INV-46") == rows.index("INV-15") + 1, f"rows={rows}")
    retired = ("INV-2", "INV-5", "INV-9", "INV-10", "INV-13", "INV-28", "INV-30", "INV-44")
    check("--list carries the retired numbers, marked retired, never as runnable rows",
          tuple(rows[-8:]) == retired
          and all("retired" in l for l in out.splitlines() if l.startswith(tuple(r + " " for r in retired))),
          out[-800:])
    check("--list shows each row's scope, reads and authority",
          re.search(r"^INV-26\s+repo\s+.*gh:board", out, re.M) is not None
          and re.search(r"^\s+DEC-203\s+the board agrees", out, re.M) is not None,
          out[:600])
    inv23 = next((l.split()[2:] for l in out.splitlines() if l.startswith("INV-23 ")), [])
    check("--list INV-23 reads exactly the feature.json glob and CLAUDE.md",
          set(inv23) == {"path:.harness/*/features/*/feature.json", "path:CLAUDE.md"}, f"{inv23}")


def case_retired_numbers(out):
    """FEAT-2423 D-02: INV-2 and INV-5 are retired citing DEC-129, never runnable, and no name
    is both a row and a retired key or listed twice across the two."""
    lines = {l.split()[0]: l for l in out.splitlines() if re.match(r"^INV-\d+\s", l)}
    for name in ("INV-2", "INV-5"):
        line = lines.get(name, "")
        check(f"{name} is listed retired and cites DEC-129",
              line.split()[1:2] == ["retired"] and "DEC-129" in line, line)
    sys.path.insert(0, os.path.dirname(os.path.abspath(SCRIPT)))
    from check_state import table
    names = [row.name for group in table.INVARIANTS for row in group.rows] + list(table.RETIRED)
    check("no name is both an INVARIANTS row and a RETIRED key, and none occurs twice",
          len(names) == len(set(names)), f"{sorted(n for n in names if names.count(n) > 1)}")


with tempfile.TemporaryDirectory() as tmp:
    two_feature_tree(tmp)
    case_retired_numbers(run(tmp, "--list")[1])

# --- no arguments: the full ordered contract, features in SORTED order -------------------------
with tempfile.TemporaryDirectory() as tmp:
    two_feature_tree(tmp)
    code, out, err = run(tmp)
    inv1 = [l for l in out.splitlines() if NO_APPROVAL in l]
    check("no arguments runs the full table: exit 1 with INV-1 violations for both features",
          code == 1 and len(inv1) == 2, f"code={code}\n{out}")
    check("features are iterated in SORTED order, not filesystem order",
          len(inv1) == 2 and "FEAT-A-first" in inv1[0] and "FEAT-B-second" in inv1[1], "\n".join(inv1))
    check("the report tail is unchanged: rows then exit, no verb-mode chatter",
          not err.strip() and "all state invariants hold" not in out, err[-200:])

# --- --only -------------------------------------------------------------------------------------
with tempfile.TemporaryDirectory() as tmp:
    two_feature_tree(tmp)
    code, out, err = run(tmp, "--only", "INV-1")
    check("--only INV-1 runs exactly that invariant: its two violations and nothing else",
          code == 1 and out.count("VIOLATION") == 2 and NO_APPROVAL in out
          and "approval is pending" not in out, out)
    code, out, err = run(tmp, "--only", "INV-3")
    check("--only INV-3 reports only notes and exits 0",
          code == 0 and "VIOLATION" not in out and out.count("approval is pending") == 2, out)
    code, out, err = run(tmp, "--only", "INV-1,INV-3")
    check("--only takes a comma list and keeps table order (INV-3's notes print after INV-1's violations, as the report always did)",
          code == 1 and out.count("VIOLATION") == 2 and out.count("note") == 2
          and out.index("VIOLATION") < out.index("note "), out)
    code, out, err = run(tmp, "--only", "INV-9")
    check("--only on a RETIRED number resolves deterministically: says so, runs nothing, exit 0",
          code == 0 and "INV-9 is retired" in out and "VIOLATION" not in out, f"code={code} {out}")
    code, out, err = run(tmp, "--only", "INV-99")
    check("--only on an unknown name is a command error: exit 2, names --list",
          code == 2 and "--list" in err and not out.strip(), f"code={code} out={out!r} err={err!r}")

# --- --feature ----------------------------------------------------------------------------------
with tempfile.TemporaryDirectory() as tmp:
    two_feature_tree(tmp)
    code, out, err = run(tmp, "--feature", "FEAT-B-second")
    inv1 = [l for l in out.splitlines() if NO_APPROVAL in l]
    check("--feature limits feature-scoped rows to that feature",
          code == 1 and len(inv1) == 1 and "FEAT-B-second" in inv1[0], out)
    code, out, err = run(tmp, "--feature", "FEAT-B-second", "--only", "INV-1")
    check("--feature and --only INTERSECT",
          code == 1 and out.count("VIOLATION") == 1 and "FEAT-B-second" in out and "note" not in out, out)
    code, out, err = run(tmp, "--feature", "FEAT-NOPE")
    check("--feature naming no feature runs no feature-scoped row (repo rows still speak)",
          NO_APPROVAL not in out and "approval is pending" not in out, f"code={code} {out}")

# --- --changed ----------------------------------------------------------------------------------
def quiet_repo(tmp):
    """A git repo whose git-backed rows (INV-25/29/31) are silent, so what --changed
    selects by PATH is the only thing that prints."""
    hooks = os.path.join(tmp, _HOOKS_REL_T)
    os.makedirs(hooks)
    pm = os.path.join(hooks, "post-merge")
    with open(pm, "w") as f:
        f.write("#!/bin/sh\n")
    os.chmod(pm, 0o755)
    init_repo(tmp, "main", config=(("core.hooksPath", _HOOKS_REL_T),), git=checked_git)
    commit_all(tmp, "fixture", git=checked_git)


with tempfile.TemporaryDirectory() as tmp:
    two_feature_tree(tmp)
    quiet_repo(tmp)
    # Rows with git:/gh: inputs cannot be mapped to a path, so --changed always includes them;
    # on this fixture they are silent (no worktrees, no board), which is what makes the
    # path-mapped selection observable.
    code, out, err = run(tmp, "--changed")
    check("--changed on a clean tree runs nothing path-mapped and is SILENT (exit 0, no output)",
          code == 0 and out == "" and err == "", f"code={code} out={out!r} err={err!r}")
    with open(os.path.join(feature_dir(tmp, "FEAT-B-second"), "BRIEF.md"), "a") as f:
        f.write("\nmore\n")
    code, out, err = run(tmp, "--changed")
    check("--changed maps a dirty BRIEF.md to the rows that read it, scoped to that feature",
          code == 1 and out.count(NO_APPROVAL) == 1 and "FEAT-B-second" in out
          and "FEAT-A-first" not in out and "approval is pending" not in out, out)
    commit_all(tmp, "brief", git=checked_git)
    new = os.path.join(feature_dir(tmp, "FEAT-A-first"), "notes")
    os.makedirs(new)
    with open(os.path.join(new, "handoff-plan.md"), "w") as f:
        f.write("# Handoff — seq-1\n## Next\nx\n## Trust\nx\n## Dead ends\nx\n## Working set\nx\n## Done when\nx\n")
    code, out, err = run(tmp, "--changed")
    check("--changed sees an UNTRACKED file and selects the rows that read handoff notes, for that feature only",
          "FEAT-A-first" in out and "FEAT-B-second" not in out and "handoff-plan.md" in out
          and NO_APPROVAL not in out, f"code={code} {out}")
    code, out, err = run(tmp, "--changed", "--only", "INV-19")
    check("--changed intersects with --only: a selected row that reads nothing dirty runs nothing (silent)",
          code == 0 and out == "", f"code={code} out={out!r}")


def evidence_run(raw):
    """A feature.json run whose lead-digest cycle evidence is cycle-evidence.data hashing `raw`."""
    return [{"id": "R", "squad": "product", "verdict": "FAIL", "cycles_used": 0,
             "cycle_evidence": {"source": "lead-digest", "path": "cycle-evidence.data",
                                "sha256": hashlib.sha256(raw).hexdigest()}}]


EVIDENCE = b"```yaml\nVERDICT: FAIL\nDIGEST: {cycles_used: 0}\nartifact: cycle-evidence.data\n```\n"

with tempfile.TemporaryDirectory() as tmp:
    two_feature_tree(tmp)
    with open(os.path.join(feature_dir(tmp, "FEAT-A-first"), "cycle-evidence.data"), "wb") as target:
        target.write(EVIDENCE)
    patch_feature(tmp, "FEAT-A-first", runs=evidence_run(EVIDENCE))
    patch_feature(tmp, "FEAT-B-second", runs=evidence_run(b"other bytes\n"))
    quiet_repo(tmp)
    git(tmp, "mv", os.path.relpath(os.path.join(feature_dir(tmp, "FEAT-A-first"), "cycle-evidence.data"), tmp),
        os.path.relpath(os.path.join(feature_dir(tmp, "FEAT-B-second"), "cycle-evidence.data"), tmp))
    code, out, err = run(tmp, "--changed", "--only", "INV-7")
    lines = out.splitlines()
    check("--changed handles a RENAME pair: the source side selects FEAT-A-first (its evidence is gone)",
          code == 1 and any("FEAT-A-first" in l for l in lines), f"code={code} {out} {err}")
    check("--changed handles a RENAME pair: the destination side selects FEAT-B-second (hash does not match)",
          any("FEAT-B-second" in l and "hash does not match" in l for l in lines), f"code={code} {out} {err}")

with tempfile.TemporaryDirectory() as tmp:
    two_feature_tree(tmp)
    evidence = os.path.join(feature_dir(tmp, "FEAT-A-first"), "cycle-evidence.data")
    raw = b"```yaml\nVERDICT: FAIL\nDIGEST: {cycles_used: 0}\nartifact: cycle-evidence.data\n```\n"
    with open(evidence, "wb") as target:
        target.write(raw)
    patch_feature(tmp, "FEAT-A-first",
                  runs=[{"id": "R", "squad": "product", "verdict": "FAIL", "cycles_used": 0,
                         "cycle_evidence": {"source": "lead-digest", "path": "cycle-evidence.data",
                                            "sha256": hashlib.sha256(raw).hexdigest()}}])
    quiet_repo(tmp)
    with open(evidence, "ab") as target:
        target.write(b"changed bytes\n")
    code, out, err = run(tmp, "--changed", "--only", "INV-7")
    check("--changed revalidates arbitrary target-local evidence without a feature.json edit",
          code == 1 and "hash does not match" in out and "FEAT-A-first" in out
          and "FEAT-B-second" not in out, f"code={code} {out} {err}")

with tempfile.TemporaryDirectory() as tmp:
    two_feature_tree(tmp)
    patch_feature(tmp, "FEAT-A-first", factory={"repo": "org/missing", "issues": {}})
    quiet_repo(tmp)
    with open(os.path.join(tmp, ".harness", "factory", "fleet.yaml"), "a") as target:
        target.write("\n")
    code, out, err = run(tmp, "--changed", "--only", "INV-37")
    check("--changed fleet registry alone revalidates authoritative feature bindings",
          code == 1 and "INV-37" in out and "org/missing" in out
          and "FEAT-A-first" in out, f"code={code} {out} {err}")

# --- repo rows still narrow through ctx.features -------------------------------------------------
with tempfile.TemporaryDirectory() as tmp:
    two_feature_tree(tmp)
    for feat in ("FEAT-A-first", "FEAT-B-second"):
        patch_feature(tmp, feat, factory={"repo": "org/undeclared", "issues": {"T-01": 7}})
    code, out, err = run(tmp, "--only", "INV-24")
    check("a repo-scoped row that loops features sees ALL of them without --feature (INV-24 undeclared-repo finding x2)",
          out.count("INV-24") == 2 and "FEAT-A-first" in out and "FEAT-B-second" in out, out)
    code, out, err = run(tmp, "--only", "INV-24", "--feature", "FEAT-A-first")
    check("...and is narrowed by --feature because it loops ctx.features",
          out.count("INV-24") == 1 and "FEAT-A-first" in out, out)

sys.exit(C.report())
