#!/usr/bin/env python3
"""FEAT-2688 QA perturbation proof: one-line mutants of harness-hooks.ts at the review pin.
Each mutant replaces exactly one occurrence, runs its probe, then restores the original bytes.
argv: optional name prefixes selecting a subset of mutants."""
import re
import subprocess
import sys
from pathlib import Path

PIN = Path("/Users/molchairuangutai/GitHub/harness/.claude/worktrees/.pins/"
           "FEAT-2688-auto-rename-session--2026-11-28-02-validate-validator--harness-qa")
SRC = PIN / ".omp/extensions/harness-hooks.ts"
GUARD = ('if (toolName === "bash" && !currentAgent && runtimeAgentId === "Main" && !runtimeParentAgentId\n'
         '      && event.isError !== true && !Number((event.details as Dict | undefined)?.exitCode)) {')
UNIT = ["bun", "test", "tests/unit/omp-hooks.test.ts", "-t", "session rename"]
TSC = ["bun", "run", "typecheck"]
PORT = ["python3", "tests/integration/test-check-omp-port.py"]

MUTANTS = [
    ("SC-03 exit leg: drop non-zero details.exitCode guard", GUARD,
     GUARD.replace(' && !Number((event.details as Dict | undefined)?.exitCode)', ''), UNIT),
    ("SC-03 isError leg: drop isError guard", GUARD,
     GUARD.replace('event.isError !== true && ', ''), UNIT),
    ("SC-03 RESUME leg: drop RESUME-line requirement",
     ' && /^RESUME: \\S+/m.test(output)) {', ') {', UNIT),
    ("SC-03 persona leg: drop !currentAgent", GUARD,
     GUARD.replace('!currentAgent && runtimeAgentId', 'runtimeAgentId'), UNIT),
    ("SC-03 non-Main id leg: drop runtimeAgentId === \"Main\"", GUARD,
     GUARD.replace('runtimeAgentId === "Main" && ', ''), UNIT),
    ("SC-03 parent id leg: drop !runtimeParentAgentId", GUARD,
     GUARD.replace(' && !runtimeParentAgentId', ''), UNIT),
    ("SC-03 control: drop BOTH non-Main id and parent id legs", GUARD,
     GUARD.replace('runtimeAgentId === "Main" && !runtimeParentAgentId', 'true'), UNIT),
    ("SC-05 return leg: always return a result object",
     '      if (line) return { content: [...content, { type: "text", text: line }] };',
     '      return { content: [...content, { type: "text", text: line ?? "" }] };', UNIT),
    ("SC-05 no-trigger leg: non-trigger yields a label",
     '  return id ? `${id[1]}: ${id[2].replaceAll("-", " ")} · ${stage}` : undefined;',
     '  return id ? `${id[1]}: ${id[2].replaceAll("-", " ")} · ${stage}` : "x";', UNIT),
    ("SC-05 policy leg: drop main-session early return in tool_result",
     '      && !runtimeParentAgentId;\n    if (!currentAgent && !ompMainTask) return;\n',
     '      && !runtimeParentAgentId;\n', UNIT),
    ("SC-06 typecheck: pass a number as command",
     'const label = sessionRenameLabel(text((event.input as Dict | undefined)?.command), output);',
     'const label = sessionRenameLabel(42, output);', TSC),
    ("SC-07 port marker: lifecycle listener moved from pi.events.on to pi.on",
     '  pi.events.on("task:subagent:lifecycle", async (data: unknown) => {',
     '  pi.on("task:subagent:lifecycle", async (data: unknown) => {', PORT),
]


def run(cmd):
    p = subprocess.run(cmd, cwd=PIN, capture_output=True, text=True, timeout=600)
    return p.returncode, p.stdout + p.stderr


def main():
    only = sys.argv[1:]
    chosen = [m for m in MUTANTS if not only or any(m[0].startswith(o) for o in only)]
    original = SRC.read_bytes()
    text = original.decode()
    rc0, _ = run(UNIT)
    print(f"CONTROL unmutated unit filter exit={rc0}")
    try:
        for name, old, new, probe in chosen:
            assert text.count(old) == 1, f"{name}: anchor occurs {text.count(old)} times"
            SRC.write_text(text.replace(old, new), encoding="utf-8")
            try:
                rc, out = run(probe)
            finally:
                SRC.write_bytes(original)
            reds = re.findall(r"^\(fail\) (.*?)(?: \[[\d.]+ms\])?$", out, re.M)
            print(f"\nMUTANT {name}\n  probe={' '.join(probe)} exit={rc} -> {'RED' if rc else 'GREEN'}")
            for r in reds:
                print(f"  (fail) {r}")
            if probe is not UNIT:
                for l in [l for l in out.splitlines() if l.strip()][-4:]:
                    print(f"  | {l}")
    finally:
        SRC.write_bytes(original)
    st = subprocess.run(["git", "status", "--porcelain", "--", str(SRC)], cwd=PIN,
                        capture_output=True, text=True).stdout
    print(f"\nRESTORE git status --porcelain harness-hooks.ts: {st!r}")


if __name__ == "__main__":
    main()
