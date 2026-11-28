# FEAT-2688 validate c2 — qa mutation driver and sibling probe (sources + probe output)

Driver ran from /tmp against the managed pin `.claude/worktrees/.pins/FEAT-2688-auto-rename-session--2026-11-28-03-validate-validator--harness-qa` (HEAD b8a91e85597fa82f78601a31d949e68de0ab23c8); output in `qa-c2-mutants.md`, SC-07 control in `qa-c2-sc07-control.md`.

## mutants.py
```python
#!/usr/bin/env python3
"""FEAT-2688 validate c2 QA perturbation proof: one-clause mutants of harness-hooks.ts in the
managed review pin (b8a91e85). Each mutant replaces exactly one anchor, runs its probe, then
restores the original bytes; final git status --porcelain proves the restore."""
import re
import subprocess
from pathlib import Path

PIN = Path("/Users/molchairuangutai/GitHub/harness/.claude/worktrees/.pins/"
           "FEAT-2688-auto-rename-session--2026-11-28-03-validate-validator--harness-qa")
SRC = PIN / ".omp/extensions/harness-hooks.ts"
GUARD = ('    if (toolName === "bash" && !currentAgent && runtimeAgentId === "Main" && !runtimeParentAgentId\n'
         '      && event.isError !== true) {')
SIGN_IF = ('  if (command.includes("plan-merge.py") && command.includes("sign-approval")'
           ' && /^RESUME: \\S+/m.test(output)) {')
CREATE_IF = '  } else if (exitedZero && /feature-worktree\\.py["\']?\\s+create(?:\\s|$)/.test(command)) {'
ARG_NEW = ('  const argument = (flag: string) => {\n'
           '    const match = command.match(new RegExp(`${flag}(?:\\\\s+|=)(?:"([^"]*)"|\'([^\']*)\'|([^\\\\s"\']+))`));\n'
           '    return match?.[1] ?? match?.[2] ?? match?.[3] ?? "";\n'
           '  };')
ARG_OLD = ('  const argument = (flag: string) => command.match(new RegExp(`${flag}(?:\\\\s+|=)["\']?([^\\\\s"\']+)`))?.[1] ?? "";')
UNIT = ["bun", "test", "tests/unit/omp-hooks.test.ts"]
TSC = ["bun", "run", "typecheck"]
PORT = ["python3", "tests/integration/test-check-omp-port.py"]

MUTANTS = [
    ("SC-03/G1 exit gate on create dropped (exitedZero removed from create trigger)",
     CREATE_IF, CREATE_IF.replace("exitedZero && ", ""), UNIT),
    ("SC-03 isError leg dropped", GUARD, GUARD.replace("\n      && event.isError !== true", ""), UNIT),
    ("SC-03 RESUME requirement dropped", SIGN_IF, SIGN_IF.replace(" && /^RESUME: \\S+/m.test(output)", ""), UNIT),
    ("SC-03 persona leg dropped (!currentAgent)", GUARD, GUARD.replace("!currentAgent && ", ""), UNIT),
    ("SC-03 non-Main id leg dropped", GUARD, GUARD.replace('runtimeAgentId === "Main" && ', ""), UNIT),
    ("SC-03 parent id leg dropped", GUARD, GUARD.replace(" && !runtimeParentAgentId", ""), UNIT),
    ("M1 create anchoring reverted to /\\bcreate\\b/ anywhere", CREATE_IF,
     '  } else if (exitedZero && command.includes("feature-worktree.py") && /\\bcreate\\b/.test(command)) {', UNIT),
    ("M2 --file/--id extractor reverted to [^\\s\"']+", ARG_NEW, ARG_OLD, UNIT),
    ("G1 exit gate re-applied to the sign trigger", SIGN_IF,
     SIGN_IF.replace("  if (command", "  if (exitedZero && command"), UNIT),
    ("SC-05 return leg: always return a result object",
     '      if (line) return { content: [...content, { type: "text", text: line }] };',
     '      return { content: [...content, { type: "text", text: line ?? "" }] };', UNIT),
    ("SC-05 no-trigger leg: non-trigger yields a label",
     '  return id ? `${id[1]}: ${id[2].replaceAll("-", " ")} · ${stage}` : undefined;',
     '  return id ? `${id[1]}: ${id[2].replaceAll("-", " ")} · ${stage}` : "x";', UNIT),
    ("SC-05 policy leg: drop main-session early return in tool_result",
     "      && !runtimeParentAgentId;\n    if (!currentAgent && !ompMainTask) return;\n",
     "      && !runtimeParentAgentId;\n", UNIT),
    ("SC-06 typecheck: pass a number as command",
     "sessionRenameLabel(text((event.input as Dict | undefined)?.command), output, exitedZero);",
     "sessionRenameLabel(42, output, exitedZero);", TSC),
    ("SC-07 port marker: lifecycle listener moved from pi.events.on to pi.on",
     '  pi.events.on("task:subagent:lifecycle", async (data: unknown) => {',
     '  pi.on("task:subagent:lifecycle", async (data: unknown) => {', PORT),
]


def run(cmd):
    p = subprocess.run(cmd, cwd=PIN, capture_output=True, text=True, timeout=600)
    return p.returncode, p.stdout + p.stderr


def main():
    original = SRC.read_bytes()
    text = original.decode()
    rc0, out0 = run(UNIT)
    print(f"CONTROL unmutated full omp-hooks.test.ts exit={rc0} :: "
          + " ".join(re.findall(r"^ *\d+ (?:pass|fail)$", out0, re.M)))
    try:
        for name, old, new, probe in MUTANTS:
            n = text.count(old)
            if n != 1:
                print(f"\nMUTANT {name}\n  ANCHOR COUNT {n} -> NOT APPLIED")
                continue
            assert old != new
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
                for line in [l for l in out.splitlines() if l.strip()][-4:]:
                    print(f"  | {line}")
    finally:
        SRC.write_bytes(original)
    st = subprocess.run(["git", "status", "--porcelain", "--", str(SRC)], cwd=PIN,
                        capture_output=True, text=True).stdout
    print(f"\nRESTORE git status --porcelain harness-hooks.ts: {st!r}")


if __name__ == "__main__":
    main()
```

## probe.ts (run: `bun probe.ts`, bun 1.3.14)
```ts
// FEAT-2688 c2 sibling-preservation probe: evaluates sessionRenameLabel as committed at each SHA.
// At 453f31d6 the exit gate lived in the handler (both triggers); emulated here as `exit0 &&`.
import { execFileSync } from "node:child_process";

const REPO = "/Users/molchairuangutai/GitHub/harness";
function load(sha: string): (c: string, o: string, z: boolean) => string | undefined {
  const src = execFileSync("git", ["show", `${sha}:.omp/extensions/harness-hooks.ts`], { cwd: REPO, encoding: "utf8" });
  const start = src.indexOf("function sessionRenameLabel(");
  const end = src.indexOf("\n}\n", start) + 3;
  const js = new Bun.Transpiler({ loader: "ts" }).transformSync(src.slice(start, end));
  const fn = new Function(`${js}; return sessionRenameLabel;`)();
  return fn.length === 3 ? fn : (c, o, z) => (z ? fn(c, o) : undefined);
}
const R = "RESUME: ready\n";
const F = "/x/.harness/harness/features/FEAT-1-a-b/plan.yaml";
const W = "python3 .claude/skills/harness/bin/feature-worktree.py";
const cases: Array<[string, string, string, boolean]> = [
  ["sign unquoted space --file", `python3 plan-merge.py sign-approval --file ${F} --by op`, R, true],
  ["sign unquoted = --file", `python3 plan-merge.py sign-approval --file=${F} --by op`, R, true],
  ["sign double-quoted --file", `python3 plan-merge.py sign-approval --file "${F}"`, R, true],
  ["sign quoted spaced --file", `python3 plan-merge.py sign-approval --file "/My Repo/.harness/harness/features/FEAT-1-a-b/plan.yaml"`, R, true],
  ["sign RESUME + exit 1 (G1)", `python3 plan-merge.py sign-approval --file ${F}\npython3 gh-sync.py open x`, R, false],
  ["sign no RESUME", `python3 plan-merge.py sign-approval --file ${F}`, "plan-merge: refused\n", true],
  ["sign --file not a plan.yaml", `python3 plan-merge.py sign-approval --file ${F}.bak`, R, true],
  ["plain create", `${W} create --repo harness --id FEAT-1-x`, "", true],
  ["create --id=", `${W} create --repo harness --id=FEAT-1-x`, "", true],
  ["create quoted script path", `python3 "/a b/.claude/skills/harness/bin/feature-worktree.py" create --repo harness --id FEAT-1-x`, "", true],
  ["create exit 3", `${W} create --repo harness --id FEAT-1-x`, "", false],
  ["path --id FEAT-1-x-create", `${W} path --repo harness --id FEAT-1-x-create`, "/x\n", true],
  ["path --id FEAT-1-worktree-create", `${W} path --id FEAT-1-worktree-create`, "/x\n", true],
  ["discard --id FEAT-1-create", `${W} discard --repo harness --id FEAT-1-create --expect-worktree a --expect-branch b`, "", true],
  ["create --id with uppercase slug", `${W} create --repo harness --id FEAT-1-X`, "", true],
  ["boundary: echo of create", `echo ${W} create --id FEAT-1-x`, "", true],
  ["boundary: grep -n 'feature-worktree.py create'", `grep -n "feature-worktree.py create" docs.md --id FEAT-1-x`, "", true],
  ["boundary: create; then path chain", `${W} create --repo harness --id FEAT-1-x && ${W} path --repo harness --id FEAT-2-y`, "", true],
];
const pin = load("b8a91e85597fa82f78601a31d949e68de0ab23c8");
const c1 = load("453f31d6b1e3681ba63cb903731fcb0f84dfac66");
for (const [name, cmd, out, z] of cases) {
  const a = c1(cmd, out, z), b = pin(cmd, out, z);
  console.log(`${a === b ? "same   " : "CHANGED"} | ${name} | 453f31d6=${JSON.stringify(a)} | b8a91e85=${JSON.stringify(b)}`);
}
```

## probe output
```
same    | sign unquoted space --file | 453f31d6="FEAT-1: a b · build" | b8a91e85="FEAT-1: a b · build"
same    | sign unquoted = --file | 453f31d6="FEAT-1: a b · build" | b8a91e85="FEAT-1: a b · build"
same    | sign double-quoted --file | 453f31d6="FEAT-1: a b · build" | b8a91e85="FEAT-1: a b · build"
CHANGED | sign quoted spaced --file | 453f31d6=undefined | b8a91e85="FEAT-1: a b · build"
CHANGED | sign RESUME + exit 1 (G1) | 453f31d6=undefined | b8a91e85="FEAT-1: a b · build"
same    | sign no RESUME | 453f31d6=undefined | b8a91e85=undefined
same    | sign --file not a plan.yaml | 453f31d6=undefined | b8a91e85=undefined
same    | plain create | 453f31d6="FEAT-1: x · plan" | b8a91e85="FEAT-1: x · plan"
same    | create --id= | 453f31d6="FEAT-1: x · plan" | b8a91e85="FEAT-1: x · plan"
same    | create quoted script path | 453f31d6="FEAT-1: x · plan" | b8a91e85="FEAT-1: x · plan"
same    | create exit 3 | 453f31d6=undefined | b8a91e85=undefined
CHANGED | path --id FEAT-1-x-create | 453f31d6="FEAT-1: x create · plan" | b8a91e85=undefined
CHANGED | path --id FEAT-1-worktree-create | 453f31d6="FEAT-1: worktree create · plan" | b8a91e85=undefined
CHANGED | discard --id FEAT-1-create | 453f31d6="FEAT-1: create · plan" | b8a91e85=undefined
same    | create --id with uppercase slug | 453f31d6=undefined | b8a91e85=undefined
same    | boundary: echo of create | 453f31d6="FEAT-1: x · plan" | b8a91e85="FEAT-1: x · plan"
CHANGED | boundary: grep -n 'feature-worktree.py create' | 453f31d6="FEAT-1: x · plan" | b8a91e85=undefined
same    | boundary: create; then path chain | 453f31d6="FEAT-1: x · plan" | b8a91e85="FEAT-1: x · plan"
```
