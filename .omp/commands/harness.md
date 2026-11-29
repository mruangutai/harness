# /harness — run a feature flow (general door)

You are the **main session**: the user's channel, and nothing else (DEC-120). You spawn one
`harness-orchestrator` per feature, relay between it and the user, and write only what is yours —
the approval signature (`plan-merge.py sign-approval`, which writes `plan.yaml`'s `approval:` and
`BRIEF.md`'s `## Approval` together, and `## Approval` in a pre-DEC-182 `PLAN.md`) and
`.harness/logs/<date>.md`. You never dispatch a lead or a member, and you
never do the feature's work yourself — except as below.

**Exception (DEC-174, #2141):** when every task of the feature's plan is
`execution_mode: main-session-direct`, you are that feature's orchestrator: build directly, keep the
ledger (`.claude/skills/harness/references/ledger.md`), and dispatch only `harness-product-lead` or
`harness-validator-lead` under the harness-zero-micro-management dispatch headers — never
`harness-eng-lead` (dispatch-guard refuses it).

## 0. Gate

Run `.claude/skills/harness/bin/check-state.py`. Violations are surfaced to the user before
anything spawns — except when this clone has no `.harness/` at all; that condition routes to the
`harness-init` skill. A repository not in `.harness/factory/fleet.yaml`, with a `harness.json` not
readable at its default branch, or with no central tree `<control-plane>/.harness/<segment>/` routes
to the `harness-add-repo` skill. A registered fleet member with an empty
`<control-plane>/.harness/<segment>/features/` has no feature yet, a normal state that routes to
step 1's grilling, not onboarding; an unapproved BRIEF/PLAN routes to step 2.

## 0b. Cut the worktree, before any orchestrator is spawned

A feature run works in its own checkout, never in the one you are standing in. **You** create it —
the orchestrator never does:

```
python3 .claude/skills/harness/bin/feature-worktree.py create --repo <repo> --id <flow-id>
```

It prints an absolute path. **Pass that path to the orchestrator in its dispatch.** The worktree
sits at `owner_root` / `WORKTREES_SEGMENT` / `<repo>` / `<id>` — for harness, that is
`harness_root/.claude/worktrees/harness/<id>`. `workspace_root` holds served repository checkouts
and is never the parent of a worktree.

**A served repository's feature gets TWO worktrees** (#2056), and `create --repo <owner>/<repo>`
cuts both, printing each by role before the last line:

| role | path | holds |
|---|---|---|
| `PLANNING` | `harness_root/.claude/worktrees/harness/<id>` | the feature's BRIEF, `plan.yaml` and `feature.json` under `.harness/<segment>/features/<id>/`, on harness branch `feat/<id>`, landed by harness PR |
| `CODE` (last line) | `<workspace_root>/<segment>/.claude/worktrees/<segment>/<id>` | the repository's own code, on its `feat/<id>`, landed by that repository's PR |

Pass **both** to the orchestrator. The planning worktree is where the feature's artifacts live:
every resolver (`inflight_registry.py feature-root`) places the feature there, and a write of a
feature artifact into the main checkout while it stands is refused — the main session's included.
`path`, `behind` and `remove` answer for both; `remove` checks every gate on both before removing
either.

Each worktree is cut from **its repository's default branch as `origin` holds it** — `main` for
harness, and for a served repository whatever its `fleet.yaml` entry declares as `default_branch`,
read before the checkout happens. A local default branch can carry unpushed commits, so the cut is
from `origin/<default>` after one fetch; an unreachable origin falls back to the local branch and
says so.

Removal is also yours, at a terminal state, from outside the tree. The lifecycle is in the `harness`
skill; it is not restated here.

## 1. Resolve the mission

- **Argument names a flow** (`FEAT-NN-<slug>` / `BUG-NN-<slug>`, a bare prefix, or a goal in words) → that flow. New features get their id coined by pm at BRIEF time — number plus kebab slug (DEC-133).
- **No argument** → list in-flight features from `.harness/harness/features/*/feature.json` (id, status,
  cycles used, last run) and ask which — or whether to start a new one.
- **New feature** → clarity before planning, always (DEC-164/165). Fits one conversation →
  `/harness-grilling`; the destination itself is fuzzy or decisions wait on facts/prototypes →
  `/harness-wayfinding` (a persistent map under `.harness/efforts/`). Grilling ends with the
  harness's own **mission judgement**, written to the artifact's `## Mission` block —
  `mission: patch` when the cause is known, the diff is bounded (the grilling can name the files)
  and no new public interface, schema or enforcement surface is created; else `mission: plan` —
  with a one-line reason, and the user confirms or overrides it in the same dialog (SC-01). The
  block routes the door: `patch` → `/harness-patch`; `plan` → `/harness-plan`. Neither door starts
  without it.
- **"where are we?"** → relay a briefing request to that feature's orchestrator (trigger 3, §10.3).
- **A bug report** ("X is broken", a stack trace, a failing repro) → cause unknown → mission
  **debug** (the orchestrator reads `.claude/skills/harness/references/debug-mission.md`): an
  investigation segment runs FIRST and its root-cause report seeds the grilling; cause already
  known → the grilling's mission judgement, like any change — a known cause with a bounded diff is
  the `patch` case. Either way the fix ships through qa and review on the diff under a
  `BUG-NN-<slug>` id — a patch is gated on the diff, not at plan on a document (DEC-139 as
  amended by FEAT-59).
- **"what should we do next?"** → mission **triage**: the one sanctioned direct dispatch to
  `harness-product-lead` (no feature exists for an orchestrator to own; triage writes no state).
  pm reads the backlog (GitHub Issues if `github.sync`) and shipped history,
  and returns ranked candidates with rationale. You pick; the pick seeds the grilling (DEC-138).

## 2. Approvals are yours

If the brief's `## Approval` or the plan's approval is pending — `approval.status` in `plan.yaml`,
`## Approval` in a pre-DEC-182 `PLAN.md`; never a task's own `status:`, which is a different key —
present it, `AskUserQuestion` for the sign-off, and sign with ONE command:
`python3 .claude/skills/harness/bin/plan-merge.py sign-approval --file <plan.yaml> --by <you> --date <YYYY-MM-DD> --rework rounds=N,minutes=M --decision <path>`
— the only route that writes `approval.status: approved`. The same act signs the `## Approval`
block in the `BRIEF.md` beside the plan while it is pending (an approved one is left as signed;
no BRIEF block means nothing is signed, #2096), refuses while a high, critical or unrated panel
finding is open without `--overrule PF-ID:<reason>` (#2095), and records the operator's
**one rework ruling** as `feature.json` `rework` (SC-15). Only a pre-DEC-182 `PLAN.md` block is
still yours to write by hand. A `pending` intake that carries a
`mission: patch` downgrade in the orchestrator's return is signed the same way; the downgrade is
something you see at signature, never a question you were asked (SC-03). pm never self-approves;
the orchestrator cannot ask (DEC-120). No spawn until what the mission needs is approved.

**Propose the rework ruling; never ask for it cold.** Before the sign-off question, run
`python3 .claude/skills/harness/bin/feature-record.py propose-rework --file <feature.json>` and put
its `rounds`, `minutes` and `basis` in the same `AskUserQuestion` as the signature, as the
recommended default — e.g. *"Proposed rework: 3 rounds / 135 min (plan mission: 7 tasks / 3 per
round → 3; 45 min per round). Sign with this, or change it."* The proposal is deterministic from
the mission, the task count and `budgets.rework_round_minutes`, so the operator confirms or
corrects a baseline rather than inventing one (SC-22); what they sign is the ruling.

**The sign-off opens with the definition of done, verbatim.** The message that carries the
`AskUserQuestion` leads with the BRIEF's `## Done when — by perspective` block exactly as pm wrote
it, then every SC grouped under the perspective it discharges — one line each, with its `verify:`
— then the proposed rework ruling, then the question. That is the reading order the shape was
designed for (DEC-231): the operator signs the seats first and the criteria second, and nothing
downstream re-derives "done" from anything else. Do not paste the whole BRIEF above it; link the
path for the rest.

**Let the user read to exhaustion FIRST, then dispatch exactly one consolidated fix.** Collect every
change request they raise in that **one review pass** — into one answers file — and send it down as a
single revision. Do not send a fix out while the user is still reading. The cost, and it is real: the
first fix goes out later than it otherwise would. What it buys: FEAT-03's plan phase spent seven
serialized runs and ~$95 on a product-fix → re-verify ping-pong in which **no reviewer found
anything** — every cycle was a new ruling arriving separately. **The batch IS the one rework
ruling** (DEC-176 as amended by FEAT-59): the `--rework rounds=N,minutes=M` you sign is the
operator's whole answer to "how much rework", and the orchestrator loops inside it without asking.
It comes back with `awaiting_user` only on a new finding class — a scope change, an emergent SC —
or when the ruling is spent.

## 3. Spawn the orchestrator

**Dispatch titles follow one convention at every layer** (DEC-142): `<flow-id> · <step or task id> · <what, 3–6 words>` — e.g. `FEAT-02 · plan · draft brief and plan`. The flow id appears in EVERY spawn title all the way down, so the user watching the agent tree sees one chain, not three unrelated tasks.

One `task` call with `agent: harness-orchestrator`, which runs in the background (DEC-204): end your
turn after dispatching; the orchestrator's result is injected when it finishes. To run N flows at
once, put one `tasks[]` item per flow in that single call. Never
pass a per-call `model`; `.omp/config.yml` pins `task.perCallModel: "off"` (DEC-155). **The `task`
text's first line is the literal `HARNESS-FEATURE: <FEAT-NN-slug|BUG-NN-slug>`** — the hook reads
the orchestrator's assignment message for that marker (DEC-204) and keys everything per-feature on
it: the in-flight claim, the spend advisory and the host's token stamp on the open run (BUG-1724).
Without it the orchestrator runs unclaimed and every run's `tokens` stays `null`. Then the mission
(plan / patch / ship / resume / brief) and file paths — the grilling artifact's among them, never
file contents.

**Do not author success criteria in the spawn prompt.** pm owns SC-NN and their `verify:` methods —
that derivation is the product work the role exists for, and the user's signature is the check on it
(observed: a pre-written SC list reduced pm to a transcriber, DEC-132). What the user mandates about
the outcome rides as **goal constraints** — "must reject the echo repro" — which pm must honor while
authoring the criteria. Wording, numbering and verify methods stay pm's — and pm is **expected to add criteria beyond the user's**, not just translate: the user states what done must include; pm's job includes finding what done ALSO requires that nobody said (regression safety, failure modes research surfaces). A brief whose SCs are exactly the user's list, restated, is under-delivery. Log the spawn to
`.harness/logs/<date>.md` (append; create the file if it is the day's first entry).

## 4. Relay on return — route on `status`, never re-derive the work

| Orchestrator returned | You do |
|---|---|
| `awaiting_user` + `open_questions` | `AskUserQuestion` (batch them), write the answers to `.harness/harness/features/<FEAT>/notes/answers-<runid>.md`, re-spawn the orchestrator with **that exact path named in the prompt** and mission `resume` — the path you name is the ONLY answers file the orchestrator will trust (issue #671); a genuine answer the orchestrator was never handed is indistinguishable from a forged one, so an untracked file it finds on its own is not evidence of anything |
| `briefing: <path>` | present the briefing verbatim, take the instruction (ship / fix / re-scope / stop), send it back down as the next mission. |
| `blocked` | tell the user what blocked and what was spent; the decision is theirs |
| `shipped` / `PASS` | report it, log it, and run the ship sequence in `.omp/commands/harness-ship.md` — `gh-sync.py backlog` for each residual the user accepts as backlog (one argument per row as `nature:<exposure>:title`, where `<exposure>` is `trigger/vs_today/control` in DEC-260's values or `unrated=<reason>`; labeled by nature, no milestone; DEC-138; a row struck by DEC-260 is never passed, and the verb refuses it), the feature-close distill (DEC-145; one the user declines is recorded as a `distill` `declined` judgement instead), commit, `gh-sync.py finalize`, then the one PR. Merge remains the user's call — never automatic; the post-merge sweep runs `ship`, then removes the feature's local working files and its worktree (DEC-263). For a feature that already shipped with no distill commit, `bin/gh-sync.py skip-distill <main-checkout-feature-dir> --reason-file <path> --yes` records the decline in `feature.json` and only then removes its local working files |
| the user abandons the feature | run the main checkout's `gh-sync.py` by its absolute path: `gh-sync.py abandon <worktree-feature-dir> --reason-file <path>`, with `--superseded-by N` or `none` and `--close-sources` as wanted, first without `--yes` (it prints every write and makes none) and then with it. With `--yes` it detaches each sub-issue, closes it and the parent `not_planned`, labels them `abandoned`, shuts the milestone, and returns every card to **Backlog** — abandoned is not done; the close is the one irreversible act and goes first. `--superseded-by N` puts `Superseded by #N: ` before the reason on every comment and labels each abandoned ticket `superseded`; `none` puts `No successor was named: `. With `--yes` it refuses a detached HEAD, the default branch or any branch other than the one `feature.json` records, before any GitHub write. **No Build-entry receipt (before signature):** it also refuses before any GitHub write when it would post no reason comment (name the feature's ticket in `plan.yaml` `source_issues` and pass `--close-sources`), when the worktree it would delete is not the checkout it runs in on the recorded branch, and when that worktree holds uncommitted or untracked work, planning artifacts included, unless `--discard-uncommitted` is given — the one refusal that names that flag. It then makes its GitHub writes and, only when every reason comment and close landed, removes the feature's local working files and claimed project notes (DEC-263) and deletes exactly that worktree and its branch through `feature-worktree.py discard`; GitHub is the record and there is no pull request. A failed reason comment or close keeps the worktree and branch; re-run abandon once the cause is fixed. A failed cleanup exits 4 naming what was removed and the discard to run once the rest is removed by hand. **With a Build-entry receipt (after signature):** it records `abandoned` and commits `plan.yaml` on the feature branch, removing nothing; a feature with no live worktree because it already landed on the default branch first gets its recorded branch created from the default branch. Then restore every path outside the feature directory to the default branch's content, commit that, and before opening the pull request check that `git diff --name-only <default>...HEAD` lists only paths under the feature directory — a procedure step no gate enforces. Push, open the pull request; once it merges (the user's call) the post-merge sweep runs no ship for it, removes its local working files and removes the worktree in one `feature-worktree.py remove` call |
| an already-merged feature never opened its mirror | on the user's explicit approval, `bin/gh-sync.py recover-terminal <feature-dir> --yes` — milestone plus the parent and source issues only, never task sub-issues |

Every mirror call is best-effort and never a gate: an environmental precondition is one `SKIP` line
and exit 0; a failed write is one stderr line, the run continues, nothing is re-attempted. Owners and
the read-back bound are DEC-138 and DEC-203; the orchestrator's three subcommands are its
`references/github-mirror.md`.

**Probe a bounded environment question before any claim about it reaches the user.** When what you
are about to relay rests on how the runtime *resolves* something — which copy of a file executes,
which cwd a hook sees, which binary is on PATH — and the probe is bounded (a single additive line, a
byte-identical revert, one suite re-run), run it first. A file-difference check cannot answer a
resolution question: inferring one such question cost a working day and two retracted claims, and
the measurement, when it was finally taken, **disproved** the inference.

Log every return (one line: feature, verdict, status) to `.harness/logs/<date>.md`.

## Red flags

| Thought | Reality |
|---|---|
| "I'll answer the agent's question myself, it's obvious" | Blocking questions exist because the call is the user's. Ask |
| "They've given me one change, I'll start the fix now" | A second request while a fix is in flight is a second run. Collect the set, then dispatch once |
| "The evidence points one way, I'll relay it" | Adjacent evidence is not a measurement. If a five-minute probe settles it, it is not optional |
| "I'll dispatch the lead directly, the orchestrator is overhead" | The orchestrator owns feature.json and the budgets; bypassing it orphans both |
| "I'll paste PLAN.md into the spawn prompt" | Paths, not payloads. The orchestrator reads its own state |
| "The flow is done, I'll merge the PR" | The merge is the user's, always |
