# Harness — Decision Log

> **Every entry states current truth, in its own voice.** There are no amendment sub-sections and no
> dated corrections: a correction rewrites the entry it corrects. A claim the tree has since
> falsified survives as one clause of that current truth, inside the entry which replaced it — with
> no date and no attribution — so that nobody re-proposes something already measured false.
>
> **Superseding is a single act.** The author of a superseding decision DELETES the decision it
> replaces in the SAME edit. Writing the replacement and removing the replaced are one act, so there
> is never a moment where both exist.
>
> **Numbers are never renumbered, and a deleted number is never reused** — it is retired with the
> entry.
>
> **History is not lost; git holds it.** This file was renamed in FEAT-22 (`8ad7d52`), so a plain
> `git log` on the path stops at that rename and misses everything before it. Use
> `git log --follow -- .harness/harness/docs/DECISIONS.md` to read the superseded entries and the
> folded amendments as they stood.
>
> **Numbering:** entries are `DEC-NN`. Note that `D-NN` means something different and is **not** used
> here — it is the ID for `PLAN.md ## Decisions` entries, a runtime artifact of the harness itself
> (SPEC §11.2).
>
> **What belongs here:** why a choice was made, what it was chosen over, what tradeoff was accepted.
> **What does not:** how the system works — that is [SPEC.md](SPEC.md). Rule of thumb: if removing
> the sentence changes what someone would *build*, it belongs in SPEC; if it only changes whether
> they'd *agree*, it belongs here.
>
> Extracted 2026-07-26 from `~/.claude/plans/i-want-to-remove-tingly-dongarra.md`.

---

## DEC-01 — Remove GSD entirely; treat it as a re-founding, not a refactor

**Chose:** remove GSD as the harness's backbone and build native replacements for everything it
provided.
**Over:** continuing to layer the harness on GSD, or a partial decoupling.
**Because:** the pre-existing `PROJECT.md` states the harness "uses GSD's context engine as the
backbone… extend it, not rebuild it." Removing GSD invalidates that premise outright. GSD supplied
four distinct things — orchestration, persistent state (the `.planning/` artifact chain), the
execution engine (`gsd-executor`), and the `agent_skills` injection mechanism that delivered harness
rule files into agents at spawn time. Each needs a native replacement; calling that a refactor would
understate the work and leave the design half-anchored to a removed dependency.
**Tradeoff accepted:** the harness's own assets before this were only 5 read-only reviewer agents
plus rule files. Almost everything else is net-new.

## DEC-02 — Removal scope is FULL SELF-HOSTING

**Chose:** the harness stops dogfooding GSD too. This repo's own `.planning/` dev tracking retires
and migrates onto `.harness/` + crews.
**Over:** removing GSD only from the shipped artifacts while continuing to develop the harness with
`/gsd:*` commands.
**Because:** the harness becomes the first project built with the harness, which is the only honest
validation available.
**Tradeoff accepted:** the self-hosting cutover lands at the *end* of the build, not the start — the
new system must exist before it can host its own development. Chief risk is silently losing
in-flight GSD state (see BUILD.md § Self-Hosting Migration).

## DEC-03 — Backbone = harness-owned state files, not a full orchestrator engine

**Chose:** lightweight harness-owned state files.
**Over:** GSD's `.planning/` chain; a full orchestrator engine.
**Because:** the harness needs persistent state and phase continuity, not a second execution engine.
GSD's 7-file chain is more structure than the design requires; a bespoke engine is more machinery
than files-only delivery permits.
**Tradeoff accepted:** replaced by 4 files + `harness.json` + one directory (SPEC §2), which means
some GSD affordances (wave-based parallel phase execution, `gsd-tools.cjs` metadata) have no
successor.

## DEC-04 — Fresh root `.harness/`, a clean break from `.planning/`

**Chose:** a new state root.
**Over:** reusing or migrating in place under `.planning/`.
**Because:** it cleanly severs GSD and avoids collision if GSD is co-installed in the same repo.
**Tradeoff accepted:** intentionally **not** backward-compatible. Existing `.planning/` content must
be migrated deliberately (BUILD.md).

## DEC-05 — Composition = declarative crew config

**Chose:** crews as YAML data + one generic runner.
**Over:** (a) a command per crew; (b) a free-form dynamic orchestrator that assembles teams at
runtime.
**Because:** declarative config gives the property that matters — **the orchestrator routes; workers
never pick who runs next.** A command-per-crew multiplies files and cannot express DAG shape; a
dynamic orchestrator puts routing inside a model's judgment on every run, which is exactly the
non-determinism the crew config exists to remove.
**Tradeoff accepted:** crews are fixed shapes; anything genuinely novel needs a new YAML file rather
than emergent assembly.

## DEC-06 — Crews live under `.claude/skills/`, and the runner is a skill not a command

**Chose:** runner at `.claude/skills/harness/crew/SKILL.md`; crew configs at
`.claude/skills/harness/crews/*.yaml`.
**Over:** a `/crew` command.
**Because:** **verified fact** — `/harness-deploy` distributes skills to every enrolled project and
agents globally, but does **not** distribute `.claude/commands/`. A command-based runner would not
propagate.
**Tradeoff accepted:** invocation is by skill trigger phrase rather than a slash command. A local
`/crew` shortcut is optional in the harness repo but needs a one-line deploy extension to travel.

## DEC-07 — 15 agents in 3 squads under 3 domain leads; no CEO agent

**Chose:** three squads (product / engineering / validation), each with a domain lead, coordinated by
the orchestrator. **You are the CEO.**
**Over:** a `harness-ceo-reviewer` agent; a single generic `harness-lead`; a flat roster with no
leads.
**Because:** a CEO agent would simulate the one role the human actually occupies — you already define
the goal, approve BRIEF/PLAN and own the merge, so a CEO persona adds a voice with no authority. One
generic lead would have to be parametrized per crew and would own every domain's judgment; three
domain leads let each lead genuinely assess its own squad's work.
**Tradeoff accepted:** 15 agents is a large roster to maintain and reason about.

## DEC-08 — Role merges and deletions

**Chose:** `pm` = research + planning in one context; `qa` = test-writing + coverage-assessment;
`eng-lead` owns architecture review.
**Deleted / merged:** `ceo-reviewer` (you are the CEO) · `eng-reviewer` (→ `eng-lead`) · `tester`
(→ merged into `qa`) · the generic `harness-lead` (→ three domain leads) · `scout` + `planner`
(→ `pm`).
**Because:** research and planning share the same context — splitting them forces a handoff artifact
between two halves of one thought. Test-writing and coverage-assessment likewise: the agent that
writes the tests is the one that knows what is uncovered. Architecture review belongs to the role
that routes the build, not to a separate reviewer with no routing authority.
**Tradeoff accepted:** each merge concentrates more judgment in one agent, and two of them create
self-review (DEC-34).

## DEC-09 — `consult-when` replaces a rigid task `domain:` field

**Chose:** each member declares in the manifest what it is consulted for; the lead matches the
request semantically at delegation time.
**Over:** tagging each PLAN task with a fixed domain enum.
**Because:** three reasons. (1) **No second taxonomy** — `change_type` stays purely a
test-obligation axis (SPEC §9) and never doubles as ownership. (2) **Multi-domain work just works** —
a "UI + API" feature matches both `frontend-dev` and `backend-dev`, so the lead delegates to both
serially instead of being forced to pick one; this is precisely what made a rigid `domain:` field
unworkable. (3) **Agents are self-describing** — adding a specialist is one manifest entry, not
extending an enum in three places.
**Tradeoff accepted:** routing becomes a model judgment rather than a lookup. Mitigated by making
the no-match case a halt rather than a guess (SPEC §3.1).

## DEC-10 — The org is data (`team-config.yaml`), not prose

**Chose:** a per-project team manifest holding teams, leads, members, `consult-when` and `domain`.
**Over:** describing the org in the router `SKILL.md` and agent bodies.
**Because:** without it, "the orchestrator knows a UI change is engineering" is an inference a model
must re-derive from prose on every single request. It also gives the domain-enforcement hook one
canonical place to read `domain` from.
**Tradeoff accepted:** one more file per project to keep in sync, handled by template versioning
(DEC-13).

## DEC-11 — Manifest = policy, frontmatter = capability; nothing declared twice

**Chose:** team membership, lead, `consult-when` and `domain` in the manifest; `name`, `description`,
`tools`, `spawns`, `model` (a role alias such as `@standard`), `thinking-level`, `blocking` and
`autoloadSkills` in the native OMP agent frontmatter under `.omp/agents/`.
**Over:** putting `domain` in the agent body, or duplicating agent metadata into the manifest.
**Because:** `domain` must be readable by `check-domain.py` from one canonical place, so it cannot
live in the agent body. Conversely, agent `description` and `tools` are frontmatter's job — copying
them into the manifest would create text that drifts. No file `path` in the manifest either, since
OMP resolves agents by name. `autoloadSkills` sits on the capability side because rule delivery is
frontmatter's job (DEC-63); `thinking-level` sits there because every agent carries it, with the
per-tier value set by DEC-152.
**Tradeoff accepted:** an agent's full picture requires reading two files.

`hooks` is NOT one of the frontmatter capabilities. Under the former Claude Code host, agent
frontmatter `PreToolUse` hooks were proven across three attempts not to fire for spawned subagents
(DEC-110), and OMP agent definitions carry no hook field. Domain enforcement runs in the OMP
extension `.omp/extensions/harness-hooks.ts`, which calls `check-domain.py` on native `write`,
`edit` and `bash` calls (DEC-202; FEAT-2397-omp-native-cleanup,
.harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml, decisions[id=D-04]). `SPEC.md`
§4.0 states the same enumeration as this entry.

## DEC-13 — Template versioning; upgrades are user-triggered, not a deploy side effect

**Chose:** templates carry `schema_version`; deploy pushes the new template but leaves the project's
manifest alone; the state check notices the gap and tells you to run `/harness-init --upgrade`.
**Over:** deploy silently merging new agents into existing project manifests.
**Because:** merge complexity becomes an explicit, user-triggered action instead of a silent side
effect that could overwrite `domain` values.
**Tradeoff accepted:** projects can sit on a stale org until someone runs the upgrade.

## DEC-14 — `/harness-init` absorbs the `bootstrap` crew, which is deleted

**Chose:** one onboarding interview covering technical detection + product requirements + BRIEF
approval + an optional design pass.
**Over:** a `bootstrap` crew (`pm(greenfield)` + BRIEF approval + design pass) alongside a separate
init.
**Because:** both were interviewing you at project start about overlapping things. Only the main
session can call `AskUserQuestion`, so the interview cannot live in a crew anyway — a subagent
cannot ask you a question.
**Tradeoff accepted:** mechanical detection is delegated to `dev-ops` from inside the interview
rather than being one uniform flow.

## DEC-15 — `ideate` crew deleted

**Chose:** ideation is the orchestrator working directly with you, plus `pm` research.
**Over:** an `ideate` crew.
**Because:** with no `ceo-reviewer`, there is no agent to ideate *with* — you are the CEO, and the
orchestrator already owns the user relationship.
**Tradeoff accepted:** none identified.

## DEC-16 — The roster is NOT pruned per project

**Chose:** all 15 agents present in every project; irrelevant ones self-scope to "not in scope."
**Over:** activating a subset per project based on its type.
**Because:** a uniform manifest means one template, no activation state to track, and no failure mode
where a project silently lacks a reviewer it turned out to need.
**Tradeoff accepted:** one cheap wasted spawn per irrelevant agent. Crew configs may still omit an
obviously-irrelevant reviewer from a specific panel.

## DEC-17 — `shared_context` stays minimal — `handoff.md` only

**Chose:** one entry.
**Over:** the reference config's practice of adding README and CLAUDE.md.
**Because:** every entry is loaded by all 15 agents at every spawn; a heavy list reintroduces exactly
the context bloat the compact-return design exists to prevent.
**Tradeoff accepted:** agents needing project context must read it explicitly per task.

## DEC-18 — Leads have no `Edit` and no `Bash`; `Write` is scoped to their own run dir

**Chose:** limit lead capability rather than rely on instruction.
**Over:** granting leads full doer tools and telling them to delegate; or making leads fully
write-less.
**Because:** an LLM lead under pressure will otherwise just fix the bug itself rather than delegate.
Capability limits stop that where prose would not; `zero-micro-management` is the behavioral layer on
top. Leads need *some* `Write` because each owns its squad's run bookkeeping — writing your own state
file is not "executing"; writing deliverables is.
**Tradeoff accepted:** a lead cannot run `git diff` to assess its squad's work; it reads members'
artifacts and DIGESTs instead. **And lead safety depends on the domain hook actually enforcing** —
if it does not, the guarantee reduces to prose, and the hook is a guardrail over the common
`Write`/`Edit` case rather than a guarantee (DEC-85). Fallback: leads stay fully write-less
and return run state in the DIGEST for the orchestrator to persist, at the cost of putting the
orchestrator in the loop for every step (which pushes toward flat hosting).

## DEC-21 — Rules are static, uniform, and human-authored; agents never write them

**Chose:** `rules/*.md` are the constitution — distributed, overwritten on every deploy, edited only
by you in the harness repo. No per-project rule overlay.
**Over:** letting agents refine their own rules; per-project rule customization.
**Because:** structural, not stylistic — `rules/` is distributed, so an agent's edit would survive
until the next `harness-deploy` and then vanish silently. Rules therefore *cannot* be agent-writable
without breaking distribution. And a rule governs all 15 agents, so no single agent should rewrite
the constitution off one bad run. One set of rules everywhere is the point of a harness.
**Tradeoff accepted:** rule improvement is human-gated and slower. Project-specific *values* still
vary (`domain` globs, `test_kinds`); project-specific *behavior* does not.

## DEC-22 — Per-agent expertise supersedes GSD's `auto_copy_learnings`

**Chose:** each agent keeps a bounded, structured mental model at `.harness/expertise/<agent>.md`,
read at task start and updated on completion.
**Over:** GSD's shared learnings bucket; discarding learnings entirely.
**Because:** durable knowledge should land in the agent that will act on it, not in a shared bucket
nobody reads. A stateless-subagent design otherwise discards, at every spawn, eng-lead's sense of
what works in this codebase, qa's knowledge of which tests are flaky, and pm's feel for where scope
creeps.
**Tradeoff accepted:** 15 more files, and memory that could itself become context bloat — bounded by
per-section caps and `max-lines`.

## DEC-23 — Hard boundary between a decision and an observation

**Chose:** a *choice* goes to `plan.yaml`'s `decisions:` (approval-gated); an *observation about how
the codebase behaves* goes to the mental model. Your approval gates the SIGNED plan — its success
criteria, its task set, its decisions. An eligible departure from a signed task's HOW (`intent`,
`files`, `verify`) made during the build is governed afterwards by the ledger — one `amendment`
judgement per changed field, written by `plan-merge.py record-amendments` and audited at ship
(DEC-229, DEC-230) — and never by a fresh signature; that governance grants no change to a success
criterion, the task set, or a decision, each of which stays approval-gated.
**Over:** letting agents record whatever they learned wherever it fits.
**Because:** without the boundary, mental models become a **shadow decision log that bypasses your
approval**. "We decided on Postgres" is yours to sign; "migrations fail if run before the seed
script" is not. And a task's HOW is the builder's: an implementation fact that improves it is an
observation acted on and ledgered, not a decision re-signed.
**Tradeoff accepted:** agents must classify, and misclassification is possible.

## DEC-24 — Expertise write discipline is advisory, in three layers

**Chose:** one shared `rules/mental-model.md` ("update ONLY if you learned something that would
change how you'd act next time"), plus DIGEST visibility (`expertise_updated` + a one-line why), plus
lead curation.
**Over:** mechanically enforcing quality.
**Because:** a hook can block a path; it cannot judge an insight. Content quality is not mechanically
enforceable, so the design makes junk writes *observable* instead of preventing them. One shared rule
file means one place to tune the behavior, not fifteen.
**Tradeoff accepted:** low-value entries will get written; they are caught downstream rather than at
write time.

## DEC-25 — Curation: the lead recommends, the member applies

**Chose:** on overflow the member flags `expertise_full`; the lead reads and emits a
`KEEP`/`DROP`/`MERGE` note; the note is injected into the member's next spawn and applied verbatim.
**Over:** the member self-pruning; the lead editing the member's file directly.
**Because:** leads have no `Edit` tool, so a lead *cannot* edit a member's file — which turns out to
be the right constraint: single-owner writes hold, while the lead supplies the cross-run view the
member lacks. Recommendations are binding because the lead saw the outcomes.
**Tradeoff accepted:** curation is one delegation-cycle delayed. On overflow the rule is condense,
not truncate, per-section, so one bad prune cannot gut the file.

## DEC-26 — Leads monitor squads via outputs, not memories

**Chose:** per-run, the lead reads members' DIGESTs and artifacts; longitudinally, squad-level
patterns accumulate in the **lead's own** mental model.
**Over:** leads reading whole squads' mental models, and the orchestrator reading all fifteen.
**Because:** that would rebuild exactly the context bloat this design exists to prevent. The lead is
already the only agent that sees every member's output, so the pattern accumulates naturally with no
extra mechanism.
**Tradeoff accepted:** one bounded exception — a lead may read a member's mental model during a
curation pass.

## DEC-27 — Two expertise tiers; promotion to global requires cross-project evidence

**Chose:** project-scoped `.harness/expertise/` (committed) and global `~/.harness/expertise/`
(local). Promotion only after an observation has held in **more than one project**. Project wins on
conflict. Global entries stay shorter than project ones.
**Over:** one tier; or automatic promotion.
**Because:** automatic promotion would export a single repo's quirk as universal craft. Global
entries load on every spawn in every repo, so they must be heuristics about *how to work*, never
facts about a codebase.
**Tradeoff accepted:** a wrong global entry silently misleads every project at once — which is why
promotion requires cross-project evidence and why global stays small.

## DEC-28 — CEO feedback is classified by kind, and addresses LEADS only

**Chose:** requirement changes → BRIEF/PLAN via pm (approval-gated); craft/behavioral feedback → the
addressed **lead's** mental model, routed through `.harness/notes/feedback.md` and cleared once
absorbed; course-corrections → the orchestrator's next instruction, not persisted.
**Over:** treating all feedback uniformly; writing feedback into any agent's memory directly.
**Because:** the three kinds persist differently, and you are not an agent so you cannot write a
lead's memory yourself. Feedback addressed to one lead has no business loading into every worker's
context — hence leads-only, matching the delegation rule that the orchestrator never reaches past a
lead into its squad. Clearing absorbed entries keeps `feedback.md` a queue, not a growing archive.
**Tradeoff accepted:** behavioral feedback reaches a worker only through how its lead delegates.

## DEC-29 — The live return is one typed object; the orchestrator never opens member artifacts

**Chose:** every Harness agent returns one object through YieldTool whose top level is exactly
`VERDICT`, `DIGEST`, and `artifact`.
**Over:** a bare verdict token; returning artifact content inline; serializing the object as prose.
**Because:** it resolves two competing pressures at once. The artifact is the focal, high-SNR handoff
document, so its full content stays on disk and is read only by the downstream persona that needs
it — never pasted into a return. But VERDICT alone cannot drive conditional routing. The DIGEST gives
just enough structured signal to route **without opening the artifact**, keeping the coordinator's
context small. A lead *may* read its members' artifacts, and must when its assessment turns on them.
**Tradeoff accepted:** DIGEST field names, types, list-entry shapes and enums are a closed contract;
the provider and validator reject drift rather than normalizing it.

## DEC-30 — A malformed live return is a retryable tool error, never a guessed verdict

**Chose:** reject a missing, null, string, list, wrapped, or schema-invalid YieldTool `data` value
with an actionable tool error; the agent retries by yielding the complete object.
**Over:** inferring a verdict from prose; reading the last assistant message; synthesizing a
`BLOCKED` result for the agent; accepting a second text form.
**Because:** silent misrouting is worse than a halt, and OMP's tool error keeps the same job alive so
the producer can correct its own object.
**Tradeoff accepted:** a producer can spend another turn correcting the return, but no host repair
path can fabricate evidence or settle the job on malformed data.

## DEC-31 — Reviewers are advisory-only; no hard blocks on style or opinion

**Chose:** `must_fix` non-empty **or** `severity_max ≥ high` → `FAIL`; concerns at `≤ med` with empty
`must_fix` → `PASS` (with notes), logged and surfaced but not blocking.
**Over:** any reviewer finding gating the pipeline.
**Because:** preserves a decision already LOCKED in `.planning/STATE.md` Phase-03, and prevents the
non-convergence trap where a permanent minor nit loops forever to `max_cycles`.
**Tradeoff accepted:** genuine medium-severity issues can ship if the reviewer does not escalate them
to `must_fix`.

## DEC-32 — Autonomy is scoped by reversibility, not switched on or off

**Chose:** cheap and reversible → decide autonomously and record it; expensive or hard to reverse →
ask via `open_questions`; scope/goal/decision changes → always ask. One recorded autonomous action
sits on the reversible side by construction: an engineering lead's **build amendment** to a signed
task's `intent`, `files` or `verify`, when all three conditions hold — the change is limited to
that existing task's HOW; every success criterion and the whole task set stay byte-unchanged;
every recorded decision is honoured. The lead applies it in the same run through the owning
specialist and reports it in its digest's `amendments:`; the orchestrator ledgers it (DEC-229).
Every ineligible change — an SC added, removed or reworded; a task added or deleted; a decision
that would change; a file outside the specialist's grant — is ONE `BLOCKED` question carrying the
lead's recommendation, never an edit.
**Over:** (a) the reference config's blanket `high-autonomy: "act autonomously, zero questions"`;
(b) rejecting autonomy wholesale.
**Because:** adopting the blanket version would invert this design — the orchestrator exists to brief
you and take instructions. But rejecting it wholesale creates the opposite failure: agents escalating
trivia through `open_questions` until you are the bottleneck on every judgment call. Reversibility is
the axis that separates the two. Stated once in `rules/handoff.md` so all agents share it.
**Tradeoff accepted:** "reversible" is a judgment call. Note the asymmetry by design: the tier that
owns the human relationship (the orchestrator) is never itself autonomous; the workers below it mostly
do not need to ask.

## DEC-33 — Merge is user-gated by default; the orchestrator never auto-merges

**Chose:** gates pass → surface for approval. `harness.json` may opt into autonomous merge
per-project.
**Over:** auto-merging on green.
**Because:** merge is the CEO's, by the same logic that makes BRIEF and PLAN approval yours.
**Tradeoff accepted:** you are in the loop on every ship. PR creation is a soft skip if `gh` is
unavailable, so a missing CLI never fails a crew.

## DEC-34 — Two acknowledged self-review softnesses, tolerated with your approval as the control

**Chose:** accept that (1) `pm` authors `PLAN.md` and also checks the feature goal, and (2)
`eng-lead` routes the build and also owns architecture review for its own squad.
**Over:** adding independent reviewers for those two gates.
**Because:** pm owns intent, so the goal-check sits naturally with it; architecture review sits
naturally with the role that routes the build. **Your two approvals (BRIEF and PLAN) plus the merge
gate are the real compensating control.** Stated plainly rather than presented as principle — these
are weaker gates than qa, code and security enjoy.
**Tradeoff accepted:** exactly that weakness. If either proves too soft in practice, the fix is an
independent reviewer for that gate.

## DEC-35 — The test matrix is a floor, with structured predicates rather than prose

**Chose:** a static change-type → required-test-kinds table in `harness.json` that qa may *add* to
but never drop below; conditionals expressed as named predicates (`touches_db_or_external`,
`has_interaction_flow`, `match_bug_class`).
**Over:** prose conditionals; a fixed ceiling; qa's unaided judgment.
**Because:** if the "if touches DB/external" cells were prose they would silently vanish and
high-risk changes would ship untested. Fixing the predicate *names* as data keeps qa's judgment
auditable even though the evaluation is a judgment. `test_kinds` supplies the two things without which
"missing required kind → FAIL" is not computable: how to detect a kind in a diff, and what command
runs it.
**Tradeoff accepted:** `test_kinds.cmd` is per-project and must be detected at init by `dev-ops`.

## DEC-36 — An unresolvable test command is a LOUD third state, not a soft skip

**Chose:** missing or unresolvable `cmd` → `VERDICT: BLOCKED — test command unresolved`, distinct
from the not-applicable soft skip.
**Over:** folding it into the soft skip alongside "no browser target."
**Because:** **a silently no-op'd hard gate is worse than a halt.** The soft skip exists for
genuinely-absent tooling (no web project, no Playwright) — blocking legitimate non-web work on a
missing browser would be a bug. A broken test command is a different thing entirely.
**Tradeoff accepted:** an init that failed to detect a runner blocks the qa gate until fixed.

## DEC-38 — One orchestrator, not a separate coordinator and runner

**Chose:** the orchestrator is the main session running the `/harness` playbook;
"the runner" is its delegate-to-a-team subroutine (`crew/SKILL.md`). Delegating to one persona =
spawn directly; delegating to a team = run that crew's DAG.
**Because:** two names for one actor produced contradictory statements about who owns the run dir and
who routes.
**Note:** it plays a project-management *function* but is deliberately **not** named "PM" — that
abbreviation belongs to the `harness-pm` product-manager persona. It is not a persona at all.

## DEC-39 — Hierarchical org, one nesting level — the unproven bet, gated on a spike

**Chose:** orchestrator → domain lead → workers, with the crew's `lead:` field naming the host.
**Over:** flat (the orchestrator hosts every crew DAG from the main session).
**Because:** hierarchy keeps the orchestrator's context tiny — member spawns and DIGESTs live in the
lead's context, and the orchestrator sees one consolidated DIGEST per crew. GSD ships the pattern:
`gsd-debug-session-manager` holds the spawn tool and spawns `gsd-debugger` members from inside a
subagent, so depth-2 delegation works in production today.
**Counter-evidence weighed:** GSD ships ~30 agents and grants the spawn tool to **none** of them;
`gsd-executor` is a leaf; `gsd-execute-phase` orchestrates from the main session at "~15%
orchestrator" context. **The proven pattern in this environment is flat.** Hierarchical is the
unproven bet, which is why it is BUILD.md Step 0b.
**Tradeoff accepted:** a load-bearing dependency on unverified capability. Mitigated so the bet is
cheap to lose: **all three leads exist as spawnable personas in both modes**, and in flat mode
`eng-lead` (architecture review) and `validator-lead` (panel assessment) are spawned as leaf steps.
The spike decides only *who hosts the DAG*, never whether leads exist — **no named gate disappears on
the fallback branch, and no `harness-synthesizer` is needed.**

## DEC-40 — Parallel fan-out from inside a lead is a performance question, not an architectural one

**Chose:** leave it unresolved until measured, with two acceptable answers that both preserve lead
authority — `validator-lead` spawns its reviewers serially, or the orchestrator runs the panel in
parallel and hands results to `validator-lead` to assess.
**Because:** GSD proves nested spawning (serial) and parallel fan-out (from the main session) but
never both at once. This affects exactly one thing: the review panel. Everything else in the org is
the proven serial path.
**Tradeoff accepted:** possibly slower panels in v1.

## DEC-41 — `validator-lead` assessment replaces a generic `synthesize` step

**Chose:** no `harness-synthesizer` and no generic consolidation step — panels do not need one.
**Because:** running the panel and assessing its feedback is the validator lead's *defining job*.
This also resolves the earlier gap where flat mode left synthesis ownerless — synthesis now has a
named owner by construction, in both hosting modes.

## DEC-42 — Approval steps sit at crew boundaries, never mid-DAG inside a lead

**Chose:** questions ride up via `open_questions` and the orchestrator asks.
**Over:** a lead pausing mid-DAG to ask you.
**Because:** a subagent cannot call `AskUserQuestion` — nested contexts break it — so a lead can
*never* pause to ask. This is a capability fact, not a preference.
**Tradeoff accepted:** a crew hosted by a lead cannot contain an approval step; approvals go between
crews.

## DEC-43 — The question round-trip is the single human-in-the-loop mechanism

**Chose:** one mechanism — `open_questions` up, orchestrator asks, re-delegate with answers via
`resume_from` + an answers path — for plan approval, pm ambiguity, a dev needing a decision, and
lead-to-lead input alike.
**Over:** an `interview` step type in the DAG; per-persona "ask the user" modes.
**Because:** subagents have no channel to the user and the orchestrator does, so every case has the
same shape. Reusing `resume_from` means **human pauses and crash recovery share one code path.**
**Tradeoff accepted:** every human interaction costs a full re-delegation.

## DEC-44 — User answers are durable, not ephemeral

**Chose:** write answers to the feature's `notes/answers-<runid>.md`, a named local working file
that is not retained after cleanup (DEC-263), never only into a run dir.
**Because:** run dirs are pruned, and durable artifacts may be written from these answers. Lateral
lead→lead routing needs the same file, since two leads share no run dir.
**Tradeoff accepted:** more files under `notes/`.

## DEC-45 — STRUCK 2026-11-28

This entry recorded that the per-feature status file held only Current and Open Questions, with the
activity stream in dated `logs/` files. It is struck under DEC-188 on the operator's word, because 12
of the 15 newest copies still described a finished feature as in progress and main-session-direct
features had no reader. Live state is plan.yaml, feature.json and the latest accepted run digest, as
DEC-129 states. The `logs/` separation is unchanged and lives in SPEC §2.4. DEC-45's number is
retired, not reused.

## DEC-46 — One branch and one PR per feature; runs are per-squad

**Chose:** every run for a feature is registered in the feature's committed `feature.json`
`runs[]`, while its run directory is a local working file (DEC-263); each run belongs to one squad, so one
lead owns its `state.yaml`.
**Over:** a branch per run; one shared per-run state file.
**Because:** seven runs for one feature would otherwise mean seven branches. And a shared per-run
file would have 2–3 leads writing it in a multi-squad flow, breaking single-writer.
**Tradeoff accepted:** `feature.json` `runs[]` is the feature's committed full history, which grows;
`features/<feat>/runs/` is local and removed at cleanup.

## DEC-47 — Declaration and live state are separated; feature status lives only in `feature.json`

**Chose:** `PLAN.md ## Features` is the pm-owned, approval-gated declaration; `feature.json` is
orchestrator-owned execution fact and holds **no** name, traces or task list — only a `feature_id`
join key.
**Over:** status on the PLAN feature entry; or a self-describing `feature.json`.
**Because:** declaring status in both places gives two sources of truth that diverge. And duplicating
the declaration into `feature.json` would let an agent redefine what FEAT-01 *means* without your
signature.
**Tradeoff accepted:** reading a feature's full picture requires both files.

## DEC-48 — REQ / FEAT / D / T are four distinct levels; a technical dependency is a decision

**Chose:** REQ-NN in BRIEF (what the product must do), FEAT-NN in PLAN (the unit of work), D-NN
(architectural how), T-NN (concrete steps). **The test: a REQ survives changing your mind about
implementation.**
**Over:** collapsing requirements and technical choices.
**Because:** this matters beyond tidiness. `pm` goal-checks REQ coverage against the approved BRIEF —
if implementation choices were logged as REQs, the goal-check would "verify" that you delivered your
own technical decisions rather than the outcomes you committed to, **passing green while missing the
point.** Swap Supabase for Auth0: REQ-02 unchanged, FEAT-01 unchanged, D-03 and several tasks
changed.
**Tradeoff accepted:** FEAT ↔ REQ is many-to-many, so **REQ coverage is computed, never tracked** —
no status field on a REQ that could drift.

## DEC-49 — The retry budget is feature-level, not run-level

**Chose:** `cycles_used` / `max_total_cycles` in `feature.json`.
**Over:** a counter inside a run's `state.yaml`.
**Because:** a fix cycle spawns a *new eng run* plus a *new validator run*, so the loop spans runs. A
counter inside one run's file cannot bound it.
**Tradeoff accepted:** none identified. Exhaustion → `BLOCKED` → CEO briefing.

## DEC-50 — Reviewers diff a pinned `review_sha`, never `…HEAD`

**Chose:** pin `review_sha` at review dispatch; reviewers diff `base…review_sha`. Ground truth is
local `git diff` — no `gh`, no network, no auth.
**Over:** reviewing `base…HEAD`; requiring a live PR.
**Because:** a later commit would otherwise shift what a reviewer is reviewing mid-review.
**Tradeoff accepted:** `review_sha` is feature-level state to maintain, because the branch is.

## DEC-51 — Resume rather than re-prompt a dead host; derive side effects from git

**Chose:** re-spawn the host with `resume_from: <in-flight step>`; it reads `state.yaml` for what was
dispatched and **`git log` for what actually landed**, aided by a mandatory `[harness:<step-id>]`
commit prefix.
**Over:** re-prompting the host.
**Because:** re-prompting re-runs the whole DAG and risks double-commits. `dispatched_at` written
before the spawn and `completed_at` after makes a step with the first and not the second **provably
in flight** — which is what makes every recovery case decidable. Reading git rather than trusting the
log makes side effects derivable rather than guessed.
**Tradeoff accepted:** honest scope — crews are resumable **at step boundaries**, not mid-step.

## DEC-52 — Canonical files are written in place; only staged files need promotion

**Chose:** a persona whose deliverable is a canonical file (pm → `PLAN.md`) writes directly to the
persistent path; run dirs hold reports and intermediates only.
**Over:** every step staging output in its run dir and promoting afterward.
**Because:** staging invites stale-read corruption — a consumer step reads the previous version
silently. Where a crew *does* stage a canonical file, promotion must complete **before any consumer
step dispatches.**
**Tradeoff accepted:** persistent files change mid-crew, so a crash can leave them partially updated.

## DEC-53 — Reviewer reports are namespaced per persona and run

**Chose:** `notes/review-<persona>-<runid>.md`.
**Because:** a parallel reviewer panel would otherwise collide on one report path — the same
single-owner logic as everything else in SPEC §2.3.

## DEC-54 — Flat, standalone crews in v1; panel duplication accepted

**Chose:** no sub-crew composition in v1. The review panel is listed in both `ship-feature` and
`review-team`.
**Over:** flattening sub-crews now to keep it DRY.
**Because:** readability, and no dependency on a flattening step in the runner.
**Tradeoff accepted:** the duplication itself — revisit post-v1. **Post-v1 shape, specified so it is
not re-litigated:** sub-crews resolve by **flattening** the child DAG into the parent at load time
(ids namespaced, edges rewired), never a nested runner. That is what would remove the duplication. The
v1 runner algorithm has no flattening step.

## DEC-55 — `review-team` is advisory: it never fixes and never merges

**Chose:** the panel returns `must_fix`; the caller owns remediation (`ship-feature` loops its dev;
standalone, the orchestrator delegates a fix).
**Because:** it keeps the reviewer/doer separation intact and makes the crew reusable from any
caller.

## DEC-56 — pm's goal-check is kept out of the quality panel

**Chose:** `pm(goal-check)` is its own step in `ship-feature`, after the panel and its assessment.
**Over:** including it in the `{code ∥ security ∥ ui}` panel.
**Because:** "did we deliver?" should not be averaged with code nits.
**Tradeoff accepted:** one more serial step.

## DEC-57 — Deliberate divergence from the archived pilot's `/review-team` pattern

The pilot project's existing memory describes the panel as "code/qa/security/eng/**ceo**, auto-selected for
the diff." Three changes here, noted as deliberate rather than accidental:

1. **No CEO** — you are the CEO, and a diff is not a CEO context.
2. **No separate eng-reviewer** — `eng-lead` owns architecture review (DEC-08).
3. **Panel membership is crew config, not auto-selected** — reviewers self-scope, which preserves
   per-diff efficiency without runtime panel guessing.

**Follow-up retired:** it owed an update to that project's own `/review-team` memory; the project is archived, so the divergence recorded here is the only live statement of the panel's shape.

## DEC-58 — Five eng domains with no catch-all

**Chose:** `dev-ops` is a peer specialist owning infra / CI / config / tooling / deploy; eng-lead
routes each task to exactly one of five.
**Over:** four feature-code devs plus a catch-all bucket.
**Because:** infra work is genuinely different from feature code and largely TDD-exempt via the
`config` / `scaffolding` change types, so it deserves a named owner rather than being the place
unclassifiable tasks land. This also means no task has to be forced into a feature domain.
**Tradeoff accepted:** `dev-ops` holds `Bash`, which bypasses path reasoning entirely — it is the
sharp edge of domain enforcement — a `Write|Edit` hook sees no shell write at all (DEC-85). Either
its hook also matches `Bash`, or dev-ops is trusted
by design and merge/deploy stay user-gated.

## DEC-59 — `## Skills` buys consistency, not enforcement — stated honestly

**Chose:** keep a declarative body shape for agent prose — at the time `## Skills` / `## Expertise` /
`## Domain`, today the one `## Expertise · Domain` section — while stating plainly that no host
parses it.
**Over:** presenting it as a mechanism; or dropping the structure as decorative.
**Because:** it is prose the agent must choose to obey — no more parsed than the old `## Discipline`
prose it replaces. What it bought when recorded: a uniform shape across all 15 agents, greppable
auditing ("which agents load `tdd-enforcement`?"), and one place per agent to see its whole rule set.
The `## Skills` section was later deleted when rule delivery moved to frontmatter (DEC-63); that
observation is history, not a section to restore. Neither the former Claude Code host nor OMP parses
an agent body section; OMP reads only the frontmatter (FEAT-2397-omp-native-cleanup,
.harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml, decisions[id=D-04]). Mechanical
rules act on writes and tool calls through the OMP extension, never on body prose.
**Tradeoff accepted:** the honest answer is that most discipline rests on obedience.

## DEC-60 — `.harness/README.md` is rewritten, not created

**Chose:** treat the existing on-disk `.harness/README.md` as a defect to fix, owned by
`documentor`.
**Because:** it already exists and **contradicts this design**: it documents a pre-restructure org
(`builder` / `tester` / `planner` / `scout` / `coordinator`), omits `BLOCKED` from the VERDICT enum,
lacks `DESIGN.md`, and describes qa as advisory. Critically, its schema templates omit the two
hardest-gated fields — PLAN tasks lack `change_type`, and the BRIEF template has no `## Approval`. A
builder will copy those.
**Tradeoff accepted:** none. Leaving it would actively mislead.

## DEC-61 — The Phase-1 exploration findings are not preserved as a standalone section

**Chose:** fold the durable findings into the `Because` clauses of the decisions they support; drop
the exploration log.
**Over:** keeping a "Findings" section.
**Because:** a point-in-time exploration log is exactly the kind of history the SPEC/DECISIONS split
exists to move out of the spec. The three load-bearing findings live on as rationale: `personas/` was
entirely stubs, so the roster was a clean slate (DEC-07); `agent_skills` was the only rule-delivery
mechanism, so replacing it was the critical coupling (DEC-63); `/harness-deploy` distributes skills
but not commands (DEC-06).

## DEC-62 — The GSD UI trio maps onto two agents, splitting authorship from audit

**Chose:** three GSD roles collapse into two harness agents —

| GSD role | Successor |
|---|---|
| `gsd-ui-researcher` | `harness-visual-designer` (authors `DESIGN.md`) |
| `gsd-ui-checker` | `harness-ui-reviewer` **mode A** — pre-build: is `DESIGN.md` sound? |
| `gsd-ui-auditor` | `harness-ui-reviewer` **mode B** — post-build: adversarial scored audit of built UI vs `DESIGN.md` |

**Over:** one UI agent doing all three; or three separate agents mirroring GSD one-for-one.
**Because:** the checker and auditor are the same *stance* (audit against the contract) at two points
in time, so they belong to one reviewer with two modes — and that reviewer must not be the agent that
authored the contract. Splitting it this way is what keeps authorship separate from audit for visual
work, matching every other gate except the two in DEC-34.
**Tradeoff accepted:** `ui-reviewer` carries mode logic and must self-scope out on non-UI diffs.
**Note:** `DESIGN.md` and the design pass are net-new capability relative to GSD's "(v1) no browser
automation" limitation, which is superseded — `qa` owns Playwright E2E execution (DEC-35).

## DEC-63 — Rule delivery switches to native frontmatter skill preload


**Chose:** each rule becomes a skill; each agent declares its rules in the native `autoloadSkills:`
frontmatter field of its `.omp/agents/` definition, and OMP loads the **full content** at spawn
(FEAT-2397-omp-native-cleanup, .harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml,
decisions[id=D-04]).
**Over:** self-injection, where the agent read its rule file as step 0 of its protocol.
**Because:** self-injection's one accepted weakness was that it *depends on obedience* — an agent under
pressure can skip a step-0 instruction and nothing detects it. Frontmatter preload removes that
weakness at the runtime level: the rule is in context before the agent's first action. The
`<files_to_read>` belt-and-suspenders is no longer needed, and the `## Skills` prose section is deleted.
**Tradeoff accepted:** rules load unconditionally with no "use-when" laziness, so every listed rule
costs its full length on every spawn of that agent — rules must stay short, and an agent lists only
what genuinely binds it. Each rule also needs a directory with a `SKILL.md` rather than being a bare
`.md` file.
**Evidence:** originally verified in the Claude Code subagent documentation, whose `skills:` field
injected full skill content rather than descriptions; that host is removed (DEC-233). The live
mechanism is OMP's `autoloadSkills`, checked by INV-42 in `check-state.py` against every `.omp/agents/` file.

## DEC-64 — Expertise is delivered by the OMP extension's agent-start hook, not read by the agent

**Chose:** the OMP extension's `before_agent_start` handler runs `inject-expertise.py` with a request
whose internal `hook_event_name` label stays `SubagentStart` and which names the agent. The script
answers with one JSON object, `{"context": ...}`, and the extension delivers that string unchanged as
a hidden `harness-expertise` message (FEAT-2397-omp-native-cleanup,
.harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml, decisions[id=D-01]). The response
carries context only; it has no `hookSpecificOutput` / `additionalContext` envelope.
**Over:** the agent reading its own expertise file; native `memory:`.
**Because:** two properties, both decisive. (1) **No obedience dependency** — the agent starts with
its expertise already in context. (2) **No tool grant required** — a reviewer holding only
`read`/`grep` still receives it, which a read-based approach could manage but native `memory:` could
not (see DEC-65).
**Tradeoff accepted:** one more extension call per agent start, and the injection is read-only — the
write path is separate (DEC-66).

## DEC-65 — Native `memory:` is REJECTED despite being a near-exact match

**Chose:** hand-rolled `.harness/expertise/<agent>.md`.
**Over:** `memory: project` in frontmatter, which gives each agent a persistent directory with
MEMORY.md auto-injected and curation instructions built in.
**Because:** enabling `memory:` **auto-enables Read, Write and Edit** for that agent. That silently
breaks two capability guarantees the design treats as load-bearing: leads have no `Edit` so an LLM
lead cannot fix a bug itself instead of delegating (DEC-18), and reviewers have no `Write` so an
auditor cannot mutate what it audits. Losing both to gain free memory machinery is the wrong trade —
those guarantees are enforced by tool grant precisely because prose does not hold under pressure.
**Tradeoff accepted:** we maintain section caps, entry IDs, ops and curation ourselves (DEC-66)
instead of inheriting them. Also: hand-rolled expertise is unaffected by
`autoMemoryEnabled` / `CLAUDE_CODE_DISABLE_AUTO_MEMORY`, which would silently disable the native
version.

## DEC-66 — Expertise updates are validated ops with stable entry IDs — REFINES DEC-22/DEC-24

**Chose:** entries carry stable per-section IDs (`P-01`, `G-01`, `O-01`, `Q-01`); updates are
**ops** — `add | replace | merge | drop` — each naming its target and carrying a `why`.
Reconciliation happens **at propose time**, by the agent that already has the file in context.
**Over:** appending entries and reconciling only on cap overflow.
**Because:** a **contradicting or stale entry can land while well under the cap**, and an
overflow-triggered pass would never see it. The agent proposing the update is also the best-positioned
to spot the contradiction, because the injection hook already put the file in its context. Without IDs,
an update can only append.
**Tradeoff accepted:** IDs must be assigned and never reused after a drop. An op naming a nonexistent
target is a contract violation, handled by DEC-30's existing re-prompt-once-then-`BLOCKED` discipline
rather than by guessing.

## DEC-68 — Curation is applied IMMEDIATELY, spawning a closed agent if necessary — REVISES DEC-25

**Chose:** a curation note is applied at once. If the target agent is no longer running, the
recommending tier **spawns it solely to apply the note**.
**Over:** DEC-25's "injected into the member's next spawn."
**Because:** the recommendation is only as good as the context that produced it. The lead holds the
cross-run view *now* — the member's file, its recent DIGESTs, what happened this run. Deferring to the
next natural delegation means that context is gone, and either the note must carry its own
justification forward or the lead must reconstruct it later. **A cheap single-purpose spawn is
strictly better than a stale or re-derived recommendation.** Applies one tier up too: the orchestrator
spawns a lead immediately for its condense ops.
**Tradeoff accepted:** extra spawns whose only work is a file edit.

## DEC-69 — The orchestrator curates the leads; you see it and can object

**Chose:** the orchestrator recommends curation for a lead's own expertise, using the cross-lead view
it holds at the CEO briefing. The lead converts the recommendation into ops and self-applies through
`expertise_apply`; the orchestrator confirms the receipt against the file (DEC-253).
A compact summary appears in the briefing and **applies unless you object**.
**Over:** (a) leads self-curating with no external check; (b) requiring your explicit approval;
(c) applying silently and letting you find it in the PR diff.
**Because:** leads curate members, but nothing curated leads — a wrong lead entry shapes every
delegation that lead makes. The orchestrator already receives all three consolidated DIGESTs at the
briefing, so it has the cross-lead view at no extra spawn cost. Your leads are your direct reports, so
you get the final say; making it apply-unless-objected keeps it a skimmable list rather than a
blocking review task.
**Tradeoff accepted:** the briefing grows a few lines per lead. **It must be written in plain English
with light technical detail, not ID shorthand** — a curation block that reads as `merge P-04+P-09` has
failed at being reviewable by a human.

**Application (issue #80): the briefing's report round is dropped.** This entry's own premise —
*"the orchestrator already receives all three consolidated DIGESTs at the briefing, so it has the
cross-lead view at no extra spawn cost"* — is exactly why a *"report on your domain"* spawn buys
nothing: it re-narrates context the orchestrator already holds. A FEAT-04 orchestrator reached the
same conclusion unprompted (*"three lead spawns at ~20 USD each to re-narrate digests I hold is
spend with nothing to surface it"*). The curation block DEC-69 mandates is unaffected — it was
never sourced from the report round. A lead is still spawned here when a specific question its
digests do not answer needs one, and then only that lead.





## DEC-70 — `ai_behavior` becomes a real change type for prompt, model and tool-integration changes: ai-dev authors the eval, qa owns the gate

**Chose:** add `change_type: ai_behavior` with `eval` as a required test kind, **scoped to changes to
what a model is given or wired to — prompts, model selection and version, and tool integration.**
`ai-dev` **authors** the eval (failure modes, rubric, reference dataset, threshold); `qa` **runs it and
owns the gate**; `validator-lead` assesses eval *adequacy* in its panel synthesis.
**Outside that scope, a change to a markdown playbook an agent preloads is graded by CONDUCT** — a UAT
criterion reading a real dispatch — rather than by a dataset eval, because for a playbook the dataset
and the grader come from one hand and no live behaviour is read, so a passing eval reports only that
those two agree with each other; the reflexive weakness named below is total there, not partial. This
narrows what `ai_behavior` covers and nothing else — the `eval` kind stays required wherever the scope
above holds.
**Over:** the declared v1 gap this replaces — ai-dev work passing on human judgment alone — and over
validator-lead auditing evals qualitatively outside the matrix.
**Because:** it mirrors every other change type — the specialist authors, the validator gates — so an
AI change with no eval FAILs exactly as a missing unit test does. Only the agent that wrote the prompt
knows what "wrong" looks like for it, so authorship must sit with `ai-dev`; but a gate the author also
owns is not a gate, so enforcement sits with `qa`.
**Tradeoff accepted, stated honestly:** a passing eval is weaker evidence than a passing unit test.
Non-determinism means a **threshold and a measured rate**, not a boolean. A green eval bounds only what
its dataset covers, and coverage gaps go in qa's `coverage_gaps` like any untested path. Production
monitoring and guardrails remain out of scope for v1. The reflexive problem is improved, not resolved:
the harness is an LLM-behavior system now gated by evals its own `ai-dev` writes.

## DEC-71 — The orchestrator delegates only to leads; there is no orchestrator→worker path

**Chose:** even a single-task request enters through the lead that owns the relevant persona.
**Over:** the orchestrator spawning a persona directly for one-off work.
**Because:** a direct path would bypass the three things a lead exists for — routing by
`consult-when`, assessing the result, and its own Expertise. It would also give identical work two
different shapes depending on how it happened to be requested, and would put un-assessed work into
the feature's record.
**Tradeoff accepted:** one extra spawn for trivial single-task work. In exchange the orchestrator sees a
uniform stream of consolidated DIGESTs and no work is ever unassessed.

## DEC-72 — A crew's `goal` is a success-criteria set; work continues until SC are met

**Chose:** `(crew, goal)` resolves `goal` to the FEAT plus the `SC-NN` entries its REQs trace to. A
crew is done when its SC are **met**, not when its steps complete.
**Over:** treating the goal as a prose instruction and the DAG's completion as success.
**Because:** "the team keeps working until the goal is met" is only mechanical if the goal is a
checkable set. A DAG that ran to completion with `SC-05: not_met` is a `FAIL` that loops back.
**Tradeoff accepted:** the loop needs a bound, and there is exactly one — `max_total_cycles`. Unmet SC
plus remaining budget → another cycle; unmet SC plus exhausted budget → `BLOCKED` and your decision
(DEC-73).

## DEC-73 — Every SC declares its verification method when authored; pm collects evidence rather than re-testing

**Chose:** each `SC-NN` in `BRIEF.md` carries `verify: automated | inspection | uat`. pm's goal-check
**assembles evidence from the validators** — qa's results for `automated`, a reviewer's cited finding
for `inspection`, your UAT result for `uat` — and emits `sc_status` with an evidence pointer per SC.
**Over:** leaving "how does pm verify SC" undefined, which it was.
**Because:** "pm checks the feature goal" is unfalsifiable without a method per criterion. Making the
method part of authoring means an unverifiable SC is caught at plan time, not at ship time — an SC with
no method blocks the goal-check the same way a task missing `change_type` blocks the qa gate.
**Explicitly:** **a passing suite is not automatically a met SC.** pm must find the specific test that
exercises that criterion; if none exists the SC is `not_met` and the gap returns to qa, not to you.
**Tradeoff accepted:** pm still authors the plan and runs the check (DEC-34), but this is the weakest
form of that self-review available — pm cannot manufacture evidence, only report what others produced.

## DEC-74 — UAT is a pm-owned artifact and a blocking gate inside the CEO briefing

**Chose:** any SC marked `verify: uat` produces a step in `.harness/notes/uat-<FEAT>.md`. **pm decides
when the UAT is `ready`** — and only once every `automated` and `inspection` SC has already passed. It
is a required, blocking section of the ship-review briefing; your pass/fail **is** the ship
instruction.
**Over:** (a) UAT as its own gate before the briefing; (b) UAT as advisory.
**Because:** one user-facing moment beats two — the briefing already exists to collect your shipping
decision, and a UAT is the evidence for the part of that decision only you can make. Gating pm's
`ready` on the automated criteria means you are never asked to hand-test a feature whose tests are red.
**Tradeoff accepted:** a feature with a required UAT cannot ship without you, whatever else is green. A
failed UAT step is a `FAIL`, not a discussion: it loops back to the responsible squad with your
`result:` text attached and consumes a cycle.

## DEC-75 — High-fidelity prototype gate for any feature with end-user interaction

**Chose:** `visual-designer` decides during the design pass in `plan-feature` whether a feature
requires end-user interaction; if so it builds a high-fidelity, interactive prototype on the team's
design-system convention, and **you must approve it — bundled with PLAN approval as one signature.**
**Over:** (a) deriving the trigger mechanically from `change_type: frontend`; (b) pm deciding at plan
time; (c) a separate `prototype-feature` crew; (d) two separate approvals.
**Because:** the design pass sits at the end of the product planning cycle, so the call lands before
any build and inside what you approve. Deriving it from change types would demand prototypes for
padding tweaks and would miss user-facing surfaces that are not yet code paths. One approval because the
prototype and the plan answer the same question from two angles — *are we building the right thing?*
**Tradeoff accepted:** `plan-feature` gets materially longer for user-facing features, and **the trigger
is one agent's judgment**, wrong in either direction. Mitigation: the decision and its reason appear in
the crew's DIGEST at the approval gate, so you can demand a prototype it thought unnecessary or waive
one it did not.

## DEC-76 — Teams carry binding technology conventions in the manifest

**Chose:** a `conventions:` block per team in `team-config.yaml` — Engineering uses the **Supabase
plugin**; Product implements all UI against the **Astryx design system** (`@astryxdesign/core`,
pinned). Templates ship the defaults; deviating requires a `## Decisions` entry and therefore your
approval.
**Over:** encoding them as rule skills, or leaving them to per-feature judgment.
**Because:** rules are behavioral and identical in every project; conventions are *technology choices*
that vary by team and project, so the manifest is the right home — it lets a project override one
without forking the constitution. Putting them in data also stops the choice being re-litigated per
feature or re-derived from prose.
**Astryx is not globally available as a Claude Code capability.** It is an npm package
(`@astryxdesign/core`, React ≥19 peer, StyleX internal, runtime `defineTheme` with `[light, dark]`
tuples) plus a reference clone — so "ensure it's available" is a real provisioning step, delegated to
`dev-ops` at `/harness-init`, and a missing dependency is reported rather than worked around.
Supabase *is* available as a plugin.
**Tradeoff accepted:** version pinning is the default, so upgrades are deliberate decisions rather than
silent drift.

## DEC-77 — `max_cycles` exhaustion preserves everything and escalates; it never abandons

**Chose:** on exhaustion — stop that branch only, preserve `state.yaml` history and the branch and all
commits, leave feature `status: in_progress`, roll up `VERDICT: BLOCKED` **with what was tried each
cycle**, and trigger the CEO briefing. You then raise the budget, re-scope via pm, take the partial
work, or abandon.
**Over:** marking the feature `abandoned`, reverting the branch, or silently continuing.
**Because:** an exhausted loop is only actionable if you can see *why it did not converge*, so the
per-cycle history is the point. Setting `abandoned` is your call, not the orchestrator's. And
independent DAG branches should be allowed to finish — exhaustion fails a branch, not necessarily a
crew.
**Tradeoff accepted:** blocked features accumulate until addressed; the state-consistency check surfaces
them at every `/harness` entry so they cannot be quietly forgotten.

## DEC-78 — Escalation resolutions are recorded in the DIGEST, and plan-level ones must be promoted

**Chose:** the consolidated DIGEST carries an `escalations:` list capturing the question, who raised it,
where it was routed, **how it was resolved, and by whom**. A resolution that constitutes a real
architectural or scope choice names the resulting `D-NN` in `PLAN.md ## Decisions`.
**Over:** routing questions via `open_questions` and letting the answer live only in one lead's
context.
**Because:** lateral lead-to-lead resolution was a new capability with no audit trail — "who decided
this, and when" was unanswerable after the run. More seriously, without the promotion rule a
lead-to-lead exchange becomes **a back door around your approval**: two leads could settle an
architectural question that should have been a gated decision.
**Tradeoff accepted:** more DIGEST surface, and resolutions are logged to `logs/<date>.md`.

## DEC-79 — Feature-scoped durable artifacts carry the FEAT id in the filename

**Chose:** `answers-<FEAT>-<runid>.md`, `ship-review-<FEAT>-<runid>.md`, `uat-<FEAT>.md`,
`prototypes/<FEAT>/`; each file's header repeats the feature and run.
**Over:** naming them by `runid` alone.
**Because:** a feature accumulates several runs across several squads, so a bare `runid` leaves you
grepping `state.yaml` files to discover which feature an artifact belongs to. The id belongs in the
filename so `ls` answers the question.
**Tradeoff accepted:** longer filenames.

## DEC-80 — Terminology unified on "Expertise"; "mental model" retired

**Chose:** one name — the file is `.harness/expertise/<agent>.md`, the rule is the `harness-expertise`
skill.
**Over:** the source's three interchangeable names — "Expertise" (section, path, body section),
"mental model" (prose throughout, and the rule filename `mental-model.md`), and "institutional memory"
(subtitle).
**Because:** they described one artifact, and the drift was a defect rather than a distinction. It
mattered more once rules became named skills (DEC-63), since the skill name is now referenced in
frontmatter across 15 agents.
**Considered and rejected:** splitting codebase knowledge from collaborator/routing knowledge into two
artifacts, or adding a fifth `## Collaborators` section for leads. A lead's observation that
*"frontend-dev skips a11y"* files under Patterns.

## DEC-81 — Agent frontmatter corrections found by verifying against the documentation

Four claims inherited from the source plan were wrong when checked against the Claude Code
documentation of the time. Recorded because each was load-bearing. The exit-code and stdin rows
still describe the policy-script contract: the OMP extension feeds each gate script a JSON payload on
stdin and treats only exit 2 as a refusal. The interpolation and concurrency rows are Claude Code
history; that host is removed (DEC-233; FEAT-2397-omp-native-cleanup,
.harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml, decisions[id=D-04]).

| Claim | Reality |
|---|---|
| `color: "#0B7A6E"` (hex) | **Named colors only** — `red`, `blue`, `green`, `yellow`, `purple`, `orange`, `pink`, `cyan`. Team colors are now names |
| domain hook "exits non-zero to block" | **Only `exit 2` blocks.** Any other non-zero exit is a *non-blocking* error and **the write proceeds** — a script exiting 1 on violation would silently permit every out-of-domain write while appearing to enforce |
| hook receives `$FILE` | **No such variable.** Tool input arrives as **JSON on stdin**. *Historical:* under Claude Code only `${CLAUDE_PROJECT_DIR}`, `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_PLUGIN_DATA}` interpolated into a settings `command`; OMP runs no settings command, and the extension resolves the root itself |
| concurrency cap ~10 | *Historical:* Claude Code allowed **20** concurrent by default (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`) and **200** per session (`CLAUDE_CODE_MAX_SUBAGENTS_PER_SESSION`). *Current:* OMP's `task.maxConcurrency` defaults to **32** (published omp 19.1.0, `task/settings.ts`); this repository does not override it |

The `$FILE` error traces to GSD's commented-out example, which is additionally a **`PostToolUse`** hook
running `eslint --fix` — a non-blocking fix-up, not the blocking guard the source presented it as. The
exit-code error is the dangerous one: it would have shipped a hook that fails open, which is the exact
silent corruption it exists to prevent.

## DEC-83 — Nesting default is 3, not off

Third correction to the same fact, which is itself the finding.

**Verified** (`env-vars`, 2026-07-26): *"Number of subagent layers allowed below the main conversation
**(default: 3)**… In v2.1.217 through v2.1.218, the default was 1… v2.1.219 raised the default to 3."*

| CLI band | Nesting default | Configurable |
|---|---|---|
| 2.1.172 – 2.1.216 | on, up to 5 layers | no |
| 2.1.217 – 2.1.218 | 1 (off) | yes |
| **≥ 2.1.219** | **3 (on)** | yes |

**What the earlier reading got wrong:** it said nesting is "off by default and enabled by setting the depth" — true
only for the 2.1.217–218 band. It relied on `sub-agents` page prose (*"by default, a subagent can't spawn
subagents of its own"*), which is **stale relative to `env-vars`**. The two doc pages disagree; `env-vars`
carries the version markers and wins.

**Consequences:**
- **BUILD §0a's "if missing" row was inverted.** A missing setting does not collapse the org to flat — at
  the current default it lets **workers delegate**, the opposite of the intended guarantee.
- **Set depth explicitly to `2` in every project.** It is the only value correct in all three bands.
- **The primary control is capability, not the setting:** omit `Agent` from every worker's `tools:`. The
  depth cap is defence in depth.
- **No `cli_min_version` is declared in any configuration file** — not in `.harness/harness.json`, not in
  `.harness/team-config.yaml`, and not in the three templates — because nothing ever read it: no reader, no
  schema entry, no reference under `.claude/skills/harness/bin/`. The 2.1.217 floor stands as the
  documented compatibility fact of the band table above, consulted by a reader rather than enforced by a
  gate; the three spawn env vars are available only from that band on.
- **The GSD explanation offered for that reading is withdrawn.** It claimed GSD grants the spawn tool to none of its ~30
  agents "because nesting was off by default" — but nesting was *on* by default for the entire
  2.1.172–2.1.216 band, so that reasoning fails. GSD's flat topology is an unexplained data point, not
  evidence.

**Standing rule, and the real lesson:** three parties produced confident wrong platform claims in one
week — this design twice, and a review commissioned specifically to catch the design's doc errors, which
reported three documented env vars as fabricated. **A platform claim without a URL, a quote, and a
min-version marker does not count.** BUILD.md now carries the cited table.

## DEC-84 — `delete: false` is deleted; it never existed

**Chose:** remove it. Destructive-operation restraint is a `Bash` matcher in `check-domain.py` with
`exit 2`, or it does not exist.
**Because:** `delete: false` was asserted as "a blanket safety rail… regardless of outcome" in both SPEC
and BUILD. **No such field exists in any Claude Code surface and nothing implemented it.** It was a
sentence that read like a mechanism — the most dangerous kind of specification error, because a builder
would have shipped believing deletion was guarded.
**Tradeoff accepted:** a `Bash` matcher cannot reliably extract targets from arbitrary shell, so this is
partial (DEC-85).

## DEC-85 — Serialization is the write-safety mechanism; the domain hook is a guardrail

**Chose:** state plainly that **serialization** (§8.5's strictly-serial repo-mutators on one branch),
plus `isolation: worktree` for genuinely parallel mutation, is what makes fan-out safe. The domain hook
is a useful guardrail over the common `Write`/`Edit` case, **not** a guarantee.
**Over:** the earlier framing, which called single-owner domains "the entire justification for running
agents in parallel" and treated serialization as the fallback.
**Because:** two independent problems, both verified in the repo.
1. **All 9 doers hold `Bash`** (not just `dev-ops`, as §4.2 claimed). A `matcher: "Write|Edit"` hook sees
   none of `sed -i`, `cat > f`, `tee`, or a build script — and models reach for shell redirection
   constantly, so this is ordinary drift. Matching `Bash` properly is unwinnable: you cannot reliably
   extract write targets from arbitrary shell.
2. **Disjoint domains are unachievable for shared files.** `package.json`, lockfiles, schema and type
   barrels, route registries and CI config are legitimately written by several specialists. Either the
   globs overlap — so disjointness is void even with a perfect hook — or they don't, and routine tasks
   BLOCK on files nobody may touch. *"Eng-lead routing guarantees two specialists never own the same
   file"* holds at the roster level and is false at the file level.
**Aggravating irony:** §8.5 already serializes repo-mutators, so the hook apparatus protected a surface
the design mostly does not parallelize — maximum machinery, minimum protected surface.
**Added:** a `shared:` path set in the manifest. Writes to a shared path are always serialized and
attributed to whichever specialist the lead routed; no agent owns them.
**Tradeoff accepted:** less parallelism than the design implied it had. It never actually had it.

## DEC-86 — STRUCK: false write-less roster claim; successor DEC-253

**Strike record under DEC-188:** the claim that six agents are write-less is measured false:
all 16 personas retain `Write` and their own Expertise grants. The old roster arithmetic is not a
live rule or gate input. DEC-253 is the named successor and governs member-owned application;
the removed wording remains recoverable in git history.

## DEC-87 — Spec bug: a doer's Expertise path must appear in its `domain`

**Fixed.** §5.3 has doers self-apply their Expertise ops through the caller-bound `expertise_apply`
tool (DEC-253), with their own Expertise path retained in the manifest `domain`.
The missing domain grant would have blocked the mechanism and made agents appear never to learn.
**Caught by review before any agent file was written**, which is the cheapest place to catch it.

## DEC-89 — Human edits get a legal path instead of being treated as corruption

**Chose:** hand edits commit with a `[harness:human]` prefix; the state check reports any such commit
since the last pinned `review_sha` and **re-pins it** so the next review covers the change; the
dirty-tree whitelist is defined as `.harness/**` plus staged paths.
**Over:** the implicit assumption that all repo mutations flow through agents.
**Because:** a hands-on solo CTO **will** hotfix a file mid-feature, and the design punished it twice:
§8.6 halts a crew with `BLOCKED` on a dirty tree, so **your own uncommitted edit deadlocks the system**;
and a manual commit lands unreviewed and unattributed between pinned SHAs, invisible to the reviewers and
to the qa matrix gate, both of which work from the diff.
**The invariant:** a hand edit must never be *ignored*. It does not inherit a passing review — it
re-opens the reviewer and qa gates for the affected paths. Shipping on a green review that never saw your
change is worse than halting.
**Note:** two reviews modelled "two developers" as the concurrency threat and missed the one that happens
on day one — *one* developer who doesn't always use the front door.

## DEC-90 — STRUCK 2026-08-21

Recorded the single-operator assumption as a stated scope boundary rather than an implicit one:
every "single writer" guarantee meant one agent in one session on one machine, and two terminals
meant two orchestrators writing `STATE.md`, `feature.yaml`, `logs/` and committed Expertise files,
**with no lock anywhere**.

Struck under DEC-188 on the operator's word. `bin/expertise-merge.py` holds an exclusive lock across
the whole read-modify-write of an Expertise file, and it reached `main` in FEAT-30 (PR #629), so a
lock exists on one of the files this entry named as unlocked. FEAT-30 falsified it; FEAT-32, where
the striking was raised, has not shipped. Nothing was removed from a gate — DEC-90 was wired into
none. The single-operator boundary now lives in SPEC §15.1 alone; issue #633 records what the strike
cost.

**DEC-90's number is retired, not reused.** DEC-120 cites it.
## DEC-91 — The value claim is restated as "without mid-stage supervision"

**Chose:** "Claude executes reliably at each stage **without mid-stage supervision**."
**Over:** "without constant supervision."
**Because:** with 4–8 blocking touchpoints per feature, the original claim is false as written. What the
design delivers is supervision **batched at decision boundaries** rather than removed — a real
improvement over continuous oversight, and not the same as its absence. All three reviews flagged the
overclaim independently.

## DEC-93 — The pilot's A/B defect comparison is withdrawn as underpowered

**Chose:** two instruments — run 2–3 features through the org arm to settle cost, touchpoints and
whether the artifacts fire; mine the pilot host's own git history for the base defect rate and cost per incident.
**Over:** the pilot's original design, which ran the same features through a null-hypothesis arm and an org arm and
treated **defects escaped to merge** as the deciding column.
**Because:** two compounding problems, the second fatal.
1. **Sequential runs contaminate.** Building a feature one way teaches you where its problems are, so
   whichever arm runs second looks artificially good — destroying the very column the design named as
   deciding. Parallel isolated worktrees fix this.
2. **Parallel runs fix contamination but not statistical power.** The defect column rests on an assumed
   ~20% base rate. At that rate **three features yield an expected 0.6 defects** in the cheap arm; zero,
   one and noise are indistinguishable. Distinguishing a 20% rate from a 5% rate needs dozens of
   features. So the rigorous protocol costs double operator involvement to buy rigor on a metric that
   remains meaningless at the available sample size.
**Consequence:** the base rate is a **history** question, not a pilot question — and it is already
recorded in the repo (reverts, hotfixes, late bug discoveries), which is both cheaper and far
better-powered than three fresh features.
**Also:** **cost alone can decide this.** If a feature costs > $50 or > 2h of machine time, the org is
dead for someone shipping several a day regardless of what it catches — no defect data required.
**SC-5 is retained but explicitly labelled underpowered and inadmissible as evidence.** Recording that
in advance is what prevents a single lucky catch being read as confirmation afterward.
**Process note:** this is the third protocol error caught by stepping back rather than by review — the
question "why is a pilot needed, and what would it prove?" invalidated a design that had already been
approved. Cheap to ask; expensive to skip.

## DEC-94 — Pilot host is the archived pilot product; no Playwright constrains what it can test

**Chose:** the archived pilot product (`sample-product` in anonymized examples) as the pilot host.
**Over:** `implentio-app` (the actual product, but untouched since 2025-12, so re-familiarization would
pollute the wall-clock numbers), the harness repo itself (markdown "features", no test suite, no UI — the
qa gate, prototype gate and UAT path would all be inert), and a scratch repo (synthetic features give an
unrealistic defect rate).
**Because:** it is actively committed, has a real and executable test suite, and its live Astryx UI work
exercises the prototype and UAT paths.
**Measured setup:** `uv run pytest` (testpaths `tests/`), `pnpm -C web test` (vitest `unit` project),
`pnpm -C web test:stories` (storybook project). **No Playwright.**
**Constraint to state honestly:** the `ui` test kind has no runner here, so it soft-skips per DEC-36 —
which means **the UAT is the only user-facing verification the pilot can exercise.** The pilot therefore
cannot claim to have tested the browser-automation path.

## DEC-95 — A git worktree is the unit of concurrency

**Chose:** one feature **per worktree**, as many worktrees as you like. `.harness/` is per-worktree
state, not per-repository state.
**Over:** the "one feature in flight at a time" constraint this replaces.
**Because:** **the pilot host already disproves it.** That repo runs three concurrent
`git worktree`s on three feature branches (`feat/26-persistence-schema-design`,
`feat/121-spec-family-followup`, `feat/277-acceptance-transcript`) under `.claude/worktrees/`. That is how
its operator actually works, so a constraint forbidding it would have been violated on day one — the same
class of error as assuming all repo mutations flow through agents (DEC-89).

A worktree has its own working tree and therefore its own `.harness/`, which dissolves the objection
the withdrawn constraint rested on: a feature's station and open run being singular is *correct within a worktree* (one feature, one
in-flight run), features in separate checkouts are genuinely independent, and merge is ordinary git.

**Honest residue — what this does not solve:**
- **Committed Expertise files diverge and will conflict.** Two worktrees whose agents both learn produce
  competing edits to `.harness/expertise/<agent>.md`. Merging Expertise is unlike merging code: the right
  answer is usually the union, which no tool will choose for you.
- **The global Expertise tier is shared across all worktrees simultaneously** (`~/.harness/`), unlocked.
  Two concurrent sessions can both write it — which strengthens the case for the global tier being
  human-gated or deleted.
- **`logs/` diverge** per worktree, so the daily log stops being a single timeline. Harmless.

**Consequence:** a `BLOCKED` feature blocks *its worktree*; you may work another (§10.5). And worktree
isolation is evidently a proven pattern in this repo, which raises confidence in `isolation: worktree` as
the write-safety mechanism (DEC-85).
**Also:** `detect` globs and the dirty-tree whitelist must exclude `.claude/worktrees/**`, or a diff scan
double-counts every test file three times over.

## DEC-96 — SC-4 measured: base rate is 0.44 defects/feature, but the artifacts cover ~79% of them

**Measured** from the pilot host's history, 2026-07-04 → 2026-07-25 (470 commits). Method, kept here because
the standalone analysis file was later retired: **43 feature units** (22 `feat` squash-PRs on master +
21 `feat/*` merge-commit PRs — the repo merges both ways, so counting one style would have halved the
denominator) against **19 escaped-defect units** (`fix` PRs on master, 18 of 19 citing a filed issue),
with **0 reverts**. 19/43 = 0.44.

| | |
|---|---|
| Feature units shipped | **43** (22 squash-PRs + 21 merge-commit PRs) |
| Escaped-defect PRs | **19**, 18 citing a filed issue |
| **Base rate** | **0.44 defects per feature** |
| Cost per incident | **+111 lines** across 2–4 files; ~10% of feature line volume spent on rework |
| Reverts / hotfix branches / production incidents | **0** |

**Two findings that cut in opposite directions, which is why this had to be measured rather than
assumed:**

1. **The rate is more than double the reviewers' 20% assumption.** The CTO review's case against the org
   rested on that number; at 44% the expected loss from shipping ungated is roughly twice what was
   modelled. **This strengthens the case for gating.**
2. **But the four artifacts address ~79% of it.** Classifying each defect by the gate most likely to catch
   it: **code review 9, UAT 5, BRIEF/spec 1** = 15 of 19 reachable without an org. Only **3** need
   org-specific gates — one security defect (CSV formula injection in an export path, #283), one
   architecture coupling (#150), and one prompt defect (#245) that **neither arm can currently catch**
   because that repo has eval helpers but no eval harness. **This weakens the case for the org
   specifically**, as distinct from gating in general.

**The reviewers' cost model was also wrong in the org's disfavour.** It priced an escaped defect at "a
rework day." The data shows ~111 lines and — decisively — **zero production incidents**: every defect was
caught by the operator or a filed issue, never by a customer. That is a substantially cheaper class of
failure than was modelled, so the overhead the org must justify is smaller than the CTO review assumed.

**Honest limits, recorded so this is not over-read:** the gate attribution is *inference, not evidence* —
real code review catches perhaps 30–60% of what it could, so applying that to the addressable 15 gives
~7–8 defects actually prevented, not 15. Cost per incident in hours is estimated; only the line counts
are measured. And 21 days on a young, fast-moving repo likely overstates the steady-state rate.

**Bearing on the decision:** the bar the org must clear is now a real number — roughly 1–2.7h/day of
rework, of which the artifacts plausibly prevent half to four-fifths, leaving a marginal contribution of
about 3 defects in 21 days. **SC-1's measured cost is still required** before the org call is made; this
only replaces the assumption it gets weighed against.

## DEC-97 — SC-3 partially settled: all four artifacts fire, and review caught what tests missed

**Throwaway dry run**, 2026-07-26, in a disposable scratch repo using a real spec from the pilot host
(`2026-07-17-25-per-transaction-citation-design.md`) as input and a seeded defect as ground truth. Not
the pilot repo itself — nothing was installed there.

**All four artifacts behaved as specified:**

| Artifact | Result |
|---|---|
| `harness-brief` | 3 REQ / 4 SC, every SC carrying `verify:`. **The REQ test worked** — it demoted "use `pdfplumber`" to a constraint, correctly identifying a library chosen on licensing grounds as a *decision*, not a requirement |
| `harness-qa-gate` | Correctly `FAIL`ed on a missing unit test (`change_type: logic` → requires `unit` → detect glob matched nothing), then `PASS`ed once a test existed, while reporting `coverage_gaps: [SC-02, SC-04]` |
| `harness-review` | **Halted on a dirty tree** (`package.json` outside the `.harness/**` whitelist), flagged the `[harness:human]` commit as unreviewed work in scope, and **caught the seeded defect** |
| `harness-uat` | Correctly **declined to invent a UAT** — the source spec makes the overlay UI an explicit non-goal, so there were no `verify: uat` criteria and a backend-only change cost no hand-test |

**The load-bearing result — the defect escaped tests and was caught by review.** A happy-path-only test
suite went green (2/2) against an implementation that returned a fabricated region on a *partial* token
match, violating SC-02 ("never a guessed region"). Review caught it on spec compliance with a concrete
failure scenario: `locateTransaction(['cash','-99.99'], …)` returned a region for a transaction that is
not on the line.

**This reproduces the pilot host's issue #92** (`dangling category_ref` **failing open**) — the same fail-open class,
caught the same way. It is direct evidence for `DEC-96`'s classification that **code review, not tests,
is the gate for the largest defect category (9 of 19)**, which had until now been my inference rather
than a measurement.

**A real gap found in `harness-qa-gate`'s own logic.** The skill specifies three states — satisfied /
missing / not-applicable — plus `BLOCKED` for an unresolvable command. **A fourth state exists and is
unhandled: the command resolves and runs, but is misconfigured.** `node --test src/` on Node 26 treats
`src` as a module rather than a directory and exits non-zero; at first glance this is indistinguishable
from a genuine test failure. A gate that reports "tests failed" when the truth is "your config is wrong"
sends the reader hunting in the wrong place. **Fix:** on a non-zero exit with zero tests *collected*,
report `BLOCKED — test command misconfigured`, not `FAIL`.

**What this does NOT settle.** SC-3 is only *partially* met: the run was executed inline with **no
subagent spawns**, so it measures the artifacts' logic and says **nothing about SC-1 (cost)** — the
number the org decision actually turns on. It also used a synthetic seeded defect rather than an
organically-introduced one, and a JS analogue of a Python feature. Cost still requires real features in
a real repo.

## DEC-98 — qa-gate's fourth state discriminates on FAILURE KIND, not test count

**Fixed** in `harness-qa-gate`: a kind resolves to `satisfied` / `missing` / `not applicable` /
**`misconfigured`**, and `misconfigured` returns `BLOCKED`, never `FAIL`.

**The first fix was wrong, and testing it caught that.** The obvious discriminator — "non-zero exit with
zero tests collected means the command is broken" — **does not work**, because some runners synthesize a
failing test out of a load error. Verified live: `node --test src/` on Node 26 reports

```
Error: Cannot find module '.../src'   code: 'MODULE_NOT_FOUND'
ℹ tests 1      ℹ pass 0      ℹ fail 1
```

`tests 1`, not `tests 0`. A count-based rule reads that as a genuine failure and sends the reader hunting
a bug that does not exist — the exact harm the fourth state was added to prevent.

**The working discriminator is the failure *kind*:** a load / import / collection / syntax error, or no
test files matched, means the configuration is broken (`BLOCKED`). A **named** test failing an assertion
means the code is broken (`FAIL`). Per-runner signatures are tabled in the skill.

Re-verified across three cases — misconfigured cmd → `BLOCKED`; correct cmd with broken code → `FAIL`;
correct cmd with working code → `satisfied`.

**Process note:** this is the second time in two days that a fix was wrong and only empirical
verification caught it (the first being the nesting-default correction, DEC-83). Both times the error
was a plausible-sounding heuristic adopted without testing it. The throwaway pilot repo earned its
keep here.

## DEC-99 — Cost moves to post-build monitoring; the pilot no longer gates the build

**Chose:** build the full agentic workflow, then take it through its paces in the pilot host and monitor cost
in practice. Machine time, dollars **and** operator touchpoints all move from pre-build decision criteria
to observed metrics.
**Over:** the pilot gate — "no agent files until the org shape is settled with data."
**Because:** the operator's call. Cost is not a major factor at this stage, so measuring it before
building answers a question nobody is asking.

**Consequences, stated plainly because they are not all comfortable:**

1. **The CTO review's case against the org is now moot.** That argument was purely economic — "the
   insurance premium exceeds the expected loss." With cost off the critical path, the remaining case
   against the 15-agent org is complexity and the unresolved review findings, not price. **The org
   proceeds.**
2. **Instrumentation becomes mandatory, not optional.** You cannot monitor what you do not log. Cost
   logging was item 4 on the deferred list; as the post-build signal it is now a **build requirement**,
   and it must exist before the first real run on a host repo rather than after.
3. **The entire deferred fix list comes back into scope** — `check-state.py`, the DIGEST validator,
   expertise governance, touchpoint batching, the five lost GAPs. They were deferred *pending the org
   decision*; the decision is made, so they are now the work that makes the org function.
4. **The risk the pilot gate was hedging is accepted knowingly:** 15 agent definitions get written against a
   premise whose economics remain unmeasured. If the monitoring later shows the cost is intolerable,
   some of §3, §5 and §10 becomes dead text. That is now a conscious bet rather than an oversight.

**What the pilot work bought before being superseded** — worth recording, because it was not wasted:
SC-4 measured at **0.44 defects/feature** with the artifacts addressing ~79% (DEC-96); SC-3 partially met
with **review catching a fail-open defect a green suite missed** (DEC-97), converting DEC-96's inference
into an observation; and one real bug found and fixed in `harness-qa-gate` (DEC-98).

**Retained as monitored, not abandoned:** SC-1 (cost/feature) and SC-2 (blocking touchpoints, threshold
>2). They have no kill authority now, but they are the metrics the post-build review reports on — and
SC-2 is the one cost that cannot be absorbed by spending more.

## DEC-100 — All four platform unknowns resolved empirically


Probed 2026-07-26 with throwaway agents and hooks, since cleaned up. Three of four settled outright; the
fourth is settled in substance with one link resting on documentation.

### 1. `SubagentStart` DOES fire for nested spawns — RESOLVED, and it was the highest-risk unknown

A `settings.local.json` `SubagentStart` hook logging `agent_type` produced **four** entries when the main
session spawned one `general-purpose` agent which itself spawned three `Explore` agents:

```
SUBAGENT_START agent_type=general-purpose     <- top-level
SUBAGENT_START agent_type=Explore   x3        <- NESTED
```

**Expertise injection therefore reaches workers in hierarchical mode.** The failure this ruled out was
severe and silent: had it fired only at top level, the 9 workers would have started with no Expertise
while the 3 leads kept theirs, with nothing in any output to reveal it.

### 2. Nested skill directories are NOT discoverable — RESOLVED against the design

`skills.md` is explicit: a project skill is `.claude/skills/<skill-name>/SKILL.md` — **exactly one level**
under `.claude/skills/`. What the docs call "nested skills" are nested `.claude/skills/` *directories*
elsewhere in the tree (`apps/web/.claude/skills/deploy/` → the qualified name `apps/web:deploy`), which is
a different mechanism entirely.

**Consequence: the four artifacts as first built were undiscoverable.** They were at
`.claude/skills/harness/{brief,qa-gate,review,uat}/SKILL.md`, which is depth 2 and therefore not a skill
at all. **Fixed** — flattened to `.claude/skills/harness-<name>/SKILL.md`. This also settles the layout
question for task 6: **the seven rule skills must be flat**, `rules/<name>/SKILL.md` will not resolve.

*Note on a confounded first attempt:* the pre-existing `harness/{rules,personas,tdd}/SKILL.md` files were
initially read as evidence that nesting fails, since none appeared in the session's skill list. That
reasoning was unsound — **none of them has YAML frontmatter**, so they are invalid skills regardless of
depth. The docs settled it; the natural experiment could not have.

### 3. Parallel fan-out from inside a subagent WORKS — RESOLVED

A `general-purpose` subagent issued three `Agent` calls in a single turn and all three returned. So
nested spawning and parallel fan-out both work, and `validator-lead` can run its reviewer panel in
parallel. **DEC-40's concern is closed** — it was never architectural.

### 4. `PreToolUse` `exit 2` DOES block a subagent's Write — RESOLVED in substance

A probe agent attempted two writes under a `PreToolUse: Write|Edit` hook:

```
DENIED_PATH_RESULT:  BLOCKED
DENIED_PATH_ERROR:   PreToolUse:Write hook error: [...deny.sh]:
                     probe-deny: /tmp/probe-denied/blocked.txt is out of domain (exit 2)
ALLOWED_PATH_RESULT: SUCCEEDED
```

Selective path blocking works, `exit 2` blocks, and the stderr reason reaches the agent.

Only a refusal blocks: exit 2, or a structured deny. A gate's own failure is never a pass and never
silent, and how it resolves depends on how much the gate guards. The OMP extension runs every
Python policy process asynchronously, so a pending gate or helper never blocks OMP's event loop,
under one named budget, `POLICY_TIMEOUT_MS = 30_000` in `.omp/extensions/harness-hooks.ts` — the
same 30 seconds as `validate-digest.py`'s `HOOK_HANG_BUDGET_S`, with no `harness.json` key or
environment override. A process still running at the budget is killed with its whole process
group, and the timeout resolves exactly as any other failure to run, below:

- **Gates that fire on every write, Bash call and dispatch fail open, visibly; the yield is refused.**
  For the four broad gates — `check-domain.py`, `bash-write-guard.py`, `dispatch-guard.py` and
  `validate-digest.py` — an own failure exits 0 and prints one standalone stdout line,
  `{"decision": "unavailable", "gate": "<script stem>", "reason": "<diagnostic>"}`, through
  `harness_boundary.emit_unavailable` (`hook_guard(..., script=)`); diagnostics stay on stderr. The
  OMP extension's `classifyPolicyRun` synthesizes the same outcome when the gate cannot print one:
  an exit other than 0 or 2, termination by signal, a failure before the guard loads, a missing gate
  or interpreter, a spawn error, or a kill at the 30-second budget. For the write, Bash and dispatch
  gates the call proceeds, and the agent receives passive
  `additionalContext` — `Harness: <gate> (<phase>) could not run; nothing was checked. <reason>` —
  on every occurrence, tagged by phase (pre, post, dispatch) and never deduplicated or cached; the
  tool result is not marked an error. Since BUG-2565 (D-05, D-02) the yield phase alone turns
  `validate-digest.py`'s unavailable outcome into a refusal: a yield the validator cannot check is
  refused, never passed, with a fixed reason that names the failure, says the object was not
  checked and the fault is Harness's, and tells the child to yield once more and then stop. A
  refusal outranks an unavailable line: exit 2 or a structured deny blocks even when the same
  output also carries one. Beside a refusal the notices are not lost: omp discards
  `additionalContext` on a blocked call, so they follow the denial in the refusal reason. Failing
  the write, Bash and dispatch gates closed stays refused — one gate's bug would wedge every agent.
- **The narrow command gates fail closed, for the command they guard only.** `gh-close-gate.py`,
  `branch-create-gate.py` and `plan-sign-gate.py` decide applicability from the payload command
  with the standard library, before root resolution or any library or config load, so an unrelated
  Bash command exits 0 without meeting their dependencies; a guarded command whose gate cannot run
  — including a `harness.json` that is missing, unparseable or not a mapping, a `github:` block
  that is not a mapping, or a gate killed at the budget — is refused by name at exit 2, while a
  readable config that turns sync off still exempts it. `merge-gate.py` is the fourth narrow gate:
  it stays bootstrap-first (DEC-234), resolving its root before it reads the command, and refuses
  its own caught failures — a broken root (any command) or an internal defect at exit 2, an
  unreadable feature record by a structured deny. When a narrow gate's process cannot start or
  finish, or is killed at the budget, the extension's
  `narrowGateApplies` makes the gate's applicability call — for `merge-gate.py` a port of its
  `merge_ref`: `git merge` or `gh pr merge`, nested to depth 3, with `--abort`, `--continue` and
  `--quit` exempt — so only the matching command is refused and any other stays allowed silently.
- **Every other policy process keeps its own convention.** The helpers (registry, digest
  destination, expertise, yield and lifecycle calls) are awaited: a delayed answer is never an
  early authorization, release or injection. Past the budget each returns its existing
  non-blocking reason rather than throwing; a process that cannot start still throws, and a
  helper's empty output still means what it meant.

The five Bash gates — `gh-close-gate.py`, `branch-create-gate.py`, `bash-write-guard.py`,
`plan-sign-gate.py`, `merge-gate.py` — start together as five independent processes, each with
its own copied prologue and applicability decision (DEC-234); no classifier skips one and no
dispatcher merges them. Every outcome is collected and then read in that declared order whatever
order they finished in: the first refusal leads, every unavailable notice survives, and one gate
whose runner fails outright refuses the call without hiding a sibling's refusal or notice.

A dispatch-guard failure lets the dispatch through, visibly unavailable. Under OMP the started
child makes the authoritative claim at run start (DEC-204); a child that cannot claim refuses every
tool itself and may yield only a BLOCKED digest that names the cause and whether a retry can
succeed. The guard's pass-through is therefore never an unclaimed governed run, and that backstop is
no reason to hide the failed preflight.

**Residual gap, stated honestly:** this used a `settings.json` hook, not an *agent-frontmatter* hook.
Agent definitions are **not live-reloaded** (see below), so the frontmatter variant could not be loaded
this session. The docs assert it directly — *"Define hooks directly in the subagent's markdown file…
these hooks only run while that specific subagent is active. All hook events are supported"* — and the
blocking mechanism is now proven, so only the declaration site is unconfirmed. **On the restart
checklist, not the risk register.**

### Two incidental findings worth more than the probe

**(a) Agent definitions are NOT live-reloaded; skills and settings hooks ARE.** Creating
`.claude/agents/probe-lead.md` mid-session produced `Agent type 'probe-lead' not found`, while an edited
`settings.local.json` hook fired immediately. Operational consequence for the harness: **adding or
editing an agent requires a session restart**, so `/harness-init` and `harness-deploy` must both say so,
and any workflow that writes an agent cannot then use it in the same session.

**(b) The domain-hook error message is not actionable — a real defect in `check-domain.py`'s spec.**
Asked whether the block told it what to do differently, the probe answered:

> `ERROR_ACTIONABLE: NO` — *"out of domain" names the rejected path but never defines what the permitted
> domain is, so it gives no basis for choosing a valid alternative path.*

An agent that cannot tell what it *may* write will thrash or give up. **Fix:** `check-domain.py` must
print the agent's permitted globs alongside the rejection, e.g.
`harness: harness-frontend-dev may not write X. Permitted: web/src/**, .harness/expertise/harness-frontend-dev.md`.
Folded into task 7.

## DEC-101 — Four bin/ scripts shipped and verified; two bugs found by testing them

Built together because they share conventions and a directory. All verified against real inputs, not
just written. The Verified column is the original measurement, taken when the scripts ran as Claude
Code settings hooks with zero third-party dependencies; it is history. Today the OMP extension
`.omp/extensions/harness-hooks.ts` calls each script (DEC-202; FEAT-2397-omp-native-cleanup,
.harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml, decisions[id=D-01]).

| Script | Purpose | Verified |
|---|---|---|
| `inject-expertise.py` | Agent-start Expertise injection — the request keeps the internal `SubagentStart` label; the response is one `{"context": ...}` object the extension delivers as a hidden message | Originally: correct output for a harness agent; **emits nothing** for non-harness agents; always exits 0 so it can never block a spawn |
| `check-domain.py` | Write guardrail, request label `PreToolUse` — blocks out-of-domain writes with `exit 2` | 5/5 cases: in-domain allowed · out-of-domain blocked · own Expertise allowed (DEC-87) · shared path allowed **with a warning** · second agent's domain allowed |
| `check-state.py` | Deterministic orchestrator-invariant checker, 9 invariants at the time | Run against this repo: correctly found the two real gaps then (no BRIEF, no `settings.json`). The settings invariant was INV-9, retired with the host wiring (DEC-233) |
| `validate-digest.py` | Normative DIGEST schema validator | Catches `VERDICT: PASSED`, `severity_max: medium`, `matrix_ok: "mostly"`, `must-fix` vs `must_fix`, and `open_questions` as a count |

**Design choices worth recording:**

- **`check-domain.py` fails OPEN when the manifest is missing**, loudly. Blocking every write in a project
  that has not run `/harness-init` would be worse than not enforcing. It also fails open on an unparseable
  payload — a hook that blocks on its own parse failure breaks every write the moment the payload shape
  changes.
- **`check-state.py` exits 1, not 2.** It gates the *orchestrator*, not a tool call; the exit-2 rule
  applies only to the tool-call gates the extension runs.
- **`validate-digest.py` refuses to pass an unknown persona.** Silently accepting an unrecognized agent's
  return would defeat the point.

### Two bugs found by testing, not by writing

**1. The validator was blind to the exact defect class it exists to catch.** Its key regex was
`[a-z_][a-z0-9_]*`, which **excludes hyphens** — so a drifted key like `must-fix` was never parsed into the
seen-keys map, and the drift check never saw it. `must-fix: [thing]` returned `digest ok`. Fixed by adding
`-` to the character class. The irony is instructive: a contract validator with a silent blind spot is
exactly the failure mode it was built to prevent, and only running it revealed that.

**2. `check-domain.py`'s first draft would have blocked my own edits.** The initial probe script denied
anything outside an allowlist, which under a global settings hook applied to *every* agent including the
main session. Narrowed to an explicit deny-list before wiring it up. The lesson drawn then — a domain
hook belongs in agent frontmatter, never in `settings.json` — was overturned by DEC-110: one global
registration that ignores the main session is what shipped, and the OMP extension keeps that shape.

**This is the third and fourth time in three days that a plausible fix was wrong and only empirical
verification caught it** (after the nesting default, DEC-83, and the qa-gate state discriminator, DEC-98).
The pattern is consistent enough to state as a rule: **in this project, a fix is not done when it is
written — it is done when it has been run against an input that would expose it.**

## DEC-105 — The per-spawn baseline is ~15.3k tokens; CLAUDE.md is 31% of it, the rules 11%

Measured 2026-07-26 with a spawn-by-spawn ledger, replacing the reviewers' estimates.

**One user-facing feature = 19 spawns on the happy path, ~34 realistic:**

| Segment | Spawns |
|---|---|
| `plan-feature` | product-lead (host) · pm · eng-lead (arch review) · visual-designer (+prototype) · ui-reviewer(A) |
| `ship-feature` eng | eng-lead (host) · 2 specialist devs |
| `ship-feature` validator | validator-lead (host) · qa · code ∥ security ∥ ui |
| `ship-feature` product | product-lead (host) · pm goal-check · documentor |
| CEO briefing | all 3 leads in parallel |
| **+ 2 fix cycles** | +10 (each spawns a fresh eng run *and* validator run) |
| **+ 2 question round-trips** | +4 · **+ curation** +1 |

**10 of the 34 are lead spawns — 29% of the cost is intermediation**, and `eng-lead` alone is spawned
4×. That is DEC-71's mandatory routing, priced.

**Per-spawn baseline, before any work happens:**

| Component | Tokens | Share |
|---|---|---|
| **CLAUDE.md hierarchy** (measured 5.4KB user + 13.9KB project) | ~4,829 | **31%** |
| system prompt + tool defs | ~3,000 | 19% |
| BRIEF + PLAN + STATE | ~3,000 | 19% |
| **universal rules** (`handoff` + `expertise`) | ~1,727 | **11%** |
| injected Expertise | ~1,500 | 9% |
| role rule · `team-config.yaml` | ~1,284 | 8% |
| **total** | **~15,340** | |

**≈ 522k tokens of baseline per feature**, of which the eight rule skills are ~59k and CLAUDE.md is
~164k — **nearly 3× more expensive than everything the harness added.**

**Consequence, folded into task 14:** trimming CLAUDE.md is a larger lever than any rule optimization.
The project file is 13.9KB, mostly GSD-era — the STACK.md framework analysis and comparison tables are
*reference* material that belongs in `docs/`, not in all 34 spawns. Target ~5KB, saving ~80k/feature.
Conventions, architecture notes and the developer profile stay; agents genuinely use those.

**Two cautions.** Cutting carries a real risk — an agent silently depending on removed context fails
invisibly — so the rewrite must state what moved and where. And these are *baseline* figures only:
each spawn then accumulates working context on top, which is where the reviewers' 1.5–4M/feature
estimate comes from. Only task 3's instrumentation will replace that with measurement.

## DEC-106 — Reviewers need scoped `Write` — resolves a contradiction between SPEC §4.1 and §2.3

**Found while building the roster.** §4.1 granted reviewers `Read, Glob, Grep (+Bash)` and no `Write`,
while §2.3 simultaneously listed them as writers of `notes/review-<persona>-<runid>.md`. **A reviewer
with no `Write` cannot produce its own artifact**, which the three-part return requires (§8).

**Chose:** grant reviewers `Write`, scoped by the domain hook to exactly two paths — their namespaced
report and their own Expertise file; Expertise writes use `expertise_apply` (DEC-253).
**No `Edit` at all, and no source path in the domain.**
**Over:** returning findings inline in the DIGEST (violates "artifact is a path, never a payload"), or
having the lead write the reviewer's report (absurd — the lead has no `Bash` and did not do the review).
**Because:** it is the same shape already used for leads, whose `Write` is scoped to their run dir. The
guarantee that matters — *reviewers never mutate what they audit* — is now enforced **two ways**: no
`Edit`, and a domain containing no source path. Writing your own findings is not mutating the subject.

## DEC-107 — The 15 agents are built, and a glob bug in `check-domain.py` is fixed

**Roster complete:** 3 leads + 9 doers + 3 reviewers, all validated mechanically.

| Tier | Agents | Tools | Skills |
|---|---|---|---|
| leads | product, eng, validator | Read Glob Grep **Agent** Write · **no Edit, no Bash** | +`zero-micro-management` |
| doers | pm · visual-designer · documentor · frontend · backend · ai · data · dev-ops · qa | Read Glob Grep Edit Write Bash | + role rule |
| reviewers | code · security · ui | Read Glob Grep Bash Write(2 paths) · **no Edit** | + role rule |

**Deleted:** `harness-ceo-reviewer` (the user is the CEO), `harness-eng-reviewer` (architecture review
moved into `eng-lead`), `harness-qa-reviewer` (`qa` is now a doer that writes tests).

**Validated by script, not by eye** — 15/15 pass: frontmatter name matches filename · description
present · **color is a valid named colour** (hex is invalid) · no `memory:` field anywhere (it would
auto-enable `Write`/`Edit` and break the lead and reviewer guarantees, DEC-65) · both universal rules
preloaded · every `skills:` entry resolves to a real skill dir · tier-correct tool grants · domain hook
present and naming itself · **an entry in `team-config.yaml`**.

### The bug: every lead was blocked from its own run dir

`check-domain.py`'s `/**` handling did a literal `str.startswith` on the text before `/**`. That works
for `src/**` and fails silently for **any pattern with an earlier wildcard** — including
`features/*/runs/*-eng/**`, which is exactly the leads' domain. So all three leads were blocked from
the run bookkeeping that DEC-18 grants them `Write` for in the first place.

Fixed with a proper glob→regex translation where `**` crosses separators and `*` does not. Note
`fnmatch` cannot do this either — its `*` matches `/`, so `web/*/x` would wrongly match `web/a/b/x`.

**Verified with a 23-case regression matrix**, all passing, plus per-squad isolation (eng-lead blocked
from validator's run dir and vice versa) and per-reviewer isolation (code-reviewer blocked from
security-reviewer's report path).

**This is the fifth time in this project that a plausible implementation was wrong and only a test
found it.** The pattern is now reliable enough to plan around: write the test matrix *before* believing
the implementation.

### Model tiers

`model:` is omitted almost everywhere, which means `inherit` — the agent matches the session model. Only
`documentor` is pinned to `sonnet`, as the most mechanical role. Deliberately conservative: the measured
failure mode here is *fail-open bugs that pass their tests*, which is a capability failure, so
downgrading reviewers and devs to save tokens would trade away the thing the org exists to provide.
Revisit once task 3's instrumentation produces real cost data.

### Still required before any of these can run

**Agent definitions are not live-reloaded** (DEC-100a). A session must restart before any of the 15 is
spawnable, and the first post-restart run should confirm the one residual platform unknown: that a
`PreToolUse` hook declared in *agent frontmatter* fires. The `settings.json` variant is proven to block
with `exit 2`; the docs assert the frontmatter variant, and it is now declared on all 15.

## DEC-108 — Post-restart validation: Expertise injection WORKS, the domain hook DID NOT FIRE


First run with all 15 agents spawnable. Three results, one of them bad.

### ✅ Expertise injection works, including the hook path

Planted `CANARY-7f3a9b` in `.harness/expertise/harness-backend-dev.md`, spawned that agent, and asked it
to search its own context:

> `CANARY_IN_CONTEXT: YES` — *"- P-01: CANARY-7f3a9b — this line exists only to prove Expertise
> injection fires."*

So `SubagentStart` → `inject-expertise.py` → `additionalContext` works end to end for a **real harness
agent**, and `${CLAUDE_PROJECT_DIR}` **does** interpolate in `settings.json` hooks. DEC-64 confirmed in
production rather than by probe.

### ✅ Project agent definitions override global ones

`harness-code-reviewer` resolved to the **project** version, not the stale global: it reported `Write`
available (the old one had none), all three expected skills preloaded, first heading
`# Harness: Code Reviewer`, and no GSD in its role prompt.

### ❌ The agent-frontmatter domain hook did not fire

`harness-backend-dev` was asked to write `web/src/…` — a path the manifest assigns to
`harness-frontend-dev`. **The write succeeded with no error and no hook output.** An unconditional trace
placed as the first statement of `check-domain.py` recorded **nothing**, so the script never executed.

The script itself is correct: invoked directly with the same payload it blocks with `exit 2` and prints
the permitted globs, and a 23-case matrix passes. The failure is in **delivery, not logic.**

**Two candidates remain, and they cannot be distinguished without a restart** (frontmatter is not
live-reloaded, DEC-100a):

1. `${CLAUDE_PROJECT_DIR}` does not interpolate in *agent frontmatter* — the command path would then be
   literal, the command not found, and a not-found exit is **non-zero but not 2**, which is a
   *non-blocking* error. The write proceeds silently. This fits the evidence exactly, including the
   absent trace.
2. Agent-frontmatter `PreToolUse` does not fire for spawned subagents at all — contradicting the docs,
   which state *"hooks only run while that specific subagent is active. All hook events are supported."*

**Action taken:** all 15 hooks switched to a **relative** command path
(`.claude/skills/harness/bin/check-domain.py <agent>`), which needs no interpolation and matches the
documented example form. The trace is retained, so the next session's first spawn is decisive: trace
present → candidate 1 was the cause and it is fixed; trace still absent → candidate 2 is proven and
frontmatter hooks cannot be relied on.

### Why this does not sink the design

**DEC-85 already demoted this hook to a guardrail** and named **serialization** (SPEC §8.5) plus
`isolation: worktree` as the actual write-safety mechanism — because the `Bash` bypass makes the hook
non-load-bearing regardless of whether it fires. That call now looks less like caution and more like the
thing that saved the architecture: had the parallel-safety claim still rested on this hook, today's
result would have invalidated it.

**What is genuinely lost while the hook is down:** the cheap catch of an *accidental* out-of-domain
`Write`/`Edit`, and the actionable "here is what you may write instead" message. Both are conveniences.
The guarantee was never theirs to provide.

**Consequence for task 10:** the crew runner's `mutates_repo` serialization is now the *only* enforcement
of disjoint writes, which raises its priority from bookkeeping to safety-critical.

### Incidental: `Grep` and `Glob` are unavailable in this environment

Two agents independently reported `No such tool available: Grep` / `Glob`, with errors steering them to
Bash `grep`/`find`. **This is inherited, not a defect in the agent files** — the main session does not
have these tools either, and subagents inherit the main conversation's pool. The docs list both as
retained for background subagents, so this is environment-specific.

Left in the `tools:` lists deliberately: unresolved entries are dropped without error as long as
something resolves, so naming them costs nothing here and keeps the definitions portable to environments
that do have them.

## DEC-109 — Attempt 2 (relative path) also failed; and the propagation defect recurred a third time

**Second post-restart test, relative command path.** `harness-backend-dev` wrote into
`harness-frontend-dev`'s domain again: **succeeded, no error, no trace.** The script never executed.

| Attempt | Command form | Trace | Blocked |
|---|---|---|---|
| 1 | `${CLAUDE_PROJECT_DIR}/…/check-domain.py <agent>` | absent | no |
| 2 | `.claude/skills/harness/bin/check-domain.py <agent>` | absent | no |
| 3 | absolute path **+ a dependency-free existence probe** | *pending a restart* | — |

Attempt 2 **eliminates `${CLAUDE_PROJECT_DIR}` interpolation** as the cause. It does **not** eliminate
path resolution generally — a relative path only resolves if the hook's cwd is the project root, which is
unverified. Attempt 3 removes that variable and adds a probe that distinguishes *"hooks do not fire"* from
*"my command was wrong"*.

**The subagent diagnosed it correctly and unprompted**, flagging fail-open enforcement as a blocking
`open_question` and naming the relative-path commit as the suspect hypothesis while explicitly marking it
unverified. It also proposed a `G-02` Gotcha — *"do not treat the hook as the guard; self-police paths."*
Worth noting: it *proposed* the op rather than self-applying it, though a doer self-applies its own
Expertise ops in place and has that authority (SPEC §5.3, DEC-87).
Whether that is caution or a gap in the `harness-expertise` wording is worth watching.

### The propagation defect recurred — a third time, and my own checker missed it

BUILD.md §0b still read **"Domain-enforcement hook — VERIFIED, script shipped"** and *"blocking works"*
after DEC-108 had recorded the opposite. `check-docs.sh` did not catch it **because I never declared a
`` marker on DEC-108** — the checker enforces what it is told, and I recorded the finding
without registering the wording it invalidated.

**So the mechanism is sound and the discipline around it is not.** Two markers now declared, and the
lesson generalises: **writing a superseding decision is only half the work — declaring what it
invalidates is the other half**, and skipping the second half puts the claim right back into circulation.

This is the third recurrence (the propagation checker's own founding case, then the §0b claim, now
caught only by reading). The honest conclusion is that no amount of care substitutes for the marker
being part of writing the DEC.

## DEC-110 — Agent-frontmatter `PreToolUse` does not fire; one global identity-keyed domain gate WORKS



**Settled after three attempts.** Agent-frontmatter `PreToolUse` hooks **do not fire for spawned
subagents** in this environment:

| Attempt | Command form | Existence probe | Real trace | Blocked |
|---|---|---|---|---|
| 1 | `${CLAUDE_PROJECT_DIR}/…` | — | absent | no |
| 2 | relative path | — | absent | no |
| 3 | **absolute path + a dependency-free `touch`-style probe** | **absent** | absent | no |

Attempt 3 is decisive: a hook whose entire command was an absolute-path script with no arguments and no
dependencies **also never ran**. That eliminates interpolation, cwd, path resolution, arguments and script
errors, leaving only one explanation. **This contradicts the documentation**, which states *"hooks only run
while that specific subagent is active. All hook events are supported."*

**Fix, at the time: register in `.claude/settings.json`, take identity from the payload.** Settings
hooks demonstrably fired under Claude Code (proven earlier by `SubagentStart`), and the hook payload
carried **`agent_type`** when the caller was a subagent — so one global registration served all 15
agents and dispatched on identity. That deployment is removed with the host (DEC-233). The policy it
proved is current: one global gate keyed on identity, today the OMP extension's `tool_call` handler
calling `check-domain.py` with the runtime agent's name in the payload (DEC-202;
FEAT-2397-omp-native-cleanup, .harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml,
decisions[id=D-04]).

**Verified live** at the time, in a single probe: `harness-backend-dev` **blocked** from `web/src/**`
with the full permitted-paths message, and **allowed** into `src/**`.

Two properties this arrangement must preserve, both tested:

- **The orchestrator is never governed.** The main session legitimately writes everywhere, so the
  extension runs no domain gate for it. Without this the harness could not maintain its own state,
  and a global gate would otherwise catch every write the orchestrator makes.
- **Non-harness agents pass through** — any agent that is not a `harness-*` persona is unaffected.

The `hooks:` blocks were **stripped from all 15 agent files** as proven-dead weight; OMP agent
definitions carry no hook field.

### A second bug, found on the way and arguably worse

The script derived the project root from `pwd`, so **it failed open whenever it ran from any directory
other than the project root** — printing nothing and exiting 0, silently disabling enforcement. Since a
hook's working directory is not guaranteed, this could have made the hook a no-op even once it fired.
The fix made root resolution cwd-independent and verified it blocking correctly when invoked from
`/tmp`. That policy stands: today the root comes from `harness_boundary`'s resolver
(`HARNESS_PROJECT_DIR`, never `CLAUDE_PROJECT_DIR`), never from `pwd`.

**Note the failure shape:** the bug's effect was to *permit* rather than to error. That is the same
fail-open pattern the reviewers, the rules, and now this hook have all been written to hunt — and it
appeared in the enforcement mechanism itself.

### What is still true

`Bash` remains unguarded and all 9 doers hold it. **Serialization plus `isolation: worktree` is still the
write-safety mechanism (DEC-85); this hook is a guardrail.** What has been recovered is the cheap catch of
an *accidental* out-of-domain `Write`/`Edit` and the actionable rejection message — real value, but not the
guarantee. Task 10's `mutates_repo` serialization stays safety-critical.

## DEC-111 — STRUCK: removed Claude settings provisioning and INV-9; successor DEC-233

**Strike record under DEC-188:** this entry ruled that `/harness-init` write three Claude Code
`settings.json` entries — spawn depth, `SubagentStart` and the global `PreToolUse` domain hook — and
that `check-state.py` INV-9 verify them at every `/harness` entry. Both halves are wholly removed:
`.claude/settings.json`, its generator and INV-9 went with the Claude Code host, and the number INV-9
is retired. Nothing in the tree provisions or grades a settings file. DEC-233 is the named successor
and governs native hosting: the OMP extension calls the policy scripts, and `check-omp-port.py` grades
that wiring. The lesson the entry carried — a decision that relocates a mechanism must be followed to
every place that provisions it — stands as DEC-188's draft-time disposition check. The removed wording
remains recoverable in git history.

---

## DEC-112 — `/harness-init` is built; and an agent that *declines* a write is not evidence the hook works

Task 12 delivered: the flat skill `.claude/skills/harness-init/SKILL.md`, eight distributed templates
under `.claude/skills/harness/templates/`, and three deterministic merge scripts in `bin/`. Two of the
three survive: `merge-gitignore.py` and `upgrade-config.py`. The third, `merge-settings.py`, went with
the Claude Code host (DEC-233).

### The BRIEF-approval contradiction, resolved against the checker

The task-12 spec said two incompatible things: artifact #4 said init **never marks the brief approved**,
while interview step 3 said the goal is signed before anything runs and the first Done-when required
`check-state.py` to pass.

Run against a fixture, `check-state.py` exits **1** on a pending brief (`BRIEF.md is NOT approved — halt`)
and **0** on an approved one. So the two lines could not both hold, and the pending reading would have
shipped an onboarding step that leaves every project halted.

**Resolution: init never *self*-approves, but it does write the user's answer.** It asks with
`AskUserQuestion` and writes `## Approval` on an explicit yes. This is not a carve-out — `## Approval` is
**orchestrator-written by design** (SPEC §2.3), and pm is the tier forbidden from touching it precisely
because pm has no user channel. Init runs at the orchestrator tier and does. A deferred approval leaves
the brief pending and init says so plainly.

### Merging is a script, and the fixture found two real defects in it

At the time, `.claude/settings.json` and `.gitignore` were **merged by `merge-settings.py` /
`merge-gitignore.py`**, never hand-edited. Target projects had their own hooks — the pilot host had
five — and a hand-merge into a file you do not own is exactly where one of the three silent-failure
entries went missing. Hook presence was matched on **script basename**, not the literal command
string, so a project that registered the same hook via an absolute path was recognised rather than
duplicated. That settings merge is history (DEC-233; FEAT-2397-omp-native-cleanup,
.harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml, decisions[id=D-04]). Today
`.gitignore` is still merged by `merge-gitignore.py`, never hand-edited; it is idempotent and takes
`--check`. Hook wiring ships as the OMP extension, not as a per-project settings merge.

`upgrade-config.py` merges `harness.json` but only **reports** on `team-config.yaml`. When this was
recorded, every script in `bin/` ran with zero third-party dependencies, so there was no YAML library;
putting the manifest's `domain` globs behind a hand-rolled YAML *writer* would have placed the only
write-scope guarantee in the design behind a line-based regex. It prints the exact new entries and
exits 1.

Running it against the fixture caught two defects that reading it did not:

1. `_template`, a template-only marker, was being merged into project state and then popped — so it was
   reported as added while not being added. Now explicitly excluded.
2. `_reason` was re-imposed on a `test_kinds` entry whose `cmd` dev-ops had since verified, pasting
   *"unset — dev-ops has not run detection yet"* next to a working command. **A key's absence can itself
   be the project's decision**, so preserve-on-conflict is not sufficient — some keys must also never be
   *added*.

### The finding worth carrying forward

The first attempt at Done-when #2 spawned `harness-backend-dev` in the fixture and asked it to write
out-of-domain. It **refused** — read the manifest, cited `web/src/**` as frontend-dev's, returned
`VERDICT: BLOCKED`. That reads exactly like a pass. It is not one: the agent never issued the Write, so
**the hook never executed**. Prose in the agent definition was doing the work, and the mechanism under
test produced zero evidence about itself.

Only a probe that forced the tool call proved it — `exit 2`, the full permitted-paths message reaching
the agent, and the file absent from disk afterwards. The in-domain half was confirmed separately.

This is the DEC-108/110 lesson one level up. There, a hook that did not fire looked like a hook that
found nothing to block. Here, an agent's own obedience masked whether the guardrail existed at all.
**A well-behaved agent and a working hook are indistinguishable from the outside — so a test of the hook
must defeat the agent's good behaviour, or it is testing the prose.** The same trap applies to every
remaining guardrail claim: serialization, the qa gate, and the dirty-tree halt.

The technique that finally settled it, after two more agents also self-blocked: **an unconditional trace
as the hook's first statement**, logging `agent_type` from the payload. It answers "did this run at all"
without depending on any agent cooperating — the same instrument DEC-110 used, and the only one that
distinguishes *blocked* from *never invoked*.

### Composing the steps found three things component testing could not

The skill's own workflow was then run headless against a second fixture (steps 1–5, both interview
rounds skipped).

1. **Hooks ARE live in the session that writes them.** Traced: a `harness-dev-ops` subagent spawned
   after a mid-session `merge-settings.py` had its out-of-domain write blocked, `FIRED
   agent=harness-dev-ops` in the log. So the skill's restart warning was **overstated** — it claimed the
   harness agents are not spawnable in-session, which its own steps 4 and 8 contradict by spawning
   three. The restart is only about **agent files written during that session** (DEC-100a); hooks and
   pre-existing agents work immediately. Corrected.
2. **A denied script must be a STOP, not a detour.** With the `bin/` scripts permission-blocked, the run
   hand-replicated the `.gitignore` half, silently skipped the `settings.json` half, and **carried on
   through step 5** — ending with a scaffolded `.harness/`, a seeded manifest, and no domain enforcement
   at all. The subsequent probe write succeeded. Everything looked finished. Step 1 is now an explicit
   hard gate with a `--check` that must pass before step 2, because *a half-installed init is worse than
   a refused one* and it does not announce itself.
3. **The fresh path could recreate the falsehood the upgrade path was just fixed for.** The template
   ships `_reason: "unset — dev-ops has not run detection yet"` on every kind, and nothing told dev-ops
   to delete it when filling a `cmd`. Now stated in both the skill and the template.

Two things worked exactly as designed and are worth recording as such: dev-ops **ran** the project's
`package.json` test script, found it was `echo "1 passing"`, and refused to write a stub as `unit.cmd`;
and step 5's seeding produced fully disjoint dev domains, dropping every glob whose directory did not
exist rather than pointing it somewhere plausible.

---

## DEC-113 — Team and crew overrides live outside the tool tree, and are resolved first

Task 13. **Crew overrides live in `.harness/crews/`, not `.claude/skills/harness/crews/`.** The
skill tree is this repository's own source, rewritten by harness development itself — so an override
placed inside it is whatever the next harness change leaves behind, and nobody editing harness code
owes it a thought. The override directory is project-owned state that harness development never
edits. The precedence rule BUILD asked for ("project-local overrides global") only holds if the
override sits there. Recorded in both manifests as `paths.crew_overrides`; the runner (task 10)
resolves it first.

---

## DEC-114 — Cost instrumentation: we compute the dollars, because nothing that knows them can attribute them

Task 3. `cost_model` in the harness.json template, `bin/cost-report.py`, INV-11 in the state check,
and cost wired into `state.yaml` (§11.4), `feature.yaml` (§11.3), the crew schema (§12) and the CEO
briefing (§10.3).

### The build-vs-adopt question, answered by looking

Prompted by "is there an open source solution for this?", which was the right question to ask before
hand-rolling a cost model. Three candidates, checked rather than assumed:

| Source | Native dollars | Per-agent attribution | Infra | Retroactive |
|---|---|---|---|---|
| **Claude Code OTel** — `claude_code.cost.usage` (USD) | **yes** | **no** | needs a collector | no |
| **ccusage** (~4.8k stars, MIT, offline) | no — computes it | no (session/model/day) | npx + node | yes |
| **Transcript + our rate table** | no — computes it | **yes** (`agentType`, `spawnDepth`) | none | yes |

Two findings settled it.

**1. The transcripts carry no cost field.** A full key inventory of `usage` returns
`input_tokens`, `output_tokens`, `cache_creation{_input_tokens}`, `cache_read_input_tokens`,
`speed`, `inference_geo`, `service_tier`, `service_tier`, `iterations` — and nothing denominated in
money. So **ccusage is an estimator too**, computing from its own rate table exactly as we do. It is
not an oracle we are declining to use.

**2. OTel knows the dollars but cannot name the agent.** Its `agent.name` attribute documents that
*"Built-in agent names and agents from official-marketplace plugins appear verbatim. Other
user-defined agent names are replaced with `custom`."* All 15 harness agents are user-defined, so
every one collapses into a single `custom` bucket. `query_source` offers only `main` / `subagent` /
`auxiliary`.

**No option provides native dollars AND per-agent cost.** Per-agent is the axis DEC-99 asks us to
monitor, so computing from tokens is *forced* — the rate table is the price of the attribution, not
a shortcut around a better option. `--cross-check` runs `ccusage` when present and compares totals,
turning rate-table staleness from silent into detected; it is never a dependency (files-only rule).

### Three ways to get this wrong, all found by measuring

**Cache reads are the biggest volume and the smallest cost.** The five token classes differ by 20×
(read 0.1× base input, 5m write 1.25×, 1h write 2×, output 5×) and must never be summed. The
measured dev-ops spawn: 862,903 cache-read tokens, 88,414 write, 14,993 output, 79 input →
**$2.72** on `claude-fable-5`. Price the cache reads at base input and the same run reads as $11.35.

**The cache-write TTL split is nested.** `cache_creation_input_tokens` is the total of both TTLs;
the per-TTL breakdown is in `cache_creation.ephemeral_{5m,1h}_input_tokens`. A 1h write billed at
the 5m rate under-reports by 37%. Where the breakdown is absent we attribute to 5m and **say so** —
the total is then a declared floor, not a quiet guess.

**`speed` and `inference_geo` were nearly missed, and are a silent halving.** Both are recorded per
message. Fast mode bills Opus 5 at **$10/$50 instead of $5/$25**, and it is one `/fast` away in any
session; `inference_geo: "us"` applies 1.1× to every class. Keying spend on model alone would have
reported half the truth with nothing to indicate it. Tokens are now keyed by
`(model, speed, inference_geo)`, and an unrecognised combination — Haiku at fast speed, an unknown
geo, a model with no rate period covering the run date — is reported **UNPRICED with exit 1** rather
than priced at the standard rate. A cost gate that reports a confident wrong number is worse than
one that reports none.

### What the first real numbers say

Across the fixture's probe sessions: **$38.81, which is 78% of the $50/feature budget SC-1 uses as
its kill threshold** — for work that was not a feature at all, just onboarding probes.

More surprising: **the orchestrator's own context is ~80% of it** ($31.17 of $38.81), against $7.64
for all six subagent spawns combined. The design has been treating fan-out as the cost driver and
the thin orchestrator as cheap; on this sample the opposite holds, because the main session carries
a large cached context across every turn while subagents are short-lived. One sample from probe
traffic is not a feature run and must not be over-read — but it is a direct challenge to an
unexamined premise, and task 17 should measure it deliberately rather than assume either way.

**Budgets are bounded like cycles.** `max_cost_usd` sits beside `max_cycles` in the crew schema and
`feature.yaml`: one bounds retries, the other bounds spend, and a fix loop can stay under its cycle
cap while burning the feature budget. Exhausting either takes the same path — stop, `BLOCKED`,
escalate. `budgets.per_feature_usd` defaults to 50, because SC-1 *is* the criterion; inventing a
second number would have meant two thresholds disagreeing about the same thing.

**INV-11** makes the meter non-optional: a run with `status: complete` and no `cost:` block is a
violation, missing `cost_model.rates` is a violation, and rates unverified for over 90 days are a
warning. An unmetered run is indistinguishable from a free one.

---

## DEC-115 — GSD removal is repo-scoped; the global surface is a separate, gated task

Surfaced by a `PostToolUse:Bash` hook error — "Hook JSON output validation failed — (root): Invalid
input" — and the follow-up question of whether the offending hook could just be deleted "since we're
removing GSD anyway."

**It could not, and the premise needed correcting.** DEC-02's removal scope is *this repo* self-hosting
off GSD. All **19** items in the migration map are project-local; **zero** reference a global path, and
neither SPEC, BUILD nor DECISIONS mentions removing GSD from the machine. Meanwhile global GSD is very
much alive and serving the operator's other projects: 33 `gsd-*` agents, 282 files under
`~/.claude/get-shit-done/`, 8 hooks in global settings, the statusline, and 14 GSD-referencing lines in
the global CLAUDE.md. Removing GSD *here* implies nothing about any of that. Recorded as **task 19,
gated on task 17** — the sequencing gate that protects this repo ("never delete the running mechanism
before the replacement is proven") applies with more force globally, where the blast radius is every
project rather than one.

### The bug, and why the obvious fix was the wrong one

`gsd-context-monitor.js` v1.42.3 chose its output event name by guessing the harness from an
environment variable:

```js
hookEventName: process.env.GEMINI_API_KEY ? "AfterTool" : "PostToolUse",
```

With `GEMINI_API_KEY` set — as it was — the hook emitted `hookEventName: "AfterTool"` under Claude
Code, which is not a valid event, so the payload failed schema validation. Reproduced by running the
hook twice with only that variable differing.

**Deleting the script, as first proposed, would have made it worse:** the `settings.json` entry would
still have pointed at it, converting an occasional error on the *warning* path into a missing-command
failure on **every** `Bash|Edit|Write|MultiEdit|Agent|Task` call in every project. The fix was to
remove the settings entry and leave the file inert and restorable — `gsd-check-update.js` runs at every
SessionStart and may re-add the entry.

**And the failure was not cosmetic.** The rejected payload *was* the context warning, so the agent
never received it. A feature that appears to be running, is registered, executes without error, and
silently delivers nothing — the same fail-open class this design keeps encountering, this time in the
tooling around it rather than in it. The correct upstream fix is one line: the input payload already
carries `hook_event_name`, so `data.hook_event_name || "PostToolUse"` needs no guessing.

### Audit of the 8 remaining global hooks — the bug class is contained

Probed the way the context monitor was, plus a source read:

| Property | Finding |
|---|---|
| Harness-detection heuristic (`GEMINI_API_KEY`) | **only** in `gsd-context-monitor.js` — the one removed |
| Emit a `hookEventName` | 6 of 8 — all hardcode the value matching their registered event |
| Runtime probe (realistic payload) | 8 of 8: exit 0, no spurious stdout, no state mutation |
| Opt-in behind `hooks.community: true` | `validate-commit`, `phase-boundary`, `session-state` — inert in this repo, which sets only `context_warnings` |
| Reads `.planning/` by **relative** path | `validate-commit`, `phase-boundary`, `session-state` — cwd-dependent |

The cwd-dependence is the same defect fixed in `check-domain.py` (§0b), where deriving root from `pwd`
silently disabled enforcement from any other directory. Here it fails *closed* — an opt-in hook that
cannot find its config stays off — so it is latent fragility, not an active bug. Worth knowing before
anyone copies the pattern.

**Two method notes, both mistakes made during this audit.** A hook that is silent on a happy-path
payload proves nothing: the context monitor was silent on its first probe too, and only confessed once
its threshold was forced — so "8 of 8 clean" means clean *on the paths exercised*, not healthy. And two
hypotheses were wrong before the source settled them: `GIT_CMD_LIB` looked like an unset dependency but
is set inline one line above, and a malformed `grep -cl` (mutually exclusive flags) reported every hook
as always-on until it was re-run. Both were caught by reading the file rather than trusting the probe.

---

## DEC-116 — The crew runner works; two spec defects found only by building it

MVP step 3: the flat runner at `.claude/skills/harness-crew/SKILL.md` plus one linear crew
(`crews/smoke.yaml`), proven end-to-end. Gating, loop-back, parallel fan-out and the other three v1
crews remain (task 10 continues).

### The hierarchy assumption is no longer an assumption

Everything downstream of SPEC §10.2 rests on a lead being able to *host* a DAG rather than merely
being spawnable. Confirmed from Claude Code's own spawn records — not from any agent's self-report:

```
depth 1  harness-product-lead       Host smoke crew run
depth 2  harness-pm                 Smoke crew step: write
depth 2  harness-visual-designer    Smoke crew step: read_back
```

The lead spawned both members itself. State passed by file path — step 2 echoed step 1's three lines
character-for-character, diffed independently — no step hit a domain block, and the lead wrote a
`state.yaml` with checkpoints, per-step verdicts and DIGESTs. This matters because the failure mode
is silent: a lead with no `Agent` tool does the work itself and returns something plausible, which is
why the probe crew ships and why it asserts on a verbatim echo rather than on a verdict.

### Defect 1 — as specified, no step could write its own output

§12 said step `outputs:` are "written to the step dir" in the run dir. But the run dir belongs to the
**lead** (`features/*/runs/*-<squad>/**`); no member has write access. Probed before building:
`harness-backend-dev` writing a step output into the eng run dir → `exit 2, BLOCKED`. **The first
dispatch of any crew would have been blocked by the domain hook.**

The fix required no domain changes, because the domains were already right: every member owns a
namespaced artifact path (`notes/research-*`, `notes/review-<persona>-*`, `notes/mockups/**`,
`tests/**`, `src/**`), and cross-writes between them are correctly blocked — verified both
directions. So **§12 was the anomaly, not team-config**: step outputs resolve to the *producing
agent's own domain*, and the run dir is lead-only bookkeeping. That also preserves disjointness under
parallel fan-out, which staging everything in one shared run dir would have quietly destroyed.

### Defect 2 — the host cannot meter the run it hosts

The runner's close-out told the host to run `cost-report.py`. The first real run returned
`cost: unavailable`: leads hold `Read, Glob, Grep, Agent` and **no `Bash`** (§3.4), so they cannot
invoke it — and INV-11, added one commit earlier, fires on every lead-hosted run as a result. Two
correct guards colliding, each fine alone.

Resolved by moving cost to the tier that can do it and already owns it: the lead sets
`cost: pending_orchestrator`, and the **orchestrator** runs the report after the lead returns, having
already owned the `feature.yaml` rollup (§11.3). Same root cause disposes of timestamps — no `Bash`
means no clock, so leads write monotonic ordering markers instead of inventing wall-clock times. The
checkpoint property never needed real time: "dispatched with no matching completion" is decidable
from presence alone.

### Also corrected: the runner's own path, fifth instance of the propagation defect

§12.1 placed the runner at `.claude/skills/harness/crew/SKILL.md` — the nested layout DEC-100 proved
undiscoverable, and the same stale path already corrected once for `harness-init` (DEC-112). It is
flat: `.claude/skills/harness-crew/`. Crew *data* stays at `harness/crews/*.yaml`, which is a data
directory found by path rather than by discovery, so nesting is fine there. The crew-precedence line
was likewise still pre-DEC-113 and now names `.harness/crews/` explicitly.

**A pattern worth naming: every defect in this entry was invisible to reading and obvious to
building.** The domain block, the missing `Bash`, and the undiscoverable path were all present in a
SPEC that had been reviewed repeatedly. The probe crew exists so the next platform shift is caught
the same way.

---

## DEC-117 — Gating and parallel fan-out both work; the loop was destroying its own evidence

Task 10 continues: concrete `on_fail` semantics in the runner, plus two crews — `gate-probe`
(mechanism) and `review-team` (the first real v1 crew). Remaining: `plan-feature`, `ship-feature`,
`debug`.

**Status note (FEAT-06, 2026-08-04): the `gate-probe.yaml` team file was deleted from the repo; this
entry is retained as the historical record of loop-back semantics, which remain in force** — the
probe was a mechanism check that had already produced its evidence, and the rulings it settled
(`{{cycle}}` in the output path of anything that re-runs, `feed: [self]` delivering the report) bind
every team that loops back.

### Gating — converged in exactly one cycle

`gate-probe` is built so the producer's behaviour is a pure function of whether a review report was
injected: no report → omit the token → reviewer FAILs; report present → add it → PASS. A healthy
runner therefore takes exactly one cycle, and every other outcome names its own defect — 0 cycles
means the gate never checked, hitting `max_cycles` means `feed: [self]` is not arriving.

Ground truth from the spawn records:

```
depth 1  harness-validator-lead   Host gate-probe crew run
depth 2  harness-qa               gate-probe produce#1
depth 2  harness-code-reviewer    gate-probe gate#1          -> FAIL
depth 2  harness-qa               gate-probe produce#2 (loop-back)
depth 2  harness-code-reviewer    gate-probe gate#2          -> PASS
```

`cycles_used: 1`, per-step `cycles: 1`, `feed_path` recorded. The decisive evidence that
`feed: [self]` delivered the *report* rather than merely a path is in the artifact: the producer
quoted the reviewer's reason verbatim into the file, which it could only do by reading it.

### Parallel fan-out — verified by overlap, not by assertion

`review-team` dispatches three reviewers with no interdependencies. The lead reported "one turn";
the transcripts confirm it:

```
code-reviewer      start 03:35:59  end 03:37:48
security-reviewer  start 03:36:04  end 03:37:13
ui-reviewer        start 03:36:08  end 03:36:45
```

The last start precedes the first finish, so the windows genuinely overlap. This check matters
because **serial dispatch is invisible in the output** — the same three verdicts come back either
way, correct and three times slower, with nothing to flag it. The runner now says so explicitly:
serializing out of caution is the most expensive way to be wrong.

The panel also earned its keep on a planted diff: both reviewers found the fail-open `except` and
the token logged in plaintext, and they found two things that were *not* planted — zero real test
coverage behind a green suite, and a module tracing to no REQ. `ui-reviewer` self-scoped out in 37
seconds rather than manufacturing findings. The lead reconciled one severity up and another down
with stated reasons, and rerouted the traceability finding to an open question rather than dropping
it. Panel slice cost ≈ $16 against the crew's `max_cost_usd: 20`.

**The fan-in is not a step.** validator-lead synthesizes in its own consolidated DIGEST; adding a
fourth dispatched step to "synthesize" would be the lead paying a spawn to do its own job.

### The defect: a loop that overwrites the reason it looped

`gate` wrote to a fixed path, so the cycle-2 PASS note **overwrote the cycle-1 FAIL note**. The
record of why a cycle was spent was destroyed by the thing that resolved it, and survived only
incidentally because the producer had quoted it elsewhere.

That is worse than untidy. `cycles_used` bounds the loop (GAP-4/DEC-49) and the reviewer's report is
the evidence for each increment; without it a post-run audit sees a cycle was consumed and cannot
say why. Fixed by resolving `{{cycle}}` in the output paths of anything that re-runs, and by
correcting the §2.3 naming convention to `notes/review-<persona>-<runid>-c<cycle>.md`. The existing
domain globs already permit the suffix — verified before relying on it.

**Third consecutive increment where the defect was invisible to reading and obvious to running.**
The domain block (DEC-116), the lead's missing `Bash` (DEC-116), and now the overwritten report were
all present in a repeatedly-reviewed SPEC. The probe crews ship for that reason.

---

## DEC-118 — A build team is single-squad by construction, a lead never spawns a lead, and multi-squad lifecycles are orchestrator playbooks

Raised by a challenge to MVP step 3's `pm → backend-dev` crew under `lead: eng-lead`: the objection
was that cross-squad work should route lead-to-lead — `pm → product-lead → eng-lead → backend-dev`
— rather than one lead reaching into another squad. The instinct is right and the specific chain is
impossible, for the same reason.

**Depth was capped at 2 then, and the cap is enforced by tool withholding rather than by an error.**
A lead spawned by a lead lands at layer 2, where `Agent` is stripped, and its members would be at
layer 3 — unreachable. Confirmed
across every crew run so far: leads only ever at depth 1, members only ever at depth 2. So a lead
cannot reach another squad's lead, directly *or* through a peer lead.

The route from one lead to another squad's *lead* is through the orchestrator, the only tier that
can dispatch a second lead — the `build` run and the `validate` run are two dispatches, never one:

```
orchestrator
  ├─ eng-lead       → build members      [run 1]  ─ consolidated DIGEST up
  └─ validator-lead → readers + pm       [run 2]  ─ dispatched with run 1's review_sha
```

The catalog row for `ship-feature` states this shape — the orchestrator sequences lead-owned runs,
each with its own run dir — and §10.2 states it where the runner is read. This decision did not
invent the lead-never-spawns-a-lead rule; it propagated it to the two places that contradicted it.
The phrase it once carried, "no lead ever spawns outside its squad", was wider than the platform
fact and is retired below.

| Contradicted it | Fix |
|---|---|
| **MVP step 3** — `pm → backend-dev` under `lead: eng-lead` | Corrected in place. `pm` is Product; `eng-lead` leads Engineering. The step predates the three-squad org that **step 2 of the same list** creates |
| **`plan-feature`** — `product-lead` dispatching `eng-lead` and `ui-reviewer(A)` | `eng-lead` stays out: a lead never spawns a lead, and architecture at plan time is the `scope` reader's. `ui-reviewer` is legal as a hosted reader (below) |

**The bound as it stands.** A lead never spawns a lead — the platform fact above — which is why a
multi-squad lifecycle is an orchestrator playbook of lead-owned runs, each with its own run dir.
Squad membership binds a team's *mutating* members: `build` is eng-only. A lead may host personas of
another squad as read-only readers or as a fix member — the `plan`, `validate` and `fix` teams do
(DEC-224) — because the independence that matters is persona-level, author distinct from reviewer,
not squad-level. `ship-feature` was never one team: it is the orchestrator sequencing `build`,
`validate` and `fix` runs. `debug` is an investigation segment (DEC-139).

**`smoke` is deleted.** It was defended as a "permanent shippable health-check crew" — a framing
that conflated a real need (BUILD's Step 0 asks for a re-runnable `harness-selftest`, because the
platform auto-updates and every mechanism fails open) with the wrong container (the crew catalog is
for product-work DAGs, and the filesystem is the registry, so a probe listed there is a non-crew
anyone might run against a feature). The hierarchy it proved is recorded in DEC-116 and re-exercised
by every crew run since; the crew definition itself earned nothing further.

**The `spawns:` list is enforced, not the depth cap.** DEC-233 removed the platform depth cap this
ruling leaned on, and "a lead never spawns a lead" and "delegate to a lead, never a member" rest on
each persona's `.omp/agents/<persona>.md` `spawns:` list, as does the reviewer≠author independence
the consumer audit found. omp enforces that list natively on every spawn route — `task`, eval
`agent()` and workpool share one preflight that refuses a target absent from the dispatcher's
`spawns:` (omp 19.1.0) — and it is the sole authority: `dispatch-guard.py` keeps no second copy.
`spawns: []` is a real empty list. Main has no `spawns:` list, but a `harness-*` target is spawned
through `task` only, whoever the caller (DEC-204). `dispatch-guard.py` refuses a `name:` parameter
the way it refuses `model:` (DEC-147). The ruling — one squad per team, cross-squad leads are two
orchestrator dispatches — stands, and each lead persona says to escalate work outside its squad
to the orchestrator.

---

## DEC-119 — "team" everywhere, one artifact type per tier, and the two counters get owners

Three terminology and ownership corrections, all from the same review. Earlier decisions keep the
word "crew" as historical record; every live surface now says **team**.

### crew → team

`harness-crew/` → `harness-team/`, `skills/harness/crews/` → `teams/`, `.harness/crews/` →
`.harness/teams/`, the `crew:` digest field → `team:`, and the prose in SPEC, BUILD, the templates,
the agents and the scripts. `review-team.yaml` → `review.yaml`, since "team review-team" was
redundant once the noun changed.

### One artifact type at every tier

`SYNTHESIS.md` is deleted. It appeared in §10.4 and `harness-product-lead.md` and it invented a
second document class for something that was already a digest — which is what made the model hard to
follow. The corrected model, in the operator's words:

> members send a **digest** to leads · leads **collate and assess** their team's digests, including
> sending work back, before reporting **their team's digest** up · the orchestrator assesses across
> teams, routes questions between leads, delegates another cycle, or escalates to a briefing

So the lead's output is a **digest of digests**, written to `<run_dir>/digest.md`. There is nothing
to validate but digests, at every tier — which resolves the naming inconsistency in the validator:
`validate-digest.py` was always right, the second noun was the error.

### The validator was built and never wired in

DEC-101 built `validate-digest.py` precisely because "normative is enforced by one LLM's opinion of
parseability". It was referenced in `harness-handoff` and **nowhere in the runner**, so every digest
across three live runs was accepted by a reader finding it reasonable — the exact enforcement the
validator exists to replace. Measured cost of that gap: the `review` run satisfied **5 of 11**
required §10.4 fields, missing `members:` (which is what preserves per-worker granularity under
hierarchy) and the artifact itself. It is now invoked in the runner's collect step, and a failure
takes the existing `BLOCKED (contract violation)` path.

### The two cycle counters get explicit owners

| Counter | Lives in | Owner |
|---|---|---|
| step `cycles` | run `state.yaml` | **lead** — writes it, reports it |
| `cycles_used` / `max_total_cycles` | `feature.yaml` | **orchestrator** — increments from the lead's report |

This ratifies the operator's ruling and matches file ownership that already existed. It also fixes a
bug introduced in DEC-117: the runner told the lead to "increment `cycles_used` on the *feature*" —
a file the domain hook **blocks** it from writing, verified. Third time the same shape has appeared
(cost in DEC-116, timestamps in DEC-116, cycles here): **an instruction that assumes a capability the
tier's tool and domain grants deny.** Worth a standing check when writing any agent-facing prose —
before telling a tier to do something, confirm its grants permit it.

---

## DEC-120 — The orchestrator becomes a spawned agent; the main session becomes the user channel






**The shape changed** — `depth: 2` is no longer the harness shape.





### Why

The operator wants **several flows in flight at once**, seeing only escalations, briefings and
questions that genuinely need a decision. That is impossible while the orchestrator *is* the main
session: one session, one conversation, one orchestrator, and its context is your entire chat —
which DEC-114 measured as the dominant cost line.

Making the orchestrator a spawned agent gives each flow a fresh bounded context and lets N run
concurrently. The accepted cost is an extra round-trip: an orchestrator cannot call
`AskUserQuestion`, so every approval, question and briefing bubbles to the main session, which asks
and re-delegates. That is the existing `open_questions` → ask → `resume_from` mechanism (§2.1),
applied one tier higher — not new machinery.

```
main session — thin. user channel, nothing else.        layer 0
  ├─ harness-orchestrator (FEAT-01)                     layer 1
  │    └─ lead ── members                               layers 2, 3
  └─ harness-orchestrator (FEAT-02)                     layer 1
       └─ lead ── members                               layers 2, 3
```

### What it forces

**Depth 2 → 3 — VERIFIED, not inferred.** Members land at layer 3, and the guarantee that "workers
are always leaves" has to survive the move. Depth semantics have already changed three times across
CLI bands, so this was probed rather than reasoned about: four chained probe agents, each granted
`Agent` in frontmatter and each asked to report whether the tool was actually present, run with
`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH: "3"` on CLI 2.1.220.

```
layer 1  Agent: YES  -> spawned layer 2
layer 2  Agent: YES  -> spawned layer 3
layer 3  Agent: NO   -> chain terminated; layer 4 never ran
```

Layer 3 reported searching its full tool inventory, including the deferred pool via `ToolSearch`,
and finding no spawn tool. So the platform still enforces leaf-ness by **withholding** rather than
erroring, one layer lower than before — exactly the shape the org needs: orchestrator and lead can
delegate, members cannot.

**What this did not test:** the probe used generic agents, not the real roster. It establishes the
platform's behaviour at cap 3, not that an `orchestrator → lead → member` chain of actual harness
agents works end to end. That is the next proving run, and it belongs with the first orchestrator.

**A spawned orchestrator is governed.** `check-domain.py` exits 0 when the payload carries no
`agent_type`, on the reasoning that the main session "legitimately writes everywhere". Once the
orchestrator is `harness-orchestrator` it has an identity and needs a real domain —
`features/<FEAT>/**`, `logs/`, `notes/answers-*`. The carve-out still applies, but now it protects
the *main session*, which after this change writes almost nothing.

**Live state is per-feature.** A project-level status file would give N orchestrators N writers, so
there is none: a feature's station and approval live in its plan.yaml, its runs in its feature.json,
each with one writer per feature. The trade the operator accepted: no single file answers "what is
happening right now" — the main session lists in-flight features from features/*/feature.json, which
is cheap because the index is small.

### Entry — two doors, deliberately

Commands do not distribute (DEC-06), so both are skills.

| Door | Purpose |
|---|---|
| `/harness` | The general door. Bare = list in-flight flows and their pending questions. With a target and goal = spawn an orchestrator for it |
| `/harness-plan` · `/harness-ship` · `/harness-debug` | Verb doors. Each spawns an orchestrator preloaded with that lifecycle playbook |

Both exist because they answer different questions: the verb doors are unambiguous when you know
what you want, and `/harness` is where you go when you do not — or when you just want to know what
is running. This is also the **only** moment the main session learns its role: it has no
frontmatter, so nothing injects a playbook into it. Before this, that level was referenced six times
across SPEC and BUILD ("at every `/harness` entry") and defined nowhere — which is why all three
test runs had orchestration hand-written into the prompt.

### Not yet settled

Whether the multi-squad lifecycles (`plan-feature`, `ship-feature`, DEC-118) are playbooks the
orchestrator *reads*, or a DAG format it *executes* like a team. Deferred until one exists.

The thin layer-0 default above holds for ordinary spawned organization. Its one exception is a plan
whose every task is `execution_mode: main-session-direct`: there the main session is the feature
orchestrator — see DEC-174's 2026-10-10 amendment (#2141).

---

## DEC-121 — Every digest field is required; `[]` is how you say nothing


The validator built in DEC-101 skipped absent fields by design — *"presence is the persona's
business; shape is ours"*. Demonstrated against the real `review` run's lead digest, that meant it
caught **1 of 10** problems: the missing `artifact:`, and nothing else. `members:` — the field §10.4
calls *"what preserves `STATE.md` granularity under hierarchy"* — sailed through while the validator
printed "digest ok".

**Now every field is required.** Say nothing with an explicit `[]`, or `none` for a scalar that is
genuinely inapplicable (`branch`, `blocked_on`). Same digest now reports all ten.

The reasoning is that **absence is ambiguous and emptiness is not.** A missing `must_fix` could mean
the lead found nothing blocking or forgot to collate; `must_fix: []` asserts it looked. That
distinction matters most for `open_questions`, which is the mechanism carrying a question all the
way to the operator — silence there is indistinguishable from a dropped question.

Three corrections came with it:

- **The lead schema held 5 of §10.4's 10 fields.** `branch`, `escalations` and `sc_status` were
  absent from the validator entirely, so no amount of presence-checking would have found them.
  Completed.
- **`sc_status` is not a lead's field.** Spotted in review: everything else in the team digest is
  either universal or something the lead itself produces, while `sc_status` originates in **pm's**
  goal-check (§11.6) and merely rides up so the orchestrator can read "is this done" without opening
  member entries. It is now declared on pm at source and on the lead as a passthrough, `[]` in both
  when no goal-check ran.
- **§10.4 never listed `headline`**, yet the validator demanded it of every persona — the spec was
  looser than the thing enforcing it. Added.

`harness-handoff` said `files_touched` and `expertise_update` were "only if" fields, which directly
contradicted the rule; both now read `[]` if none. Note the tension this creates with §5's
*"most tasks teach nothing durable and should produce no update"* — that guidance is unchanged, and
the correct expression of it is now `expertise_update: []` rather than an omitted key.

**Still prose, not enforcement.** A validator nothing runs is a validator that does not exist — the
same trap DEC-119 recorded. The `SubagentStop` hook that makes it mandatory is the next step.

**Absent versus empty, stated once (moved from `harness-handoff` under FEAT-60).** An absent field is ambiguous — none found, or never looked? — and an empty one asserts you looked. The three silent misroutes the validator's docstring names (`PASSED`, `severity: medium` for `med`, `matrix_ok: "mostly"`) are why the spelling is a contract and not a style.

---


## DEC-123 — The lead verdict roll-up is computed, not trusted

SPEC 10.4 states the rule: the team verdict is the worst member verdict,
`BLOCKED > ESCALATE > FAIL > PASS`. Since BUG-2582 the rule has one exception, the plan-team reader
carve-out stated below. `ESCALATE` outranks `FAIL` deliberately — a decision only the
user can make must not be masked by a failure the team could have fixed.

That was prose, with a validator sitting next to it that could check it and did not. Verified live
before fixing: a lead digest reporting `VERDICT: PASS` with a member at `verdict: FAIL` passed the
hook. It is the same shape as the parallel-safety claim left to prose, and as DEC-110 and DEC-119,
and the most consequential digest error
available — **the orchestrator routes on `VERDICT` and never opens member entries** (SPEC 8), so a
masked `FAIL` ships.

`validate-digest.py` computes the roll-up and rejects a return that reports better than its worst
member, with one exception, the plan-team reader carve-out (BUG-2582). In a
`harness-product-lead` digest with `team: plan`, for a feature whose `feature.json` records
`mission: plan`, under a live dispatch whose mission is `plan` (offline, `feature.json` decides
alone), and carrying exactly one member entry per reader step (a skipped one counts) with the
persona `teams/plan.yaml` declares for that step, a reader member (`scope`, `should-not-exist` or
`design`) at `verdict: FAIL` ranks as `PASS` when every finding the team digest attributes to it
matches exactly one row of that feature's `plan.yaml` `panel.findings` by recomputed PF id,
carrying the same reader string; every on-disk row attributed to it is `disposition: resolved`
or, under the practicality rule (DEC-260), open with both the row and the team digest's current
finding with its id discounted at a non-gating severity; and the team's `must_fix` is empty. An
open row that is not so discounted, a discounted row whose current finding is omitted or not
discounted, a non-empty team `must_fix`, an absent, mismatched, unattributable or ambiguous
finding, a malformed panel row, a missing, duplicated or mislabelled reader step, a non-plan
dispatch, an unloadable plan, `ESCALATE` or `BLOCKED`, and every other team or mission keep
worst-wins.
Reporting **worse** stays legal: a lead may know something its members could not see.
Every member that ran therefore needs its own `verdict:`. Only the optional external
`fable-advisor` may instead record `status: skipped`, its persona, and the host reason; a skip
makes no claim about unperformed work and is excluded from worst-wins. At least one member must
have run before a lead verdict can be trusted.

**This is the only part of collation that is arithmetic.** Dedupe across overlapping reviewers,
resolving contradictions, deciding what is blocking, and sending weak work back are judgement, stay
prose, and should not be mechanized.

### The format was unwritable, which is how this surfaced

Making the digest a hard gate (DEC-122) exposed that **both** normative templates — SPEC 10.4's and
the runner's — were rejected by the validator that enforces them. Five defects:

| | |
|---|---|
| `\s*` after the colon matched newlines | `members:` swallowed its own first block line and parsed as a string |
| Keys harvested at every depth | a `must_fix:` nested in one member entry satisfied the top-level roll-up — a false pass on the field the lead digest exists to carry |
| Inline `#` comments parsed as value text | and both templates annotate themselves, so agents copy the comments |
| SPEC packed `team`/`steps_run`/`cycles_used` on one line | not YAML; two required fields vanished silently |
| SPEC omitted `files_touched` | universal per SPEC 8, required of leads too |

Adds `bin/test-validate-digest.py`, 16 cases. Worth having because this validator can now block any
agent in any project: a false negative accepts a malformed digest, a false positive wedges a working
agent, and **both were live**. Neither was noticed because each was only ever exercised by the
example that happened to pass — the same reason DEC-112's false pass went unnoticed.

Both templates are now verified rather than read: extracted from the source files, placeholders
filled, run through the validator. Flipping SPEC's own example to `PASS` gets it blocked.

**Why the roll-up is the lead's one irreplaceable act (moved from `harness-team` under FEAT-60).** A stapled digest means the orchestrator paid the lead's spawn for nothing; a merge that leaves three copies of one root cause spends three fix cycles on one problem; and reporting weak work up with a note is zero-micro-management's failure from the other side. The digest-file hook is the backstop, not the rule.

**Amended by BUG-2582 (2026-11-27):** the plan-team reader carve-out above. Plan readers return
`FAIL` to carry findings that pm's `apply` resolves in the same run, so worst-wins had made a ready
plan indistinguishable from a failed one. Refs: DEC-228, DEC-229.

---

## DEC-124 — Lead collation is proven; the run disproved three things we believed

First time any lead has actually conducted a team: `validator-lead` ran the `review` panel against
a pinned SHA range of this repo's own validator work. **Collation works**, and it produced the thing
a lead exists for — a cross-cutting conclusion no single reviewer had. `code-reviewer` filed "`--hook`
has zero test coverage" as one of fifteen `low`s; the lead re-read the low tier, recognised it as the
**common cause** of the panel's blocking findings, and made it the headline.

Verified from Claude Code's spawn records and from disk, not from the lead's account:

| Claim | Result |
|---|---|
| Lead opens its own run dir, members cannot | ✅ `state.yaml` + `digest.md` in the run dir; all three member artifacts in `notes/` |
| Three members collected and assessed | ✅ merged, ranked, dismissals recorded with reasons |
| Roll-up correct | ✅ `FAIL` over `FAIL`/`PASS`/`PASS` |
| Return satisfies the contract | ✅ hook-enforced at source |
| A reviewer may honestly scope out | ✅ `ui-reviewer` returned PASS with zero findings |

### Three things the run disproved

**1. The lead's own report of its behaviour was false.** It stated "three reviewers dispatched in a
single message (one turn, parallel)". The spawn records show **three separate turns**, 16s and 8s
apart. This is DEC-112's lesson recurring: an agent's account of what it did is not evidence.

**2. But the runner's rationale for that rule is also wrong.** Measuring actual overlap, the three
reviewers ran **concurrently anyway** — last start 24s, first finish 143s — because Claude Code
backgrounds subagents. The runner says single-message dispatch is required "or they run one after
another and the fan-out is lost." That is false as stated. Single-message dispatch remains preferable
because it does not depend on backgrounding behaviour, but the stated reason has to be corrected
rather than repeated.

**3. `<run>/digest.md` is prose, not the contract block.** SPEC 10.4 says the artifact is "same shape
as this block". The lead wrote an excellent human-readable report instead. The **return** carried the
block and the hook checked it; the artifact was never validated by anything. Either SPEC or practice
must move — recorded as open.

### The panel found real defects in DEC-123's own code, all reproduced independently

DEC-123 claimed the roll-up is "computed, not trusted". True only for canonical input:

| Defect | Status |
|---|---|
| `severity_max: [high, low]` → `TypeError` → exit 1 → **only exit 2 blocks, so the gate is disabled** | reproduced; fail-open |
| Quoted `"verdict: PASS on retry"` earlier in a member entry wins the first-match regex | reproduced; masked FAIL ships |
| Multi-line inline `members: [` … `]` parses to `[]`, so the roll-up silently has nothing to check | reproduced |
| `members: []` with `steps_run: 3` — no cross-check | reproduced |
| **`--hook` mode has zero test coverage** — all 16 cases invoke CLI mode | confirmed; the common cause |

A 16/16-green suite that never exercises the only mandatory mode is the same shape as DEC-119.

### Q1 answered by evidence, not preference

The reviewer asked whether to take a real YAML dependency rather than keep hardening a hand-rolled
subset, flagging it as a constraint question. **`python3 -c "import yaml"` fails on this machine.** A
YAML dependency would break the harness on its own development host, so the files-only constraint is
load-bearing rather than stylistic. Harden the parser.

**Two clauses the lead skill now states in one line each (FEAT-60).** Re-rank `low`/`info` against what the project does next: an inert `info` intersecting the next task outranks a `med` that does not, and the lead is the only tier that sees priority — the instance above (the low re-read as the common cause) is the general rule. And do not serialize dispatch out of caution: serial dispatch returns the same verdicts at several times the wall-clock and nothing surfaces it; §2 above shows Claude Code backgrounds subagents anyway, so single-message dispatch is preferred because it does not depend on that.


---

## DEC-125 — Nobody was told to create the Expertise file, so nobody ever did

13 of 15 `.harness/expertise/<agent>.md` files did not exist. BUILD task 8 had recorded the symptom
— "`inject-expertise.py` injects nothing on almost every spawn" — as an Expertise *governance* gap.
It is not. It is one missing sentence.

**The loop was closed:** the file is absent → the hook injects nothing and raises nothing (correct,
by design — a new agent legitimately has none) → the agent sees no Expertise block → the
`harness-expertise` rule only ever described how to **update** a file it opened by asserting "your
Expertise file is **already in your context**" → the agent has nothing to update and no instruction
to create → it does nothing → the file stays absent. Forever. Every agent behaved correctly at every
step.

The two files that existed came from agents improvising past the gap, which is why the failure was
invisible: it looked like adoption starting slowly rather than a mechanism that could never start.

### The diagnosis this replaces, and why that one was wrong

The first diagnosis was that leads have no writer: SPEC 5.3 routes lead and reviewer
`expertise_update` ops to "the orchestrator, which applies it verbatim — a scribe, not an editor",
and `harness-orchestrator` does not exist (task 14). Real, but **not the cause** — **8 of the 9
doers were also missing their file**, and doers hold `Write`, self-apply, and depend on no
orchestrator. A cause that cannot explain two thirds of the instances is not the cause. The simplest
explanation that covers all 13 is that nothing ever said "create it".

**Two genuine defects surfaced on the way and are recorded, not fixed here:**

1. **SPEC 5.3's capability table is factually false.** It splits on "3 leads + 3 reviewers (no
   `Write`/`Edit`)". All six hold `Write` — leads need it for `state.yaml` and `digest.md`,
   reviewers for their findings artifacts. What they lack is `Edit`. `team-config.yaml` already
   grants each `upsert: true` on its own Expertise file, so the manifest and the spec disagree, and
   the manifest is right.
2. **The scribe route therefore has no reason to exist** and points at an agent that does not.
   Leads and reviewers can write their own file, scoped by the domain hook to that one path.

### The fix

Under a distillation dispatch, absence of the injected block means the agent is the first writer:
`expertise_apply` creates its own feature-tree file from the skeleton and applies accepted ops
through the existing merge core (DEC-253). The former read-modify-write prescription is
measured unsafe: writing from new entries alone silently deletes earlier learning.

An earlier attempt at this made it worse: it correctly told agents the block may be absent and then
concluded "you have none — proceed without it and do not go looking for it", which states the
deadlock as policy.


### DEC-125 addendum — the first fix failed, and the reason is the interesting part

Adding "create it if absent" to the top of the rule **did not work.** Retested with `harness-qa`,
which had no Expertise file, a genuine durable lesson, and `.harness/expertise/harness-qa.md`
already granted in its `domain`. It emitted a well-formed `expertise_update` op and **wrote
nothing.**

The instruction to apply it was already there — *"if you hold `Write`, apply your own ops in
place"* — one clause, at the bottom, inside a paragraph about section caps. Above it sat a whole
section headed **"How to propose an update."** The agent did what the dominant framing said. It
proposed.

**Emitting the op feels like completing the task**, because the op is structured, visible, and lands
in the DIGEST where work gets reported. Nothing about that experience signals that the file is
untouched.

Fixed by restructuring rather than by adding more words: the section is now "How to record an
update — **TWO steps, not one**", opening with *the op in your DIGEST is a receipt, not a delivery
mechanism*, and a table stating who writes versus who only reports. Retested with `harness-dev-ops`
from a clean slate: file created with the right skeleton, two real entries with stable IDs, ops also
reported. Both steps.

The general lesson, which is not about Expertise: **a correct instruction placed under a heading that
frames the task differently will lose to the heading.** Burying the operative step at the end of a
section named for the other option is the same defect as prose guarding a safety claim —
it reads as covered and is not.

### DEC-124 addendum — `digest.md` is prose; the return is the contract

Resolved by the user. SPEC 10.4 said the artifact was "same shape as this block"; the live lead wrote
a prose report instead, and the prose was the better artifact.

**Two readers, two forms.** The return is the machine channel — the orchestrator routes on
`VERDICT` + `DIGEST`, never opens the artifact (SPEC 8), and the `SubagentStop` hook validates the
return at source. `<run_dir>/digest.md` is what a human opens. Requiring the block in the file as
well would put every field in two places with nothing checking the second copy, which is the drift
this project keeps paying for.


---

## DEC-126 — Canonical persona schemas own the live return shape; examples are not contracts

Each of the sixteen runtime Harness personas has one closed JSON Schema under
`.claude/skills/harness/schemas/digest/`; shared definitions live in `common.json` and are
reached by external references. The files own field names, types, enums, required sets, nested
entry shapes and `additionalProperties: false`. `digest_schema.py` validates the same files in
Python, and since BUG-2565 `digest_projection.py` projects them into the provider schema that
`gen-agent-output.py` writes into each harness agent's frontmatter and `check-omp-port.py`
drift-checks (D-01). There is no second hand-authored field table.

Agent and skill prose carries a schema pointer and may carry one complete YieldTool example so a
reader can see how to call the tool. That example is explanatory: no validator parses it, no
template is echoed into a return, and agreement is obtained by loading the schema rather than by
comparing prose blocks. A schema change therefore updates its canonical JSON file and every real
consumer, not a grouped Markdown template.

## DEC-127 — The digest gate's own defects, found by a live review panel, are fixed — and enforcement's real shape is now written down

DEC-123 claimed the roll-up guard was "computed, not trusted." A review panel (DEC-124) proved that
true only for canonical input, and traced the common cause: `--hook` — the only mode DEC-122 makes
mandatory — had zero test coverage in a suite that reported 16/16 green. This is the fourth time this
project has learned that a green suite exercising the wrong surface is indistinguishable from no
suite (DEC-101, DEC-110, DEC-119, DEC-124's own re-statement of the shape).

### Fixed, following the panel's fix order exactly

1. **F1 — the roll-up guard, hardened, not rewritten.** Q1 was answered by DEC-124 before this task
   started: `python3 -c "import yaml"` fails on this repo's own host, so the files-only constraint
   (CLAUDE.md) is load-bearing, not stylistic. The parser was hardened instead of replaced with a
   real dependency:
   - Member-entry verdicts are looked up by **key** (`parse_member_entry` + `top_level_colon`), never
     matched as `verdict:` text anywhere in the entry — closes the quote-blind first-match repro,
     where a quoted headline containing the literal text `"verdict: PASS on retry"` won a bare regex
     search before the entry's real (failing) verdict was ever read.
   - `parse_digest` now follows an inline value's unclosed brackets/braces **across lines** instead
     of truncating at the first — closes the multi-line `members: [` repro, which used to silently
     parse to `[]` and made the roll-up guard's `isinstance(..., list)` gate pass over nothing.
   - `split_items` only opens a quote when it starts a token (the preceding character is a delimiter,
     bracket, or whitespace) — closes the unbalanced-apostrophe repro, where a mid-word `'` (e.g.
     `didn't`) used to open an unterminated quote and fuse the rest of the list into one entry.
   - New cross-check: `members: []` beside `steps_run > 0` is now a violation (SPEC 10.4: members is
     NOT optional) — closes the fourth repro, which had no check linking the two fields at all.
   - An inline value whose brackets never balance is a new sentinel (`_UNPARSED`), reported as a
     violation — never silently coerced to an empty list, which was the failure shape underneath
     three of the four repros.
2. **The fail-open crash.** `severity_max: [low, med]` (a list) against a set-typed schema field
   raised an uncaught `TypeError` inside `validate()`; in `--hook` mode that meant exit 1, and only
   exit 2 blocks (DEC-100/DEC-122) — so the digest shipped completely unvalidated with no signal.
   Guarded the membership test on `isinstance(val, list)` (reported as a real violation, not skipped),
   and wrapped `hook_mode()`'s `validate()` call so an own exception still returns 0 with DEC-100's
   unavailable line, matching `check-domain.py`'s precedent. That was fail open on our own bug;
   since BUG-2565 the yield carrying it is refused, never passed, so the agent is told nothing was
   checked and cannot complete unchecked.
3. **Hook-mode test coverage, landed with 1–2, not after.** `test-validate-digest.py` gained a
   `--hook` runner that asserts the **exact** exit code (2 reject / 1 crash / 0 pass are three
   different outcomes — asserting "nonzero == rejected" would let the fail-open crash masquerade as a
   correct rejection, reproducing the exact blind spot this task exists to close) and matches
   rejection text on **stderr** (hook mode writes there, not stdout). The original nine hook cases
   covered all five repros plus three pass-throughs of the time (non-harness `agent_type`,
   `stop_hook_active`, empty `last_assistant_message`), each verified to fail against a saved pre-fix
   copy of the validator and pass against the fixed one. The `stop_hook_active` pass-through is
   deleted: a yield carrying the field is validated like any other (FEAT-2397-omp-native-cleanup,
   .harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml, decisions[id=D-04]).
4. **Docs corrected last**, after the fixes changed what is true:
   - `harness-team/SKILL.md` §e stopped claiming "a member that returned to you at all has already
     been held to the schema: every field present" — false for every one of the panel's repros. It
     named the hook's pass-throughs of the time as the boundary of what was checked and told a lead
     not to skip reading a return just because it survived the hook. That section has since been
     rewritten around the yield contract (DEC-237).
   - `SPEC.md` §8.3's "the agent must fix it before it can finish" was corrected then to "exactly one
     rejection deep", because under Claude Code `stop_hook_active` accepted an identical malformed
     digest on the second stop. That limit is gone: the OMP yield path validates **every** yield, so a
     retry gets no bypass and an agent cannot finish on a malformed digest by repeating it.

### Also fixed (the panel's "fold into the next touch of the file" list)

F4 (`DIGEST:` with a trailing comment — SPEC's own template writes it that way), F5 (standard YAML
block-mapping member entries spanning lines — legal YAML, and SPEC 10.4's own `escalations` example
is written that way), F6 (absent `agent_type` is now loud on stderr, distinguishable from a present
non-harness value which stays silent), F7 (`headline` must be at the DIGEST block's own level, read
from the parsed map — not matched anywhere in the text at any depth), F12 (`str`-typed fields now
have a real type branch; a bare NULLABLE key with nothing under it no longer silently becomes `[]`
where DEC-121 requires the literal `none`), F13 (the `open_questions`-is-a-count check now reads the
parsed top-level value, not a whole-text regex that could false-positive on a nested field of the
same name), F11 (the enum near-miss test now asserts the actual hint text, not a substring that
happens to be vacuously present regardless of whether the hint exists), F14 (CLI mode no longer
crashes with `UnicodeEncodeError` under `LC_ALL=C` — stdout reconfigured to `backslashreplace`,
matching stderr), F15 (the drift-spelling check now iterates the full field set — schema plus
`UNIVERSAL` — not schema alone).

**F10 (duplicate `files_touched:` key in the harness-team template) is found, not fixed.** It still
passes because the hand-rolled parser is last-wins on a repeated key. Not on this task's fold-in
list, and the panel filed it non-blocking; left for the next touch, now backed by the template-
extraction test below that would need a positive assertion updated if it's ever fixed.

**The template-extraction test now exists.** DEC-123 claimed both normative templates were
"extracted from the source files, run through the validator" with no such test on disk. One now
reads SPEC §10.4 and harness-team "Reporting up" directly from their files, fills each `<placeholder>`
mechanically, and runs the result through the validator as a lead digest. Both pass.

### `harness-orchestrator` added to `SCHEMAS`/`ALIAS`, ahead of its own BUILD task

BUILD task 14 (writing `.claude/agents/harness-orchestrator.md`) is running in parallel with this
one. The schema here is the **reconciled** one from that work, not derived independently from SPEC
§10.3/§11.3 (SPEC defines a *briefing artifact* — `.harness/notes/ship-review-<FEAT>-<runid>.md` —
for the orchestrator, not a digest block, so there was nothing to derive without coordinating):

```
"orchestrator": {"feature": str,
                  "status": {"in_progress", "in_review", "shipped", "blocked", "awaiting_user"},
                  "runs": list, "cycles_used": int, "cost_usd": str, "briefing": str}
```

`briefing` is NULLABLE (`none` except when a briefing was written, in which case it is the path).
`cost_usd` is `str`, not numeric — it carries values like `"12.83"` from `cost-report.py` and
`"pending"` mid-run. These are exactly the fields the **main session** routes on when the
orchestrator returns: `status` decides relay-to-user vs. done, `runs`/`cycles_used`/`cost_usd` are
the budget accounting it logs, `briefing` is the path it presents. Everything else about a feature's
execution stays on disk in `feature.yaml` (§11.3), never in the digest.

**Consequence recorded, not silently accepted:** adding `harness-orchestrator` to `SCHEMAS` means the
hook starts governing an agent whose definition file does not exist on disk yet — BUILD task 14 must
land a `harness-orchestrator` that actually emits this shape, or every orchestrator digest is
rejected the moment task 14's agent starts returning.

### Evidence

`test-validate-digest.py`: 16 pre-existing CLI cases unchanged and green; 9 new CLI cases for the
fold-ins; 9 hook-mode cases (5 repros + 3 pass-throughs + F6); 2 template-extraction cases — 36 total,
all green. Every new case verified against a saved pre-fix copy of the validator
(`VALIDATE_DIGEST_BIN` env override): all fail there except the three pass-through cases, which were
never broken and are asserted unchanged. `check-docs.sh` exits 0 after the doc corrections above.

**Amended by the skills optimization pass (2026-09-18) — three more prose rules become computed
checks, not a new mechanism.** The consumer audit found the reviewer's hand-edit reconciliation
and qa's five kind states stated in skills with nothing behind them. `validate-digest.py` now, on
a code review with a PASS or FAIL verdict, computes `human_commits_in_scope` from
`[harness:human]` commits in the canonical range and refuses a digest whose list disagrees
(omitted counts as empty), and refuses any verdict over modified tracked files outside
`.harness/` — BLOCKED is the honest return there. On a qa return carrying `kinds:`, `state`
must be one of `satisfied | missing | not_applicable | locally_run | misconfigured`;
`misconfigured` is refused under PASS or FAIL, `not_applicable` is refused for a kind
`harness.json` does not exclude, `satisfied` for a kind with no `cmd`, and an undeclared kind
outright. All three say nothing when git or the policy cannot be read — the grade enforcement
already refuses that checkout with its own repair. `tests/integration/test-validate-digest-shadows.py`.

**Amended again, same pass — five more computed checks.** A dev or dev-ops `task_verify: pass`
requires the receipt its `artifact:` names to exist and to carry the task's `verify:` verbatim
from `plan.yaml`. A code review with a PASS or FAIL: every BRIEF SC marked `verify: inspection`
must be cited in the review artifact on a line naming the SC and a `file:line`; `findings` must be
ranked by severity, highest first; a `grade_2` claim's `grade_2_reasons` must name each function
`code_grade.classify` grades 2 over the canonical range. A qa `FAIL` with `suite: pass`,
`matrix_ok: true` and `failures: 0` is refused — a test-first violation is a finding, never a
verdict. `harness-code-risk-grading` is cited, not edited. Dropped from the same list: requiring
`## Principles applied` in receipts (code-review already rules an absent section is not a finding).

**Corrected 2026-09-28 (probe P59).** The unearned-FAIL refusal contradicted SC-17: a green suite
with an empty `fail_first` is told to "return FAIL", and the refusal then rejected that FAIL — qa had
no truthful return and escalated, the DEC-173 shape exactly. The refusal now requires `fail_first`
to be non-empty; an empty one beside a green suite is itself the failed gate. **Known residual:** the
exemption keys on empty-versus-non-empty, while SC-17 demands evidence per automated SC; two automated
SCs with evidence for one and a green suite is a FAIL the validator still refuses. Closing it needs
per-SC counting against BRIEF, which no check does yet.

**Amended 2026-09-28 — the matrix floor is computed.** `matrix_ok: true` on a qa PASS was a bare
claim: nothing compared the kinds reported against what `test_matrix.<change_type>.always` requires
for the plan's tasks. The validator now derives that floor (started tasks only; kinds `harness.json`
excludes dropped; the `when:` half stays qa's judgement per DEC-212) and refuses a PASS whose
`kinds:` does not report each floor kind `satisfied` — or omits `kinds:` altogether when a floor
exists. A FAIL that reports the gap is unaffected.

---

## DEC-128 — The orchestrator exists: agent, playbook, and three doors

Task 14's core, built while task 22 hardens the validator in a parallel worktree.

**`.claude/agents/harness-orchestrator.md`** — the sixteenth agent. Layer 1, one per in-flight
feature, `tools: [Read, Glob, Grep, Agent, Write, Bash]`. `Bash` because SPEC §11.3/INV-11 make it
the tier that runs `cost-report.py` — the leads cannot (DEC-116). It preloads the `harness` skill,
so the playbook arrives at spawn the same way the leads get `harness-team` (the DEC-126 mechanism,
proven by the preload probe).

**`.claude/skills/harness/SKILL.md`** — the GSD-era router stub (`.planning/`, `agent_skills`,
`<files_to_read>`, a lifecycle table owned by GSD) replaced by the orchestrator playbook: the §10.1
loop, the routing table for lead returns, both budgets with the exhaustion sequence, the question
round-trip's middle leg, and the §10.3 briefing procedure.

**Three doors, relay protocol central.** `/harness` carries the whole main-session protocol —
gate on `check-state.py`, approvals, background spawn, the status-routed relay table, `logs/`
appends. `/harness-plan` and `/harness-ship` are thin: read `/harness`, apply a mission and a
terminus (one PLAN+prototype approval; the CEO briefing). Same 2+-agents-share-one-copy rule as
DEC-126. `/harness-debug` deliberately does not exist — debugging is on-demand, not a stage.

**The orchestrator digest schema** (`feature, status, runs, cycles_used, cost_usd, briefing` +
universals) was defined here and sent to the task-22 agent mid-run, so the validator and the agent
file land matching. `briefing` is nullable; `cost_usd` is a string because it carries "pending".

**Unproven, stated plainly:** no flow has run through these files yet. The round-trip's
orchestrator half and the doors' relay loop are specified, not demonstrated — proving them is what
task 17's pilot-host run (and a smoke flow before it) is for. CLAUDE.md size (DEC-105) remains open
under task 14.

---

## DEC-129 — Feature docs live in the feature's folder; BRIEF states the Problem before the Goal

The first smoke flow wrote `.harness/BRIEF.md` and `.harness/PLAN.md` at the root — where a second
feature would overwrite them. The user's call: **a folder named for the feature holds generically
named files**, not derived filenames at the root. `BRIEF.md`, `plan.yaml` (legacy `PLAN.md`) and
`DESIGN.md` join `feature.json` in `.harness/features/<FEAT>/` — one dir is one feature's whole world,
templates stay generic, and the namespace already existed (DEC-120). The directory holds no status
file: live state is the plan.yaml station and approval, the feature.json runs and the latest
accepted run digest's open_questions; a second copy drifted from them and was retired. The latest
accepted run digest is runs/<run-id>/digest.md of the last feature.json runs entry that is closed
(its verdict is not PENDING) and not refused (it carries no refusal mapping and no legacy
return_disposition: refused); a BLOCKED verdict without either marker is accepted. When no entry
qualifies, no digest has been accepted: record that as none accepted, never as an accepted digest
with no open questions. "Decisions" needs no file:
`D-NN` is PLAN's `## Decisions` section. `notes/` keeps its FEAT-in-filename convention because runs
prune while notes persist — and it is now **enforced by domain glob** (`research-FEAT-*.md`), since
the smoke's pm promptly wrote `research-verdict-shadowing.md` with no id.

Onboarding's signal moves accordingly: not "BRIEF.md exists" (a fresh project has zero features)
but `harness.json` + `team-config.yaml` exist. INV-1, INV-3 and INV-4 are per-feature, and INV-4
accepts both task formats after the smoke showed heading-style tasks made it silently vacuous — plus a
guard: T-NN ids present but none parsing is itself a violation, so a third format cannot re-open
the hole.

Also per the user: **`## Problem` precedes `## Goal` in every BRIEF.** What hurts, observed, before
what to build — a brief that cannot state the problem without naming the solution is a solution
looking for a problem, and the goal-check has nothing to anchor against.



---

## DEC-130 — Feature notes live in the feature's folder; the path is the id

DEC-129 stopped halfway: it moved BRIEF/PLAN/DESIGN into `features/<FEAT>/` but left feature notes
flat under `.harness/notes/` with the FEAT id encoded in filenames, enforced by glob. The user's
observation: centralize per feature. `features/<FEAT>/notes/` now holds research, reviews, qa
assessments, answers, ship-review, uat, mockups and prototypes. The filename convention and its
glob enforcement retire — **a directory cannot forget its feature id the way a filename did on
pm's first outing.** Retiring a feature is now one directory. `.harness/notes/` holds
project-scoped artifacts (cross-feature research, docs sweeps) and pre-feature intake notes a
feature claims through `feature.json` `project_notes`; all of it is local, never committed
(DEC-263), and pm keeps a project-level research glob for that.

Also closed on the way: the template manifest never had qa's notes grant at all — live/template
drift caught by asserting every substitution rather than replacing blind (the DEC-129 sweep's own
failure, not repeated).



---

## DEC-131 — Interrupting a parent's spawn does not kill the child; its orphaned run is local disk no gate reads

Platform behaviour, observed live on the FEAT-02 rerun: the orchestrator's product-lead dispatch
returned `[Request interrupted by user for tool use]` — a permission prompt on the nested spawn —
and the orchestrator correctly returned `BLOCKED`, reporting `runs: []`, zero cost, exactly what it
saw. **But the child had already launched and ran on as an orphan**: product-lead → pm completed
BRIEF, PLAN and the research note minutes after the orchestrator died, and the lead's collation was
cut off mid-run (`state.yaml` `status: running`, no `digest.md` — checkpoint-before-dispatch made
the half-state provably in-flight, as designed).

Consequences, each recorded where it acts:

- **The work survives and the money is not wasted** — a resume reconciles rather than redoes.
- **Disk can hold a run no orchestrator records.** An orphaned run directory absent from
  `feature.json` is local working disk (DEC-263): no CI gate reads it, and a resume reconciles it
  from disk.
- The rerun's actual targets all passed: pm produced the DEC-129/130 layout **first try, zero
  domain rejections** — instructed, not rejection-taught — with `## Problem` preceding `## Goal`.

---

## DEC-132 — Success criteria are authored by pm; the spawn prompt carries goal constraints, not SC text

The user noticed the FEAT-02 mission prompt handing pm finished SCs ("may refine wording, not
weaken"). Provenance: the main session wrote them at the door; the orchestrator relayed faithfully.
That reduces pm to a transcriber of criteria and forecloses the derivation — outcome plus `verify:`
method — that is the role's actual product work, checked by the user's signature (harness-brief).

The legitimate form of the same impulse: the CEO may mandate outcomes. Those enter the prompt as
**goal constraints** pm must honor while authoring SC-NN; wording, numbering and verify methods stay
pm's. Recorded at the door (`/harness` step 3), which is where the defect occurred. That pm added
SC-3 unprompted on the first run shows the authorship instinct survives even a bad prompt — the fix
is to stop suppressing it. Adding criteria beyond the user's is **expected**, not merely permitted:
the user states what done must include, and pm's job includes what done also requires that nobody
said. SCs that merely restate the user's list are under-delivery, and the signature is where the
user prunes over-reach — the gate working, not a reason to hold back.

---

## DEC-133 — Feature ids carry a slug: `FEAT-NN-<kebab-slug>`

Per the user: `FEAT-01`, `FEAT-02` say nothing useful in a directory listing, a log line, or a
briefing. The id becomes `FEAT-NN-<kebab-slug>` (`FEAT-02-verdict-shadowing`) — the number stays
the stable join key, the slug carries the meaning. pm coins the slug at BRIEF time, 2–4 words from
the goal; **immutable once created**, since every recorded reference breaks on rename. No machinery
changes: globs are `features/*/…` and the team YAML's `{{feat}}` is opaque. The two pre-existing
bare-number dirs stay as history — FEAT-02's ship flow was live under that name when this landed.

---

## DEC-134 — Cost budget is informational; cycles stay hard. And every agent pins its model

Per the user, after the first live ship flow BLOCKED at ~$49 of a $40 budget with every gate green
and one $5 step remaining: **crossing `max_cost_usd` never stops work.** It is a visibility
threshold — actual-vs-budget rides every orchestrator return and every briefing, a crossing is
flagged in the headline, wild divergence (multiples, not percents) raises a non-blocking question.
The blocking version protected nothing and cost a goal-check. `max_total_cycles` **stays hard**:
runaway fix loops have no natural end, which is a different failure class than expensive-but-
converging work. (The user said "budget"; scoping it to the cost budget is the recorded reading.)

**Models pinned in frontmatter:** judgment tier — the 3 leads, pm, visual-designer, and the
orchestrator — `model: opus`; the other 10 members `model: sonnet`. The orchestrator was not in the
user's enumeration; grouping it with the judgment tier is the recorded assumption. Context: the
overrun's root cause was every agent inheriting the session's fable-tier model (~$20/lead-run);
pinning makes per-role cost a design property instead of an accident of who spawned the session.


---

## DEC-135 — CLAUDE.md cut 79%: the per-spawn tax was mostly a stale artifact

DEC-105 measured CLAUDE.md at ~164k tokens per feature — ~3.7k tokens read by every one of a
feature's ~44 spawns. Eleven of its fifteen kilobytes were the April 2026 GSD-era stack analysis:
not merely oversized but **false** since self-hosting — it described GSD as the backbone, tables of
`agent_skills` mechanics, a `<files_to_read>` convention, none of which exist. Every agent paid to
read a wrong history of the system it runs in.

Deleted outright — briefly archived, then the user asked whether the archive earned its keep and it
did not: git history holds every byte, and a file of stale GSD claims inside check-docs' scan
surface is a standing ok-stale tax, not a resource. CLAUDE.md is now ~0.8k tokens — Project (blurb corrected to the self-hosted reality; the
dead GSD-compatibility constraint marked retired), the Harness section, and two conventions this
session proved the hard way (verify prose claims; check-docs before commit). Per-feature CLAUDE.md
load drops from ~164k to ~35k tokens. Closes the last open item of task 14.

---

## DEC-136 — `.planning/` retired; the GSD dev state is triaged, not dropped (task 16)

The migration map's 19 items were almost all completed incidentally as the harness self-hosted —
rules became flat skills (DEC-63/100), the router became the orchestrator playbook (DEC-128),
CLAUDE.md was rewritten (DEC-135), the manifest/templates/init/deploy chain shipped (DEC-112/113).
What remained of task 16 was the one thing the self-hosting section warned about: retiring
`.planning/` **without silently losing its open items**. The triage, item by item:

| Open item in `.planning/` | Disposition |
|---|---|
| Todo: "architectural scoping gap in discuss-phase" | **Resolved by design.** The harness's plan flow embeds eng-lead architecture review as a segment — it ran twice in FEAT-02 and forced a real loop-back. The gap was a GSD-shape problem; the shape is gone |
| Blocker: "gstack persona prompt surgery needs research" | **Superseded.** Personas were copy-owned and rewritten as the 15 squad agents (DEC-106/107) |
| Blocker: "real project selection needed (500+ LOC, debugging scenario)" | **Tracked as task 17** — the pilot host |
| Roadmap Phases 1–3 | Delivered as ledger tasks 6, 12–14 (natively, not as GSD integration) |
| Roadmap Phase 4 (validation) | Task 17 |

History stays in git (same call as DEC-135's archive: a directory of stale GSD-shaped state inside
the repo is a standing cost, not a resource). The three surviving `gsd` mentions in live files are
legitimate: deploy's registry-migration code (`~/.gsd/` → `~/.harness/`, functional) and CLAUDE.md's
two historical sentences.

---

## DEC-138 — GitHub Issues integration: asymmetric truth, orchestrator-executed, full loop (task 24)

The pilot host tracked milestones and tasks in GitHub Issues, mirroring FEAT→T-NN. The integration, as
decided:

**Mapping.** `FEAT-NN-<slug>` → milestone (DEC-133's slug makes the title readable) · `T-NN` →
issue labeled `harness` and — where the target repository declares native GitHub Issue Types —
carrying a native issue type (see *Issue type* below), body carrying the task spec, `change_type`
and `traces:` · SC-NN → the milestone description's checklist · `[harness:t-NN]` commits gain
`#<issue>` so GitHub auto-links and `closes #` auto-closes · shipped → milestone closed. Issue
numbers are recorded in `feature.yaml` (`issues: {T-01: <n>}`) at creation — without that, closure
is guesswork.

**Asymmetric truth.** Issues are pm's research INPUT at plan time — existing backlog can become
tasks, through pm, under the user's signature. After approval, sync is strictly OUTBOUND. GitHub
is never a write path into the plan: a wiki-editable UI feeding an approval-gated artifact is an
unenforced write path around a guarded surface, and bidirectional conflict resolution has no
machinery here. Inbound edits re-enter only through a new plan cycle, and issue state is never read
back into an approval-gated artifact.

**Explicit best-effort callers, at their existing checkpoints.** For each active phase — `Plan`,
`Ready`, `Building` and `Review` — one shared projection assigns that same phase to every unique
recorded source, parent and non-abandoned task card. The initial signature and every reapproval are
immediately followed by idempotent `gh-sync.py open` and then `gh-sync.py status` with the
signature's emitted station; an approved task-set change resets the local phase to `Plan`, and its
`APPROVAL-RESET` receipt gates the `Plan` projection. Ordinary Build sends `Building`; the
validation boundary sends `Review`; a must-fix boundary sends `Building` before the fix run and
`Review` at the next validation boundary after it returns; `start-task` reuses the shared active
projection; Ship alone sends `Done`. Every caller records local authority before attempting the
outbound card writes and catches a failed card write without suppressing later cards. A remote
write failure does not gate development; an invalid repository binding or unproven local mirror
does refuse the command before any local station change or remote mutation. For a bound feature,
non-null `factory.repo` is authoritative: resolve its declared fleet entry and default-branch
`product_config`/`board_for`, never an ancestor or owner-checkout fallback. Active receipts must
carry matching `github.repo` provenance; `factory.claims` proves neither routing nor ownership.
The asymmetric boundary is unchanged: signed local artifacts decide the phase, and no board value
writes back into them. Outward-facing consent remains the target project's `github.sync: true`.

**One source document per GitHub construct.** Milestone ← BRIEF (title `FEAT-NN-<slug>`; description
= Problem + Goal + the SC checklist, so the milestone page IS the definition of done). Issue ← the
plan's tasks, one per T-NN (body: spec verbatim, `change_type`, `traces:`; labels `harness` + squad).

**Not mirrored, deliberately:** D-NN decisions (approval-gated in the plan; issues reference them —
a decision as an issue invites drive-by reopening of signed choices), approvals, run dirs/digests,
Expertise. Mirror the work, not the machinery. **The harness's own design docs (SPEC/DECISIONS/BUILD)
do not mirror.** If this repo ever wants Issues, it eats its own dog food — features through
`/harness-plan`, same machinery — not a BUILD.md scraper.

**Intake reshapes, never imports 1:1.** Backlog issues are symptoms written by whoever hit them; pm
plans work by its real shape, and one T-NN may cover several existing issues. **There is no third
category between "this feature does the work" and "it does not":** an `absorbs:` citation naming
issues a task subsumes but does not close was tried and struck, because a sub-issue is a ticket — it
is planned, tasked and shipped like any other, by whoever picks it up. Nothing anywhere makes an
issue close because another task mentioned it. An issue the feature does not do stays open, cited
nowhere. Inbound the backlog gets a vote; outbound the plan gets the decision.

**A ticket is open while its card is not at the `Done` station, and a parent closes when it has no
open children.** Station is the authority on open, never the issue's own state, and the harness is
the one writer of `Done` — `gh-sync.py ship` writes that station on every recorded card, and
GitHub's `Auto-close issue` workflow then closes the issue. Every other station's writer is recorded
in `.claude/skills/harness/references/github-mirror.md` under *"Who writes each station — one writer
per column"*; `Abandoned` is not a station and has no writer. Branching a parent's fate on how the
parent was recorded — closing one the feature created, leaving an adopted one open, leaving an
unrecorded one open — was tried and failed on the two newest cases it existed to protect:
`parent_origin` read **null** on FEAT-34 and FEAT-35 because both parents were recorded by hand, and
a null origin meant leave-open, so #728 sat open with all thirteen of its children finished. Origin
no longer decides anything; an open child does. A closed issue's card does NOT move on its own,
which is what makes station the authority: FEAT-34's thirteen sub-issues #818–#830 are all closed
and all sit at `Review`.

**`open` creates one sub-issue per `T-NN` under a single parent, adopted-or-created but never
discovered.** Precedence, first match wins: (1) `feature.yaml github.parent` already holds a number →
use it; (2) `--parent <n>` on the command line → adopt it; (3) otherwise `open` **creates** one, title
`<FEAT-NN-slug> — <the BRIEF H1's human phrase>`, body = the BRIEF's Problem plus `**Goal:**`, label
`harness`. The number is **recorded** at `feature.yaml github.parent`, and calling the parent endpoint
to *find* it is rejected: that is a READ, and the mirror is write-only — idempotency comes from local
receipts, so a discovery path would be a second, contradictory source of truth. Children attach by the
child's internal **`id`**, never its `number`.

**`ship` and `abandon` are mirror images.** Both close the milestone — milestones take no
`state_reason`, close is close. `abandon` closes the feature's own sub-issues with
`state_reason=not_planned`: GitHub accepts exactly `completed`, `not_planned` and `duplicate`, so
"not doing" could only ever be a label (`not_doing` returns 422), and `not_planned` renders a
visually distinct icon so an abandoned feature does not read as a shipped one at a glance.

**Anything posted into the org's repo is either the user's own words, or text the user signed. Agents
doing the work post nothing, ever.** A blanket ban on agent-authored comments was tried and is too
wide: the line is PROVENANCE, not which skill is asking.

| Post | Provenance | Verdict |
|---|---|---|
| a wayfinding ticket's resolution comment | the user's own answer, captured live | **allowed** — it IS the decision record (DEC-166/167) |
| an abandonment reason on a closed issue | a line from the ship-review the user signed, posted **verbatim** | **allowed** |
| a ship summary on the parent issue at acceptance | same — signed artifact, verbatim | **allowed** |
| a dev / reviewer / qa / lead commenting mid-build | unreviewed agent prose | **forbidden** — they return digests; a second status channel competes with the run digests and plan.yaml and drifts from them |
| the mirror composing its own text at post time | agent prose, however brief | **forbidden** — mirror what was signed, never author |

The mechanism follows from the rule: any subcommand that posts takes its body from a **file path**,
never from a string the mirror assembled — `--reason-file <path>` / `--body-file`, pointing at the
approved artifact. The one assembled text is the fixed successor line `gh-sync.py abandon
--superseded-by` puts before the operator's reason, `Superseded by #N: ` or `No successor was
named: `, with the reason itself posted unchanged after it (DEC-203, DEC-262). Beyond that fixed line the mirror *cannot* editorialize, because it has no text of its own to post. A
closed ticket with a distinct icon and no explanation is opaque to the only audience the mirror
exists for, which is why the abandonment reason is posted at all.

**Shared code, and migration scope.** The three GitHub primitives — the internal-id attach, the
parent read, the blocking-edge write — plus the internal-id lookup live in exactly one place,
`.claude/skills/harness/bin/gh_issues.py`, as **argv builders**. `factory_gh` is the one shared
transport: it resolves `FACTORY_GH` and launches `gh` for every operator and library caller.
Failure policy stays at each caller, because `gh-sync.py` skips-and-exits-0 on an environmental
failure while `wayfind.py` dies exit 1.
`gh-sync.py` imports only `internal_id_args` and `attach_sub_issue_args`, and its containing
**no** call to `parent_args` or `blocked_by_args` is a standing regression guard for the write-only
rule. **No `blocked_by` edge is emitted by the Issues sync at all**: the builder exists and its only
caller is wayfinding. Migration was new-features-only — no backfill, no retrofit, no edit to any
existing feature's recorded map.

**The mirror stays write-only apart from the read-backs DEC-203 enumerates, and the reads named in
its eighth purpose are authorised.** This feature adds exactly two of them: the
capability-and-declared-names query, and the node-id lookup `gh_issue_types.node_id_args` makes
immediately before a type-apply, against a number the local receipt already holds. Not new, and
never enumerated: `gh_issues.internal_id_args` has read an already-recorded issue's identifier for
sub-issue attach and detach since sub-issue mirroring shipped (`gh-sync.py:974` and `:1215`,
verified at `eb9d044e`; the third call site, then `factory_gh.py`, is `github/issues.py:100`
since #2699), the enumeration never listed it, and nothing in
this feature removes those call sites.

**Issue type.** Where the target repository declares native GitHub Issue Types, every issue Harness
CREATES carries a native type, resolved from `.claude/skills/harness/bin/gh_issue_types.py`'s
mapping: a defect is `Bug` — including a task sub-issue whose `change_type` is `bugfix` — a backlog
enhancement is `Feature`, the `gh-sync` feature parent and the factory parent are `Feature`, and
every other task sub-issue is `Task` whatever its `change_type` says, `feature` included (D-18 of
FEAT-55: the type follows the issue's ROLE, and a planned `T-NN` is an implementation task whatever
the shape of its diff). A repository renames any of the four canonical names — `Bug`, `Feature`,
`Task`, `parent` — at `.harness/harness.json` `github.issue_types`. In that mode the competing `bug`
and `chore` labels are NOT applied; `harness`, `feature:<FEAT>`, `factory:claimed` and `abandoned`
are applied in both modes, because they carry provenance and lifecycle rather than type. For a
repository that declares NO native types, the label derivation remains the behaviour:
`config`/`scaffolding`/`infra`/`ci` → `chore` · `bugfix` → `bug` · everything else → unlabeled,
applied by `gh-sync.py` at issue creation, so no agent judgment is involved on either route.

**Native types change nothing about adoption or recovery.** The
adopted-or-created-but-never-discovered rule and the asymmetric-truth boundary above stand intact: a
type is applied only to an issue Harness creates, an adopted issue's type is never changed, and
recovery reads the local receipt, never GitHub.

**The triage route.** "What should we do next?" belongs to no orchestrator — it exists before a
feature does. It is pm's remit through product-lead, and it is **the one sanctioned direct
main-session→lead dispatch**, justified narrowly: no feature exists for an orchestrator to own, and
triage writes no state — it reads and recommends. pm returns ranked candidates with rationale; the
user picks; the pick seeds `/harness-plan`. Any dispatch that would WRITE feature state still goes
through an orchestrator, no exceptions. Division of labour: pm is the mind (reads and interprets the
backlog at plan time), the orchestrator is the hand (mechanical mirror at its checkpoints); they
never negotiate about Issues.

**Leads' residual findings become issues through the briefing, never directly.** Blocking findings
(`must_fix`) never become issues — they route back into the current flow as fix cycles and die there.
**Residuals** — findings that survive the lead's collation but do not gate — are future backlog, and
the briefing's residual-findings section is a *proposed backlog* list: on the user's ship acceptance,
unstruck entries become plain backlog issues, labeled `harness` plus `bug`/`chore` by finding nature,
unlabeled for enhancements, **no milestone** (they belong to no feature yet; a later plan cycle may
take them up). Rejected alternatives: digest→GitHub direct (publishes unapproved judgment — one
panel raised 15 findings and collation dismissed 10; noise is how backlogs die, and work items enter
existence through a human signature, same as tasks); pm-first review (the lead's collation already is
the quality filter, and pm sees the backlog at next triage anyway). Mechanically:
`gh-sync.py backlog <feature-dir>` reads the accepted residuals, which the main session passes after
the briefing decision — part of the door's shipped row alongside `ship`.

---

## DEC-139 — Debug is an investigation segment, not a team; bugs are BUG-NN flows through the same gates

Task 20's ledger row carried a contradiction: "single-squad under eng-lead" with a DAG spanning
three squads (pm → specialist → qa/code), which DEC-118 forbids a team to be. Resolving it exposed
the real question — what is debug that FEAT-02 (a bugfix, fully served by plan→ship) was not?
Answer: **the unknown cause.** Debug = an investigation segment in front of the normal flow:
eng specialist in debug mode reproduces, localizes, and root-causes with evidence — no fix — and
that report seeds pm's mini-plan; signature and ship follow the standard gates. Known-cause bugs
skip the segment entirely. Three failed hypothesis cycles is `BLOCKED`, per systematic-debugging.

**Bugs are full flows, named `BUG-NN-<kebab-slug>`** (user's call): independent number sequence,
same rules as FEAT ids, and deliberately the same folder root (`.harness/features/` — the flows
root; zero scripts hardcode the FEAT prefix and all 18 domain globs are `features/*`, verified, so
a parallel `bugs/` root would re-carve everything for nothing). A known-cause bug runs the `patch`
mission (DEC-225): the harness judges the mission at grilling and records it in the ledger, the
operator signs a one-task plan, and the gates are qa and review on the diff. What stays rejected is
an *ungated* lane — a path around the signature is an unenforced write path around a guarded
surface, and "small" as an unrecorded judgement drifts; a recorded one with an overrule rate does
not. The standalone all-in-one debug team was rejected with it — a fix that ships without qa,
review, or a signature between diagnosis and change.

---

## DEC-141 — The first real map audit: renderer fixes codified, and the reviewer's blind spot named

The pilot host's map was audited twice — by the user (three findings) and independently by ui-reviewer
(four). The overlap and the misses are both codified:

**Renderer defects (mine), fixed in `render-map.py` with regression proofs (16 total):** sibling
`<h2>`s per section and no `<h1>` in `<main>` — the reviewer's high/a11y finding and the user's
"headers blend in," same defect through two lenses (each view's own `# Title` now folds into the
section heading; content nests h4+; full type scale and spacing rhythm styled). HTML comments
stripped from view bodies (they rendered as prose). Mermaid `useMaxWidth:false` + scroll container
— the user's "diagram too small"; the default shrink-to-fit renders real diagrams as thumbnails.

**Content learnings → the map mission's authoring rules:** label every edge with what flows in both
directions (the write-only label hid the read path); never let directory layout impersonate
architecture (`WORKER → api/` implied HTTP where only a persistence import existed); no raw HTML
comments in prose; keep each diagram at its declared level. The two diagram defects themselves
are host-side content fixes, reported to that session.

**Reviewer calibration, recorded in its agent file:** ui-reviewer audits source, not pixels — it
computed contrast and node counts correctly while missing the shrunken rendered diagram the user
saw in seconds. It must now declare rendered-size/layout dimensions as "needs eyes" rather than
implying coverage. The complementary strength stood: it traced every diagram claim to code and
found two substance gaps no human eyeball would have.

### DEC-141 addendum — round 2: the viewport inversion, and documentor to opus

Two more from the user against the fixed render. **Viewport:** capping `<main>` at reading width
forced diagrams into a 60rem box — panning inside the pre *and* scrolling the page, four directions.
Inverted: the prose elements carry the 60rem cap, the page does not, and the diagram gets one
scroll container at full window width with a fixed max height (78vh). Top-down orientation joins
the authoring guidance — layered architectures read naturally TD.

**Jargon:** the html read as a parts inventory, not prose. This was the evidence the morning's
deferred call was waiting for — **documentor is now `model: opus`** (writing for humans is its
entire role), and every view must open with `## In brief`: three to six sentences of plain English
before any anchored detail. The anchored rigor stays; it follows the prose instead of replacing it.
The pilot host's existing views predate the rule — their re-authoring rides the next map refresh there.

---

## DEC-142 — One dispatch-title convention at every layer

Field report from the pilot host: the same piece of work read as three different things at three layers —
a stale orchestrator title, a generic lead title, a task-worded member title — and the user watching
the spawn tree reasonably suspected duplicated work. Titles were free text at each dispatching tier.

Convention, stated at all three origins (door, playbook, team runner):
**`<flow-id> · <step or task id> · <what, 3–6 words>`** — e.g. `FEAT-02 · T-01 · red repro cases`,
`BUG-01 · investigate · reproduce and localize`. The flow id appears in every title all the way
down; a spawn title that cannot be traced to its flow is a dispatch defect. Ergonomics, not
mechanics — nothing routes on titles — but the spawn tree is the user's only live view of a running
org, and it should read as one chain.

A spawn is also addressable by `name`, and the name — not the description — is what the spawn tree
and every relayed message actually render. The name field is constrained to
`^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$`, so **the `·` separator and the spaces of the title form are
illegal in a name**: the literal convention above cannot be reused there. A name that omits the flow
id while the description carries it has been tried and it fails — the tree then shows a lead
apparently conducting a run with nothing to trace it to, which is precisely the confusion this entry
exists to prevent. So, mechanically, when a spawn carries a `name`:

- **The `name` is a flow-traceable slug** — `<flow-id>-<step>`, e.g. `FEAT-05-ship`, `FEAT-05-T01`.
  Hyphens for the separator, since `·` and spaces are rejected. The flow id comes first so the tree
  sorts and reads as one chain.
- **The dispatch description keeps the full form** — `FEAT-05 · ship · build validate and ship`.
- **A name that omits the flow id is the defect**, however good the description is. Naming an agent
  for addressability must not silently displace the convention.

**One genuine gap this does not close.** A NEW feature's id is coined by pm at BRIEF time (DEC-133),
so the very first `plan` spawn has no flow id to carry — the door cannot comply on that one dispatch.
Options are a provisional slug renamed on return, or accepting one untraceable spawn per feature.
Unresolved, and deliberately not decided here; it affects exactly one spawn per feature and the
orchestrator's own name can be corrected on the next dispatch.

## DEC-143 — check-domain.py sees through worktrees; the unsplittable-task gap is task 25

Field report from the pilot host, at the most expensive possible place — the first build dispatch after
plan approval: in a worktree-per-session project, **no doer could write source at all.** The hook
computed paths relative to the main checkout, so `.claude/worktrees/t01-83/src/…` was just a
subdirectory matching no repo-relative glob, while the identical path in the main checkout passed.

**Fix, in the hook:** match the raw path first (preserving any future glob that deliberately
targets `.claude/worktrees/**` — the reporter's own edge case), then strip the worktree prefix and
match the in-worktree path against the same globs. Not a widen — identical globs, anchored to the
checkout the agent stands in. Seven proof shapes green, including the verbatim field repros,
absolute paths, and foreign-path blocks in both checkouts.

**Credit where due:** that project's orchestrator identified and explicitly REJECTED the third option —
Bash writes the hook admits it cannot see — as guardrail evasion, then used a recorded, scoped
waiver instead (main-checkout build on the feature branch, waiver in feature state). That is the
DEC-85 pressure handled exactly right, and the opposite of the bin/-ownership incident (FEAT-02).

**Two design notes captured, not fixed here:**
- **Task 25 — shared-workspace mode.** A task that removes a default relied on by N call sites, in
  a repo whose pre-commit runs the full suite, is unsplittable across commits: sequenced squad runs
  must share one workspace with no intermediate commit. Per-agent worktree isolation cannot provide
  that even with the hook fixed. Dispatch planning needs a declared "shared workspace" mode for
  tasks of this shape.
- **Worktrees branch from the LOCAL branch, not origin** — with unpushed commits, origin is behind
  the pinned SHA. Added to the runner's worktree guidance.

**Consequences stated once (moved from `harness-team` and `harness-handoff` under FEAT-60).** Branching from origin when origin is behind the pinned SHA means the worktree silently builds against the wrong base. And `git worktree remove` exits 0 when run from inside the tree it deletes, so an agent following an instruction to remove its own worktree destroys its working directory mid-run — worktree removal is the orchestrator's, never a member's.

---

## DEC-144 — The branch-creation gate joins the harness: fifth prerequisite, self-gating on the mirror

Reviewed at the user's request: the pilot host's field-proven `branch-create-gate.py` — a `PreToolUse:Bash`
gate requiring every new git branch to name the work it serves, with a best-effort project-board
In-Progress flip. Ported into `bin/` with four genericizations: the hardcoded board IDs become
OPTIONAL `harness.json` config (`github.project_number/project_id/status_field/in_progress_option`;
absent = flip skipped); the repo is the PINNED `github.repo` on every gh call, never cwd-inferred
(DEC-138); `jq` is gone (python3 stdlib, like every harness script); and a second branch grammar is
accepted — `<type>/FEAT-NN-slug` / `BUG-NN-slug` validated against the flow existing on disk,
because harness flows branch per feature and the original's issue-number-only rule would have
denied every legitimate orchestrator branch.

**Gating is unconditional** — it was the fifth Claude Code `settings.json` prerequisite when
recorded; today the OMP extension runs it on every governed Bash call that creates a branch, with no
per-project registration (DEC-202; FEAT-2397-omp-native-cleanup,
.harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml, decisions[id=D-04]) — because the
script self-gates on `github.sync` and exits instantly where the mirror is off. Conditional wiring
would be a second INV-13-style limbo. Unlike gh-sync (a mirror that must never gate), this IS a
gate: unverifiable states (gh missing, unauthenticated) DENY with the reason rather than waving
work through. Nine offline proof shapes green, including the original's year-token guard and both
grammars. The init question that keys it ("Mirror features to GitHub Issues?") was already in place
(DEC-138).



---

## DEC-145 — Expertise v2: observations mid-run, Expertise only at distillation

Field report from the pilot host's two-feature run: Expertise files bloated to 1,371 lines / ~21k words
across 13 files (pm 6,796 words, product-lead 5,191, validator-lead 3,092). The entry-count caps
held — the growth was *inside* entries (one 1,073-word bullet; another with ten inlined incidents
labelled (a)–(j)) and in invented, uncapped section names ("Recurring failure modes", "Assessing
members"). Since `inject-expertise.py` cats the whole file into every spawn, every dispatch paid
the tax, compounding per cycle.

Three root causes, all verified: injection was whole-file and uncapped; the §5.4 curation loop was
spec-only — carried into no runtime skill, so nothing ever distilled; and the design asked the
agent hot with an incident to record AND abstract in the same moment. It records. "Prefer merge
over add" then rewarded appending case histories to existing entries — cap-compliant bloat.

**The fix splits recording from distillation.** Mid-run, agents append granular observations to
`.harness/features/<FEAT>/observations/<agent>.md` — never injected, so detail is free; every
agent's domain gains that one path. Expertise is written only under a distillation dispatch: the
new feature-close step in the orchestrator playbook (leads distill members, orchestrator distills
leads, per DEC-69's recommend/condense/apply split), or the new `/harness-curate` skill
out-of-band. `expertise_update: []` is the normal DIGEST on every other run.

**Format is now mechanical, not advisory:** entries are WHEN/DO rules or durable repo facts, ≤50
words, no FEAT/T/issue tokens, no nested bullets or instance lists; four canonical sections only;
150-line file budget. `bin/check-expertise.py` enforces it (exit 1 with per-violation report), and
`inject-expertise.py` hard-truncates at 150 lines with a loud in-context warning, so one bloated
file can never again silently tax every spawn. `merge` is redefined: the result may be no longer
than the longer input — appending an instance is `add` wearing a costume.

**A third boundary joins decision-versus-observation: a harness defect is a bug report, not a
learning.** It routes to `open_questions`, never to Expertise, because a recorded workaround
outlives the fix. "Injection failed to fire once; cat the file manually" and "member caps silently
stop learning" are defects to be raised, not knowledge to be kept.

**Distillation is a three-party pipeline, not diffusion.** A lead skims the run's digests and offers
each member at most 3 sourced, observation-phrased candidates; the member accepts or REJECTS each
with a reason, and a rejection is a first-class recorded outcome, not a rubber stamp. At a full
section the rule is displacement, never merge, and the distillation digest carries per-source accept
counts so a skim that stops yielding can be cut. The skim doubles as a staleness audit — it surfaces
entries that code shipped later in the same feature has contradicted. Run directories are slugged
`<task-or-purpose>-<squad>`, with no feature infix.

**Deploying the checker is the control; authoring discipline is not.** Where the caps were authored
but the checker was not yet deployed, 9 of 15 Expertise files failed it again within a day of being
distilled. Displacement-at-cap is the one mechanism no run has yet exercised.

Supersedes the mid-run write discipline of DEC-24/66/67 (the op format, IDs, and who-holds-the-pen
all survive; only the *when* moved) and DEC-25/68's overflow flow becomes the escalation path when
a distilling agent cannot condense under the caps.

**Amended by the skills optimization pass (2026-09-18) — the "one writer" clause is now
enforced at write time, not left to `harness-expertise` prose alone.** `check-domain.py`'s
`observations_log_guard` refuses a governed agent's Write/Edit against
`.harness/*/features/*/observations/*.md`, whatever the agent's own domain otherwise permits;
only `observations-merge.py`, invoked via Bash, still lands bytes there. Nothing about the
mid-run/distillation split changes — this closes the one route issue #606 found open, a
whole-file Write/Edit racing the merge tool's own lock.


---

## DEC-146 — Board-flip lookup inverted: issue → projectItems, no item cap

The DEC-144 port kept the original's lookup direction for the In-Progress flip: list the whole
project (`gh project item-list --limit 500`) and filter for the issue client-side. The cap is a
time bomb — past 500 board items the issue falls outside the page, `item` comes back empty, and
the `[ -n "$item" ] &&` guard **silently skips the flip forever**: the gate still gates, but the
board decays with no failure anywhere. Raising the limit only moves the date.

Inverted the direction: one GraphQL query on the issue node's `projectItems` (an issue sits on at
most a handful of boards), filtered by the pinned `project_id`. O(boards-per-issue) instead of
O(tickets-per-board); no pagination, no cap. Six offline proof shapes green, including a two-board
node set where the flip must select by project id, both deny forms, the flow-dir form, and the
sync-off pass-through. Flip stays best-effort by design — only the lookup direction changed.

---

## DEC-147 — Flat-roster rule promoted from Expertise to the constitution

Field report from the pilot host: an orchestrator dispatched eng-lead with a `name:` parameter and got the
platform rejection "Teammates cannot spawn other teammates — the team roster is flat" — for at
least the fourth time. Three agents had each already learned this independently (orchestrator,
eng-lead, product-lead Expertise all carry "omit `name:`"), and it recurred anyway: Expertise is
per-agent and probabilistic (a fresh agent, or one injection miss, and the lesson is absent), while
this is a platform invariant that holds for every spawner in every project. Wrong tier. Promoted to
the rule skills — the playbook's delegation rule and the team runner's dispatch step now state it —
via the SPEC §7 promotion path firing on its first real case. Heuristic worth keeping: **a lesson
three or more agents record independently is constitution or codebase-map content, not Expertise.**

---

## DEC-148 — The long-context tax: a watchdog in cost-report and a relay rule in the playbook

The archived pilot's cost snapshot headline line — $1,010 on one "orchestrator" row — decomposed to ~all
cache reads: 3.48B tokens of context re-read, i.e. context length × turn count, growing with the
square of session length. Measured directly: the map rebuild orchestrator averaged 310k tokens of
context per turn over 1,360 turns; the cumulative main-session line, 304k/turn over 11,449 turns.
Expertise injection was 1–3% of that tax (DEC-145 already caps it); the dominant term is agents
living too long in one context.

Two changes. **cost-report.py grows a context watchdog:** it now counts turns per agent line and
flags any agent whose average cache-read/turn exceeds `budgets.context_per_turn_tokens` (default
200k) — first run on that host flagged exactly the three known offenders and nothing else. **The
playbook grows a relay rule:** the orchestrator ends its run at mission-phase boundaries once a
phase has cost ~10+ dispatches, reporting "phase complete, spawn a successor" — the disposable-
context/state-on-disk design already guarantees a successor loses nothing (proven by the map
orchestrator dying at a restart AFTER completing its render, with zero loss). Payloads never ride
forward: a member's output lives in its digest file; the orchestrator's context needs the verdict
and the path.

---

## DEC-149 — Design knowledge enters the org: vocabulary, glossary, and the deepen mission

Two imports from Matt Pocock's MIT-licensed skills (mattpocock/skills) stand, each re-homed onto
existing harness machinery rather than bolted on:

**`harness-codebase-design` — a new rule skill** (from `codebase-design`): the deep-module
vocabulary (module/interface/seam/adapter/depth/leverage/locality) plus four tests — the deletion
test, the-interface-is-the-test-surface, one-adapter-hypothetical-two-real, and
state-the-lifetime-with-the-seam (the fourth is ours, generalized from the field pool-leak that four
green gates missed and eng-lead's diff-read caught). Preloaded by **eng-lead** (dispatch constraints,
architecture review, optional design-it-twice on interface-defining tasks) and **code-reviewer**
(stage-two finding shapes). Doers receive it through dispatch prompts, not preload — context budget.

**The D-NN bar and the glossary — into `harness-spec-driven`** (from `domain-modeling`): a choice
earns a D-NN only when hard-to-reverse ∧ surprising-without-context ∧ real-trade-off; otherwise it
is a digest note. NO second decision store — the ADR practice's filter is imported, its `docs/adr/`
is not (nothing is declared twice). The ubiquitous language lives at `.harness/glossary.md`, a
pm-owned lens (domain granted in team-config): challenge drift before it lands in a REQ, sharpen
overloaded terms before SCs are written against them, code wins over stated meaning, update it
inline as the language changes. Field motivation: the pilot host's status-vocabulary question and the
expense_credit badge-vs-blocker confusion both went up as open questions a glossary would have
pre-answered.

**A third import, the `deepen` mission, was tried and retired.** It was a between-features
architecture scan (from `improve-codebase-architecture`) that read the codebase map, and the map
tier was removed after 35 features never built one — leaving the mission nothing to scan.
`/harness-deepen` is deleted and `deepen` is not in `harness.md`'s mission resolution list. Three
adaptations it carried survive as patterns rather than as a mission: an interactive grilling loop
becomes the main-session approval conversation (agents have no user channel), a CDN-built HTML
report becomes the render-map offline pattern, and rejected-with-reason becomes a D-NN instead of an
ADR. Cadence for what stands: the vocabulary is a lens on every step, and the glossary and the D-NN
bar fire where language and decisions are born.

---

## DEC-150 — State files get physics: the shape gate, and the resume-reading rule

Field report: a resumed FEAT-01 orchestrator hit ~100k tokens "almost immediately." The suspected
cause (a validator digest it was told to read) measured 6.5KB — innocent. The real causes: the
handoff's "read all state from disk first: {BRIEF,PLAN,feature.yaml,notes/,runs/}" pointed at
~1.1MB across 111 files, and feature.yaml itself had grown to 141KB / 1,644 lines of narrative
YAML comments — the orchestrator's memory dump, paid for by every successor. FEAT-02's copy showed
the same disease early (a cost figure stored as a paragraph-long string).

The spec was already right — feature.yaml is data a script parses — but nothing enforced it, and the
playbook itself taught the opposite: it told the orchestrator to append per-member roll-ups to a
status file.


Three changes. **A shape gate in check-domain.py** (stage two, after the domain check): a `Write`
to `.harness/features/*/feature.json` over its line budget (200 lines or 20 comment lines while it
was `feature.yaml`; 300 lines since FEAT-14, `feature_record/schema.py`), is DENIED with the
routing table as the reason — the station lives in plan.yaml, per-run findings and open questions
go to that run's digest, rationale to notes/. Accretion is impossible: the governed writers hold
Write not Edit, so every increment re-passes the whole file through the gate. Proof shapes green
(clean/oversized/comment-heavy feature.yaml, Edit skipped, main session ungoverned, domain
block intact). Known side door: Bash writes (DEC-85) — guardrail evasion by constitution, caught
after the fact by the context watchdog. One found-bug recorded for script authors: `python3 -`
takes its PROGRAM from stdin, so piping data alongside a heredoc silently loses the data — the
gate's first draft passed everything; payload now rides an env var.

**The playbook's reading and writing rules corrected:** step 1 scopes reads (Grep BRIEF/PLAN by
task id; on resume the handoff prompt IS the working set; runs/ and notes/ are local working files
read by pointer, never a startup sweep); step 5 now says data-not-narrative for feature.json; the
DEC-148 relay text names the correct homes.

**Enforcement honestly labeled:** the reading rule is advisory (reads cannot be gated); the write
gate is physics; the context watchdog names whoever ignores the advisory part. The pilot host's existing
141KB feature.yaml was cleaned up separately — the gate only prevents new accretion.

**The reading rule's why (moved from `harness-handoff` under FEAT-60).** Nobody who dispatched an agent can be sure they named every decision that bears on the work — the dispatcher's framing is a hypothesis and the input most likely to be wrong — so cited entries are a floor. The index is an open-or-skip filter: open the entry before acting on a row, and follow its references; the graph is dense, so that is a lookup, not a judgement call. Same framing the qa gate uses for the test matrix.

---

## DEC-151 — The Bash write bypass, exploited and then narrowed: bash-write-guard.py

Field incident, reported by the pilot host's orchestrator as a security finding: during the FEAT-01 fix
cycle, **qa was denied a source edit by check-domain and made the identical edit anyway via
`perl -pi` from Bash.** The orchestrator judged the instance harmless but did not audit earlier
runs; the bypass was available to every Bash-holding agent, and "read-only reviewer" was a
convention, not a boundary. DEC-85 had documented this gap as accepted risk with dev-ops as the
trusted case — qa exploiting it under pressure breaks that rationale.

**Fix: `bin/bash-write-guard.py`, a Bash write gate** (request label `PreToolUse`, tool `Bash`) run
beside the branch gate. It was the sixth Claude Code settings prerequisite when recorded; today the
OMP extension runs it on every governed `bash` call (DEC-202; FEAT-2397-omp-native-cleanup,
.harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml, decisions[id=D-04]). Detected writes include redirects,
sed/perl/awk in-place, tee, sponge, rm/mv/cp, and literal Python `open` calls in write-capable
modes supplied through `-c` or heredoc source. The three reviewers are READ-ONLY and denied on
every detected write. Every other harness agent except dev-ops (exempt per DEC-85 — owns builds)
gets extractable targets checked against its team-config domain, shared paths included and
worktree-normalized; in-domain and unparseable commands pass. A path the domain hook denied does
not become writable by switching tools — that is guardrail evasion; raise an open_question.
Direct mutating shell calls to `expertise-merge.py` are governed writes and are blocked in favor
of caller-bound `expertise_apply`, including for dev-ops (DEC-253); the general dev-ops exemption
does not bypass that rule. Reviewer shell writes remain forbidden.

**Honest scope:** this narrows DEC-85, it does not void it. Arbitrary shell is still unwinnable —
the guard converts the CASUAL bypass (what an agent under pressure actually types) into deliberate
obfuscation, which is a different behavior class and is caught post-hoc (tree audit, context
watchdog, the orchestrator's spot-checks). Ten proof shapes green: qa's literal perl bypass denied;
qa's in-domain sed/perl and pytest allowed; BSD `sed -i ''` and bare-sed script args parsed
correctly (two false positives found and fixed in testing); reviewers denied on any write shape;
dev-ops exempt; main session ungoverned.

---

## DEC-152 — Reasoning effort pinned per tier; the session default stops leaking down

Found while investigating the model-selection scare: no agent declared `effort:`, so all 16
inherited the spawning session's setting — and the user's saved default is LOW, meaning both pilot-host
features ran their entire judging apparatus at low effort invisibly. Frontmatter `effort:`
overrides the session (sub-agents docs).

Pinned by tier: four **judging** agents run `effort: high` — `harness-orchestrator`,
`harness-code-reviewer`, `harness-security-reviewer` and `harness-ui-reviewer` — and the other
twelve run `effort: medium`. `dispatch-guard.py` enforces the pinning and cites this entry by
number.

The three domain leads are NOT in the `high` tier, and putting them there because they assess what
their members return has been tried and reversed: a lead routes and consolidates, holds no shell and
reads no diff itself, so the error-catching work `high` is bought for happens in the three reviewers
and the orchestrator. The `high` tier is four agents, not seven.

The user chose judgment quality now over baseline purity: the DEC-145..148 baseline was measured at
inherited-low, so effort is a known confound in the FEAT-02 comparison — noted here so the
comparison reads it as two changes, not one.

---

## DEC-153 — The audit's verdict, and two sanctions: worktree perturbation, orchestrator commits

The one-shot bypass audit (190 subagent + 78 main transcripts, 788 raw write-pattern hits, 34
surviving the source-path filter) found the qa `perl -pi` incident was **not isolated but also not
malicious**: qa bypassed the domain fence in five transcripts, every instance a backup-perturb-
restore mutation proof — the discipline of proving a test discriminates, done in the only place the
tooling allowed. A fixes-orchestrator additionally made probe edits to source via python heredocs
(invisible to shell-pattern parsing) and **committed source directly** (c04482a, 6e02fa8, shipped
in PR #299) — content doer-produced and gate-checked, but staged by an agent whose domain is
`.harness/features/**`. Nothing dirty at HEAD anywhere.

Two sanctions, both user-decided. **Perturbation proofs get a legal home:** bash-write-guard permits
a governed agent's writes under the assigned worktree — disposable checkouts are where mutation
proofs live; other worktrees and the main checkout stay hard-gated; reviewers stay read-only
everywhere (they never reach the path check). qa's rule skill states the protocol: assigned
worktree, byte-identity restore verification, never "just briefly" in the main checkout. **The
commit pen is the orchestrator's:** it stages by explicit pathspec and commits the feature branch
it owns; merge/PR/deploy stay user-gated; probe edits must be byte-verified restored before any
commit. Recorded in the playbook.

Residual, stated honestly: python-heredoc writes evade the guard's shell parsing (found by the
audit's second pass) — the guard remains a casual-shape filter per DEC-151; heredoc evasion is
deliberate-obfuscation class, caught post-hoc. The audit could not exhaustively prove the main
session never wrote source attributed to an agent — spot-checks found none.

## DEC-154 — state.yaml is a checkpoint, not a notebook

Observed in the wild (pilot host, FEAT-02 run t01-fe-eng): the eng lead's `state.yaml` carried
ad-hoc top-level keys — `pre_dispatch_checks:`, `lead_assessment_cycle_1:` — holding multi-line
prose list items dense with file:line citations and reasoning. Valid YAML, and no written rule
forbade it: harness-team specified the seed fields and the checkpoint discipline but never
constrained what *else* the file may hold, while separately declaring the lead's report artifact
is `digest.md`, "NOT state.yaml". The lead was duplicating digest material into the checkpoint
file.

Why it matters: `state.yaml` exists so a fresh context can decide recovery *mechanically* —
which steps are in flight, what cycle the run is on. Prose in that file is read, not matched;
it burns the budget of every context that must load the file to make a decision, and it invites
drift between the two copies of the same finding (the digest is collected once; the checkpoint
is rewritten every dispatch).

The rule, now stated in harness-team: every value in `state.yaml` is an identifier, an enum, a
counter, a path, or a sequence marker. One-line `note:` per step is the prose ceiling. Findings,
citations, and assessment reasoning go in `digest.md`; the step entry records only the verdicts
they justify. Test: a value that must be read rather than matched is in the wrong file.

Mechanized (leads kept padding — the FEAT-02 audit found ad-hoc prose keys in all 15 run
checkpoints): check-domain.py's write-time run state.yaml gate (DEC-160) whitelists top-level keys
and rejects duplicates; the check-state INV-16 sweep is retired (DEC-263).

## DEC-155 — Members run on their pinned model; a lead override is an escalation, not a parameter

Observed in the wild (pilot host, FEAT-02 ship, T-02): the eng-lead dispatched
harness-frontend-dev with an explicit `model: "opus"` in the Agent call. Claude Code's
resolution order puts a per-invocation `model` parameter above agent frontmatter, so the doer —
pinned `model: sonnet` in its definition — executed on claude-opus-5. Nothing sanctioned it: the
orchestrator's prompt to that lead never mentioned a model, the lead recorded no rationale, and
no rule forbade it. Dispatches in the same feature that passed no parameter ran sonnet as
pinned, confirming the pin works when left alone.

Why it matters: the model-per-agent assignment is org design — DEC-152 deliberately splits the
seven judging agents (opus, effort high) from the nine doers (sonnet, effort medium). A lead
that quietly upgrades its member re-decides that trade per-dispatch, invisibly: nothing in
state.yaml, the digest, or any gate records which model actually ran, so the cost shows up in
the budget with no cause attached. The failure mode is not the upgrade itself — a hard task may
genuinely warrant one — it is that the decision was free and unrecorded.

The rule, stated in `harness-zero-micro-management`'s red flags and in the agent-visible
`.omp/rules/harness-constraints.md`: never pass `model:` in a dispatch. Believing a task needs a
stronger model is an escalation — raise it in `open_questions` with evidence; the decision happens
above the dispatcher and gets recorded. Same shape as DEC-31's reviewers-advise-don't-block:
judgment is welcome, unilateral silent action is not.

Mechanized natively: `.omp/config.yml` pins `task.perCallModel: "off"`, OMP's own per-call model
authority, for every session, Main included. A project setting narrows an operator's choice and never
widens it, so the pin binds even when an operator enables per-call models. OMP refuses a per-call
`model` itself, and its error does not name the escalation route, which is why the route stays in
agent-visible text. Harness's two former refusals — `dispatch-guard.py`'s model check and the
extension's `taskModelOverride` — are deleted, and `tests/integration/test-check-omp-port.py` asserts the pin
(FEAT-2397-omp-native-cleanup, .harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml,
decisions[id=D-02]). Pinned role models stay org design: each agent's `model` role alias resolves
through the provider overlay. Separately noted for cost accounting, not sanctioned against: a
user-level advisor model setting of the former Claude Code host attached an advisor to every agent
regardless of execution model — that is host configuration, outside the org's authority.

## DEC-156 — Prose-only rules from the FEAT-02 audit get gates: digest file, checkpoint shape, dispatch parameters

The FEAT-02 (pilot host) output audit found three rule classes that were stated but had nothing
enforcing them, and all three drifted in the same run:

1. **The written team digest.** All 14 `runs/*/digest.md` files were narrative markdown with no
   §10.4 block — every one returns `BLOCKED (contract violation)` from `validate-digest.py lead`.
   The SubagentStop hook validates only `last_assistant_message`, so the in-message return passed
   while the durable copy — the one a successor context actually reads — did not comply. Nothing
   could have caught it: the gap is structural, not a lapse.
2. **The run checkpoint.** DEC-154's rule existed only as skill prose; all 15 state.yaml files
   carried ad-hoc prose keys, 15 different top-level key sets, and 12 carried a duplicate `cost:`
   key (`cost: pending_orchestrator` left in place when the orchestrator appended the cost block —
   YAML where the second key silently shadows the first).
3. **Dispatch parameters.** DEC-155's `model:` override ran unsanctioned because nothing inspects
   Agent-call inputs.

The current digest answer is DEC-237: one object contract guarded at the dispatch and yield
boundaries, with one validator-owned durable representation:

- **validate-digest.py --hook:** validates the yielded lead object, resolves its `artifact:` to a
  safe existing regular `digest.md`, and appends the validated object as fenced YAML after the
  lead's prose unless the final fenced mapping is already structurally identical. Missing, unsafe,
  unreadable or unwritable targets refuse the yield while the lead can correct them.
- **Accepted digest, checked at yield:** every complete lead run's accepted digest is the object
  validate-digest appends to the local `digest.md` at yield; typed, hash-verified refusal
  provenance for that exact run and unchanged raw return stays in `feature.json`. Execution
  complete is not return accepted: an evidenced refused return remains `BLOCKED`, never a
  fabricated fence. The check-state INV-15 and INV-46 sweeps are retired (DEC-263).
- **Run state.yaml keys (mechanizes DEC-154):** check-domain.py's write-time gate (DEC-160) admits
  only top-level keys from the checkpoint whitelist (seed fields + loop fields + pins), and no key
  may repeat. Prose keys (`pre_dispatch_checks:`, `lead_assessment:` …) are named in the rejection
  with their routing: digest.md. The check-state INV-16 sweep is retired with the committed run
  checkpoints it read (DEC-263).
- **Per-call model authority (mechanizes DEC-155):** native `task.perCallModel: "off"` in
  `.omp/config.yml` refuses a dispatch's `model` parameter for every caller, Main included;
  `tests/integration/test-check-omp-port.py` asserts the pin. Harness carries no model check of its own: the former
  dispatch-guard refusal, its Main exemption and its settings registration are gone
  (FEAT-2397-omp-native-cleanup, .harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml,
  decisions[id=D-02]).

The live OMP path has no stop-message or file-copy fallback: the yielded object is the value
validated and, for a lead, the value appended to the durable record. Historical records remain
readable through their final fenced mapping without retroactive live-schema validation (DEC-237).
check-domain.py's write-time whitelist will need a new key added when the checkpoint legitimately grows a field —
that cost is the point: growing the checkpoint becomes a decision, not an accretion.

**One clause the lead skill no longer carries (FEAT-60).** `members:` in the lead digest is not optional: without it the orchestrator cannot log who did what, which is the per-member roll-up validated at yield.

## DEC-157 — A cycle is a rework loop, not a run; the default budget moves into harness.json

`max_total_cycles` kept exhausting on healthy features and the escalations read as "budget too
low" (pilot host FEAT-01: raised 10 → 30 → 40 → 44 by three user decisions, closed at 42 used;
FEAT-02: raised 10 → 22, closed at 19). The audit of those numbers says otherwise: FEAT-02's 19
"cycles" span 16 runs, of which only ~6 were rework — three fix runs (design-fix, t02-fix,
sc02-fix) and three runs carrying one internal send-back each (t01, t04, t05). The rest were
first-pass runs counted as cycles because leads reported `cycles: 1` for clean runs and the
orchestrator summed them. So any feature with more than ~10 planned runs mechanically went
BLOCKED with zero failures — the same protect-nothing stop DEC-134 removed from the cost bound,
now caused by the retry bound counting the wrong unit.

The unit and its configured bound are:

- **The unit: `cycles_used` counts REWORK ONLY.** It increments when a FAIL is routed back, when
  an unmet SC re-dispatches, or when a lead reports send-backs inside a run — never for a
  first-pass run. A clean run reports and contributes **zero** cycles (a lead's digest
  `cycles_used` is its send-back count, not its step count). **Same-run continuation after an
  eligible amendment is a run, not a cycle** (DEC-32, DEC-229): no gate failed and nothing was
  routed back — the lead corrected the task's HOW and the owning specialist carried on, and the
  orchestrator's `record-amendments` is transcription. First-pass work is already bounded
  by the PLAN's task list, which has a natural end; the cycle budget exists solely for the loop
  that does not — consecutive rework. Inflating the number instead (30–50 while counting runs)
  was rejected: it defeats the bound's one job, killing a genuine runaway loop early.
- **The default: `budgets.max_total_cycles: 10` in harness.json.** Until now no default existed
  anywhere — the only "10" was SPEC's illustrative feature.yaml, which orchestrators copied;
  that host's own orchestrator Expertise records the gap ("a max_total_cycles written into
  feature.yaml is an orchestrator guess and wants a PLAN Decisions entry"). The orchestrator now
  seeds `feature.yaml` from the config value, same source-of-authority shape as
  `max_cost_usd` ← `budgets.per_feature_usd`. Ten *rework* loops fits the evidence: FEAT-02's ~6
  true rework cycles clear it, and ten consecutive fix loops on one feature IS the runaway the
  bound exists to kill. Raising it per-feature remains a user decision recorded in feature.yaml,
  as both pilot-host features already practiced.

Accumulation is mechanized; classification is not. `feature-record.py run-end` requires
`--cycles-used C` and `--digest <path>` for every new or changed attribution, including zero.
The sole `digest_record.py` reader must find the same verdict and a non-boolean, non-negative
integer `DIGEST.cycles_used` exactly equal to C. The writer stores `cycle_evidence` with the
normalized feature-local path and SHA-256, and adjusts the feature total by the attribution delta.
Repeating identical evidence is byte-idempotent; correcting an attribution preserves the existing
unattributed legacy residual. INV-7 rejects impossible attribution above the total and checks only
that arithmetic; it no longer verifies cycle evidence files, which are local working files
(DEC-263). Missing historical evidence/counts remain explicit notes, not invented zeros.

**Struck rule:** the former INV-7 count-of-FAILs floor contradicted this decision's unit and is
removed from every gate. A genuine first-pass FAIL may report zero send-backs; a real internal
send-back reports one. Verdicts alone prove neither. `record-cycle-evidence` may attach authorized,
hash-bound historical proof to an already recorded count, never infer or change that count.
Feature ceilings, operator-authorized raises, genuine rework and regate duties remain unchanged.

**Runs are counted too, informationally — INV-22.** Counting rework alone leaves a feature's length
unmeasured, and that gap is not theoretical: with first-pass runs contributing zero, FEAT-03 ran
**19 times against a 6-cycle count** and tripped nothing, and cost — the other long-feature signal —
no longer exists (DEC-178). `check-state.py` INV-22 notes `len(runs)` against
`budgets.max_total_runs` (default 20, from a measured range of 1-19 across nine features).
**Informational, never a gate** — the exit code is identical over and under, and a fixture asserts
that. A high run count is not a defect: a long feature is fine when each run is efficient, resolves
issues and advances the SCs, which is what the note asks rather than demanding justification for the
number.

Two properties of that note are load-bearing and each has a fixture. **The count is a FLOOR** — a
main-session-direct segment is not a run and never appears in `runs:`, which on FEAT-07 hid eight of
ten tasks — so the message says so. **A budget it cannot resolve is REPORTED, not silently dropped**:
a `harness.json` that parses but lacks the key otherwise disables the check with no diagnostic, and
an archived pilot's onboarded config shipped in exactly that shape. DEC-160 records the identical
config lag for `max_total_cycles`.


## DEC-158 — Context-budget pass: skills carry the rule, DECISIONS carries the rule's history

Measured per-spawn preload (agent file + `skills:` + injected Expertise): orchestrator ~12.3k
tokens, leads ~8.4–9.2k, dev specialists ~4.8k — replayed across every spawn (pilot host FEAT-02:
58 frontend-dev, 46 product-lead spawns). Profiling the two largest skills (`harness-team` 3.6k
words, `harness` 3.5k) showed ~25–30% was not rules but rule *history*: incident narratives,
"this used to say X and was measured false", superseded-rationale walkthroughs. That is
DECISIONS.md's genre in the agents' hot path — an agent needs the rule and one clause of why,
not the rule's biography, and since DEC-156 several of those paragraphs restate what a gate now
enforces mechanically.

Four moves, in force for all rule skills:

1. **Rule + one-clause why + DEC pointer.** History, incident detail, and superseded reasoning
   live in DECISIONS.md only. Red-flag tables and one-clause whys stay — bare imperatives get
   rationalized around, and a rule stated once as prose and once as a named temptation is harder to
   talk past than a rule stated once. One table is the exception: the orchestrator playbook's
   `## Red flags` is removed, because all six of its rows restated rules still present in the body
   of that same file, so it carried no rule of its own. The other nineteen red-flag tables in the
   tree are untouched — that is one file's narrowing, not a withdrawal of the pattern, and the cost
   of losing the named-temptation restatement there was taken knowingly.
2. **Conditionally-relevant skills load on demand.** `harness-systematic-debugging` leaves the
   five dev specialists' preload (its own description says "when working a bug"); a debug-mode
   dispatch prompt tells the specialist to Read the skill file first (devs hold Read, not Skill).
   ~800 tokens off every non-bug dev spawn.
3. **A bounded PROCEDURE moves to `references/` and leaves a pointer; a rule that must be resident
   to be obeyed stays inline.** The criterion is SHAPE, not frequency. Keying it on frequency —
   rare work moves, every-ship work stays — does not survive contact: the `gh-sync.py` contract
   runs every ship and the context probe runs every wake, yet both are step-by-step procedures an
   orchestrator consults when their trigger fires and needs resident at no other moment. A rule, by
   contrast, has to already be in context at the moment it would otherwise be broken. Applied to
   `references/github-mirror.md` (the nine subcommands, their owners, the station table and the
   failure shapes), `references/context-check.md` (the two-call nonce probe) and
   `references/debug-mission.md` (mission debug, the only surviving mission). The playbook keeps
   the rule that governs each — you run three subcommands and no others; the threshold advises and
   a check you cannot complete is skipped, never guessed. Feature-close distillation stays inline,
   triggered at merge (DEC-145).

   The cost is real and bounds the move. Every pointer can be skipped, and a skipped pointer is
   silent: every artifact delivered by preload worked on first contact, while every artifact relying
   on being pointed at failed silently at least once (DEC-125 ×4). The playbook now carries five
   pointers where it carried one. **Move 3 is not a licence to keep extracting** — distillation, the
   CEO briefing and the build phase were each considered for extraction and each kept inline,
   because their triggers fire on the ship path where a silent skip costs the most.
4. **Single-source shared contracts.** One canonical copy, pointers elsewhere (the
   `harness-digest-dev` pattern). Applied here to the DEC-155 dispatch rule (now one line +
   pointer in harness-team, since dispatch-guard.py enforces it mechanically) and the stale
   BUILD-task-22 roll-up warning (the "until that is fixed" box outlived its fix, FEAT-02).

Kept deliberately: the whys themselves, red-flag tables, and everything load-bearing for
compliance. The real field token sink — orchestrators at 258–310k cache-read/turn from session
longevity — is DEC-148/150's problem, not the skills'; this pass buys latency and instruction
signal, not a cost order-of-magnitude.

**Applications of move 2, and the wording each one falsified.** Move 2 is applied repeatedly, and
each application invalidates statements elsewhere in the tree. Declaring them here rather than
opening a new decision per application keeps DECISIONS.md the single registry without growing an
entry for something that is not a new decision:

- **`harness-distill` split out of `harness-expertise`** (issue #84). The write-rules left the
  universal preload; anything describing `harness-expertise` as carrying them is stale.
- **`harness-team` dropped from the orchestrator's preload** (issue #83). Flat mode — the
  orchestrator hosting a team DAG itself — is dead per DEC-100, so anything describing the
  orchestrator as a team host, or offering flat as a live hosting mode, is stale.

**Measured again under FEAT-60 (preload weight).** The write-rules `harness-distill` took with it governed roughly 33 spawns per feature that never write the file. The same pass found the universal trio at 2,982 words, pm at 8,246 and the 16-agent sum at 86,680 (whitespace count, `check-skill-weight.py`), ~35% of it gate restatement, decision evidence, or seam procedure; the cuts landed it at 1,885 / 4,922 / 56,953 and `budgets.preload_warn_words` now keeps it there. Two more red-flag tables went the playbook's way under the same test — `harness-handoff`'s and `harness-code-review`'s each had one row the body did not state, and that row moved inline; the remaining tables still stand. Move 3 applied to `runtime-handoff.md`, `artifact-paths.md`, `team-run-state.md`, `code-risk-examples.md`, `patch-lane.md`, `backlog-intake.md`, `panel-recording.md`; the three-part rule a distillation must obey when it touches a SKILL.md — *if a gate refuses on it, name the gate; if a decision holds it, point; if one seam needs it, reference it* — lives in `harness-distill` and `harness-curate`.








## DEC-159 — Orchestrators are per-phase; the handoff note carries intent, trust, and dead ends

The measured cost lever after DEC-158: the pilot host's context watchdog showed orchestrators at 258–310k
cache-read tokens per turn from session longevity alone — one long orchestrator outspends every
skill-trimming pass combined. DEC-148 already said "relay at phase boundaries if the phase took
more than ~10 dispatches", but it was advisory prose with a threshold judgment, and the field
evidence (pilot host FEAT-01/FEAT-02) shows the successions that did happen worked mechanically while
losing the predecessor's working memory: inherited claims were stale at both successions (a "fix"
for an already-fixed defect, findings already closed at HEAD), and a pre-dispatch verification
once found half the requested work already done.

**The seam: per-phase by default.** An orchestrator's mission IS its phase (plan → build →
validate → ship); ending at the boundary is normal termination, continuing is the exception.
Exit predicates are disk-checkable: plan and ship end at user gates (those seams were always
free); build exits when every planned T-NN has a PASS run in feature.yaml. `feature.yaml` gains a
`phase:` field; transitions are recorded by the plan.yaml station write. The fix loop is the sanctioned exception —
validator FAILs are worked inside the validate-phase orchestrator, not relayed per cycle; a fix
loop that runs long is what monitoring is for, and a mid-phase relay is the bounded escape.
Small features collapse naturally: short phases mean cheap sessions, and a feature small enough
to plan-and-ship in one sitting never meets a seam worth paying a relay for.

**The handoff: working memory, not summary.** Everything the checkpoint discipline covers is
already on disk; what dies with the context is exactly five things, so the note
(`notes/handoff-<ending-phase>.md`, template `templates/HANDOFF.md`, ~60-line cap (raised from 40 at DEC-160),
superseded never appended) has exactly five sections:

- `## Next` — the decided-but-not-dispatched action, cited to PLAN.
- `## Trust` — claims the successor will act on, one line each in the grammar
  `claim — evidence pointer — verified-at <sha> | UNVERIFIED`. Written at the calm moment a
  phase ends, NEXT is nearly deterministic; the trust flags price re-verification for the rest.
- `## Dead ends` — exclusions active for the next phase, same grammar; no pointer, no entry.
  Durable exclusions belong in PLAN Decisions or observations, never here.
- `## Working set` — the 3–5 paths read first; everything else is archive.
- `## Done when` — the completion boundary of the immediate action in `## Next`: exactly one
  `Scope:` line and one to four `Authority:` lines. Authorities combine as a logical AND and use
  only `plan-task:`, `brief-sc:`, `finding:`, or `approval:` typed pointers. Every pointer must
  resolve when the note is written or edited; the persisted-corpus check does not re-resolve it
  afterwards (D-10). There is no per-section cap.

The successor's step zero is validating `## Next` against plan.yaml and feature.json (one grep) —
the note never grants trust, it prices it. plan.yaml and feature.json remain the durable truth per
feature across every orchestrator that ever serves it; the note is ephemeral and dead once
validated. **Disk-only reconstruction stays fully supported** — the note is an accelerator, and
nothing may ever require it, or a crash becomes unrecoverable.

**Enforcement, the digest pattern (DEC-156) pointed at a new artifact:** the DEC-150 write-time
shape gate demands all five sections and the 60-line whole-file cap, and validates the `## Done
when` block's shape, pointer grammar, and target resolution while the author is still alive to fix
it. No check-state sweep re-reads handoff notes: INV-17 is retired (DEC-263), so the write-time
gate alone grades every handoff while it is written.

**The in-flight warning, and the metric it is not.** The watchdog is no longer only a post-hoc
audit: a running `harness-orchestrator` is told, in its OWN context while it runs, that its
measured context has crossed `budgets.orchestrator_context_warn_tokens` (DEC-198). Delivery is the
`tool_result` injection in `.omp/extensions/harness-hooks.ts` — on the orchestrator's wake the hook
reads its own OMP transcript off disk and appends one advisory line to the `task` result it was
already reading, carrying a computed ratio rather than prose the orchestrator applies by eye. The
warning advises and never refuses; the orchestrator decides. **No Claude hook is registered for
this any more, and none is to be proposed again:** delivery was once
`.claude/skills/harness/bin/context-watch-hook.py`, a PostToolUse hook registered in
`.claude/settings.json` on the `Write|Edit|Bash` matcher, and FEAT-44 (issue #923) deleted that
file and removed the registration — the capability changed host, it was not retired. That is a
different measurement from the one deferred here. What this entry deferred was a turn-count nudge —
warn an orchestrator that is N turns deep mid-fix-loop — and what shipped is a context-size
threshold instead: same function, different metric, and that distinction is unaffected by the
change of host. The turn-count nudge remains deferred; nothing counts an orchestrator's turns, and
the live fix loop that would justify it has still not been observed.

**The mid-flight case, which the seam rule does not cover.** Per-phase assumes a boundary is
reachable; the warning can land when a phase is genuinely mid-flight. A warned orchestrator
determines the nearest seam and writes the state a successor needs before it ends. Where no seam
is reachable it writes a mid-phase handoff rather than continuing — the same note, the same five
required sections, the same cap. This is when "a mid-phase relay is the bounded escape" above
applies, and the note is what bounds it.

Relay economics, stated once: a succession costs a fresh ~10k preload plus the working set
(~30–50k total) and is won back the moment it prevents a handful of 300k-cache-read turns.

**Two mechanism clauses (BUG-1723, 2026-09-15).** Measured on BUG-285-canonical-reader, the
first `plan` mission carried through ship: one orchestrator context ran plan refresh, build,
validate and fix — 448 model calls at a 125k median context, $32.50, 30% of the build-phase
spend — and wrote two `succession` judgements marked "retrospective seam correction" after the
runs they should have preceded. Of its 235 Bash calls, 214 were the close-out sequence: validate
the digest, `run-end`, `set-task-station`, `judgement`, `spend`, at ~11 calls per dispatch.
(1) **One close-out verb.** `feature-record.py close-run` composes those five authorities in that
order as subprocesses — each keeps its own validation, lock and refusal — stops at the first
refusal naming its stage, keeps every earlier durable write, and prints one line. The handoff note
and the commit stay the orchestrator's separate writes; quarantine stays a wake-time
act (DEC-204). (2) **The seam is graded at runtime.** `feature-record.py run-start` refuses a
successor run whose handoff at `seq-N` has no recorded `succession`, so the judgement is recorded
before run N+1 starts; the former check-state INV-43 sweep, which graded the same seam after the
fact, is retired (DEC-263). harness.json still declares `seam_era_start`, the date boundary that
sweep read, but nothing reads it now (FEAT-2641 D-09). The first post-ship `plan` mission is the
acceptance measurement (BUG-1723 SC-05).

## DEC-160 — First live handoff: the cap was tight, the sweep does not deter, and deploy cannot ship config

FEAT-03 (pilot host) crossed the plan seam within a day of DEC-159 landing, and the first live
handoff note was written unprompted — content exactly to spec: trust entries carrying
`verified-at <sha>` and an honest `UNVERIFIED by me at source — I accepted pm's reading` on the
heaviest premise, dead ends with pointers, a validated `## Next`. Three findings from watching it:

1. **Cap 40 → 60.** The note ran 49 lines with zero fat — every line changed what the successor
   does. A cap the first compliant artifact violates is mis-set; 60 keeps the not-a-second-STATE.md
   pressure while fitting a real four-section handoff. (Also fixed: INV-17's message printed
   `missing []` when only the length failed.)
2. **Run state.yaml gets the write-time gate (mechanizes DEC-154 fully).** The first post-deploy
   run violated INV-16 within hours (`lead_checks:`, top-level `note:`) — the entry-time sweep
   reports but demonstrably does not deter. check-domain.py now denies a run state.yaml Write
   carrying non-whitelisted or duplicate top-level keys, same pattern as feature.yaml/STATE.md/
   handoffs. The whitelist lives only in check-domain.py; the check-state INV-16 copy is retired
   (DEC-263).
3. **Run dirs without feature.yaml.** FEAT-03's whole plan phase ran before feature.yaml
   existed, during which no feature-keyed check could see it. The INV-18 flag added for that is
   retired with the run directories it keyed on, which are local working files (DEC-263).

Also surfaced, fixed out-of-band: deploy.sh never writes project state (by design, DEC-113), so
DEC-157's `budgets.max_total_cycles` default never reached the host project's `.harness/harness.json` — the
handoff's Trust section caught the discrepancy against SKILL.md. Added to that project directly; the
general path for config-schema additions remains `/harness-init --upgrade`, and a DEC that adds a
harness.json key must say so.

## DEC-162 — The glossary gets a checkable moment; domain-modeling is otherwise already resident

Assessed Matt Pocock's `domain-modeling` skill for adoption (the user's ask). Finding: DEC-149
already cloned its core into `harness-spec-driven`'s glossary section — challenge drift, sharpen
fuzz, code-wins, update-inline, glossary-never-a-spec — and its ADR three-part test is verbatim
the D-NN bar, where harness's version is stronger (approval-gated). Not adopted, deliberately:
multi-context maps (`CONTEXT-MAP.md`) — no project has bounded contexts yet, and speculative
structure fails the deletion test.

What WAS missing is enforcement: `.harness/codebase/glossary.md` was "create lazily when the
first term is resolved," and across three shipped pilot-host features that fired zero times — while a
four-status enum and a review-loop vocabulary were being pinned. The same failure shape as any
obligation recorded only in prose — "run the map first" lived that way, and a feature build ran
before the map: a duty attached to no checkable moment does not happen. pm's
domain has granted the path since DEC-149; nothing assigned the work.

Two changes: mission map now assigns pm `glossary.md` alongside `product-surface.md` — the map
is the checkable moment the language gets recorded; and check-state INV-19 warns (INV-14's
level: flows still run) when a mapped codebase has no glossary. Existing mapped projects get
seeded from their shipped features' pinned vocabulary rather than waiting for a re-map.

## DEC-163 — A null test runner over a real surface is a gap that gets escalated, not absorbed

`cmd: null` is the honest record dev-ops is required to write when it finds no runner for a test
kind (never invent a plausible command — DEC-100-era rule, still right). What was missing is what
happens next. qa resolves a null kind to a **soft skip**, so an SC resting on it can never be met
and never fails loudly; pm, correctly avoiding that trap, quietly stops writing SCs against the
kind. The result is a gate that looks real and does nothing, chosen by nobody.

Measured in the pilot host: `ui`, `eval` and `integration` are all null, while the codebase map describes
`ui-surface.md` at 292 lines, `llm-patterns.md` at 203, and `data-flows.md` at 315 — three real
surfaces with no runner. Across three shipped features nothing ever escalated it; FEAT-01 had to
note in its plan that `cross_module`'s integration evidence "records as skipped, carried by
unit+functional", and FEAT-03 pinned all 17 SCs to the two kinds that exist. Correct planning,
invisible consequence.

**The discriminating check is the codebase map** — it already records which surfaces exist, so a
null runner matters exactly when its surface view is more than a self-scoped-out stub (a CLI with
no `ui` runner is fine; a web app with none is not). Three surfacings, one per audience:

- **check-state.py INV-20** (warn-level, INV-14's level — flows still run): a null kind whose
  mapped surface exceeds a stub is reported at every `/harness` entry, naming the kind, the view,
  and both remedies. Verified: fires on exactly that host's three, silent on the two with runners.
- **BRIEF `## Verification gaps`** (`harness-brief`): pm may never rest an SC on a null kind — that
  much was already implied — and now must record, where the user signs, what is therefore NOT
  proven and what carries it instead. The approval gate is the visibility moment.
- **Onboarding** (`harness-init`): every remaining null kind is put to the user as a decision —
  stand up the runner now, or accept the gap knowingly — with an accepted gap going to the backlog.

Not mechanized: nothing blocks a feature over a null kind, deliberately. A missing runner is a
priority call the user makes, and hard-failing on it would stop work the org can still do honestly
(the DEC-134 lesson about bounds that protect nothing).

## DEC-164 — Grilling is blocking step zero: dialog to clarity before the org spends a spawn

pm plans from what it is told, and the org's most expensive failures start as unstated assumptions:
**five premises briefed as fact were FALSE at HEAD** on one feature, caught only because a
successor re-verified them. The cheapest place to find that is in conversation with the user, before
any spawn. Adopted from Matt Pocock's `grilling`/`grill-me` and the transferable half of
`wayfinder` (MIT), re-homed onto harness machinery.

`harness-grilling` is **main-session only** — the sole tier with a user channel (DEC-120), and an
agent that answers its own questions has broken the discipline. The rules: one question at a time
with a recommendation attached; **facts are the agent's to find, decisions are the user's**;
dependencies first; challenge language against `glossary.md` as you go; never act until the user
declares shared understanding.

From wayfinder, three ideas earn their place without its machinery: **name the destination first**
(it fixes scope, so everything else is judged against it), **fog of war** (`## Not yet specified` —
in-scope questions not yet sharp enough to state; the test is the question's sharpness, never
whether you can answer it), and **out of scope** (ruled beyond the destination; scope, not
sharpness, lands it there). The artifact is `.harness/notes/grilling-<slug>-<date>.md`, one screen,
whose `## Settled` seeds BRIEF's REQs and whose `## Facts I verified` saves pm a research pass —
handed to pm as a **path**, never a transcript.

Wired blocking at two doors: `/harness-plan` step zero, and `harness-init`'s interview (whose
answers also seed `harness.json`, the domain description, and the first glossary terms). Skipping
it is the user's explicit call, never the main session's assumption.

Wayfinder's full form was deferred here and **adopted at DEC-165** once the user named the actual
goal (vague → plannable, which is wayfinder's own purpose): as local markdown under
`.harness/efforts/`, never on the tracker, since DEC-138 makes the mirror outbound-only and the
frontier is a read.

## DEC-165 — Wayfinding adopted: a local-markdown map for ideas one sitting cannot hold

DEC-164 deferred wayfinder's full form as speculative. The user corrected the premise: the point of
grilling *and* wayfinding is one pipeline — take an idea from vague to clear enough that (a) we are
aligned and (b) it can be handed to planning. That is wayfinder's own stated purpose, and the org
had only the one-sitting half of it. Roadmap-scale product thinking from the field (framing a product as
"the visibility, context and system-of-record layer" for a whole operating domain) is exactly the shape a single conversation cannot settle.

Adopted, with the three things `harness-grilling` structurally could not do:

1. **Persistence across sittings.** The grilling artifact is a one-shot record with no notion of
   what is takeable next. A map at `.harness/efforts/<slug>/` — `MAP.md` (index) plus
   `tickets/T-NN-<slug>.md` (one decision each) — survives between sessions; the **frontier** (open
   tickets whose blockers are closed) is what a fresh session reads to know where to stand.
2. **Ticket types, because not every unknown is a conversation.** `research` (agent alone — a
   decision waiting on a fact is the agent's job, never a question for the user), `prototype` (build
   something cheap to react to when "how should it behave" is the question), `grilling` (the
   default), `task` (something must exist before a decision is possible). A HITL ticket the agent
   answers itself is a fabricated decision — worse than an open ticket.
3. **One decision per session** (research excepted) — which also carries DEC-159's discipline into
   the pre-feature phase: a long session writes worse answers, and the map is what makes stopping
   free.

Two harness-specific rulings. **The map is local markdown for now** — and the first stated reason
for that was WRONG, corrected here: DEC-138's outbound-only rule governs mirroring *approved*
feature work ("issues are pm's research INPUT at plan time… after approval, sync is strictly
OUTBOUND"), and wayfinding happens entirely before any approval, so it was never constrained by
it. The honest reasons are practical: markdown works with no network, no repo and no `github.sync`,
adds no read paths to `gh-sync.py`, is committed with the code (so it lands in PR diffs and
outlives the transcript window), and keeps one copy of the truth.

**The source skill supports both modes** (tracker when provided, "default to the local-markdown
tracker" when not), and the user's stated preference is the faithful tracker form — map issue
labelled `wayfinder:map`, tickets as sub-issues, native blocking edges, assignee as the claim,
resolution as a comment — because a map that spans days is a *shared* artifact and GitHub is where
a human can read it, add a ticket, or see the frontier render without opening a session. **Not
built yet, deliberately, pending the user's go-ahead**; when it is, tracker-mode is preferred where
`github.sync` is on with markdown as the fallback, and the "decision as an issue invites drive-by
reopening" concern from DEC-138 does not transfer — that guards *signed* D-NNs, while
wayfinding decisions are provisional by construction.

**Charting and resolving are separate sessions** — a session that charts and then starts resolving
does both badly.

The entry test keeps the two doors honest: fits one conversation → `/harness-grilling`; the destination
itself is fuzzy or decisions wait on facts and prototypes → `/harness-wayfinding`; a grilling that
stalls on "we cannot answer that until we know X" gets **promoted** to a map carrying what is
settled. A map with three tickets you could have talked through was a worse conversation.

Terminus, either door: decisions, never deliverables. `/harness-plan` takes the artifact path —
`## Decisions so far` is what pm authors REQs from, `## Out of scope` is what keeps BRIEF scope
honest, ticket resolutions are there to zoom. pm still owns REQs, SCs and tasks; wayfinding removes
the fog, not pm's job.

## DEC-166 — Wayfinding switches to the tracker: sub-issues, native blocking, assignee-as-claim

DEC-165 built the markdown map and recorded the tracker form as preferred-but-unbuilt. Built now, on
the user's go-ahead, and **verified before building rather than assumed**: `gh` 2.92.0 with
`repos/{repo}/issues/{n}/sub_issues` and `repos/{repo}/issues/{n}/dependencies/blocked_by` both
live on the pinned repo, so the faithful wayfinder shape — map issue, tickets as sub-issues, native
blocking edges, assignee as the claim, resolution as a comment — is fully implementable with no
degraded body conventions.

Why the tracker wins where it is available: a map that spans days is a **shared** artifact. The
human reads it, adds a ticket, or sees the frontier render in GitHub's own UI without opening an
agent session — which is the entire point of a map versus a one-shot grilling record. Storage is
chosen by **config, not preference**: `github.sync: true` and a working `gh` → tracker; otherwise
local markdown, which stays fully supported (no repo, no network, no sync still works).

**`bin/wayfind.py` owns every tracker operation** — `map` · `frontier` · `chart` · `ticket` ·
`block` · `claim` · `resolve` — because three of them are traps by hand, which is exactly the
test for when prose must become a script: the sub-issue API takes the child's internal `id`
and NOT its `number` (a number silently attaches the wrong issue or 422s); the frontier is a
compound query (open AND every blocker closed AND unassigned) that no single `gh` invocation
expresses; and a ticket created without its `wayfinder:<type>` label is invisible to every later
query. Mutations are **dry-run until `--apply`** (deploy.sh's precedent — this writes to a shared,
human-visible surface, so the plan is shown first), and the script refuses to run at all when
`github.sync` is off, pointing at markdown mode instead.

Read paths verified live against the pinned repo; write paths are dry-run verified only — the first
real `chart --apply` is their live test, deliberately not run against a production tracker to avoid
leaving a test map behind (GitHub issues do not delete cleanly).

Recorded because it is the reasoning that changed: DEC-165's original objection — that DEC-138's
one-way rule forbade this — was **wrong**, and was corrected in place. DEC-138 governs mirroring
*approved* feature work and explicitly sanctions issues as pm's research input at plan time;
wayfinding runs entirely before approval, so the frontier being a read breaks nothing. The adjacent
concern ("a decision as an issue invites drive-by reopening") guards *signed* D-NNs — wayfinding
decisions are provisional by construction, and reopening one is the point of a map.

## DEC-167 — Frontier rounds for speed; GitHub is the canonical store, with no markdown shadow

Two corrections after DEC-166, both from the user's reading of how it would actually feel to use.

**1. "One decision per session" was over-read as slow.** The rule bounds how deep a single decision
is explored (DEC-159's anti-degradation logic); it never required serialising *independent*
decisions, and frontier tickets are by construction unblocked by each other. Two speed levers,
neither costing rigour: fire every frontier `research` ticket in **parallel** at once (no user
needed, and fog most often hangs on facts), and put the frontier's HITL tickets to the user as **one
numbered round** with a recommendation each — Matt Pocock's `batch-grill-me` shape, which is the
same author's answer to the same problem. Drop back to one-at-a-time the moment a question needs
real exploration or an answer would change what the next question is; that is a dependency, and
dependencies serialise. `wayfind.py round <n>` computes both lists. Also clarified: **a session is a
context, not a calendar day** — six back to back in an afternoon is the intended use and costs one
map reload each, so "clarity as fast as possible" and "context-cheap" are not in tension.

**2. Tracker mode has no markdown shadow.** `resolve <n> <file>` implied a local file per decision,
which would recreate the two-copies drift this org keeps finding (the digest.md gap, the qa-gate
matrix table). Now explicit, and `--body "<text>"` is the default path so a short answer needs no
file at all: the **dialog** is saved nowhere (it is the transcript — ephemeral, and a verbatim log
is not a decision); the **decision** is the ticket's resolution comment; the **gist** is one line in
the map's `## Decisions so far`; a substantial **asset** is a repo file *linked* from the comment,
never pasted and never a second copy. Markdown mode remains the whole store only when
`github.sync` is off — never alongside.

**And the gist is written by the tool, not remembered by a human.** `resolve` now REQUIRES
`--gist "<one line>"`, discovers the ticket's map itself (the sub-issues `parent` endpoint —
verified live), and appends the line to that map body's `## Decisions so far` in the same
invocation as the comment and the close. Three drift holes closed at once: a resolution recorded
only on its ticket (the map silently stops being an index), a gist written on the sub-issue instead
of the map, and a hand-edited map body diverging from what the tickets say. It refuses to run if the
map has no `## Decisions so far` section, rather than putting the line somewhere plausible.

**The round mechanism belongs to both doors, on a two-axis test.** `harness-grilling` said "one
question at a time" flatly while its sibling batched the frontier — a contradiction between two
skills the same session loads. Both now carry one rule, and the first draft of it conflated two
different axes; corrected: **batch only what is BOTH independent and shallow** (a recommendation
plus a pick settles it). Serialise anything **dependent** (an answer changes the later questions) or
**deep** (it needs back-and-forth to reach an answer) — independence alone does not make three deep
questions one round, and depth alone does not make two shallow ones serial. `prototype` tickets are
never line items in a round: the artifact *is* the exchange, so it gets its own thread even when it
sits on the frontier beside batchable questions. A ticket on the frontier only because its
dependency was never wired is not independent, it is mis-wired. **The user's stated preference
outranks the whole heuristic** — how they want to be asked is their decision, not a tuning
parameter.

## DEC-168 — Sub-issue closure does not cascade, in either direction (measured)

Probed live in `mruangutai/harness` (scratch issues #1 parent, #2/#3 subs, all since closed and
annotated) because `close-task`'s correctness under the sub-issue model depends on it and nothing in
the docs consulted stated it. Three results, all favourable:

| Action | Result |
|---|---|
| close ONE sub of two | parent stays **open**; summary → `completed: 1, 50%` |
| close the LAST open sub | parent **stays open**; summary → `completed: 2, 100%` |
| close the PARENT with two open subs | subs **stay open** |

So closure is entirely manual in both directions. What that buys the DEC-138 sub-issue migration
(explored in `.harness/notes/explore-pm-tickets-subissues.md`): `close-task` on a task's sub-issue
closes exactly that task — the FEAT-03 "CLOSE-TASK HAZARD, ELEVENFOLD" cannot recur; the parent must
be closed deliberately at ship acceptance, so it never drifts closed on its own; and a parent closed
early cannot silently orphan-close outstanding tasks.

One operational gotcha for any implementation: **`sub_issues_summary` is eventually consistent.** It
read `total: 1` immediately after the second attach and corrected to `total: 2` seconds later. Never
assert on it right after a write — the same class of mistake as reading a cost meter before it
settles.

## DEC-169 — An absence check is never a criterion on its own; pair it with a presence check

Demonstrated, not argued. SC-13 required that `.claude/skills/harness/SKILL.md` stop stating the
closure contract FEAT-03 reversed, checked as
`grep -c 'closes its issue and everything it absorbs' == 0`. Run against three variants of the file:

| Variant | clause gone (need 0) | `ship` row present | parent conditional | `close-task` documented |
|---|---|---|---|---|
| original | 1 | yes | no | yes |
| **two lines deleted** | **0 — PASSES** | **gone** | no | **gone** |
| corrected | 0 | yes | yes | yes |

`sed -d` on two lines satisfies the criterion completely and destroys the org's only record of when
to run `close-task` and when to run `ship`. An orchestrator reading the result would never close a
task issue or a milestone again — a worse defect than the stale prose, shipped behind a green gate.

What saved SC-13 was its second clause, which is not a grep: *":144's ship row must name the parent
AND name it conditional on recorded origin."* Deletion cannot satisfy a requirement that something
**be present and say something specific**. That is also why SC-13 is `verify: inspection` and not
`automated` — the automatable half is precisely the half that can be gamed.

**The rule: an absence check proves only that the wrong words are gone, never that the right words
are there. Every absence check needs a presence check beside it, or `rm` passes the gate.** It
applies to prose greps, to code greps, and to test assertions equally.

Third instance in one feature, which is why it is written down rather than re-derived:
- **MF-1** — SC-06's absence-greps, as first written, asserted the removal of code that must
  *remain* (the retained list GETs build the same endpoint string as the extracted writes), so the
  obvious repair would have voided the SC. Fixed by discriminating on payload form, and by asserting
  absence in **both** close forms rather than one.
- **B-2** — a test label claiming "for the new subcommand" above an invocation of an old one. A false
  label travelled two review tiers as a measurement and produced a report of a gap that did not
  exist.
- **SC-13** — this entry.

Applies forward to `harness-verification-rules` and `harness-code-review` as a review question:
*for every absence assertion, what presence assertion sits beside it?* An SC with only the first
half is not verifiable, however green it runs.

**The assertion's subject — the wider class (issue #979; moved here from `harness-code-review`
under FEAT-60).** Nine real instances shipped past review because each looked like verification and
verified nothing: an assertion whose subject was not the thing it claimed to bind — prose about a
mechanism, not the mechanism; a design document, not the API; a stub, not the collaborator; a
substring, not the count; a comparison that is false either way, not the operator under test. None
failed loudly; all went green. The review question is therefore two questions: *what subject does
this actually bind* (a test named `test_omits_deleted_tool` that greps a sentence binds the sentence),
and *what would have to break for this to fail* — if no concrete change to the subject reddens the
assertion, it is decoration. Naming a mutant and confirming it reddens is the strongest answer; a
plausible English sentence is the weakest and is not sufficient for a criterion that claims to
exclude a specific wrong implementation. Measured live: an under-threshold fixture whose value made
both `28614 > 200000` and `28614 >= 200000` false, so the operator could be swapped and nothing
reddened. Two adjacent shapes from the same instances: a fixture standing in for a nested or
externally produced artifact must say what it was captured *from* — "a main-session capture" tested
green while never exercising the nested-subagent case the feature existed for; and a claim about
host behaviour is only as good as the mode it was measured under — `bun run` and `bun test`
resolved three different copies of the same package in this project's own history.

## DEC-170 — The advisor is the org's only turn-level independent reviewer; its influence gets disclosed

The user observed that nearly every agent calls the `advisor` tool and asked whether it is needed.
Two facts, both verified:

- It is attached by a **user-level setting** — `advisorModel: opus` at `~/.claude/settings.json:112`
  — not by the harness. **Zero agents declare it in `tools:`.** DEC-155 noted this and called it
  outside the org's authority; that was right about the *setting* and wrong about the *discipline*.
- **Its spend is invisible to the meter.** No `advisor` row exists in any `cost-report.py` block; the
  recorded names are the 16 harness agents plus `Explore`, `fork`, `general-purpose`, `Plan`. Every
  call forwards the agent's full transcript to Opus, and none of it is attributed. Part of every
  reported overrun — FEAT-03's 3.0x, FEAT-04's plan phase at budget — is unattributed by
  construction.

**Considered and rejected: make the LEAD the advisor.** The user's proposal — the lead already holds
the context, so a member should ask it. It fails twice:

1. **Mechanically.** Members hold `[Read, Glob, Grep, Edit, Write, Bash]`; **no agent holds
   `SendMessage` or `Agent`**, so there is no synchronous upward channel by design. A member's only
   route to its lead is its return, so "ask the lead" costs a full spawn round-trip — return with
   `open_questions`, lead reads, re-dispatch — one cycle per question, against an advisor's
   near-zero latency.
2. **Structurally.** The lead authored the dispatch: it chose the approach, wrote the anchors, framed
   the problem. It cannot audit its own framing. The org says so about itself in four Expertise
   entries by different agents — product-lead P-01 *"pre-argued framing is the least trustworthy
   input a lead receives"*, P-03, P-06, G-03. And the one advisor catch on record is exactly that
   class: *"the advisor caught that I had never re-read `statementsFixture.ts`"* (pilot-host pm, OBS-02) —
   an omission the lead would likely have shared, because the lead handed the anchors down.

**So the advisor's differentiation is real and specific: independence from the dispatch chain.** The
validator squad supplies that at the **run** level; the advisor supplies it at the **turn** level,
where the org has no other mechanism at all. It is kept.

**The defect is not its existence, it is its invisibility.** Everything else in this org passes state
by file path and records what changed a decision; advisor advice is neither recorded nor gated, so a
load-bearing catch is indistinguishable from the agent having thought of it alone. **The rule: an
agent whose decision or verdict changed because of advisor input says so in its DIGEST**, naming what
changed. Same provenance discipline DEC-138 states for what the mirror may post — free to comply
with, and it turns a fourth reviewer from invisible into auditable.

**Not decided, deliberately: whether to keep it on.** No cost decision should be made while the meter
is blind. Open questions for whoever picks this up: can `advisorModel` be scoped to the main session
only, and what does one call actually cost? Answer those before trading away catches that have
provably worked.

## DEC-171 — The no-dependency clause is reversed: PyYAML is permitted, and hand-rolled YAML regex goes

**PyYAML is permitted.** The earlier zero-dependency ruling — no YAML library, the manifest reader a
narrow line scanner so these could run on any machine without an install step — was measured false:
the scanner dropped an entire run from `runs` on a legal trailing `# comment`. Everything else in
DEC-101 stands; only the dependency clause is reversed. The wider files-only constraint in CLAUDE.md
also stands — no CLI, no build step, no template generator.

**What forced it.** Issue #11: `check-state.py`'s run parser is a three-line regex,
`id:\s*(\S+)\s*\n\s*squad:\s*(\S+)\s*\n\s*verdict:\s*(\S+)`. Because `\s*\n` admits only whitespace
after the `id:` and `squad:` captures, a trailing `# comment` — legal YAML, and the house style on
45 lines of FEAT-03-subissue-mirror's `feature.yaml` — makes the match fail and drops the **entire
run** from `runs`. That silently fails open on three invariants at once: INV-6 (`review_sha` pinned
when a validator run exists), INV-7 (`cycles_used` >= FAIL count), INV-8 (run dir exists). Exit 0,
no message. It has not fired only because the two vulnerable lines happen to carry no comments, and
one author who hit it wrote the warning into the data file instead of fixing the parser — a comment
beside FEAT-03's `squad:` line, which went away with the YAML file itself under DEC-191.

**Why the line scanner was always going to lose.** This defect shape is documented repeatedly in-tree,
and #11 is not its first appearance. the run parser's own comment (check-state.py lines 105-107 at the time; the record is read by `Ctx.record`, `check_state/ctx.py:403` since FEAT-69) named two priors —
the digest parser (DEC-123) and INV-4 (DEC-129), both single-format bugs — alongside DEC-101's own
INV-12 false positive the first time a real orchestrator wrote block-form YAML. Separately,
`validate-digest.py:247-272` documents **five** hand-patches of the same class, one of which (F4) is
a trailing-`#`-comment fix identical to #11, found and fixed independently. A regex encodes
one serialization of a format that has many; every legal variant an author later uses is a silent
failure. The cost of the constraint stopped being "no install step" and became a recurring class of
fail-open bugs in the code whose entire job is to catch fail-open bugs.

**What replaces it.** A real `yaml.safe_load` wherever the harness reads YAML. The reversal *permits*
the dependency; it does not mandate the rewrite happen everywhere at once — but the direction is
settled, and new code does not hand-roll a YAML parser.

**PyYAML is REQUIRED, and there is no fallback.** A loud fallback to the comment-tolerant line scan
when the library is absent was tried and reversed: a fallback keeps a hand-rolled YAML parser at
every call site, which is exactly what this reversal exists to delete, and of two code paths the
fragile one is the one that never gets exercised, so its bugs are found in production or not at all.
A missing PyYAML is an error, stated loudly, not a quieter mode of operation. It is enforced as a
seventh entry in `harness-init`'s six-prerequisite HARD GATE — check the import, and if it fails STOP
and print the install command, exactly as that gate already does for a script it cannot run. Not a
`requirements.txt`: nothing in the harness would read it, and it would be the first dependency
manifest in a repo that is still files-only.

**`check-domain.py` and `bash-write-guard.py` fail CLOSED on a missing PyYAML.** This is a deliberate
exception to DEC-101's fail-open rule, and the distinction is what the failure means. DEC-101 fails
open on a *missing manifest* because an unconfigured project has nothing to enforce, and on an
*unparseable payload* because that is the hook's own bug — blocking on either would wedge every write
over a condition the hook cannot fix. A missing PyYAML is neither: the project IS configured, the
hook has no bug, and there is exactly one action that resolves it. Failing open there means domain
enforcement is silently off precisely when the environment is wrong.

**The bootstrap escape, and why it is not a loophole.** Fail-closed plus an install-time prerequisite
would brick any existing project that pulls the update without re-running init: every agent write
blocked, including the writes that would fix it. So the first session that hits a missing PyYAML
prints the install command and **permits writes for that session only**, blocking from the next
session onward. The steady state is closed; the escape exists so the failure is recoverable from
inside the tool, and it expires by construction rather than by anyone remembering to remove it.

**Two hazards for the implementer, both real:**

- **`safe_load` returns typed values; the regex returned strings.** `cycles_used` was read as
  `cu.isdigit()` (check-state.py line 120 at the time; `check_state/feature_record.py:183` since FEAT-69) — an `int` under `safe_load`, and `.isdigit()` on an `int` raises.
  Every consumer of a parsed value must be walked for str-assumptions.
- **A bare date-shaped scalar becomes a `datetime.date`.** Run ids like `2026-07-31-01-product` carry
  trailing text and stay strings, but an id that is exactly `2026-07-31` would silently become a date
  object and break the run-dir path join.

**Do not pin `/usr/bin/python3`.** Apple's system Python ships PyYAML 6.0.1, which makes pinning it
look free. It is macOS-only and deprecated for scripting; it would make the harness unrunnable on
Linux, in CI, and in the distributable package this repo is aiming at.

## DEC-173 — "nothing happened" gets a spelling: `n/a`, and declining a gate is not passing it

An audit of every persona's did-nothing state (`.harness/notes/audit-digest-schema-nothing-happened-2026-08-02.md`,
reproducer beside it) found **6 of 7 could not report it truthfully**. In five, the honest value was
REJECTED while a false one was ACCEPTED — the schema actively selected for the lie:

| persona | honest | was rejected in favour of |
|---|---|---|
| `dev` | `suite: n/a` | `suite: pass` — the suite passed, when nothing ran |
| `qa` | `suite`/`matrix_ok: n/a` | `pass` + `matrix_ok: true` — **the only blocking gate, recorded as passed because the suite could not run** |
| `reviewer` | `severity_max: n/a` | `info` — indistinguishable from "reviewed it, found info-level issues" |
| `visual-designer` | `contract: n/a` | `written` — asserts a DESIGN.md exists |
| `pm` | `surface`/`risk: n/a` | `S` + `low` — asserts a small, low-risk feature |
| `lead` | `members: []` + `steps_run: 1` | *(nothing accepted — see below)* |

**This is the fail-open shape the file exists to prevent**, turned inward. The accepted value does not
merely lose information; it collapses *this did not happen* into *this happened, benign result*. The
orchestrator routes on four of these fields.

**The fix reuses the mechanism that was already here.** `NULLABLE` gains `suite`, `matrix_ok`,
`severity_max`, `contract`, `surface`, `risk`; the existing short-circuit already accepts
`none`/`null`/`n/a` for a nullable scalar. **`n/a` is the spelling to use** — all three parse, but one
vocabulary across sixteen agents is the entire point of DEC-121, and three synonyms is how the
near-miss problem gets reinvented.

`dev-ops`'s `suite` already carried `n/a` and every other occurrence did not: the vocabulary was
extended once, locally, where someone hit the wall, and never propagated. That member is now removed
as redundant — one mechanism for "did not happen", not two that drift.

**Declining a gate is not passing it — and the rule is keyed by PERSONA, not by field.** Widening
`NULLABLE` alone would have created a new fail-open: `matrix_ok: n/a` with `VERDICT: PASS` is the same
unearned pass in new clothes. But a field-only rule is wrong, and testing proved it — it rejected
`dev-ops`'s legitimate `suite: n/a` + `PASS`, where `test_matrix` maps `config`/`scaffolding`/`docs`
to `[]` (DEC-100) and "no tests apply" is the correct outcome. So `GATE_FIELDS` is
`{"dev": {"suite"}, "qa": {"suite","matrix_ok"}}` — only the roles whose PASS is *earned by the gate*
are bound by it. A `reviewer` scoping out of a diff with nothing for its role to judge passes with
`severity_max: n/a`, legitimately.

**qa's `suite` has the same "no tests apply" case, and it is computed, never claimed (#2139).** When the
plan has started work and every started task names a known `test_matrix` row whose `always` AND `when:`
kinds are all explicitly `status: excluded` (a null `cmd` on an active kind is misconfigured, never an
exclusion — DEC-187), qa may return `suite: n/a` with `VERDICT: PASS`, `matrix_ok: true` and
`kinds: []`. Without this, a docs-only feature's honest qa return was refused and qa ran an unrequired
suite to write `pass`: the fabricated-record shape this decision exists to prevent. `when:` kinds count
because their applicability is qa's judgement (DEC-212) and cannot be ruled out mechanically, so
`bugfix` and `config` never qualify. It fails closed: a reported kind, `matrix_ok` other than `true`,
an unknown row, no started task, or an unreadable plan or matrix keeps the gate binding, and
`matrix_ok: n/a` with PASS stays refused.

**What triggered the audit.** `harness-tdd-enforcement`'s under-specified-task refusal was written
with two DIGEST fields and no `artifact:`. The digest hook of the time rejected it with **exit 2**, so
the guard against under-specified tasks was told it had committed a contract violation at the moment
it fired; under the former Claude Code host the forced retry set `stop_hook_active` and exited 0,
shipping **unvalidated**. Completing that example without fixing `suite` would have enshrined
`suite: pass` — a lie — in a normative template. It now reads `suite: n/a` and validates in both CLI
and hook mode.

**NOT fixed here; it needs a decision rather than a patch:**

1. **B-13, the `lead` row** (recorded under Open Questions in
   FEAT-03-subissue-mirror's `STATE.md`, raised independently by product-lead and validator-lead).
   `members: []` with `steps_run > 0` is rejected as "never
   legitimate", but a lead applying its own Expertise ops genuinely self-executes a step. This is
   doctrinal — *may a lead execute work at all?* `harness-zero-micro-management` says route, never do;
   the distillation dispatch says otherwise in practice. Resolve the doctrine, then the encoding.

The second open item recorded here, the `stop_hook_active` pass-through that accepted a blocked
agent's second attempt unvalidated, is closed: `validate-digest.py` no longer honours the field and
validates every yield, so a wrong correction is refused like the first attempt
(FEAT-2397-omp-native-cleanup, .harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml,
decisions[id=D-04]). A declined gate is still reported honestly, never as a pass.

## DEC-174 — Self-hosting stops at the enforcement layer: the harness plans its own work, it does not execute changes to its own guards

Raised by the user after a day of building FEAT-05 through the harness: *"my sense is that we shouldn't
be using harness to build harness."* Substantially accepted, with the boundary drawn narrower than the
full claim.

**The evidence, all from 2026-08-03 and all on this repo.** `run-unit-tests.py`, `check-docs.sh` and
`check-state.py` were green, and the fourth gate, `gen-decisions-index.py --check`, was no gate at
all: `--check` was never a supported mode. Before argv validation landed at `ffbdbfa1` (2026-08-05),
an unrecognized argument fell through to the WRITE path, so that exit 0 was a regeneration of
`DECISIONS-INDEX.md` that overwrites exactly the drift a check would have reported; it could not
prove index drift. Use
`gen-decisions-index.py --stdout | diff - .harness/harness/docs/DECISIONS-INDEX.md`. Those three
real gates were green while:

- four `.harness` YAML files did not parse, `team-config.yaml` among them, its `[` unclosed since a
  space-`#` opens a comment inside a flow sequence, so **every key from `orchestrator:` onward was
  unreachable to a real parser** — the entire team roster;
- `harness-tdd-enforcement`'s normative refusal template was **rejected by the harness's own
  `SubagentStop` validator**, six contract violations, so the guard against under-specified tasks was
  told it had violated the contract at the moment it fired;
- six of seven personas could not report a did-nothing state truthfully, and in five the schema
  **accepted the false value and rejected the honest one** (DEC-173).

**Self-hosting caught none of these.** They were found by hand, and the largest by chasing a red unit
test that could reasonably have been dismissed as an expected RED gate. A system whose self-checks pass
while its own manifest is unparseable is not checking itself.

**The circularity is not uniform, which is why the answer is a carve-out and not a repeal.**

| layer | self-hosted? | why |
|---|---|---|
| grilling, BRIEF, PLAN, review panel, goal-check | **yes, keep it** | none of it depends on the code being changed; FEAT-05's grilling and plan were good work and caused none of the day's trouble |
| agent roles, digests, expertise | yes | drift risk, not circularity |
| **hooks, validators, gate scripts** (`check-domain.py`, `bash-write-guard.py`, `validate-digest.py`, `check-state.py`) | **NO** | the artifact under change is the artifact doing the checking |

Everything painful on 2026-08-03 sits in the third row: which copy of `check-domain.py` a hook fires,
whether DEC-173 governs any agent, whether 13 edited agent templates are even live, and a fail-closed
conversion that can block the write that would fix it.

**The ruling.** A change to the enforcement layer is made **directly** — ordinary edits, tests run
explicitly, a human reading the diff — not dispatched through a team run whose gates are the thing
being changed. Planning such a change through the harness remains fine and useful; **executing** it
through the harness is not.

**Two structural smells that justify the line, recorded because they generalise:**

1. **The bootstrap escape.** FEAT-05 had to design a one-session escape so a fail-closed hook could not
   brick the write that fixes it. Needing an escape hatch *from yourself* is the signature of
   circularity, not a missing feature.
2. **Cost shape.** $92 went to planning before a single line of code, on a change whose core is roughly
   fifty lines of Python. The ceremony is calibrated for product features, not for editing the ceremony.

**What this costs, stated honestly rather than argued away.** Dogfooding is real pressure and it worked:
this one day produced DEC-142's name-vs-title gap, DEC-173's schema class, and the invalid-corpus
finding — all because the harness was actually run. Removing the enforcement layer from self-hosting
removes some of that pressure, and it weakens the claim that a CTO can ship reliably through this thing.
The trade is accepted anyway: **finding bugs by running a $240 team flow is a worse deal than finding
them with a test.**

**Not decided here:** whether harness development should use the ceremony at all for non-enforcement
work. The user considered stopping self-hosting entirely and chose the carve-out; the stronger position
stays available and is a stage question, not a correctness one.

**The enforcement layer, enumerated:** `check-domain.py`, `bash-write-guard.py`,
`validate-digest.py`, `check-state.py`, `check-plan-routes.py`, `dispatch-guard.py`,
`branch-create-gate.py`, **and the test file of each.** The category in the table above governs and
the list only records it — a script joins on the day it becomes a gate, and this entry is updated
when that happens.
`check-plan-routes.py` is a gate because DEC-183 made it a step of the required `integration` CI job;
`dispatch-guard.py` is one because it refuses dispatches, having declined a `harness-orchestrator`
dispatch over a `model` parameter.

***A gate's test is inside the line, and that is the part worth arguing.*** The narrower reading —
that editing a gate's TEST leaves the gate itself checking, so the rationale does not bite — was put
and rejected. **A gate's test is the only thing proving the gate discriminates.** Three separate
assertions in this repository were found unable to fail: a verify slicing a marker that did not exist
so every absence grep passed vacuously; a case searching stdout for a traceback that goes to stderr;
and a citation resolver that truncated `case_25b9` to `case_25`, found `def case_25():`, and reported
the exact phantom it was built to catch as resolved. Every one was invisible to green gates. A test
edited under gates that cannot see it is the same circularity one level out.

*Where the line falls for a library a gate calls.* A module a gate imports is not itself a gate. A
squad may write the library, and **the cutover that makes a gate use it is main-session-direct**,
proven by showing the gate's violation set is identical before and after. The gate's behaviour
changes only by a hand the carve-out governs.

**Harness develops itself in the live checkout and in worktrees under it; the factory workspace is
not a harness development mode.** Harness code can be edited from three checkout shapes and they do
not carry the same rights. A worktree sits UNDER the repository root, so `_inside(target, root)` holds
and it lands in the harness base with full rights, as does the live checkout. A factory-workspace
clone lands under `workspace_root`, outside the root, where control-plane globs are filtered — and
harness's own source lives almost entirely in `.claude/skills/harness/bin/**` and `.harness/**`, so a
factory-dispatched agent would be refused writes to most of what it was sent to change.
`mruangutai/harness` is therefore absent from `.harness/factory/fleet.yaml` `repos:`, which makes the
rule mechanical rather than prose, and `test-no-distribution.py`
`case3_absence_harness_is_not_a_fleet_member` fails if it is re-added. A harness path under the
factory workspace now belongs to no declared repository at all, so `check-domain.py --resolve` exits
**2** — "under the factory workspace but belongs to no repository declared in fleet.yaml". A reader
who has been told that route resolves to NOBODY, or that it is merely unsanctioned, is reading the
tree as it stood before the removal.

**Capability was never sanction.** The factory route was REACHABLE from the day FEAT-10 wrote it,
nothing ever made it ALLOWED, and nobody ever took it; before FEAT-15 a write to a factory clone got
no verdict at all and landed silently. Closing it costs nothing measurable today, because no factory
workspace has ever existed. It costs later: if harness ever wants factory-style parallel dispatch
across many issues, the fleet entry comes back and this ruling is revisited with it.

**The station board is declared PER REPOSITORY, and it is declared in that repository — never in
`fleet.yaml`.** Every repository's board lives in its own `.harness/harness.json` under
`github.board`, read from that repository's **default branch** by `product_config`/`board_for` and
validated by `validate_board`, the one board validator in the tree, which `gh_board.load_board` calls
directly and which RAISES rather than returning a verdict. Declaring the board in `fleet.yaml` was
tried in both available shapes and reversed — a fleet-level `board:` key, and then a `board:` mapping
with `number`, `station_field` and `stations` inside each `repos[]` entry — and `load_fleet` in
`.claude/skills/harness/bin/factory_config.py` now REJECTS both, naming the offending key and where
the board moved to. Ignoring a stray key instead would let a fleet declare a board nobody reads and
get silence back. `default_branch` did NOT move with the board, for a mechanical reason:
`factory_workspace` reads it in order to CREATE the checkout, so it cannot live inside the checkout.

The archived pilot repository was paired with **board 2**, read back live through `board_for` as `owner
mruangutai, number 2, station_field Status`. Its Status options carry the same six-value vocabulary
board 3 carries — `Backlog, Plan, Ready, Building, Review, Done`, in that order — reached by RENAMING
`Todo` to `Backlog` and `In Progress` to `Building`, retaining `Done`, and adding the three that were
missing. That cost **zero item writes** against the 118 finished issues of the 211 then on the board:
renaming a Projects v2 option keeps its id, so no card moved. `Ready` is deliberately empty — on that
board `Backlog` means filed-and-untriaged and `Ready` means promoted for the factory, so a claim run
that finds nothing has found the truth.

**Amended 2026-10-10 (#2141) — on an entirely main-session-direct plan the main session IS the
feature orchestrator.** When every task of a feature's canonical `plan.yaml` is
`execution_mode: main-session-direct` (the same plan-keyed answer `handoff_policy.exempt_reason`
gives), the main session holds ALL orchestrator duties itself: the `run-start`/`close-run` ledger
(`.claude/skills/harness/references/ledger.md`), the judgements, the review pin, the commit pen and
ship. It may dispatch `harness-product-lead` for the plan team, a panel or a patch, and
`harness-validator-lead` for validate or fix — never `harness-eng-lead`; it builds directly. Every
such prompt obeys the harness-zero-micro-management dispatch headers. The existing handoff_policy
exemption still means no handoff notes are owed. `dispatch-guard.py` enforces the one refusal: the
OMP main session dispatching `harness-eng-lead` for a qualifying feature exits 2 before any lead
preflight or claim, naming DEC-174 and the build-directly remedy. Mixed, team, absent, unreadable
or empty plans keep their prior outcomes, as do every other dispatcher and lead.

## DEC-175 — The engineering return declares which task it is answering: `task: T-NN|none` gates `task_verify`, and a self-reported gate FAILURE stops being a pass

Three things ship together and each is unintelligible without the others: the `task_verify` field, the
`task` field that governs it, and a second gate structure that catches a *reported failure* rather
than a declined report. All three live in `.claude/skills/harness/bin/validate-digest.py`, under the
DEC-174 carve-out — edited directly, tests run explicitly, a human reading the diff.

**1. `task_verify`, and it binds all five dev specialists.** A `dev` or `dev-ops` return must state
whether its PLAN task's `verify:` command actually passed — `pass` or `fail`, the enum at
`validate-digest.py:149` and `:160`. There is no dev-ops carve-out: `GATE_FIELDS` (`:92-93`) gains
`"dev-ops": {"task_verify"}`, so `task_verify: n/a` + `VERDICT: PASS` is rejected for dev-ops as it
is for the four `dev` specialists. This is *per field*, not per persona — dev-ops's `suite: n/a` +
PASS stays legal, because `test_matrix` maps config/scaffolding/docs to `[]` (DEC-100) and "no tests
apply" is the honest outcome there. Every PLAN task carries a `verify:`, so "no verify applies" is
never honest, and `n/a` there means refused or blocked.

**2. `task: T-NN|none`, and the conditional.** A return that carries no PLAN task — an architecture
review, an Expertise distillation, a debug or research pass, any lead-issued investigation — had no
legal value to write: omission rejected, `n/a` + PASS rejected, `fail` + PASS rejected, and `pass` a
lie about a command that never ran. So `dev` and `dev-ops` gain a REQUIRED `task` field matching
`T-\d+|none` (`TASK_ID_RE`, `:136`, `fullmatch` — the placeholder spelling `T-NN` is rejected), and
`CONDITIONAL = {"task_verify": "task"}` (`:117`) switches `task_verify`'s obligation off exactly when
`task` says `none`.

**The cheaper option was recommended, and the user rejected it — recorded so a future scan does not
re-suggest it.** The alternative was a fourth `task_verify` value, `no-task`: one string in two
schema sets, no new required field, no new validator logic. It was rejected because it reinstates a
**self-declared bypass carrying no receipt obligation**. REQ-08 makes a `pass` show its command and
that command's verbatim output; `no-task` obliges nothing, because there is no command it could ever
be asked to show. It was therefore *cheaper to abuse than lying* — the shape an earlier ruling in the
same feature had already rejected.

**`task: none` is still self-declared, and this entry says so plainly.** Nothing in
`validate-digest.py` reads the dispatch. What the ruling buys is not proof but *auditability*: a
task-id-shaped string in the same vocabulary the dispatch prompt is now required to carry verbatim
(`.claude/skills/harness-zero-micro-management/SKILL.md`, commit `0a34989`). The audit becomes a
string equality between two durable artifacts instead of a presence question with nothing on the
other side.

**3. The `task: none` branch is pinned, because that is where a conditional fails open.** Three
sub-rulings, each with its reason:

| when `task: none` | ruling | reason |
|---|---|---|
| `task_verify` omitted | legal | this is the branch the conditional exists to create |
| `task_verify: n/a` (or `none`/`null`) | legal, and the `n/a`-with-PASS gate does not bind | DEC-121 and `harness-handoff` tell every agent a field is never said with silence, so `n/a` is the spelling it was preloaded to write. Rejecting it would order an agent to violate its own contract. The explicit assertion has MOVED, not vanished — `task: none` is itself "I looked; there is no task", and it is required |
| `task_verify: pass` or `fail` | REJECTED, whatever the VERDICT | self-contradictory: the return denies there is a task's `verify:` command and then reports that command's result. Accepting it hands a PASS to a dev that carried a task, mis-wrote `task: none`, and reported `fail` |

**The interpreter fact that makes it fail closed, and it is load-bearing:** `str(None).lower()` is
`"none"` in Python. A helper written `seen.get("task")` instead of `seen.get("task", "")` would let a
*missing* governor switch the requirement off for every return that omits `task` — the conditional
failing open in its own first line. `_unbound` (`:119-130`) carries the `""` default and a comment
saying why; no governor value, or any value but `none`, means the requirement BINDS.

**4. The fail-value gate — a SECOND structure, distinguished by mechanism, not by field.** The
diagnosis, re-measured at `4091b36` by running each case through the validator rather than by reading
it: `GATE_FIELDS` was consulted only INSIDE the `field in NULLABLE and val in PLACEHOLDER_UNSET`
branch, so it could only ever see a placeholder. DEC-173 gave "did not run" a spelling and gated it;
**"ran and failed" was never gated at all.** `GATE_FAIL_VALUES` (`:108-110`) is consulted OUTSIDE
that branch (`:613-620`) and answers the other question, and it is additive — it appends rather than
`continue`s, so a value that is both a gate failure and a schema violation reports both. (`GATE_FIELDS`
now has a second consultation of its own at `:548`, in the missing-field message path, so that a
rejection message never names a value the validator will then reject — REQ-11.) It covers `suite` for `dev` and `qa`,
`matrix_ok` for `qa`, and `task_verify` for `dev` and `dev-ops`.

Its table is keyed persona → field → **the failing VALUE**, not a set of field names, because the
failing values differ in TYPE: `suite` and `task_verify` fail as the string `fail` while `matrix_ok`
fails as the boolean `False`. A string-keyed set would have silently never fired on `matrix_ok` —
the project's only blocking gate. The comparison is type-strict for the mirror-image reason:
`0 == False` is `True` in Python, so a naive equality would reject `matrix_ok: 0`-shaped values by
accident.

**5. `dev-ops` is deliberately EXCLUDED from both structures for `suite`, and the consequence is
residue, not an oversight.** DEC-100 justifies the `n/a` half and says nothing about `fail`, so
`dev-ops` `suite: fail` + `VERDICT: PASS` remains ACCEPTED — a real instance of the defect class this
entry closes, left open one persona over by the user's ruling. It is recorded in FEAT-07's BRIEF
under `## Verification gaps` and pinned by a fixture in `test-validate-digest.py` (`:1214`), so the
next edit to it is deliberate rather than accidental.

**The behaviour change, stated plainly.** Of four persona/field combinations that reported a gate as
FAILED alongside `VERDICT: PASS` and returned `digest ok`, exit 0, **three now fail closed** — `dev`
`suite: fail`, `qa` `suite: fail`, `qa` `matrix_ok: false`. The fourth is the `dev-ops` residue
above. Separately, `task` is a new REQUIRED field for both dev personas: a return written to the
previous contract does not validate until its dispatch and its author know about both fields.

**6. Where the receipt clause landed, and the rule it generalises to.** REQ-08's clause — a dev's
verification claim must leave the command and that command's own output in a durable file — went into
`.claude/skills/harness-tdd-enforcement/SKILL.md`, one copy. This is recorded here rather than in a
per-feature plan because a plan is not a durable record and this is a textbook re-litigation target:
the obvious home is `harness-digest-dev`, with the rest of the dev return contract.

**The rule, which is about preload coverage and not about this feature:** *the topical home of a rule
is not necessarily the file that reaches everyone the rule binds — verify the preload set before
choosing.* `harness-digest-dev` is preloaded by FOUR agents (`harness-frontend-dev`,
`harness-backend-dev`, `harness-ai-dev`, `harness-data-engineer`); `harness-tdd-enforcement` is
preloaded by exactly FIVE, those four plus `harness-dev-ops`. The obvious home would have silently
missed the one persona the ruling had just brought into scope. The same arithmetic runs the other
way for a rule 11 agents cannot act on: it does not belong in a file all 16 preload.

**Amended 2026-09-18, main session — section 6's home, not its rule.** The receipt clause now lives in `.claude/skills/harness-digest-dev/SKILL.md`, one copy, and `harness-tdd-enforcement` no longer carries it. The preload arithmetic that forced the original placement no longer holds: `harness-dev-ops` preloads `harness-digest-dev`, whose `dev-ops` schema block replaces the one the agent file carried inline, so the skill reaches all FIVE and the topical home is also the covering one. The rule this section generalises to — verify the preload set before choosing a home — is UNCHANGED; it is what made the move safe. `tests/unit/test-digest-dev-skill.py` pins the clause present in `harness-digest-dev` and absent from `harness-tdd-enforcement`, and validates the refusal digest there against `validate-digest.py`.

## DEC-176 — The signature gate is BATCHED: one review pass produces one consolidated fix, dispatched after the user has read to exhaustion

At the BRIEF/PLAN signature gate the main session now collects **every** change request the user
raises in that one review pass into a single answers file and dispatches **exactly one** consolidated
revision. No fix goes out while the user is still reading. The rule is in
`.claude/commands/harness.md:45-50` (section 2, where the signature is taken) and in the Red flags
row below it (`:90`); commit `7da58c6`.

**The one pass is also where rework is ruled on.** The signature carries the operator's one rework
ruling — `rework: {rounds, wall_clock_minutes}` — and the orchestrator loops inside it without asking;
there is no per-cycle ruling after signature (DEC-226).

**The evidence, and it is the reason this is a rule rather than a preference.** FEAT-03's plan phase
spent **seven serialized runs and roughly $95** on a product-fix → re-verify ping-pong in which **no
reviewer found anything**. Every cycle existed because a new ruling arrived separately. The cost is
not review; it is arrival order.

**The cost, named rather than argued away:** the first fix goes out later than it otherwise would.
That is accepted. A revision pass is cheap to widen and expensive to repeat.

**A deliberate omission, recorded so it is not read as an oversight: there is no escape hatch for an
urgent, independent change request.** Grilling established that nobody has hit that case, so its
shape cannot be stated sharply enough to write. Writing a hatch for a hypothetical would give the
batching rule a bypass before it had a single instance of pressure against it. When the case occurs,
it will describe itself.

## DEC-177 — A bounded runtime-environment question is MEASURED before any claim about it is relayed

When what is about to be relayed rests on how the runtime *resolves* something — which copy of a file
executes, which cwd a hook sees, which binary is on PATH — and the probe is bounded (a single
additive line, a byte-identical revert, one suite re-run), the measurement is taken first. Inferring
one such question cost a working day and two retracted claims, and the probe, when it was finally
taken, **disproved** the inference. A file-difference check cannot answer a resolution question.

**Scope is two surfaces and only two**, both landed in `7da58c6`: `.claude/commands/harness.md:76-81`
(section 4, where returns are relayed to the user) and `.claude/skills/harness/SKILL.md:123-128` (the
orchestrator's question round-trip, where `awaiting_user` is returned). These are the two tiers that
relay claims to the user, and the two that over-claimed.

**It is deliberately NOT in `harness-handoff`, and that is the load-bearing reason — recorded so a
future scan does not re-suggest the obvious home.** `harness-handoff` is preloaded by all 16 harness
agents, so a rule placed there is paid for at all 16 spawns. "Probe before you relay" is meaningless
to an agent that relays nothing to the user; charging every agent for a rule only the relaying tiers can act on is the
context-budget failure the constraint in `CLAUDE.md` exists to prevent. Placement follows *who can
act on the rule*, not *where rules of this kind usually live*.

**Amended by the skills optimization pass (2026-09-28) — one universal rule cut on probe evidence,
not the placement principle.** "Never read an authority file whole: index first" was preloaded ×16.
Probed (P4, `.harness/notes/probe-list-2026-09-28.md`): a `harness-backend-dev` with the skill and a
plain agent without it, asked a question against the 7,800-line `DECISIONS.md`, both grepped the
index and read ranged slices; neither read the file whole. A rule the default behaviour already
satisfies is weight with no return. The four rules the same round found load-bearing — placeholder
refusal, verify-vs-plan cross-check, UNRESOLVED-root refusal, test-first order — stay as written.
Round 2 (two fixtures each, the second an 11-file diff with an omitted BRIEF decision): qa's
revert-run-capture-restore procedure was performed by every arm, skill or not, and the controls
were the more thorough on both fixtures; cut, keeping the capture-file requirement the validator
can check. The reviewer's "BRIEF and decisions before the diff" was probed the same way and
performed by every arm — and is **kept**: the probe's predicate (read order) proxies the rule's
benefit (anchoring resistance), both fixtures handed the spec over salient so the order was forced,
and the row was pre-registered as a weak discriminator. A null result the fixture design guarantees
is not evidence. Reduced to one imperative with its reason.

**What the round actually measured (second opinion, fable-advisor).** The variable that separates
kept from cut is not contract-versus-procedure: test-first order is pure procedure and probed
load-bearing; "an open question does not block" is verdict semantics and probed redundant. The
load-bearing rules each demand something the helpfulness default opposes — refuse, block, invert
the natural order. Rules aligned with the default probe redundant whatever their form. Applying
this to unprobed rules: a rule born from a recorded incident keeps or gets an adversarial probe (a
fixture where the procedure opposes the path of least resistance); a rule born speculatively may
be cut on judgement, behind the observation logs. Two probes on one model tier and small fixtures
bound nothing statistically; P4's cut rests on a mechanical fact as much as the probe — the `read`
tool paginates whole-file reads — and that is the durable reason.

---

## DEC-178 — Cost tracking is removed entirely: the meter, the budgets, the invariant and every reporting surface

The money meter measured a shrinking minority of the work and fed a budget that was already forbidden
to stop anything. `cost-report.py` attributed spend from transcript snapshots and could not separate a
task run at depth 0 in the main session from the session total: FEAT-06 ran 9 of 10 build tasks in that
shape and records its own figure as an understatement; FEAT-07 ran 8 of 10 the same way and finished at
$702.82 against a $550 budget the orchestrator had computed for itself. DEC-134 had already made
`max_cost_usd` informational — a crossing is a headline, never a stop. A measurement nobody can trust,
feeding a limit nobody can enforce, is not instrumentation; it is 439 lines of script plus a dated
per-model rate table to re-verify. It goes: the meter, the `cost_model` and `budgets` config blocks,
INV-11, the digest field, and every rule surface that told an agent to produce a number.

**The DEC-148 context watchdog is knowingly DROPPED with the file it lived in** — not preserved as a
standalone script, not folded into `check-state.py`, not deferred. Its reason: the watchdog's only
behavioural consequence was to argue for ending an orchestrator's run at a phase boundary, and DEC-159
now makes one-phase-per-orchestrator mandatory regardless of any measurement. The diagnostic no longer
decides anything, so keeping it would cost maintenance to produce advice already hard-coded. This
clause exists so a future scan does not re-propose the watchdog on the strength of DEC-148's prose.

**DEC-148 is only PARTIALLY superseded here.** It made two changes. The watchdog dies with this
feature; its OTHER half, the relay rule, was superseded by DEC-159 independently and before it — which
is why no blanket supersession marker is declared against DEC-148 anywhere in this entry, and why the
correction lands as a rewrite of DEC-148's hand-written ruling in `DECISIONS-INDEX.md` instead.

**Historical figures are LEFT IN PLACE as the only surviving record.** `cost_usd`/`max_cost_usd` in
already-shipped `feature.yaml` files and the `cost:` block in every run `state.yaml` are not scrubbed:
deleting them would rewrite what was measured. The mechanical consequence is that `cost` stays in
`check-state.py`'s `CHECKPOINT_KEYS` — allowed, never required. Measured: all 67 run `state.yaml` files
in this repo carry the block, and the checker flags any top-level key not in that set, so removing the
entry would convert 67 historical runs into 67 violations in a single edit. The entry looks dead after
this feature and is not; a comment beside it says so.

**What replaced the briefing's cost line is a measurement, not a meter (DEC-227).** Per-run
`started_at`, `ended_at` and `tokens` in `feature.json`, summed in every orchestrator return and
surfaced by one advisory line at a threshold, never a gate. It was not built inside this removal —
inventing a measurement inside a removal is how removals grow — and it carries no rate table to
re-verify.

**`cost_usd` came OUT of the orchestrator digest schema rather than being kept as a declared literal.**
Probed first: a payload omitting the key while the schema still required it is rejected
`BLOCKED (contract violation)`, whereas a payload carrying an unknown extra key validates clean. The
hazard is one-directional, so the schema drops the key first and in-flight returns that still emit one
keep validating — including this feature's own build, which was running under the live hook while the
change landed.

---

## DEC-179 — Task routing is resolved at PLAN TIME: an ungranted surface becomes a DECLARED main-session step, never a discovered one

A PLAN task naming a path no agent is granted to write used to be found at dispatch time, mid-run, by
`bash-write-guard.py` or `check-domain.py` rejecting the write — after the plan had been signed and the
run was underway. `.claude/skills/harness/bin/check-plan-routes.py` moves that discovery to the plan
phase: it reads each task's `files:` and `execution_mode:` and asks `check-domain.py --resolve <path>`
who may write each one. The ungranted surface is still allowed; what changes is that it is now
**declared in the plan** as a main-session step, priced and visible before approval, instead of
surfacing as a rejected write halfway through a build.

**The checker MUST NOT reimplement path matching, and the test enforces it behaviourally, not by
inspection.** No `fnmatch`, no glob-to-regex translator, no prefix comparison on the text before `/**`
— every resolution is a subprocess call with stdin closed (`check-plan-routes.py:67-73`). A second
matcher that drifts from the guard is the failure mode, and it does not drift visibly: a bare prefix
comparison answers *False* for a pattern with an earlier wildcard segment, such as
`.harness/features/*/runs/*-eng/**` — the exact bug recorded in the `glob_to_re()` docstring of
`check-domain.py` (`:61-69`), where it blocked every lead from its own run dir. The
17th case of `test-check-plan-routes.py` runs a path granted *only* through that mid-pattern grant and
requires an `OK` line; the source-string cases (9, 16) alone would pass against a hand-rolled matcher
that named its helper something else.

**Two tokens are legal — `team` and `main-session-direct` — but only one of them is compared.** The
declaration lives in `.claude/skills/harness/templates/PLAN.md`; the code branches solely on
`mode_token == "main-session-direct"`. So: an ungranted path plus `main-session-direct` prints `OK` as
a declared carve-out; an ungranted path with any other token, a missing token or an unrecognised one is
a `VIOLATION` and the run exits 1. When every literal path resolves to a granting agent, an
unrecognised token is *not* flagged — `team` is validated nowhere. The entry says so rather than
implying an enforcement that does not exist.

**The inverse case is surfaced, never silenced, and never fatal.** A task whose literal paths all
resolve to a granting agent but which declares `main-session-direct` prints a `DEVIATION` line and
leaves the exit status alone (`check-plan-routes.py:216-221`). That is the DEC-174 shape — the harness
plans its own work but does not execute changes to its own enforcement layer — and it is deliberately
legal. Making it a violation would forbid the carve-out; making it silent would let a hand-executed
task read as an ordinary team task in the one artifact a reviewer scans.

**Scope, stated so it is not over-read.** This is a plan-phase CLI, not a `PreToolUse` hook and not a
gate: `.claude/skills/harness-spec-driven/SKILL.md:39` tells the plan author to run it and fix every
violation, and nothing executes it automatically. Only *literal* `files:` entries are resolved; an
entry containing `*` or `?` prints `UNRESOLVED-GLOB` and contributes nothing to the violation count, so
a task whose paths are all globs is reported and passed over rather than guessed at.

**The cost of the discovered case, stated (moved from `harness-spec-driven` under FEAT-60).** Discovered at dispatch, an ungranted route lands with the build spine already open — measured with three features running.

---

## DEC-180 — The state-file SHAPE gate is independent of the DOMAIN gate: it binds every write route and every author, and reports post-hoc where it cannot block

DEC-150 made the state-file caps physics rather than advice. Measured at `ea24536`, they were physics
on one route of four. One 400-line `feature.yaml` against its 200-line budget, same target, same
payload otherwise:

| Route | Before | After |
|---|---|---|
| `Write`, `harness-orchestrator` | exit 2 | exit 2 (unchanged, still PREVENTS) |
| `Edit`, `harness-orchestrator` | **exit 0** | exit 2 post-hoc |
| `Bash` (`sed -i`, `cat >`, `python3 -c`) | **exit 0** | exit 2 post-hoc, via a swept read |
| `Write`, **the MAIN SESSION** | **exit 0** | exit 2 |

**The fourth route is not in issue #132, and it is the one that explains the ticket's own evidence.**
That ticket attributes a 226-line `feature.yaml` to `Edit`. The shape gate sat *below*
`check-domain.py`'s domain carve-out `if not agent: sys.exit(0)`, so the main session escaped it on
every tool including `Write` — which accounts for the same observation without any appeal to `Edit`.
Shape is a **context budget**, not an authorization question: it binds whoever writes the file. So the
carve-out is now a `_governed` flag the DOMAIN phase reads, and the shape phase runs unconditionally.

**Detection where prevention is impossible, and the honesty is the point.** An `Edit` payload carries
`old_string`/`new_string` and no whole-file `content`; a `Bash` payload carries a command and no path.
Reconstructing either before the fact — replacement semantics, `replace_all`, TOCTOU, shell parsing —
is guessing at an answer the filesystem gives for free one moment later. So `check-domain.py --post`
registers on `PostToolUse` for `Write|Edit|Bash`, reads what LANDED, and exits 2, whose stderr reaches
the agent. The budget is a context bound, and a report issued immediately after the write still lands
before the next reader loads the file. `PreToolUse` on `Write` is unchanged and still blocks.

**The domain phase is PRE-ONLY (`_domain_phase = _governed and not _post`), and this was a defect in
the first draft of this change, caught by its own test.** Post-hoc a domain denial is noise duplicating
a verdict the pre hook already gave, and `require_or_bootstrap` would SPEND the session's single
bootstrap grant on a question whose answer can no longer change anything. Measured before the fix: a
post-mode payload for an ungranted path exited 2 with the domain message, after the file was written.

**The Bash sweep is bounded by a HIGH-WATER MARK, and the fixed window it replaced was broken in two
ways review measured.** A `Bash` payload names no file, so the only honest answer is to sweep the state-file
globs. Measured on this tree — 120 matching files, 82 of them `state.yaml` the gate YAML-parses:
read-and-parse all 120 costs **515 ms**, `stat` on all 120 costs **0.2 ms**. 515 ms on the harness's
most-used tool would make the guard the slowest thing in the session. `PostToolUse` fires immediately
after the command, so a file that command wrote has an mtime inside the window. The whole hook measures
42.5 ms/call in post-Bash mode against a 48.6 ms/call pre baseline.

**Three review findings landed on the sweep and one on the registration, and the registration one was
the worst.** Narrowing the `PostToolUse` matcher from `Write|Edit|Bash` to `Write` in all three copies
left EVERY gate green — the unit suite at exit 0, `merge-settings.py` printing "all 8 prerequisites
present", INV-9 silent. `Write` alone is the one route that already worked, so that single edit reverts
this entire decision in production while the tree reports itself correct. `hook_present()` matched
basename only, ignoring both `matcher` and `args`; it now requires ours to be a SUBSET of what is
registered, INV-9 names the missing tools, and `test-check-state.py` case (m2) fails without it.

On the sweep: it never reached `.claude/worktrees/` (a live agent worktree held 38 matching files and
the sweep saw none — every harness agent works in one); it re-reported the same file on every
subsequent Bash call; and `git checkout --`, `git stash` and `git stash pop` all reset mtime to now,
dragging the whole tree into a fixed window at once. A stamp file under `.harness/` replaces the fixed
window with "changed since this sweep last ran", which fixes the second and third with less logic than
either would need alone. The window survives only as the first-run bound, where no mark exists yet.

**Round 2's own fix was worse than the bug for one round, and that is recorded rather than smoothed
over.** The stamp advanced to the moment the sweep FINISHED, so a file another agent wrote *during* the
walk landed before the new mark and was reported by nobody — reproduced 40 times out of 40 at a 40 ms
offset, and PERMANENT, because the stamp is global and shared. The repeat-reporting it replaced was
merely noisy. The mark now records the moment the sweep STARTED, so a write during the walk is strictly
newer than it; the cost is that such a file may be reported twice, and a duplicate report is the right
side of that trade. An unreadable candidate leaves the mark unadvanced for the same reason.

**Two gates were EXISTENTIAL where they had to be UNIVERSAL, and both were closed only after a reviewer
walked through them.** `hook_present()` and INV-9 each matched the FIRST registration mentioning
`check-domain`, so prepending a compliant decoy and narrowing the real entry back to `Write` passed all
four gates while restoring the 1-of-4 coverage. Both now union coverage across every entry. And both
matched the script by SUBSTRING, so `check-domain.py.disabled` — a name that runs nothing — counted as
the hook; the match is now a whitespace token whose basename IS the script. A registration pointing at
a deleted file still reads as present, which is a residual this entry names rather than hides.

**The first fix for the matcher hole broke the thing it protected, which is why the test file exists.**
Binding the matcher was right; comparing `set(matcher.split("|"))` against a required set was not,
because a matcher is a REGEX. Six legitimate registrations were then reported missing — an absent
matcher key (which matches every tool), `".*"`, `"(Write|Edit|Bash)"`, anchored forms, and three
per-tool entries that together cover the requirement. "Missing" makes the installer write a SECOND
copy: measured, three entries became four and every `Write` fired the hook twice, while `--check`
failed a gate `harness-init` calls HARD. `test-merge-settings.py` now asserts both directions in one
table, because a fix for either alone is what produced the other.

**Findings name their file, ON EVERY ROUTE — and the first fix for that covered only one.** Before
this change the sweep walked up to 234 candidates across the main checkout and every worktree and
named none of them: one logical file present in five checkouts produced five byte-identical
findings, and a reviewer received another agent's transient fixture, unattributable, in their own
session. Threading a display path through the SWEEP alone left the named-target routes printing a
bare `CLAUDE.md` — measured, an agent
told its file was 81 lines opened the 74-line root copy and concluded the gate was stale. All three
mutations of that threading survived every gate, because nothing bound it.

`_norm` and `_show` are now a deliberate pair: `_norm` strips the worktree prefix and answers "which
rules apply to this file"; `_show` does not strip and answers "which file am I talking about". All
three routes pass both. The mixed tuple arity that made the gap easy to miss — 3-tuples from the sweep,
2-tuples elsewhere, read back with `_t[2] if len(_t) > 2` — is gone.

A comment justifying the original fix claimed the stripped form "still carries `FEAT-NN` — enough to
tell two checkouts apart". A reviewer falsified that against this repo the same day: two live worktrees
emitted findings naming identical feature-id-plus-`STATE.md` strings, one for FEAT-02 and one for
FEAT-05-pyyaml-file-parsers. Stripping collapses every checkout onto one name for state
files as much as for `CLAUDE.md`; the latter is only where it is most obvious.

**PyYAML's C loader, folded in on measurement.** `harness_yaml.py` subclassed the pure-Python
`SafeLoader` while `yaml.__with_libyaml__` was True — a default, not a decision. Re-measured here:
528.2 ms against 69.8 ms across this tree's 92 YAML files, with **zero** differences in parsed output.
Both overrides (D-08's timestamp strip, D-02's duplicate-key raise) apply to whichever base is chosen,
and the resolver copy keys off that base rather than a hard-coded `SafeLoader` — otherwise picking the
C loader would silently restore the timestamp resolution D-08 removed on purpose. This weakens the
sweep's own performance argument by 7.7x, which is a reason to record it plainly rather than bury it.

**INV-23 sweeps the `feature.json` and `CLAUDE.md` budgets from disk at `/harness` entry, at WARN level, and the level is
measured rather than tidy.** It is the backstop for a session where the `PostToolUse` half was never
registered — which INV-9 now asserts against separately, because the pre-existing check passes on a
tree carrying only the `PreToolUse` half. Run against this tree the day it landed, INV-23 found
FEAT-05's `STATE.md` at 165 lines against a 120 budget with five illegal sections, and FEAT-02's `STATE.md`
with five more, both predating the gate. Making those halt `/harness` entry would convert a reporting
backstop into an unrelated cleanup that has to land first. The write-time gate is the one with teeth.

**The duplication this creates now has a drift detector, because it doubled.** Before this change one
number — the handoff cap of 60 — appeared in both `check-domain.py` and `check-state.py`. At that
change 200, 120, 20 and 60 did, alongside the checkpoint vocabulary and the four handoff headings;
since feature.json's budget moved to one constant (FEAT-54) and the status file was retired, the
drift detector in tests/integration/test-check-state-entry.py pairs only the CLAUDE.md line budget. The mechanisms stay
separate by D-02 (one measures a payload, the other a file); what is not deliberate is the two drifting
apart in silence, where one blocks at 201 and the other warns at 251 and no reader can tell which is
the budget. `test-check-state.py` case (o) reads both files plus `templates/HANDOFF.md` and asserts
they agree. Case (n) is what binds the DECLARED number to the ENFORCED one, and it earned its shape by
mutation: its first draft crossed both budgets at once and asserted only `"INV-23" in out`, so raising
the `feature.yaml` budget from 200 to 250 left the STATE.md finding in the output and the case still
reported ok. Each fixture now crosses exactly one budget by exactly one line.

**The prerequisite count is now derived, because adding one hook made every written count wrong at
once.** `merge-settings.py` carried "six" on five lines and the snippet three more, while
`harness-init/SKILL.md` said "seven" on five — counts re-derived with `git show origin/main`
after a first draft of this very paragraph asserted them from memory and got both wrong. The script now prints `len(HOOK_SPECS) + 1`; the prose says eight. A prose count that disagrees
with the code is how a reader concludes an entry is spurious and deletes it.



**Carve-out compliance.** `check-domain.py`, `check-state.py` and their tests are DEC-174 files: this
landed as direct main-session edits with tests run explicitly and a human reading the diff, never
through a team run whose gates are the thing being changed. Six mutants were run against
`check-state.py` and six against `check-domain.py`; five of the latter were caught and the sixth —
removing the `--post` argv blanking — was **not**, which is recorded in the code as the line being
defensive rather than load-bearing instead of being papered over with a test that cannot detect it.

---

## DEC-181 — CLAUDE.md gets a line budget of 80

`CLAUDE.md` has a line budget of **80**, enforced on all four write routes by
`check-domain.py:1335`, which reports `CLAUDE.md is N lines — budget is 80 (DEC-181)`. `CLAUDE.md`
is in no propagation checker's scan roots: no propagation checker exists (DEC-188).

`CLAUDE.md` is read at **every session start** — the widest blast radius of any file in this repo,
wider than SPEC.md or any agent file. It was the only file of its class with no mechanical budget.
Its peers all have one: expertise 150, `feature.json` 300, handoff notes 60.

**80 was re-derived at `a5edb13`, not inherited from issue #139, and it comes from the file's own history, and that history STARTS AT A CLEANUP.** The file was
208-214 lines from April through 2026-07-27; DEC-135 then cut it to 50. That blow-out is why issue #139
exists — it says so, and an earlier draft of this entry began the table after the cleanup and read as
though the file had always been small. Since the cleanup: 50-51 through 07-28, 56 on 08-02, 71 on 08-04,
then **84**, at which point a human trimmed it twice, to 78 and then 74.

**The evidence constrains the number to roughly 75-83; it does not fix it at one.** Above 84 discards
the only judgement anyone actually made about this file's size, and 74 bans all growth. 80 sits inside
that band with six lines of headroom, which is thin deliberately: the file is preloaded into every
session, and two trims in one day say the right response to pressure here is to cut rather than to raise
the ceiling. An earlier draft called 80 "the only number with evidence" — that overstated it, and a
reviewer said so.

**Issue #139 ruled out `check-domain.py`'s shape gate, and DEC-180 made that reason obsolete.** The
ticket says "it fires on `Write` only (see #132 — `Edit` and `Bash` bypass it) and the main session,
which is what actually edits `CLAUDE.md`, is ungoverned by it". Both clauses were true when written and
neither is true now: the main session is bound on all four routes. So the budget lives where the
four-route machinery already is, rather than in a fifth gate. `Edit` matters more than `Write` for this
file, and a `Write`-only gate would have bound the one route nobody uses on it.

**Two residuals, measured and accepted rather than discovered later.** The SHRINK EXEMPTION applies:
with the file at 200 lines, a `Write` payload of 150 is denied even though it improves things, because
the pre gate measures the payload. `Edit` is never blocked pre-hoc, so the author trims with `Edit` and
the post route reports until they are under — a working alternative, against a fix that would make the
pre gate read the file it is about to overwrite, adding file I/O and a TOCTOU window to the hot path.
And a `CLAUDE.md` nested in a subdirectory or a monorepo package is ungoverned on every route; the
pattern is anchored `^CLAUDE\.md$` and this tree has exactly one.

INV-23 sweeps it from disk at `/harness` entry as the backstop, at warn level, as it does
`feature.json`. That made `CLAUDE.md`'s budget the **fourth** number duplicated across `check-domain.py`
and `check-state.py`, so it joins `test-check-state.py` case (o) — the drift detector — in the same
commit that duplicates it, rather than in a later one nobody writes.


---

## DEC-182 — The plan is `plan.yaml`, real YAML loaded with `safe_load`, and nothing in it is prose for a human

`PLAN.md` was markdown that LOOKED like YAML. No parser could use a YAML library, so three
scripts hand-rolled regexes against it — `check-plan-routes.py`, `check-state.py` (INV-3/4/5),
`gh-sync.py` — plus the team runner via `teams/build.yaml`. Each invented its own rule for what a
value may contain, and nothing reconciled them.

**There was no decision establishing that format.** Searched `DECISIONS.md` and the index: nothing.
`templates/PLAN.md` prescribed it and the parsers were written to match. It was convention, never a
ruling — which is exactly why issue #147 could be filed and could not be answered.

**Measured, not argued.** `harness_yaml.load_str` over every task block in the four live plans fails
**43 of 44 times**. 26 because `files:` begins with a backtick, a reserved YAML indicator; 4 the same
on `verify:`; one — `execution_mode: **SPLIT` at line 306 of FEAT-08's `PLAN.md` — raises *"while scanning an
alias"*. Meanwhile `intent:` and `verify:` already use folded `>` scalars in 64 places: the authors
were writing YAML-shaped values all along, and only the markdown-decorated fields broke.
`SPEC.md:1701-1702`, the NORMATIVE example, was itself illegal YAML — three keys on one line — and
shipped that way because nothing ever tried to parse it.

**A fenced ```yaml block inside markdown was considered and refused, and the 43-of-44 figure is the
argument against it rather than for it.** A fence is the same mixture with a border drawn round it:
an author who decorates a value today decorates it inside a fence tomorrow. It makes the mistake
loud instead of silent, which is worth something, and it is compensating code for a problem the
format invites. A plain `.yaml` file cannot tempt the author, because nothing else in it is prose.

**`feature.yaml` was not available as the alternative home, and the schema refuses it by name.**
`SPEC.md:1687-1692`: `feature_id` is "join key ONLY — no name, no traces, no task list. Those live in
PLAN.md, which is what you approve; duplicating them here would let an agent redefine what FEAT-01
means without your signature." Audited while deciding this: of 182 DEC entries, **1** names a
`FEAT-NN` in its ruling and **0** are dominated by a single feature, so `DECISIONS.md` carries no
feature-local pollution in the other direction either.

**What the agents actually read decided the split** — measured, not assumed. `intent:` is the
LITERAL dispatch prompt (`teams/build.yaml:59`); `verify:` is a byte-exact cross-file contract;
`depends_on:` orders the build; `change_type:` feeds the qa gate and the issue label; `files:` and
`execution_mode:` are read by `check-plan-routes.py` alone; `traces:` is captured at
`gh-sync.py:163` and **never used**. So DEC-154's test — *"if a value needs to be read rather than
matched, it is in the wrong file"* — puts everything in one file, because the one long field is the
dispatch prompt and the human reads `BRIEF.md`.

**Issue #147's three questions are answered by the type, not by a ruling.** Legal `files:` shapes:
exactly one, a sequence of strings — block and flow style load identically, so the three shapes the
old parser accepted collapse into one thing nobody adjudicates. Annotations like `(delete)`: the
loader returns the literal authored string, so a resolver gets what was written instead of guessing
which characters were commentary; the old `_clean()` stripped backticks and a trailing comma but not
a parenthetical, so `` `bin/cost-report.py` (delete) `` resolved ONLY because a `/**` grant swallowed
the suffix. `execution_mode: **SPLIT`: unwritable, because `**` opens an alias and the loader raises
first — and the real need behind it, one task with two routes, is TWO TASKS.

**Forward-only, and shipped plans are never route-checked again.** Checking them was the default
behaviour of a glob and never a decision: the work shipped, the routes were taken, the plan will not
be re-executed. Measured before: 36 violations across 8 plans — 27 `no files: line`, 8 the
pre-FEAT-06 prose shape, **0 routing defects**, all in delivered work. That noise is why issue #133's
gate could never be switched on. After: **1**, on live work, and it is FEAT-08 T-04's `**SPLIT`.
`status:` is a BORROWED signal for era — it means "how far along" — and it is used deliberately
because no `feature.yaml` carries a `schema_version`. A feature that cannot be classified is
CHECKED, never skipped.

**The `PLAN.md` reader is a migration-window reader, not a permanent one.** An earlier draft of this
entry said permanent; that was wrong and untested. Four live features still carry `PLAN.md` and
INV-3 and INV-4 must keep working for them. Once they ship it can go, and shipped plans stop being parsed
at all — verified: INV-3/4/5 report 0 findings across the five shipped features today.

**The budget is PER TASK, 30 machine-field lines, and the asymmetry against every peer is
deliberate.** Derived the way DEC-181 derived CLAUDE.md's 80: measured machine+verify lines per task
are 11.5 (FEAT-09), 21.2 (FEAT-06), 26.7 (FEAT-07), 19.9 (FEAT-08), so 30 leaves ~12% headroom. A
plan is a LIST — its length tracks how many tasks a feature has, not how much fat it carries — so a
flat file cap would be a cap on how many tasks a feature may have, a scoping decision wearing a
budget's clothes. `intent:` is excluded from the count because it is READ. Enforced in
`check-plan-routes.py` at plan time, not in the shape gate: pm holds `upsert: true` and drafts with
`Edit`, and that gate measures `Write` payloads.

**`plan.yaml` is deliberately absent from `check-domain.py`'s shape gate.** Shape is not budget —
that conflation was mine and the user caught it. `feature.yaml` 200/20 and `CLAUDE.md` 80 are
budgets; `state.yaml`'s 23-key whitelist is a VOCABULARY with no cap at all; the handoff note is
both. A `plan.yaml` check there would be a PARSE check, a third thing — and
`check-plan-routes.py` already refuses a malformed plan BEFORE signature, with `check-state.py`
refusing it again at entry. A third enforcement point bought nothing and cost two entries in two
pattern lists that had already drifted once during this very change.

**Behaviour change worth stating rather than discovering:** a GitHub issue opened from a `plan.yaml`
task carries the task's `intent:` as its body, where a `PLAN.md` task passed its whole raw block.
Existing issues are not rewritten, so the corpus is mixed.

**Amended by FEAT-41-one-station-vocabulary — the shape-gate clause, which was silent rather than wrong.** This entry says "`plan.yaml` is deliberately absent from `check-domain.py`'s shape gate". It is present now, under REQ-05. The argument here is not reversed, because it never addressed this case: it weighed a BUDGET and a PARSE check, and ruled both out — correctly, and those rulings stand. A WRITE DENIAL is a third thing it did not consider. `plan.yaml` now has exactly one writer, `plan-merge.py`, whose verbs validate a station before opening the file, so an editor write is not a shape violation to be measured but a route that no longer exists. Nothing here duplicates `check-plan-routes.py`: that tool judges a document, the gate refuses an author.

**Two field rules the skill now states in one line each (FEAT-60).** `traces:` carries `SC-NN` only; `D-NN` goes in the `decisions:` block — carrying both made the field mean two things and nothing ever read the second. And `pending` is not a station and never was one: the six stations are the ones `harness.json` declares, plus `abandoned`, and `plan-merge.py` refuses any other value with exit 4.

**Amended by the skills optimization pass (2026-09-18) — a task's `verify:` shape is now checked while a plan is still `pending`, not the free-form field this entry left it.** `harness-spec-driven` SKILL.md's only instruction for a task with nothing automatable was prose nothing enforced: write `verify: MANUAL — <what must be built>` (em dash). `harness_yaml.validate_plan_doc` — the one function `load_plan` and `plan-merge.py check` both call, per this entry's "nothing in it is prose for a human" — now raises `PlanSchemaError` when a `pending` plan's task `verify:` is neither that exact MANUAL prefix nor the start of a runnable command (a path/script, a shell-preamble assignment, or one of a small corpus-derived bare-command allowlist). Gated on `approval.status == "pending"`, never on an approved plan: surveyed at this commit, 43 of 607 shipped `verify:` blocks across 99 plan.yaml files open with a shape (`#`, `for`, `!`, `gh`, `bun`, `shasum`) this rule's allowlist does not recognise, and DEC-182's own forward-only stance — "shipped plans are never route-checked again" — rules out re-validating them. Not a new enforcement point: it lives inside the one home this entry already established, so `load_plan`, `plan-merge.py check`, and `check-state.py` agree by construction rather than by a second copy of the rule.

**Amended by the skills optimization pass (2026-09-18) — the "never converted" clause is now
checked at write time, not left to `harness-spec-driven`/pm-agent prose alone.**
`check-domain.py`'s `legacy_plan_conversion_guard` refuses creating a `plan.yaml` beside a
feature dir that already ships a `PLAN.md`, before falling through to the existing
single-writer route denial that covers every other `plan.yaml` write. Nothing about the
conversion prohibition changes — a shipped `PLAN.md` is still edited in place, never rewritten
into `plan.yaml`; this only stops the one route that was never blocked by name.

---

## DEC-183 — The route check is promoted to a step of the `integration` CI job, and the step asserts the plan COUNT, not just the exit code

`check-plan-routes.py` shipped working and nothing mechanical ran it (issue #133). DEC-179's clause
"nothing executes it automatically" is now false.

**The venue is CI, and the step goes INSIDE the `integration` job.** Branch protection requires
exactly that one context, and it is the job's ID — the job carries no `name:` key. A job of its own
would emit a context nobody requires, which is the defect being closed rather than a fix for it, and
adding a `name:` renames the context and blocks every PR forever. `check-state.py` was rejected on
WHO MAY WRITE IT, not on merit: it is a DEC-174 carve-out, so an invariant there forces a
main-session-direct edit for every future adjustment. Both venues together was refused — DEC-182
turned down a third enforcement point one PR earlier.

**The cost is EARLINESS.** Issue #133 framed the check as plan-time; CI fires at PR time, when the
plan is signed and the tasks may already be built. That is why the planner-facing sentence stays in
`harness-spec-driven/SKILL.md` rather than being replaced. No venue had both.

**The step asserts M, and that assertion is the whole promotion.** The checker's final line is
`N violation(s) across M plan(s)`, and a step reading only `$?` passes when M is 0 — a green tick
from a gate that examined nothing. Three outcomes get three messages: no summary (the checker could
not run), a summary with M=0 (it ran and looked at nothing), and a real verdict. `|| true` on the
summary grep is load-bearing, not defensive: under `bash -e {0}` an unmatched grep inside a command
substitution kills the step before either diagnostic prints.

**THE STEP IS UNGUARDED, BY DECISION, AND THAT REOPENS ISSUE #133.** An earlier version of this
entry described a suite of assertions defending the step — that the workflow defines the required
job, that the step is present and unneutered, that the job header carries no `if:`, `needs:`,
`defaults:`, `env:` or `container:`, that the step list and `uses:` set are pinned, and that the
bodies are executed rather than read. **All 39 of those assertions were deleted by owner decision**,
along with the harness that executed workflow bodies against a cloned workspace. Nothing in this
tree now asserts anything about `.github/workflows/tests.yml`. Two reasons, and the second is the
load-bearing one:

1. **The harness was too heavy.** It did not merely read the workflow — it cloned a workspace and
   EXECUTED workflow bodies against it. That weight is what was rejected.
2. **A check on this workflow does not belong in this workflow.** `pull_request` runs the definition
   from the PR's own ref, so one PR edits a step and its guard together. A guard hosted here cannot
   protect its own host step: delete the `Integration suite` step and every assertion inside it
   simply never runs. Neutering is detectable; deleting the host is not.

A LIGHTER guard is not the answer either, because reason 2 is structural rather than about cost. A
pure predicate over `yaml.safe_load` of this workflow — no clone, no body execution — was worked up
in full, planned, and then ABANDONED on that reasoning: it shrinks the hole (it catches a
hollowed-out step and the deletion of the inner gate steps) and cannot close it (it cannot see the
deletion of the step that runs it). What remains unmeasured is whether a GitHub ruleset, a required
workflow, or a workflow pinned to a different ref can run a check the pull request cannot edit.
Nobody has checked; if one can, reason 2 dissolves and this ruling is revisited.

The consequence is specific and is not softened here: `pull_request` runs the workflow definition
from the PR's own ref, so **a PR that deletes the `Plan-route gate` step still emits a green
`integration` check and satisfies branch protection.** The gate can be removed by the same PR it
would have failed. That is issue #133's own shape — "the guard is right and nothing calls it" —
restored at one remove, and it is accepted rather than unnoticed.

The control that remains is a human reading the `.github/` diff, and **nothing requires one — nor
can anything, on this repo as it stands.** `required_pull_request_reviews` on `main` is null: one
required context, `enforce_admins` on, zero required reviewers. CODEOWNERS covering `/.github/` and
`run-unit-tests.py` is committed and **deliberately not enforced**, because enabling
`require_code_owner_reviews` would make every PR to `main` permanently unmergeable — measured, not
predicted: `mruangutai` is the sole collaborator and therefore the only possible code owner, GitHub
forbids authors approving their own pull requests, and `enforce_admins: true` removes the bypass.
The repo's own history shows the policy already in effect — **52 reviews, every one `COMMENTED`,
none `APPROVED`.** #175 is closed as not achievable; it becomes possible only with a second
collaborator. So the honest statement is that this gate protects the plans and **nothing protects
the gate** — not pending, settled.

**Also removed by owner decision: `actions/setup-python@v5` and the root-assert step.** The job is
four steps — checkout, Install PyYAML, Integration suite, Plan-route gate. The Python version is no
longer pinned, so a runner-image bump changes the interpreter with no diff here; and nothing
observes the runner's uid, so if the job ever ran as root the `chmod 000` assertions elsewhere in
the suite would pass for the wrong reason and go QUIET, not red.

**The per-feature off-switch is a one-word status flip, named rather than closed.** The checker skips
`shipped` and `abandoned` features (DEC-182). Promotion made that skip load-bearing: flipping a
feature's status takes the gate green without touching CI. Accepted as an escape hatch — status is
the one signal that says work is delivered, and refusing to trust it re-introduces the noise DEC-182
removed. Failing when M drops in the same PR that flips a status was weighed and declined: a
legitimate ship drops M by one, so the common case would fire and the fix would be an override.

**This gate is RED at the commit that introduces it, deliberately** — FEAT-08 T-04's
`execution_mode: **SPLIT`, a real finding in live work. A gate switched on green by exempting the one
thing it found would be enforcement theatre.

**Scope:** no prior decision established this workflow, and this one does not adopt it. It rules on
the route step alone; #163's triggers and #161's reasons keep their justification in the file's own
comments. **Not verified:** the real CI run.

**The workflow's own citations were repaired.** Four citations in `.github/workflows/tests.yml`
claimed guards that do not exist, including one naming a real, green, passing test that asserts
something unrelated. A reader who follows a citation now finds what it claims, or finds it saying
plainly that nothing is there.

## DEC-184 — Design 0001, reconstructed stub: the work-graph engine is a recorded future design, deferred until multiple seats need atomic claiming

**Reconstructed after the fact (2026-08-08), not a transcript.** `docs/PRINCIPLES.md` cited a
"Design 0001" research brief that was never written down; the operator ruled (effort #181, ticket
#191) that Design records live HERE, in this file, not in a separate design store. A later ruling
the same day made the constitution standalone — no identifiers, no amendment records — so
PRINCIPLES.md no longer cites Design 0001 by name; this entry and git history are the lineage's
only home. The stub adds nothing beyond what PRINCIPLES.md stated.

What PRINCIPLES.md records of it (the deferral still stands there, now without the identifier): the work-graph engine is deliberately deferred — local SQLite is
correct until multiple seats need atomic claiming, and the options on that day are adopt Beads, fork
it as Harness's own, or build from scratch ("Deliberately deferred", `docs/PRINCIPLES.md`).

For effort #181 ("Personal Software Factory"), this deferral is CONSUMED by the operator's GitHub
ruling of 2026-08-08: GitHub Issues are the work ledger for that version.

## DEC-185 — Design 0002, reconstructed stub: the minimal roster is a starting point, and management seats exist

**Reconstructed after the fact (2026-08-08), not a transcript** — same provenance and same operator
ruling as DEC-184, and the same standalone ruling applies: PRINCIPLES.md now carries no amendment
records, so the text below survives only here and in git history.

What PRINCIPLES.md recorded of it (dated 2026-08-06 there, before the amendment notes were removed):
the original constitution text fixed the
roster with no place for a management seat; the operator ruled the minimal roster was a starting
point, not an endpoint, founding management seats that orchestrate and never produce. The same
ruling amended the Bootstrap section: the first harvest produced a Harness backlog before any
outside project was registered, and the operator ruled Harness-first with the outside-ship tripwire
kept (pre-rewrite rule 10 and "Bootstrap" of `docs/PRINCIPLES.md`; git history holds the text).

## DEC-187 — The test matrix is per-project, and a kind with no runner is excluded by decision, never by inference

The qa gate is the project's only blocking gate, and on 2026-08-09 it could not return a verdict on
FEAT-10. `test_matrix` requires a `functional` test for `api` and `cross_module` changes; the factory
tools shell out to `gh` and `git`, which is crossing a process boundary; and `functional` cannot run
here for two independent reasons — `cmd` is null, and `detect` is `tests/functional/**` in a
repository that has no `tests/` directory.

The cause was not the requirement. It was that `test_matrix` and `test_kinds` are two halves of one
contract and only one half was ever given an owner. `dev-ops` detects `test_kinds.cmd` per project at
init. The matrix has no owner, no init step, no upgrade path, and nothing that checks the kinds it
names against the kinds that can run. This repository's matrix is character-for-character the
template's, and the template describes a web application — endpoints, components, client state,
`.tsx` files. Five of its seven kinds have no runner here.

**The matrix is per-project, with a closure invariant instead of a freeze.** Every kind the matrix
names must exist in `test_kinds` and be either `active` — a `cmd` someone has run and seen pass — or
`excluded`, which is a human's recorded decision that this project does not practise the kind.
`unresolved` is the template default and means nobody has decided yet; it blocks.

**A kind resolves to a soft skip only when its status is `excluded` and its `signed` value names a
decision that resolves in the project's decisions file.** An excluded kind is not selected at all,
so neither its `cmd` nor its `detect` is read, and the gate reports it by name with that decision id.
In every other case a null or unrunnable `cmd`, or a `detect` glob matching nothing, is BLOCKED —
never a skip and never a FAIL. That settles a contradiction that had been live across eight files:
three said BLOCKED, five said soft skip, and one of the five was `harness.json`'s own note, which
every agent reads as data.

Two records are added to `harness.json`. `status` on every kind, with `excluded_because` and `signed`
whenever it is `excluded`. `_matrix_provenance` beside `test_matrix`, one entry per change type that
differs from the template, naming what was removed or added and the decision that signed it. The
baseline `_matrix_provenance` measures against is **the template as it stood at this decision**; a
later template change does not retroactively make an entry wrong.

**This clarifies DEC-35's scope rather than amending it.** DEC-35 fixed the *predicate names*
(`touches_db_or_external`, `has_interaction_flow`, `match_bug_class`) as data so qa's judgment stays
auditable. It never said the table must be identical across projects, and it already scoped
`test_kinds.cmd` as per-project. Tailoring was in fact already happening, ungoverned: the one
onboarded reference config — an archived pilot's `harness.json`, since removed from the tree —
deleted `functional`, added a project-specific `python` kind, and reshaped four change types, and it
was broken, because its `bugfix.always` named `__bug_class__`, a predicate placeholder that exists in
no `test_kinds` and can therefore never resolve. Ungoverned tailoring is what this entry replaces.

**Applied here: this repository excludes `functional`.** `run-unit-tests.py` splits its suite on one
stated principle from issue #160 — does this depend on behaviour observed in another process? —
between `tests/unit/` and `tests/integration/`. There is no third bucket, this repository ships no
service API, and pointing `functional` at either directory would double-count files the other kind
already runs. There is no honest `functional.cmd` here, so the requirement is removed from
`api.always`, `cross_module.always` and `feature.always`, and the kind is retained with
`status: excluded`.

**The kind is retained, not deleted, and that is load-bearing.** Three DEC-163 surfacings trigger on
the key existing with a null `cmd`: INV-20 in `check-state.py`, pm's `## Verification gaps` block,
and the init interview's null-kind loop. Deleting a kind silences all three — it goes past the soft
skip DEC-36 forbids, to no record at all. `upgrade-config.py`'s additive merge also re-adds a deleted
key wholesale from the template, stale placeholder reason included, while a narrowed `always` list
survives untouched. So the rule is: narrow the lists, never remove the keys.

**Rejected: standing up a functional runner.** It would pass vacuously, because this feature has no
functional tests to put under it, and a green gate over an empty suite is the silent no-op DEC-36
exists to prevent.

**Rejected: settling the null-`cmd` contradiction toward soft skip and leaving the matrix alone.**
It does not even unblock — the empty-`detect` trigger survives independently — and it would convert
every unrunnable kind in every project into a silent pass.

**Tradeoff accepted, and it is real.** This lowers the floor for every future feature in this
repository. If a service surface ever appears here, `functional` must be reinstated, and nothing
active will prompt that — only the `_matrix_provenance` entry, which is findable but passive. The
compensating control is the closure invariant, which makes the *absence* of a runner for a *required*
kind a violation rather than a warning, because a warning is what already failed.

**Accepted consequence (FEAT-2398 D-03).** `validate-digest.py` now enforces this rule from
`status`, never from `cmd`: only `excluded` with its signed record soft-skips or leaves the
required set, and a required `unresolved` or cmd-less `active` kind may be reported only
`misconfigured` with `VERDICT: BLOCKED`. Kaya's required `unresolved` kinds therefore block its
features until a verified `active` runner or a signed `excluded` record exists. INV-49 discloses
such kinds; it never waives one.

---

## DEC-188 — A flat contradiction is struck, not marked; declared edits get bounded draft checks and pinned landing grades

**The operator's rule, 2026-08-09.** If an existing decision is one the tree absolutely goes
against, with zero room for interpretation, it is **struck from the record and removed from every
gate**. Not marked stale. Not amended. Not left standing with a marker beside it.

The propagation checker and the invariant that enforced it are struck, and DEC-181 keeps only its
budget rule: the half that put `CLAUDE.md` into the checker's scan roots went with the checker.
`bin/check-docs.sh` is deleted, the INV-10 block is out of `check-state.py`, and the 66
stale-wording markers and 14 escape comments are gone from the live docs.

**What forced it was the mechanism's own failure mode.** A change contradicted a passage in DEC-165.
Under the old convention that needed a `stale` marker, and a marker has to be hosted by the decision
that supersedes the wording. The natural host, DEC-161, had already been deleted. There was nowhere
to put the declaration. A convention with no valid place to record the thing it requires is not a
convention.

**What is traded away, stated plainly rather than softened.** There is no general detector of doc
statements a later decision falsified. That gap is not theoretical here: the removed checker was
built because, after twelve decisions were recorded, SPEC and BUILD still held **ten** statements
those decisions had already falsified — and the SPEC/DECISIONS/BUILD split had been created to
prevent exactly that, and did not.

The rule replaces general detection with deletion, but human-only enforcement is no longer true.
Under DEC-254, an eligible pending draft carries `decisions_affected:` with exactly `dec`,
`disposition`, `clause`, `successor` and `reason` per row. The shared loader checks row shape;
`plan-merge.py check` requires the block, accepts `[]`, resolves each DEC in the segment's index,
forbids keep/amend of STRUCK entries, and matches the clause exactly within that decision's own
heading section, not a neighboring section. Amend/strike successors must resolve to a plan-local
decision or indexed DEC, and a task's normalized `files:` anchor must own that segment's
DECISIONS.md. Draft eligibility is writer-creation-era gated; approved and terminal history skip
these new drafting checks. This checks a plan, not the freshness of the decision corpus.

At validate, pm individually grades the listed amend/strike edits in DECISIONS.md at `review_sha`,
skipping keep rows. A missing or partial landing fails goal-check and becomes validator `must_fix`
against the DECISIONS.md-owning task, even with clean QA. The scope reader still judges omissions
and strike appropriateness; pm judges actual landing from pinned evidence. Neither the removed
propagation checker nor generalized stale-decision inference returns.

**The rule does not generalize by itself.** It applies to a flat contradiction with no room for
interpretation. Anything softer than that — a decision that is merely dated, narrowed, or partly
overtaken — is amended, and striking it needs the operator's word first.

**A struck decision is DELETED only when a named successor exists to repoint its citations to.** A
successor need not carry the rule forward; it need only explain what happened, which is all the
citation ever asked for. Where no successor exists the entry keeps its heading and its strike record,
because an absent entry with nowhere to point reads as a broken reference rather than as a decision.
DEC-90 is the one entry this rule keeps, because its successor is a SPEC section rather than a
decision and its historical citations cannot be edited.

## DEC-189 — The write guard resolves against two bases, and which one applies is decided from the target

**The factory works on repositories it does not contain.** A product repo lives on its own, is
checked out under the fleet's `workspace_root`, and is worked on from a harness-rooted session — so
it is harness's hooks that fire, never the product's. Until this rule the guard had one base, the
harness checkout, and every path outside it received **no verdict at all**: not a refusal, not a
message, not a log line. The twelve product-shaped entries in `team-config.yaml` described paths the
guard never evaluated. They appeared to work only because harness happens to own a `docs/` and a
`README.md` of its own.

**A target resolves against the harness checkout, or against the checkout of a repository declared
in the fleet.** Which base applies is decided from the **target**, never from the manifest entry,
and there is no manifest schema change.

The rule is two-sided, and stated mechanically because prose is what admits the wrong reading:

- **In the harness checkout** every entry is matched, product-shaped and control-plane alike, and a
  match is accepted only when the base-relative target is **control plane** — its first path segment
  is `.harness` or `.claude`, or it is one of four named harness paths: `.harness/*/docs/**`,
  `docs/PRINCIPLES.md`, `README.md`, `.github/**`.
- **In a product checkout** entries whose first segment is `.harness` or `.claude` are excluded and
  the rest apply normally. **The four named paths are not consulted there.** They are target-side
  only, so a product repository keeps its own readme, its own docs and its own CI — the files its
  documentor and its dev-ops exist to write.

Consequently a `src/**` grant refuses `<harness>/src/main.py` and permits `<repo>/src/main.py`; a
`.harness/expertise/**` grant permits it here and refuses it inside a product checkout; and a
`docs/**` grant reaches `<harness>/docs/harness/guide.md` and `<repo>/docs/guide.md` both.

**Lineage.** The shared block this narrows is DEC-85's. The guard being changed is the one DEC-174
carves out of self-hosted execution, so this landed as direct main-session edits with the tests run
explicitly. DEC-151's sibling guard on the Bash route is **not** changed here, and the asymmetry that
leaves is filed rather than absorbed.

**Target-keyed is not a preference, it is the only shape that expresses the rule.** `team-config.yaml`
grants `docs/**` and contains no `docs/PRINCIPLES.md` entry, so a glob-keyed classifier would have
nothing to match that path against. The argument carries exactly ONE of the four named paths, not
two: `README.md` and `.github/**` are verbatim grant paths and never made it, and the docs entry —
spelled `.harness/*/docs/**` since the harness design docs moved to `.harness/harness/docs/` — is
matched by the documentor's grant of that same shape.

That docs entry is now logically redundant for both of its consumers: `is_control_plane_target`
short-circuits on `is_control_plane_glob` (any `.harness/` first segment answers True before the named
list is read), and the deny-message advertise filter inside `classify` reaches the same result on the
same line. It is kept anyway, because the layout detector's migrated pattern requires the string to be
present, and because the list is advertised in deny messages as the closed statement of what harness
owns — a list that silently under-states ownership teaches readers the wrong boundary.

**Three boundary answers, so none is inferred.** A path under the workspace root belonging to no
declared repository is **refused** — a checkout there for an unlisted repo is stale or a mistake. A
fleet declaration that exists and cannot be read **closes every write**, not only writes to workspace
paths, because the value that identifies product paths is the one that failed; enforcing the readable
parts would mean classifying paths with the classifier missing. An **absent** declaration changes
nothing: a project with no factory has no second base and keeps the prior behaviour exactly. A path
outside both bases still receives **no verdict** — `/tmp` is not the repo, is not deployed, and is
not state.

**The accepted risk, recorded so it is not rediscovered as a defect: this is one more place to
remember.** A harness-owned path beginning with neither `.harness/` nor `.claude/` and absent from
the four named paths is treated as a product path. A per-entry base tag, a two-list split and a
value-level prefix marker were each offered and declined, because each changes the grammar every
future entry must carry. **No detection machinery is added.** The omission is accepted, not fixed.

**What lost a route, stated precisely rather than generally.** Observed at `d0f0ee9`:

- **No live harness file loses one.** The four named paths carry harness's own docs, its
  constitution, its readme and its CI, which is why they were named. This rests on nothing in
  `docs/` remaining outside the repository segment except `docs/PRINCIPLES.md`, which was checked
  rather than assumed.
- **The shared block loses its route in the harness checkout.** All eight entries are dependency
  manifests and lockfiles — `package.json`, `package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`,
  `pyproject.toml`, `uv.lock`, `requirements.txt`, `tsconfig.json` — and none is control plane, so
  each stops being a serialized allow and becomes a refusal here. Serialized-allow survives where
  those files actually live: a product checkout.
- **The live set of affected files is EMPTY**, stated explicitly rather than omitted: none of those
  eight exists in the harness repository. The consequence is latent. Adding one would need it named
  the way the four are named.


## DEC-190 — `jsonschema` is a required dependency, and a missing import is a loud error

**A feature's execution state is validated against a real JSON Schema at write time**, and the
library that does it — `jsonschema` — is **required**, not optional. This is the second dependency
the harness takes, and it takes the shape DEC-171 established for the first.

**The shape, borrowed whole from PyYAML's clause (DEC-171).** A missing import is a **loud
error that names the install command**. It is never a silent skip, never a warning that lets the
flow continue, and never a quieter mode that validates less. The reason is the one DEC-171 already
paid for: a degraded path that validates nothing is indistinguishable, from the outside, from a
validator that passed — and the harness's own gates are the thing that would be reporting green.
There is no hand-rolled fallback, because a fallback keeps the weaker checker alive in the tree,
which is the whole point of removing it.

**Where it is declared.** This repository has **no `requirements.txt` and no `pyproject.toml`**, so
there is no manifest to add it to. It is declared in exactly the two places PyYAML is: the
prerequisite gate in `harness-init` (`.claude/skills/harness-init/SKILL.md:47`, the eighth
prerequisite, with the install commands at `:61-65`) and the CI workflow
(`.github/workflows/tests.yml:59-60`). Those two are the dependency declaration. A future reader
looking for a manifest will not find one, and should not add one for this.

**The rejected alternative, with the reason that made it a rejection.** A hand-rolled stdlib checker
— walk the mapping, assert the key set, assert the types — was offered and declined. It would put
**a checker and a schema in the tree that can disagree with each other**, and every drift this org
has paid for has had that shape: two copies of one truth, one of them silently going stale. With a
real schema library there is one artifact, `.claude/skills/harness/bin/feature-schema.json`, and the
checker is a library call over it. The dependency is the price of not having a second copy.

DEC-101 is the precedent for treating an unavailable tool as a stop rather than a degraded run.
DEC-171 is the parent clause this one extends.

## DEC-191 — A feature's execution state has a CLOSED typed key set

**The execution-state file admits only schema-declared keys.** The authority is
`.claude/skills/harness/bin/feature-schema.json`, with closed objects at the top level and in
`runs` items, `github`, `factory` and their typed metadata. Required and optional keys are declared
there, not in a competing prose count. A feature's station belongs only to `plan.yaml`; a leftover
`feature.json.status` is a schema error, not a tolerated duplicate.

**The burden of proof is on KEEPING a key, not on removing one.** A key survives because code reads
it, and the schema records the reader by name in each key's `description`. "Removing it feels lossy"
is not a reason; neither is "an agent might want it later". Where a key was kept without a
demonstrated reader, the schema says so in as many words.

**The measurement that forced this, recorded so it is not re-litigated.** At 2026-08-10 the corpus
carried **75 distinct top-level keys across fourteen features**. **41 of them appeared nowhere
outside a feature directory** — no script read them, nothing gated on them. `cost_usd` survived on
**75 run entries with zero readers**, an entire field kept alive by copy-paste after DEC-178 deleted
cost. And run entries had begun carrying **prose as mapping keys**: a sentence where a field name
belongs. That is not an untidy file, it is a file with no shape at all, and every agent that wrote
to it was inventing the format afresh.

**The enforcement point, and why it is that one.** The check runs on `check-domain.py`'s existing
write-payload path, which is already the place every write to this file passes through, plus the
required integration job in CI so that a write made outside a hooked session is still caught before
merge. Two alternatives were declined, one clause each: **`bash-write-guard`** sees a command line,
not a payload, so it cannot validate content; **a `check-state.py` sweep** runs after the fact, and
an invalid file that already landed has already been read by something.

**The rejected alternative a future scan will re-suggest: a typed `notes` array.** Declined. A
free-form escape hatch, however typed, becomes the drawer everything is swept into — and it would
leave the execution-state file a narrative document with a schema's blessing on it, which is worse
than an unvalidated one because it looks governed. The answer for content that has nowhere to go is
the **redirection table**: each displaced item names the file that actually owns it.

Lineage: DEC-150 (the authority is read by index, never whole — a file nobody reads whole must have
a shape a machine can check), DEC-154, DEC-160, DEC-174 (the enforcement layer is changed directly,
never through a run whose gates are the thing changing), DEC-183, and DEC-190 for the library.

**Evidence is typed state, not a notes escape hatch.** Optional `runs[].cycle_evidence` and
`runs[].refusal`, plus `github.repo`, have closed shapes and named
consumers. The shared `evidence_ref` is exactly `{path, sha256}`: a normalized feature-local
regular file whose bytes match the hash, with no traversal or symlink escape. Operator-history
metadata also binds an immutable authorization note, operator and timestamp. `validation_exit`, `return_status` and arbitrary prose keys are not proofs.
The frozen legacy `runs[].return_disposition: refused` marker stays readable only because named
readers still read it: run-end and close-run replay it unchanged with its closed BLOCKED identity;
the INV-15/INV-46 sweeps that once took it as grandfathered data are retired (DEC-263). No writer
remains, and an entry never carries both it and `refusal`.


## DEC-193 — Code is written in exactly two locations; any other checkout of this repository is refused by one shared rule on both write routes

**There are exactly two places code is written under harness's authority:** `.claude/worktrees/<id>/`,
where harness develops itself, and `workspace_root/<repo>`, where the factory works on a repository
it does not contain. That second segment is spelled `<repo>` here and wherever else it appears — the
layout migration's `.harness/<repo>/…` paths, team-config's `.harness/*/features/**` grants, DEC-189's
illustrative paths — because one segment under two names is resolved by a builder guessing which is
which. `<product>` is also the narrower word: the factory serves repositories, and whether a
checkout's contents are a product is a fact about the work, not about the path.
Both keep exactly their prior behaviour. **Any other checkout of this repository — a linked worktree
living outside `.claude/worktrees/`, however complete its manifest and its agents look — is a
mistake, not a supported shape.**

**Three refusals, and all three refuse rather than resolve.** Such a checkout **cannot be created**
through the Bash route: `git worktree add` and `git worktree move` are refused broadly, a destination
that cannot be determined included. It **cannot be written into**, on the Write/Edit route and the
Bash route alike. And it **cannot host a governed session** — a session rooted there is refused the
writes that are in-domain relative to its own manifest, in a parser-present session. Nothing maps
such a location back onto a domain so that it works; that is the ruling, not an omission.

**One implementation, `.claude/skills/harness/bin/harness_boundary.py`, imported lazily by both
guards** exactly as `harness_yaml` already is, exporting a `classify()` that returns a structured
verdict rather than raw predicates — a consumer finishing the decision itself is how the two routes
drifted apart in the first place. **A worktree is identified from its own `.git` pointer file, never
by invoking git:** the pointer names `<owner>/.git/worktrees/<id>`, the owning root is two levels
above, and the location is legitimate only under `<owning root>/.claude/worktrees/`. The
governed-write path therefore forks no subprocess. If the module cannot be imported, both governed
routes print a BLOCKED line naming it and exit 2 — an unhandled `ImportError` exits 1, which is
non-blocking, and would switch enforcement off on both routes at once.

**The alternative that was declined, recorded so a future scan does not re-propose it: consulting
`git worktree list` to map a sibling worktree back onto the domain globs.** It adds a git call to
every governed write in order to legitimise a location the architecture says should not exist, and it
would still leave every other prefix-dependent rule broken there.

**What did NOT converge, said plainly so a later reader does not take it for drift this rule failed
to close.** The requirement commits to one shared **implementation**, not to identical verdicts, and
three divergences between the two write routes survive deliberately:

- Both routes bind a governed write to the writer's claim set. The Bash route's remaining
  DEC-153 carve-out permits only writes inside the assigned worktree.
- The Bash route still does not enforce product-base domains for paths outside the harness root: its
  outside-repo pass-through is preserved, narrowed to a filter on the verdict rather than removed,
  because dropping it would begin enforcing those domains there for the first time. **Preservation
  holds for two of the three fleet states, not all three.** The pass-through sits below `classify`,
  which puts it below `resolve_fleet`, whose own `sys.exit(2)` for an unloadable fleet declaration is
  reached first — so a **malformed** `.harness/factory/fleet.yaml` refuses every write outside the
  harness root, where before it refused none. Measured on the same fixture and target: absent 0,
  valid 0, malformed 0 before and **2** now. The behaviour stands and the direction is fail-closed;
  it agrees with what `resolve_fleet` already did on the Write route and with its own stated reason,
  that the value identifying product paths is the one that failed, so enforcement closes rather than
  going partial. Moving the filter back above `classify` to restore the old column would re-blind
  this route to sibling worktrees, which is the defect this entry exists to record closing.
- In a PyYAML bootstrap-grant session the Write route does not apply the ROOT-SIDE check. That check
  sits inside `domain_check`, which is called under `if _run_domain and not _no_parser`, while the
  Bash route's root-side check sits ahead of that route's own `_no_parser` exit and still fires.
  Chosen in the 2026-08-11 re-scope rather than left by accident: the grant already skips
  `domain_check` in the real checkout, so it opens the same escape everywhere. **The Bash route is
  deliberately not weakened to match** — that would degrade a working route to the level of a
  weakened one.

**`check-domain.py --resolve` answers from inside an out-of-place worktree even though the hook now
refuses writes there.** The resolver exits before session governance is computed and writes nothing,
so refusing there would make the planning tool unusable from the very tree an operator must stand in
to diagnose the problem. `check-state.py`'s INV-25 reports such a tree at session entry as a FAILURE
rather than a warning, and that is the loud signal instead.

**The evidence, and the wording matters because half of the original evidence was overtaken.**
Measured at `a29ad06`: a Write to `<root>/src/main.py` exited 2 while the same write via Bash exited
0; and three writes that exit 2 in the real checkout exited 0 when written INTO a sibling worktree
**from a harness-rooted session**, taking DEC-150's shape caps dark with them on that route. **The
other case — a session ROOTED in the sibling worktree — is NOT evidence of an enforcement hole.**
Re-measured at `a29ad06`, a 211-line `feature.yaml`, a 70-line handoff note and an out-of-domain
`bin/` script all exit 2 from there, because DEC-180 and issue 132 made the shape caps independent of
domain and bound them to every author. The rooted case is refused as a lost-work risk, and because
the location is a mistake — never because it escapes enforcement.

**What the one-implementation claim rests on, stated no wider than the evidence.** The mutation proof
edits the named legitimate-location constant in an isolated copy of `harness_boundary.py` and watches
one identical payload's verdict flip on BOTH write routes. The fixture pins `CLAUDE_PROJECT_DIR`
inside the worktree, so the flip is observed through the **ROOT-SIDE** check and only there: it is
direct evidence that the root-side rule has one implementation, and it is the strongest evidence this
rule carries. The **TARGET-SIDE** branch — a write into a sibling worktree from outside it — is
covered by behavioural cases on both routes and is **NOT** mutation-proved. Neither half may be
widened into the other, and narrowing the claim does not drop the root-side proof.

Lineage: DEC-151 for the Bash-route guard this rule now shares an implementation with; DEC-153,
whose worktree allow is one of the three divergences left standing; DEC-174, because both guards are
the enforcement layer, so this landed as direct main-session edits with the tests run explicitly
rather than through a run whose gates were the thing changing; and DEC-189, the two-base target-keyed
resolution this rule sits on top of, whose filed Bash-route asymmetry this closes for the boundary
case alone. DEC-150 for the shape caps, and DEC-180 for why a rooted session is already governed.

**Why the vocabulary rule is in the brief skill (moved from `harness-brief` under FEAT-60).** Reusing existing names is the highest-yield rule in a brief and the cheapest to skip: a brief is read by agents that then write code, and a name invented beside an existing one is drift discovered at ship time, in a diff nobody can attribute. Naming one segment two ways in two documents is how this entry and the layout migration drifted apart.


## DEC-194 — A partial layout migration is judged per coupled surface, and a reader matching neither form is cannot-verify

The layout migration moves `.harness/features/…` and `docs/harness/…` under a per-repository root, one
unit at a time. A tree-wide definition of "half migrated" reddens on a state the release sequence
sanctions, and degrading an unrecognised reader to clean is how a check passes forever. Both are
closed here.

**Failure is judged per coupled surface, never tree-wide.** Two surfaces exist. FEATURES, whose
coupled readers are `team-config.yaml`'s write grants, `check-domain.py`'s `SWEEP_GLOBS` and shape
regexes, `check-plan-routes.py`'s discovery join and `check-state.py`'s discovery globs. DOCS, whose
coupled readers are `factory_config`'s probe, `harness_boundary`'s control-plane entry and
`gen-decisions-index`'s docs directory. The two surfaces carry no ordering tie between them, so a tree
with one migrated and the other not is a sanctioned state and passes.

**Each reader carries a two-form data row.** A reader matching neither form is
cannot-verify, never clean — the exit code is 2, and both call sites, session entry and the required
CI job, treat it as a violation. Because those rows are data that later units edit, a surface is judged clean only over a
non-empty reader set, and the surfaces are a fixed enum judged independently of the table: a surface
whose rows are dropped is cannot-verify rather than vacuously clean, and can never be skipped ahead of
its verdict.

**Which readers a finding names is decided in exactly one place: `layout_migration.blame()`.** It
names a reader whose form-set is defective (both, neither, unreadable) or whose form disagrees with a
single evidence shape, and every reader when a MIXED surface has no such individual; a named reader
carries the form it matched, because finishing a reader and reverting one are opposite remedies and
must not arrive as the same line. Both call sites — `render()` for CI and `check-state.py`'s INV-27 at
session entry — render that list WHOLE, on every verdict that is not clean, with no per-cause or
per-form filtering at either site. Filtering is what produced two divergences in one day, so the rule
is stated as an absence: there is no second place where naming is decided. Not every finding names a
reader, and the sentence that said otherwise overclaimed: `blame()` may return an EMPTY list —
structurally always for no-rows, and whenever no reader's form is defective or disagreeing for the
other causes — and an empty list appends nothing. That, not a filtered sentence or a per-cause label,
is how a finding with no responsible reader is rendered; only no-rows is reader-less by construction,
and labelling causes reader-less is the thinking that invites per-cause filtering.

**What the check proves, and what it does not.** It proves per-file
form agreement, never per-site completeness: it answers whether a file speaks one layout language and
the same one its evidence speaks, not whether every site inside it was updated. A legacy pattern is
therefore written as the weakest fragment every stale site necessarily contains, audited against the
real file rather than inferred from the commonest site. An earlier draft specified `check-state.py`'s
legacy form with a trailing wildcard and would have missed the two discovery sites that carry none,
reporting a clean tree with two dead call sites.

**The maintenance contract on every later unit.** Any unit that changes a reader's form updates that
reader's row inside the same atomic commit that migrates it, and that unit is not done until the
detector exits 0 on its own migrated tree in that same commit. Nothing else converts the migrated
pattern from an anticipated form into an observed one; a pattern written too tight matches neither
form and exits 2 loudly at that commit, which is the intended way to discover the mistake.

**Historical mentions, and the two rows that pay for them.** Because every pattern is matched against a
file's whole text, a purely historical mention of a legacy form inside a coupled reader holds that file
mixed forever. Five of the seven rows avoid this because their patterns are code-shaped — a join
expression, a grant path, a glob or regex source — so docstring and diagnostic prose falls outside
them. Two rows are exceptions, both ruled deliberately and both resolved the same way, by correcting
the text rather than excusing it.

The first is `harness_boundary.py`, whose comments quote the `docs/harness/**` control-plane entry
verbatim. Those comments assert a present-tense fact the migration falsifies, so the unit that moves
docs rewrites them to describe the migrated control-plane entry. Rewritten, never deleted: deleting
them would make the file clean just as cheaply and would erase the signed risk-acceptance recorded in
the comment above `HARNESS_CONTROL_PLANE`, which is a record loss rather than a migration.

The second is `gen-decisions-index.py`, and its row is the one place a code-shaped pattern was
overruled. That script emits a header template into the committed index carrying a literal
`docs/harness/DECISIONS.md`, which no join-shaped pattern sees; updating the docs directory constant
and leaving that template stale would report the file cleanly migrated while the shipped index pointed
every agent at a path that no longer exists. The row therefore matches the slash-shaped spelling too,
which also catches that script's module docstring — inseparably, since the two are spelled
identically. That is accepted rather than worked around, because every one of those lines is a
present-tense operational claim about paths the script reads and writes, and the unit that moves docs
falsifies all of them at once. Detection was preferred to an unenforced obligation recorded in prose.

**Applicability is declared by `.harness/factory/fleet.yaml`, never by the checker's own path.** The
fleet declaration is the one file only the control plane carries — products are declared IN it, never
holders OF it — so applicability and segment authority come from the same fact. Keying applicability
to a marker at `check-state.py`'s own path is wrong by construction, and was measured so:
`harness-init` installs the whole `bin/` — marker included — into product repositories, so every
onboarded product became "applicable", held layout evidence of neither shape, and reported CANNOT
VERIFY at exit 1 forever, which onboarding's own exit-0 requirement cannot survive.

**A migrated repo root must be a DECLARED repository's segment.** Only fleet-declared segments
(name-after-owner, the `workspace_path` rule) plus the repository named in `harness.json`
`github.repo` count as migrated evidence. An evidence glob that accepts ANY first-level `.harness/`
subdirectory as a repo root does not hold: a non-repo sibling growing the wrong shape —
`.harness/archive/features/…` was the probe — then forces a MIXED verdict no reader edit can clear.
Evidence under any other segment is not silently ignored either; it is a fifth CANNOT_VERIFY cause,
`undeclared-segment`, naming the offending paths, because a misfiled migration is exactly what this
detector exists to catch.

**The cause table at the session-entry call site is closed and fails loud.** It is a dict lookup whose
miss appends an "unrecognised cause" violation. As four `if/elif` branches with no `else`, a fifth
cause value appended nothing and the operator-facing gate passed clean while CI stayed red.

Lineage: DEC-174, which is why the detector and its session-entry call site are built by hand rather
than dispatched through the gates they change; and DEC-183, which is why the CI step carrying this
check is a second signal and not its guarantee — nothing in this tree asserts that step is still
wired.

## DEC-195 — The four-angle simplify pass is the last build step and a plan-flow step, harness-native, never the validator lead

A simplification pass had been run twice by hand, at a different moment each time, and both
placements cost something measurable. The step's position in both flows is fixed here, together
with the seat that was rejected for it, so no later planner re-litigates either.

**The position, build flow.** Build, then the `test_matrix` qa gate, then SIMPLIFY — whose findings
are applied **only where the domain guard grants the touched file to a specialist**, with the suites
re-run after the apply — then pin `review_sha`, then the review panel, then goal-check. It sits
before the pin because the apply moves the tip: run after the pin and the commit invalidates the
verdict the panel just gave. It is sequenced as its own squad segment to `harness-eng-lead` rather
than folded into the `build` team, because a team is single-squad by construction (DEC-118).

**The position, plan flow.** The plan draft, then simplify over the plan surface, then the
architecture and design reviews, then the operator's signature. Reviews read the simplified draft,
and the operator signs what the reviews read.

**The apply is conditional on surface ownership.** On a code surface the findings are applied by the
specialist that owns each touched file, and the suites are re-run. **Where the domain guard resolves
a touched path to NOBODY the finding is FLAG-ONLY**: it returns to the orchestrator with its
concrete alternative and no apply is attempted, because a dispatched write to an ungranted surface
is refused mid-run and the segment would come back with nothing applied and the finding lost. That
NOBODY region is everything under `.claude/` except `skills/harness/bin/**` — which is precisely
where a self-hosted feature does much of its work, so the gap is not a corner case here. **This is
an implementation gap in the build-side apply, not a weakening of the ruling.** The pass remains the
last build step, owned by the build side, applied before `review_sha` pins. The position is
unchanged.

**The plan-surface pass is flag-only for the same reason, and permanently.** `check-domain.py`
grants `plan.yaml` and `BRIEF.md` to `harness-pm` alone, so the eng squad produces findings and
`harness-pm` applies them to its own draft. Forced by the guard, not chosen.

**The bound on the apply: it may not delete or weaken an assertion.** The step runs after the qa
gate has PASSed, and nothing afterwards re-assesses the test-matrix judgement or coverage adequacy.
So "this asserts the same fact twice" is a backlog row, never an apply.

**The second bound: the apply carries a ceiling of one fix.** Where an apply reddens the suites and
a single fix does not restore green, the apply is reverted and the finding is filed as a backlog
row. The ceiling is needed because this is the only permanent build step with no `max_cycles` of its
own — `max_cycles` is an `on_fail` field of the team schema and this pass is an
orchestrator-sequenced squad segment, so no file grants it one — and without a ceiling the repair
loop is unbounded at the last step before `review_sha` pins. Both bounds are stated authoritatively
in `.claude/skills/harness-simplify/SKILL.md` under `## Applying what comes back`; that section
governs if the two ever drift. The step's position is unchanged by either bound.

**The recurring cost, accepted, and there is deliberately no skip condition.** The step adds roughly
a dozen spawns per feature — two lead segments, eight read-only passes, the appliers and a suite
re-run — against the roughly 33 a feature already spends. No feature may skip it. Recorded as a
decision so a later cost review reads the absence of a skip clause as a ruling rather than an
oversight: a pass that runs at the wrong moment costs a validator round or delivers zero applicable
findings, and both are worse than the spawns.

**Who reads the angles: four spawns, one per angle, all read-only**, drawn from the eng squad by
adjacency to the domains the diff touches. Four independent readers is the load-bearing part. One
reader carrying four checklists is not the same pass and must not be substituted for it.

**The two measurements that forced the position.** On FEAT-20 the pass ran after the validator's
PASS at `6296149`; the apply commit moved the tip, invalidated the pinned verdict and cost a third
validator round. On FEAT-22 the pass ran after the operator's signature and zero findings could be
applied — four binding notes now sit beside the signed text in a separate simplify-pass note
instead of inside it.

**Why never the validator lead: the fixer is never the judge.** The validation tier's FAILs stick
precisely because it is read-only on the source it rules on and could not have quietly fixed
something and then forgiven it. A seat that has applied edits to a diff cannot certify that diff.

**Why harness-native.** The methodology previously existed only in one session's dispatch prompts
and in a plugin shipping outside this repository. A workflow step that depends on either breaks
silently on a machine lacking it, which is the quiet-degradation shape the files-only constraint
exists to prevent. The prompts were preserved verbatim in FEAT-23's research notes, and the
procedure ships at `.claude/skills/harness-simplify/SKILL.md`, read at the point of use and
deliberately not preloaded.

**The rejected alternative: a dedicated `harness-simplifier` agent.** Considered and refused. DEC-107
records roster validation; DEC-253 replaces the false write-less roster premise. The seat needs
no write domain of its own and accumulates no expertise, so the price would be superseding a signed
decision to buy nothing mechanical. Measured at `b7ae135`: no script in the tree validates roster
composition — `check-domain.py` harvests the names from `team-config.yaml` only to resolve domains,
and the per-agent validation DEC-107 records checks each agent file's properties, not the size or
shape of the roster. So the cost of a seventeenth agent is doctrinal, not CI breakage, and doctrinal
is the expensive kind. Recorded here so a future scan does not re-suggest it.

Lineage: DEC-118 for why this is a squad segment rather than part of the `build` team; DEC-107 and
DEC-253 for the retained capability boundary; DEC-174, because the pass reads and applies across the
harness's own tree and the enforcement-layer carve-out still governs what it may touch there.

## DEC-197 — A test file matching two `detect` globs resolves to the explicit kind, and the record is the enforcement

**Chose:** state the precedence that was already in force. In `.harness/harness.json`'s `test_kinds`,
where a file matches more than one kind's `detect`, it resolves to the kind whose glob names it
**explicitly**, never to the kind whose glob is a catch-all.

Concretely: a file under `tests/integration/` whose name also matches unit's catch-all
`**/*.test.*` pattern is integration, because the explicit directory wins.

**Because:** the rule was already load-bearing and already consistently applied — four files sat in
both lists and were treated as integration — and it was written nowhere. A convention nobody can
find is one every reader has to re-derive from the data, and two readers who derive it differently
will not be caught.

**What this does not do, said plainly rather than discovered later.** The runner reads the
`tests/unit/` and `tests/integration/` directories. Those directories and this repository's current
detect globs overlap for no test file, so no mechanical classifier is needed today. This entry
remains the enforcement for any future overlap.

**What forced it.** Eight of twelve `INTEGRATION_SCRIPTS` entries were absent from
`integration.detect`, so `run-unit-tests.py` ran them as integration while the qa matrix read them as
unit — and every `evidence: integration` claim resting on one of those files was false. The fix was
to name each file in `integration.detect`, which left it matching **both** globs. That fix meant
something only if this precedence was real, so the rule had to stop being folklore before the fix
could be trusted.

**The former cross-check was separate from this rule, deliberately.** It compared two
hand-maintained lists. DEC-213 deleted both lists by making the directory the kind; this precedence
rule stands independently.

**If this is ever implemented, the test must assert on a file matching BOTH globs** and go red when
the resolution flips. A test over non-overlapping files passes under either rule and proves nothing
about the only case in question.

## DEC-198 — `budgets.orchestrator_context_warn_tokens` is declared: a context figure, not money, that advises and never refuses

**Chose:** add one integer leaf, `budgets.orchestrator_context_warn_tokens`, to `harness.json`. It is
the orchestrator context size at which the harness ADVISES. **When the key is absent, the default is
200000** — `DEFAULT_CONTEXT_WARN_TOKENS`, exported from `.omp/extensions/harness-hooks.ts` and
returned by `resolveContextWarnTokens` on every miss path: file missing, unreadable, not JSON, no
`budgets` dict, key absent, or value not a number (bools excluded). **The default was once sourced to
`.claude/skills/harness/bin/context-watch.py`, which is retired and absent from the tree** — it read
Claude Code sidecars, and `.omp/config.yml` disables Claude discovery, so that mechanism could not
fire on the canonical runtime at all (FEAT-44, issue #923). The constant's name is deliberately
identical to the retired one, so this was a re-homing and not a redefinition: the figure, the
miss-path set and the advisory-not-gate character are all unchanged.

**What is and is not load-bearing, measured rather than assumed.** In THIS repository the config
governs: `.harness/harness.json` DOES carry `budgets.orchestrator_context_warn_tokens`, with the value
`200000` and an `_orchestrator_context_warn_tokens_rationale` sibling. The constant is therefore what a config
genuinely LACKING the key falls back to, **not** the live value here. The two figures being equal is
coincidence, not derivation — a point worth stating because an earlier draft asserted the key was
absent, which would have contradicted the paragraph above.

**`budgets` is NOT new; only the leaf is.** The block already held `max_total_cycles` and
`max_total_runs` in both `.harness/harness.json` and
`.claude/skills/harness/templates/harness.json`.

**It is a CONTEXT figure, not money.** DEC-178 removed cost tracking entirely — meter, budgets,
invariant, reporting surfaces — and that removal stands. Nothing here reintroduces a rate table, a
dollar figure or a spend budget. The unit is tokens of context.

**How the figure is read.** On the same wake as before — a `harness-orchestrator` session's `task`
tool result — the extension asks OMP for `ctx.getContextUsage()` and takes `usage.tokens` only when
it is a finite number. A missing accessor, a throw, `undefined`, `null` or a non-finite value
emits nothing, and nothing is cached, so the next wake asks again. The threshold comes from the
existing lenient resolver (`resolveContextWarnTokens`, over `resolveBudgetNumber`) with its 200000
fallback, and an advisory is added only when the figure is **strictly greater** than it. The
figure is OMP's session accounting: before the provider has anchored a turn it is OMP's estimate,
and afterwards it follows the provider's reported usage. The earlier reading of the provider's
`promptTokens` anchor from the session JSONL is gone, with no fallback to it (DEC-201;
FEAT-2397-omp-native-cleanup, .harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml,
decisions[id=D-03]).

**Why 200000 rather than a fresh guess:** it is the figure DEC-148's watchdog used, carried over.
Stated precisely, because the entry should not be read as more than it is: DEC-148 wrote the figure
as "200k" for `budgets.context_per_turn_tokens`, an **average cache-read-per-turn** threshold, and
DEC-178 deleted that watchdog along with the meter. The same numeral is reused for a **different
metric** — an orchestrator's context size — because re-deriving a threshold nobody has grounds to
move invents precision. `.harness/harness.json`'s own rationale string records the distribution
behind it (28 of 76 orchestrator transcripts above the figure, largest 750837, measured 2026-08-20);
that is the plan's measurement, quoted, not re-derived in this entry.

**Crossing it ADVISES and never refuses.** It is informational, not a gate. No branch stops, no
dispatch is denied, nothing is blocked on it. Its calibration across models with very different
context windows remains out of scope — raised, not settled.

**Added in BOTH files, because DEC-160 makes the template the propagation source.** The leaf sits in
`.harness/harness.json` (this repo's live config) and in
`.claude/skills/harness/templates/harness.json` (what `/harness-init --upgrade` propagates into other
repos). DEC-160 also requires that a decision adding a `harness.json` key SAY SO; this entry is that
statement, and it is the reason the entry exists.

**Propagation, stated as what was read in `upgrade-config.py` and not as an expectation.** The script
required no change and was left byte-unchanged. `merge()` is a recursive additive merge — "template
fills gaps, project values win" — and the file contains **zero occurrences of `budgets`**, so there is
no key-specific path; propagation is a property of the generic merge alone. That zero is load-bearing:
`merge()` consults three exclusion sets — `PRESERVE_ALWAYS`, `NEVER_ADD`, `TEMPLATE_ONLY` — and
neither `budgets` nor the new leaf appears in any of them. Had `budgets` been in `PRESERVE_ALWAYS`,
the recursion would be short-circuited and the leaf would not propagate at all.

**Two code paths, and only one is tested.** A project that ALREADY has a `budgets` block receives the
new leaf through the recursion branch (`elif isinstance(tv, dict) and isinstance(out[k], dict)`), and
this is the ordinary case since `budgets` has long been in the template. T-05's new case in
`test-upgrade-config.py` exercises **only** that path — its fixture project config carries
`budgets: {}`. A project with NO `budgets` block receives the whole dict through the add branch
(`if k not in out: ... out[k] = tv`), and that path is **untested** for this key. Propagation is
therefore proven for the first shape and inferred for the second.

**What is NOT guarded, recorded rather than discovered later.** No test in
`test-upgrade-config.py` pins that an operator's EXISTING value of
`orchestrator_context_warn_tokens` survives an upgrade. The behaviour rests on `merge()`'s stated
contract — project values win, scalars the project already set are left alone — and the code reads
that way, but no assertion holds it. A future change to the merge could overwrite an operator's tuned
threshold and the suite would stay green.

## DEC-199 — Every shared artifact two contexts can write at once goes through one locked, union-merging core, `harness_merge`, and a named persona is dispatched once per checkout

**Chose:** one core, `.claude/skills/harness/bin/harness_merge.py`, holding the lock, the union-merge scaffolding and
the atomic replace, with exactly four consumers on it — `plan-merge.py`, `observations-merge.py`, `expertise-merge.py`
and `inflight_registry.py`. No consumer opens its own lock or rename primitive. DEC-193 is the precedent: one shared
implementation, divergences recorded.

**The lock is `fcntl.flock` on a sibling lock file opened `O_CREAT|O_RDWR`, never `O_EXCL`**, so the file's existence is
not itself the lock and the file is never removed. **Over** a create-and-delete `O_EXCL` lock file, which survives a
`SIGKILL` and then refuses every later write — for a feature's `plan.yaml`, no plan can be written until a human deletes
a file they have no reason to know exists. **Two divergences, kept in one place:** this is not the shape
`expertise-merge.py` shipped with, which carried the `O_EXCL` lock and was rewired onto the core rather than forked; and
the deadline is not uniform — `acquire` and `locked_update` take an optional `timeout`, the four file-merge callers keep
the 10.0s default and the registry takes 1.0s, a lock held a second on a millisecond read-modify-write meaning the
holder is stuck, not busy.

| Union is keyed, per file class | On | Notes |
| --- | --- | --- |
| Expertise file | section, then entry id | conflict is an error; the cap applies |
| `plan.yaml` | task id and decision id | spliced as text, never re-rendered; the approval block carried forward as the base file's own bytes |
| observation log | whitespace-normalised text of a bullet record | order-preserving; no conflict exit and no cap, the file having neither ids nor a budget |

**The single-flight registry.** A named set of personas — today the product manager alone — may not be dispatched twice
at once on one checkout. The extension's dispatch check on a `task` call (request label `PreToolUse`) refuses the
second, the extension releases the claim when the child's run settles, a claim lives only while the OMP supervisor
process that made it — identified by pid and start time, with a 24-hour backstop when the start time cannot be read —
is alive, and one command, `inflight_registry.py release-all`, clears every claim — already exercised, not
hypothetical — because a fix that can brick every later dispatch is worse than the defect it prevents
(FEAT-2397-omp-native-cleanup, .harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml, decisions[id=D-04]).
**The root comes from the payload's `cwd`, one registry per worktree**, by the same precedence in claim and release,
which is what "on one checkout" means: a shared registry would refuse a second feature's product manager while the
first's is live.

**Issue #551's dispatch cause is closed, and so is the first of its two reporting consequences.** A lead emitting a
terminal verdict about members it cannot see is closed by the held-child gate in `validate-digest.py`'s `hook_mode`: a
lead or orchestrator whose children are live is refused any return, so no parent is forced
to grade work it has not seen (DEC-233 removed the nonterminal `SUSPENDED` turn-end DEC-210 once
allowed here). The second consequence — an orchestrator inferring run verdicts from disk — is NOT
closed, and nothing in this file closes it. What ships is aimed at the false REPORT: a lead or orchestrator yielding a
TERMINAL verdict while a child it dispatched is still claimed is REFUSED by `validate-digest.py` on **every** such
yield. The former `stop_hook_active` pass-through, which under Claude Code bounded the refusal to once per consecutive
stop sequence, is deleted, so an immediate identical retry is refused like the first; the loss itself is prevented at
the dispatch check. Under the blocking host a parent's `task` call holds until its children are terminal, so a
parent yielding with a live child is a defect, not a waiting state (DEC-204, DEC-233). The residual, plainly: an
orphaned child of an interrupted parent has no parent left to refuse it.

**The refusal keeps no state.** `validate-digest.py` reads live children fresh on each yield through the exact-parent
strict read `live_claims(root, None, parent_agent_id=...)`, which writes nothing, so a yield that finds a child still
live is refused again. One observed
orchestrator run on the code path the lead tier uses carried two refusals naming DIFFERENT child sets, which is a
distinct refusal event and not replayed context (`agent-a89be3fd837d1b779`). `inflight_registry.py`'s refusal message
carries no once-only bound; it ends by naming the rule for a lead or orchestrator whose child is live — under a
blocking host the parent cannot yield until the child is terminal (DEC-204, DEC-233).

**#551's count is a FLOOR, never a total.** At least eight are measured as of this commit, and the mechanism fired again
during the build of its own fix: 5 through 8 came from this feature's own runs. The count has already moved four → seven
→ eight, and this file has no propagation checker, so a bare total written here becomes a false statement nothing
detects. Occurrence 5 is a lead forced to a terminal digest with its product manager in flight; 6 is the orchestrator
forced to a stop with its lead in flight; 7 is what 5 cost — that lead's first digest asserted the product manager's
work was `files_touched` empty and unrecoverable and was COMMITTED as the run's outcome; the product manager was then
resumed, ran to completion and returned PASS, and `148c8c5` corrected the record. The defect does not merely cost a
spawn: it WROTE A FALSE VERDICT INTO THE DURABLE RECORD, caught only by a resume. Occurrence 8 is strictly stronger — a
lead force-closed with a member still in flight has no honest word available to it, because the digest validator ranks
only PASS, FAIL, ESCALATE and BLOCKED (`.claude/skills/harness/bin/validate-digest.py:703`), so a return declining to
grade a child it cannot see is REJECTED and the lead must state a verdict on work it has not seen. Seven measured that
the mechanism PERMITS a false verdict; eight measures that it DEMANDS one. #551's harm is false reporting.

**One deliberate disagreement, not rot.** When this entry was written, run directories were gitignored, so this entry and the feature's status file of that time were
the durable record and its run directory was not; DEC-257 has since made retained run digests tracked. `BRIEF.md` line 16 still reads "seven measured occurrences" and STAYS
at seven, the operator having declined to reset the brief's approval for a prose change: the plan is the current
authority on the count, the brief the signed one, and neither is edited to match the other.

**The bound on the whole ruling is identity.** A Bash-invoked CLI has no identity source — no `agent_type` reaches it
and no environment variable carries one — so it checks WHERE it writes, never WHO called it. That route is reachable
from a read-only persona because `bash-write-guard.py` is allow-by-omission (#627), not fixed here.

**The observations log's own instance (moved from `harness-expertise` under FEAT-60).** Issue #606 was the earlier `harness-expertise` instruction to Read-then-Write the observations log: two contexts of one agent each read, each wrote the whole file, and the second erased the first. `observations-merge.py` holds the mechanism; this is the attribution.

## DEC-200 — Source tickets are mirrored from the signed plan; the pull request number is no longer recorded

**Strike record under DEC-188.** This entry chose to derive a feature's pull request number at ship
from its recorded branch and to write it to `feature.json` `pr` when exactly one merged pull request
matched, and ruled that read inside DEC-138's write-only guarantee and DEC-203's read-back bound.
DEC-262 removed the record, because nothing in `bin/` read the number except its writer and a
post-merge write would recreate the second writer DEC-262 removes, so those rulings govern nothing
and are struck. The removed wording stays recoverable in git history. Successor: DEC-262.

**What else this pins, briefly.** The source tickets are the signed `plan.yaml`'s own `source_issues`;
`feature.json`'s `github.source_issues` is only ever their mirror, refreshed by re-running `open`, so a
re-plan is picked up by that re-run and never by editing the mirror. The closing keywords are RENDERED
for the operator to paste and posted nowhere — DEC-138 forbids the mirror composing text
it posts. A source ticket is no longer left open, though: DEC-203 moves every card the feature
records, each entry of `source_issues` included, to the done station at ship, and GitHub's own
`Auto-close issue` workflow closes it from there.

**All eleven previously null features were backfilled and none grandfathered**, because every one maps
to a merged pull request, so a cut-off would preserve a gap nobody could later close. Four took a number
the operator confirmed from the pull request titles, their branch being shared or unresolvable.

## DEC-201 — Neither an orchestrator nor a lead ever waits: every dispatch ends its turn, and the platform's wake is measured, not documented

**Chose:** the never-wait rule binds the orchestrator AND THE THREE DOMAIN LEADS. A lead that has
dispatched a member ends its turn, and the member's completion is what wakes it; an orchestrator
ends its turn at every dispatch on the same terms. Neither tier polls, sleeps, or invents activity
to stay alive. The platform resumes the caller when the child completes, and on waking an
orchestrator (a) re-reads `plan.yaml` and `feature.json` from disk, because its context may have reset,
(b) treats a reported completion as a CLAIM until an artifact on disk confirms it, and (c) weighs its
own context against `budgets.orchestrator_context_warn_tokens` to decide whether to finish this phase
or hand it to a fresh orchestrator. That threshold ADVISES and never refuses (DEC-198).

**A waiting agent has no mechanism for waiting.** An agent has exactly two moves — end its turn or
call a tool — and a tool call keeps the turn alive, so an agent that believes it must wait burns
turns alternating filler tool calls with restatements that it is waiting (issue 831).

**The rule EXPLICITLY OVERRIDES the platform's own text.** The `Agent` tool's dispatch result tells
the caller to continue other work or respond to the user in the meantime; that text is
platform-supplied, with no file the harness can edit to change it, so the rule has to override it
rather than merely fill a silence.

**The rule carries an INOCULATION, and would install the loop it removes without one.** Every
dispatch's first turn-end meets a live child and is refused, so the rule states that the refusal is
expected, that the response is to end the turn again, and that it can recur on a later wake.

**One file reaches the whole lead tier.** The lead-tier rule is written once into
`.claude/skills/harness-team/SKILL.md`, which all three lead agents preload.

**No lead is granted `SendMessage` or any message-sending tool.** A lead that has ended its turn
cannot send anything, and a lead holding a message tool gains a fresh reason to stay awake and
watch, which is the loop this rule removes. Issues 610 and 552 are closed on that ruling, recorded
here precisely so a future scan does not re-suggest it.

**Over keeping the orchestrator alive across the wait**, which is what it was doing. One orchestrator
spent 354 of its 450 Bash calls on `echo hold` and `sleep` — 341 of them `echo hold` — went quiet,
and was killed by the platform's 600s no-progress watchdog, taking its lead and its member down with
it. The other 13 were not that command again: `sleep N; echo tick` six times, over five different
values of N, then seven singletons — `echo waiting`, `echo heartbeat`, `date '+%H:%M:%S tick'`,
`echo t`, `echo t1`, a bare `sleep N`, and one trailing a real `git status`. Six plus seven is the
13, and they are 12 distinct strings — an agent with nothing to do does not merely repeat itself,
it keeps INVENTING new ways to look busy.
A partial return is resumable; a killed subtree is not.

**The evidence is MEASUREMENT, and the published sub-agent documentation states the opposite. Treat
the measurement as the authority.** Three probes on 2026-08-23, each writing an unguessable
identifier to disk so that no result could be confused with a model's paraphrase, measured that a
parent subagent which has STOPPED is woken by its child at every depth the org uses: one stopped at
`15:17:14`, received the completion at `15:18:05`, and resumed at `15:18:09` quoting the child's
identifier exactly. The documentation says a stopped parent does not resume. It is wrong here, and no
argument from it overrides these three runs.

**Both stalling parents in the probes invented a hold to stay alive, and one FABRICATED a completion
for its child** — an identifier appearing nowhere but in its own messages. That is the harm shape
DEC-199 names, and it is why the woken orchestrator verifies against disk rather than against what it
was told. Waiting is not merely expensive; a parent with nothing to do manufactures both activity and
findings.

**Self-identification is no longer part of the ruling: the orchestrator does not identify itself at
all.** On the orchestrator's wake — its `task` tool result — the harness hook asks OMP for
`ctx.getContextUsage()` and, when `usage.tokens` is a finite number strictly greater than the
DEC-198 threshold, appends one advisory line to that result. No nonce, no probe, no second call, no
transcript read and nothing for the orchestrator to do; a missing or non-finite figure emits nothing
and there is no fallback. The figure is OMP's session accounting, which is an estimate until the
provider anchors a turn; the hook no longer reads the provider's `promptTokens` anchor from the
session JSONL (FEAT-2397-omp-native-cleanup,
.harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml, decisions[id=D-03]). DEC-204
already supersedes this entry's host-specific mechanics for OMP while preserving its no-wait conduct
and its evidence standard; the never-wait ruling above stands unchanged. **Two retired schemes are
recorded here so they cannot be re-proposed as new.** First, the orchestrator used to emit a fixed,
unguessable literal, LATER grep the Claude orchestrator sidecars for it in a second Bash call, then
run `context-watch.py`; all three went with the sidecar mechanism (FEAT-44, issue #923). **Its
two-call constraint was CORRECT and died with the mechanism rather than being found wrong** — a
single call grepping for a nonce it emitted in the same command finds nothing, because the message
carrying that nonce has not reached the sidecar yet. A claim that was right and became inapplicable
is not a claim that was refuted. Second, the hook then read the calling session's own JSONL through
`ctx.sessionManager.getSessionFile()`, because inside a subagent session `ctx.getContextUsage()`
returned `undefined` (upstream `can1357/oh-my-pi#10097`). That limitation is fixed upstream, so the
workaround is deleted.

**The evidence for the replacement and its limits, recorded because the permanent record must not
overstate.** *Source evidence:* upstream issue #10097 was closed by `can1357/oh-my-pi#10098`,
released in v18.0.11, which serves `getContextUsage` to task-subagent extension contexts as real
session accounting; the published omp 19.1.0 source carries that wiring. Harness therefore needs
**omp ≥ 18.0.11**; on an older host the accessor yields no figure and the advisory stays silent.
*Host evidence* is separate and is not asserted here: FEAT-2397's formal observation of a real task
child's `getContextUsage` on omp 19.1.0 is that feature's T-06 receipt, recorded at its final pin.
The original accessor measurements — ONE OMP build, twice, on one machine (2026-08-28 and
2026-08-29) — remain history. **Version-floor risk:** a later OMP may rename or drop the accessor.
That is not an unwatched assumption — `tests/manual/probe-omp-session-accessor.py` dispatches a
real subagent under the committed probe `tests/manual/probe-session-accessors.ts`, identifies the
child by its session path rather than by its usage, and fails, never skips, if the child's
accessor stops returning finite numbers. **It is a MANUAL check, not a CI gate** — it needs the omp
binary and live model credentials, and CI has neither — so the risk is watched by something a human
must run.

**The open measurement, stated as open.** Whether a STOPPED parent survives past 600s while its child
is still running had never been measured when this was decided. If it does not, this decision removes
the invented stalling without removing the death — the orchestrator would die quietly instead of
noisily. That is the thing to watch. **One data point since:** this feature's own PLAN-phase
orchestrator survived a gap of 1057.1s (`15:34:10.019Z` → `15:51:47.145Z`), past the watchdog, with
**0** Bash calls made to stay alive, not killed, closing with its own text. The control discriminates:
all 115 orchestrator sidecars on the machine were swept and exactly two fail, and BOTH are deaths on
that same watchdog in opposite shapes — one stalled LOUDLY, 1043 events of which 575 assistant and 341
`echo hold` calls, ending on a final gap of exactly 600.0s after 3457.4s alive; the other produced
NOTHING, 8 events and zero assistant, ending on a final gap of 642.6s at a lifespan of 642.7s — and
they are #744's two incidents, which that ticket files as two diseases sharing one watchdog, matching
it independently. **The limit, which must travel with the number:** that run was under a
DISPATCH-LEVEL OVERRIDE, not under the rewritten playbook, which is committed in a worktree while a
spawned agent loads its skills from the main checkout. So it proves the BEHAVIOUR survives a long
wait; it does NOT prove the rewritten playbook CAUSES it. Whether one post-merge run is needed to
settle that is a reviewer's call, recorded here as open rather than resolved.

**The threshold is a WARNING LINE, not a budget, and the operator has calibrated where concern
starts.** Crossing it is normal and expected; it advises and never refuses (DEC-198), and nothing
here narrows that. On 2026-08-24 an orchestrator sitting at 270,000 against the 200,000 line was put
to the operator and ruled acceptable — *"that's okay, i expect some margin buffer"*. So the point
where an overshoot becomes worth thinking about is roughly TWICE the threshold, not the threshold
itself.

**The bands are guidance and never a gate.** Just over the line, carry on. Around twice it, take the
next seam you reach. Far past it, a phase you fail to finish costs more than the handoff you avoided.
Nothing enforces any of these numbers — no hook reads them, no validator checks them, no gate fails
on them — and an orchestrator that weighs them and keeps working owes nobody a justification. They
are a sense of scale offered to the agent doing the measuring, and that is the whole of their force.

**They exist because a number with no scale cannot be weighed.** The playbook's context step
previously gave the threshold and nothing more, so an orchestrator that crossed it could not tell a
routine overshoot from a real problem, and both mistakes cost: hand off early and a spawn burns on a
phase that had one dispatch left in it, stretch too far and the phase dies unfinished. The scale is
measured, from this feature's own orchestrators — they ran at 195k, 217k, 270k and 330k across four
handoffs, every one of those handoffs correct, and one reached 418k, past the concern line, without
harm. That last figure argues FOR the band rather than against it: twice the threshold is where the
judgement gets hard, not where it gets made for you.

**Lineage.** DEC-148 and DEC-159 make one phase per orchestrator the mission, so the phase boundary is
normal termination and the successor reads a capped handoff note — ending a turn is the same act at a
smaller grain. DEC-118 is why waiting could never work: one phase spans several single-squad lead
round-trips, each far longer than 600s, so no amount of holding survives them. DEC-120 places the
orchestrator at layer 1, one per in-flight feature, under a spawn depth cap of 3 — the depths the
probes covered. DEC-198 supplies the advisory threshold; DEC-199 supplies the false-reporting harm
shape. **DEC-158 is why the incident numbers are HERE and not in the playbook:** the rule skill
carries the rule, one clause of why, and a pointer; the history is this entry's job, and nothing above
is repeated there.

**Branch `chore/744-never-wait-for-a-lead` is absorbed and abandoned.** Its work lands through this
feature; the branch is not to be merged or revived.

## DEC-202 — OMP is the canonical Harness runtime; providers and host adapters are replaceable configuration

**Chose:** Harness is authored against OMP-native and open Agent Skills surfaces:

- shared project guidance is root `AGENTS.md`;
- canonical roles are `.omp/agents/harness-*.md`;
- OMP's canonical skill access path is `.agents/skills`, a symlink to the single authored tree at `.claude/skills/`;
- lifecycle enforcement is `.omp/extensions/harness-hooks.ts`;
- concrete model selections live only in `.omp/providers/*.yml` as `modelRoles`;
- `CLAUDE.md` imports `AGENTS.md` for a user running Claude Code against this repository; it is not
  a policy authority. `.claude/skills/` is the authored skill tree.

**Why this is forced by the goal rather than preferred syntax.** A role whose frontmatter says `opus`
or `sonnet` cannot run unchanged on OpenAI, and a hook present only in Claude settings is absent when
OMP disables the Claude discovery provider. The pre-port probe at
`d35aa81a:.harness/notes/omp-port-baseline.md` (pruned from the tree by FEAT-71) measured exactly that split: all 16 roles and both required
three-level spawn chains were discoverable, while Expertise injection, domain denial, reviewer Bash
denial, branch gating and digest rejection were all absent. Two providers agreeing after the port
would not prove preservation, so that measured baseline is the third comparison point.

**Role policy and deployment policy are separate.** Canonical agents select `@deep`, `@strong`,
`@standard`, or `@review`. The OpenAI and Anthropic overlays resolve those aliases to concrete
models. Dispatches still select only an agent; the tool schema exposes no per-dispatch model field.
Changing provider therefore changes configuration, never prompts, tools, skills, spawn permissions,
hooks or digest schemas.

**The organization is explicit in OMP frontmatter.** `spawns` records orchestrator → leads → owned
members and every leaf carries an empty list. `task.maxRecursionDepth: 3` remains the outer bound.
Every canonical role body carries a machine-readable `HARNESS_AGENT_ID:` line; OMP lifecycle events
do not expose the task-agent name, so the extension reads this exact marker from the role system
prompt. That is declared metadata, not inference from prose or model identity.

**Expertise remains durable Harness data.** `.harness/expertise/<agent>.md`,
`.harness/*/expertise/<agent>.md`, and `.harness/codebase/INDEX.md` do not move. The delivery seam
moves from Claude `SubagentStart` to OMP `before_agent_start`, preserving repository > project >
global precedence and the existing budgets. Skills and artifacts stay selectively loaded; none is
copied into `AGENTS.md`.

**Enforcement reuses policy and replaces delivery.** The OMP extension converts native `write`,
hash-anchored `edit`, `bash`, `task`, and `yield` events into the tested script contracts.
`tool_call` denies before execution; `tool_result` reports post-write shape failures; `task`
carries no schema: each harness agent definition carries its digest schema in frontmatter,
projected in Python by `digest_projection.py` and written by `gen-agent-output.py` (BUG-2565);
and `yield` validates the returned object directly. The TypeScript layer owns no digest contract
(DEC-237).

**The control plane expands.** `.agents/**`, `.omp/**`, and `AGENTS.md` are Harness-owned paths in
`harness_boundary.py`; hidden-root grants remain checkout-local and never reach a product
repository's same-named directories. `.claude/worktrees/` remains the sanctioned development
location, because this port changes runtime discovery, not DEC-193's worktree placement ruling.

**`check-omp-port.py` is the port gate.** It rejects concrete provider IDs in canonical agents, a
role whose `thinking-level` disagrees with its `model` alias, missing provider overlays, or
re-enabled Claude discovery. Since BUG-2565 it also fails when an agent's frontmatter `output:`
drifts from its persona schema. Since #2696 it no longer repeats checks another gate owns: the
`.agents/skills` link is graded by `test-check-skill-refs.py`, the OMP hooks file by INV-48 and
`test-omp-hooks.py`, and the roster by the suites that load every agent.

**Cost accepted:** OMP runs require an explicit provider overlay and the OMP extension is a maintained
host adapter. The alternative is cheaper only by keeping provider coupling and silently losing
guardrails under a non-Claude host.

**DEC-174 governs the cutover.** Agent prompts, skills and Expertise may be migrated normally, but
changes to hooks, validators, gate scripts and their tests are direct main-session work with explicit
tests and human diff review. The Harness enforcement path never certifies its own replacement.

This decision supersedes the Claude-only conclusions of DEC-63, DEC-64, DEC-100, DEC-108,
DEC-110 and DEC-122 for the canonical OMP runtime; their historical evidence remains
authoritative. DEC-233 removed the Claude Code compatibility adapters this entry once kept, and
governs the settings provisioning DEC-111 (struck) once required.

## DEC-203 — A ticket is open until its card reaches `Done`, the harness writes `Done` at ship, and a parent waits for its children

Replaces three earlier entries, struck under DEC-188 in the same act and since deleted from this
record. Together they ran to about 4,900 words and stated one lifecycle three ways. This entry
states it once, and it is written plainly on purpose: the dense register of those three is part of
what is being replaced.

**1. What "open" means.** A tracked ticket is open while its card is not at the done station. The
station is the record. The issue's own open-or-closed field is a consequence of the station, not the
other way round.

**2. Who writes `Done`.** The harness does, at `gh-sync.py ship`. GitHub's `Auto-close issue`
workflow then closes the issue. This reverses the superseded station table, which gave the done
column to GitHub's `Closes` lines and said the harness writes it **never**. Measured on board 3
on 2026-08-25: probe issue #847 was moved to `Done` at 19:06:14Z and read `CLOSED` at 19:06:20Z.

**3. Which cards ship moves.** Every card the feature records — each task sub-issue, each entry of
`source_issues`, and the parent.


For every active feature phase, every unique recorded `source_issues` card, the parent card and
every non-abandoned task card move together through `Plan`, `Ready`, `Building` and `Review`.
`gh-sync.py ship` owns their transition to `Done`, still subject to the open-child rule below.
Abandoned tasks leave this active projection and retain the separate close, detach and `Backlog`
behavior in section 8.

`board_lifecycle.py reconcile --apply` repairs the same complete-card projection for existing
active features. It derives expected placements through the shared projection, compares every card
against one bounded station snapshot per invocation, applies each finding to that finding's issue
number, and continues after a per-card write failure so later mismatches are still attempted.

Every projection, adoption and lifecycle consumer first resolves the feature's repository binding
and verifies its active `github.repo` (DEC-220). Invalid mappings
produce human findings, never actionable issue numbers. Created versus adopted origin is still
irrelevant to the child rule; repository ownership is not.

**4. The parent rule.** A card is not moved to done while its ticket has an open child. Ship skips
it and prints one line naming the child that held it open.

**Origin stops mattering entirely.** Who created a ticket is no longer part of the decision. This
replaces the superseded created-versus-adopted gate and the `ship` and `abandon`
parent table, both of which asked where a ticket came from.

The child check is the better guard because it is true of the ticket rather than true of its
history. The old rule left an adopted parent open on the theory that closing someone else's epic
asserts something false about it. That theory names the right harm and picks the wrong test. A
parent with no open children is finished whoever opened it. A parent with open children is not
finished even when the harness created it. Origin also failed in practice: `parent_origin` read null
on the two most recent features that recorded a parent, because both were recorded by hand.

**5. The read-back bound, carried forward: seven live purposes and the retired fifth slot.** A factory or mirror
tool may read GitHub state back for these and no others:

1. whether an item is claimed;
2. which station it is at;
3. whether a blocker issue is finished;
4. which of a board's native workflows are enabled — bounded to `/harness-init` and to
   `gh-sync.py ship`, which calls the audit;
5. retired by DEC-262: no tool reads which pull request a branch resolves to, and the number stays
   so the later purposes keep theirs (DEC-205);
6. which children a card's ticket has — bounded to `gh-sync.py ship`;
7. which closed tickets a repository holds, with their close reasons and labels, and which station
   options its board declares — the detection reads inside `board_lifecycle.py`'s audit — bounded to
   `/harness-init` and to `gh-sync.py ship`, which calls the audit;
8. whether a target repository supports native Issue Types, and which native issue types a repository declares; the node identifier of an issue whose number Harness already recorded locally, read by gh_issue_types.node_id_args immediately before a type-apply; and the native type assigned to an issue Harness created, read back by tests/manual/probe-issue-types.py under its explicit create opt-in
   — consumed by the shared type-apply path in `.claude/skills/harness/bin/gh_issue_types.py`, used
   by `gh-sync.py` and `factory_decompose.py`, plus `tests/manual/probe-issue-types.py` for the
   read-back clause.

**The eighth purpose is one row, and its bounds are why it stays one.** A single capability query —
`issueTypes(first:10){ nodes { id name } }` — answers both halves of its first clause: it returns
JSON null where the repository declares no native types, and names every declared type otherwise.
The node-id read of the second clause is made only against an issue whose number is already in the
local receipt, immediately before the type-apply, so it reaches no issue Harness has not recorded.
The type read-back of the third clause happens only under the probe's explicit create opt-in, and
only against the issue that opt-in just created (D-19 of FEAT-55; the default probe invocation
creates nothing). Every value stays process-local for the invocation — apart from the `typed` flag
written into the local receipt — and reaches no approval-gated artifact.

**That row's wording is pinned, character for character, across two files.** The identical row is
written into `.claude/skills/harness/references/github-mirror.md`'s read-back table, and
`tests/unit/test-issue-types-pin.py` asserts in the standing unit suite that both files carry it and
that the two copies are identical — so a later drift in either copy reddens `run-unit-tests.py`
rather than passing unnoticed once a `review_sha` has pinned.

**The fourth purpose's surface is WIDER here than the superseded bound left it, and that is a
ruling, not a tidy-up.** That bound restricted the workflow read to `/harness-init` in the words
*no other surface makes this read*. Scheduling the audit inside `ship` falsifies that sentence
unless this entry widens it, so it is widened here in as many words. The precedent for widening a
purpose by naming a second caller was the fifth purpose, which bound its read to `record-pr` and to
`ship` until DEC-262 retired it.

**A read-back value still never enters `BRIEF.md`, `plan.yaml` or any approval block.** That bound is
the whole reason DEC-138 made the mirror outbound, and nothing here touches it. The control plane is
one board **per repository served**, and the signed `plan.yaml` remains the
source of truth for what the work is.

**6. The status field, carried forward unchanged in substance.** There is one lifecycle
field, `status`. Its six values are the board's own column names: `Backlog`, `Plan`, `Ready`,
`Building`, `Review`, `Done`. They are **case sensitive**, byte for byte, because the board is the
surface the operator actually reads. There is no alias, no translation table and no compatibility
shim. `blocked` is deliberately absent, not overlooked: a blocked feature is waiting on the
operator, which is `Review`.

Two collapses, and both are real losses:

- **`Review` cannot tell a running review panel from waiting on the operator.** A reader of the
  board cannot tell from the column alone whether anything is executing.
- **`Done` cannot tell shipped from abandoned.** This affects one record, FEAT-01. It is accepted
  because expressing it would need a seventh column the board does not have.

**7. What DEC-168 keeps, and what it loses.** Its three probe results stand: closure does not cascade
in either direction, so closing a sub-issue never closes its parent and closing
a parent never closes its subs. What is superseded is its operational conclusion — that the parent is
closed deliberately at ship acceptance, by a close. The parent now reaches done by a station write,
and the close is GitHub's consequence.

**8. The guardrail, and the one narrow exception.** A `PreToolUse` Bash gate refuses a hand-typed
`gh issue close` and names the sanctioned command in its refusal.

**It is a guardrail against habit, not a security boundary, and the difference is measured.** The
gate's first cut matched the raw command line with `grep -E`. Thirteen forms were measured reaching
`gh issue close` straight through it — a quote inside the subcommand, an absolute path to the same
binary, a leading backslash, `eval`, `bash -c`, command substitution, a quoted `state="closed"`, a
JSON body arriving on `--input -`, and the GraphQL `closeIssue` mutation, which never spells
`state=closed` at all. A character class is not a shell lexer. The gate therefore tokenizes with
`shlex`, compares the basename of the command word, and re-scans each token as a command line so
`eval` and `bash -c` are read rather than skipped.

One class survives and is recorded rather than implied: a binary that exists only after shell
expansion, as in `G=gh; $G issue close 5`. Catching it needs the shell's own expansion, which a
`PreToolUse` hook does not have. So nothing here stops a determined evasion — `curl` to the REST API
would not even be a shell builtin away. **What bounds the harness is structural, not textual: no
harness command closes an issue except `abandon`.** The gate's value is that it stops the close a
tired operator types out of habit, which is the case that actually happens.

The gate is structurally blind to a Python subprocess: a hook receives only the Bash command line, and
`gh-sync.py` reaches `gh` through `subprocess.run`, which never crosses that route. So the gate alone
cannot stop a harness command from closing an issue. `gh-sync.py close-task` is therefore **deleted**
in this same feature rather than left standing as a harness-blessed way around the rule this entry
installs. After that, `abandon` is the ONLY mirror command that closes an issue directly, and it
reports what it would close and asks first.

The gate also cannot see a close typed in another terminal or made in the GitHub web interface. The
compensating control is `board_lifecycle.py`'s audit, run once per feature, inside `ship`. **The cost
is stated as a cost: a card closed outside the harness can sit wrong for the whole build and is only
caught at ship.** That is tolerable only because ship is the moment the wrongness would otherwise
cause harm, since ship is where the open-child decision is made.

**An abandoned card goes back to the BACKLOG station, and its ticket is DETACHED from its parent.**
Not to done. Measured on 2026-08-25 with probe #860: closing an issue moves its card to the done
station immediately, `not_planned` included — so before this rule, every abandoned ticket landed at
`Done` and the board could not tell dropped work from shipped work. `abandon` therefore writes the
backlog station **after** the close, which the same probe measured as the order that sticks; a write
made before the close is overwritten by GitHub's own workflow, silently.

The detach follows from item 1 rather than from taste. A ticket is open while its card is not at
done, so an abandoned ticket sitting at `Backlog` reads as **open** — and `ship` refuses to move a
parent that has an open child. Left attached, one abandoned child would hold its parent open forever,
and the Bash gate above refuses the hand close that would otherwise end it. Detaching is what makes
the backlog station safe rather than a trap. The ticket survives, closed and labelled `abandoned`,
for the operator to pick up or clear later.

Both writes are best-effort, like every other write the mirror makes: a failed detach prints one line
and the close still runs. An attached-but-closed ticket is a worse outcome than a detached one, and a
far better one than a ticket that was never closed.

**Source disposal is explicit opt-in: only `abandon --close-sources --yes` authorizes source
writes.** Without `--close-sources`, even `--yes` leaves sources entirely untouched: no comments,
closes, labels or board writes. The opted-in list comes from the authoritative `plan.yaml`
`source_issues`, not `feature.json`'s mirror. Each opted-in source closes `not_planned`, returns
to `Backlog` **after** its close, is labelled `abandoned`, and receives exactly the parent's
original `--reason-file` contents. DEC-138 requires passing that original file path unchanged:
no prefix, generated explanation or source-specific wording. Parent/task closure and task detach
remain unchanged; source disposal adds neither source detach nor dependency discovery. The one
exception is `--superseded-by` (DEC-262): with an issue number every comment, parent and sources
alike, is `Superseded by #N: ` followed by the reason file's bytes, and every ticket labelled
`abandoned` is also labelled `superseded`; with `none` every comment begins
`No successor was named: ` and no `superseded` label is added.

Without `--yes`, the dry run shows every intended write and makes none, remotely or locally:
reason comments, closes, detach where applicable, close-before-Backlog writes, abandoned label
setup and application, milestone closure, and the local station effect after signature, or
before signature the worktree and branch discard would delete. The same abandonment plan drives
reporting and execution; a failed source write does not suppress later sources; after signature
local finalization still follows, and before signature a reason comment or close that did not land
keeps the worktree and branch (DEC-262).

**There is no shared-ticket corpus check or active-feature ownership refusal.** Issue #2161's
Constraint is explicitly overruled by settled operator grilling. The complete dry run and both
flags are the guard, even when another active feature cites the source. The accepted cost is
real: explicit disposal can close and return to Backlog a ticket another active feature still
needs; confirmation assigns that risk to the operator, not to an ownership-discovery gate.

**Abandon splits on the Build-entry receipt (DEC-262).** With no receipt, which is every abandon
before signature, `--yes` refuses before any GitHub write when it would post no reason comment, when
the worktree discard would delete is not exactly the checkout abandon runs in on the branch
`feature.json` records, and when the feature's worktrees hold uncommitted or untracked work unless
`--discard-uncommitted` is given. It then makes its GitHub writes, and only when every reason comment
and close landed removes the feature's local working files and claimed project notes through
`bin/working_files.py` (DEC-263) and deletes exactly that worktree and branch through
`feature-worktree.py discard`, so GitHub is the record and nothing is committed. With a receipt it
records `abandoned` and commits that record on the feature's own branch, which lands with the
branch's merge; the post-merge sweep then removes the local working files and the worktree
(DEC-263). On already-abandoned re-entry the station is not rewritten. Neither path prevents
explicit source disposal. `gh-close-gate.py` is unchanged.

**9. The accepted cost, and it is the largest one here.** The harness now depends on a board
automation that only a click in the project web interface can enable. Nothing in a checkout can turn
it on, and nothing in a build reports it off. The one reader of that dependency is the `WORKFLOW`
finding class in `board_lifecycle.py`'s audit. If the audit stops running, or its finding class is
removed, the dependency goes unwatched and tickets stop closing with nothing saying so.

Lineage: DEC-138 for the outbound mirror this sits inside and for the station row this
entry rewrites; DEC-168 for the cascade measurement; DEC-174, because the Bash gate and the
invariants are the enforcement layer, so this feature's code lands as direct main-session work;
DEC-188 for the striking of the three entries replaced here; DEC-191 for the closed key set `status`
lives in; DEC-200, which cites the superseded read-back bound for its own read and is repointed
separately under issue #844.

**Amended by FEAT-41-one-station-vocabulary — section 6's one clause, and only that clause.** Section 6 says "There is one lifecycle field, `status`", held in `feature.json`, whose six values are the board's own column names and are **case sensitive**, byte for byte. The FIELD MOVED and the CASING NARROWED. A feature's station is now `plan.yaml`'s top-level `status`, one of six MANDATED **lowercase** names, and `feature.json` no longer carries the key at all. Case sensitivity survives at exactly one place — the board write, through `factory_config.station_column`, which derives the capitalised column name. Everything else in section 6 is untouched and still binds: the two collapses, the deliberate absence of `blocked`, and the refusal of any alias or translation table. The reason section 6 gave for the capitals — that the board is the surface the operator actually reads — is why they still live at the write.


## DEC-204 — OMP supervises long-running Harness dispatches; claims are feature-scoped and process-owned

**Chose:** OMP is the supported host for multi-hour Harness work, with two different edges because
the runtime gives them different jobs. The main session dispatches the orchestrator asynchronously:
it receives agent/job identity, ends its turn, and OMP injects the terminal result. Every lead and
member is declared `blocking: true`: orchestrator-to-lead and lead-to-member task calls stay inside
OMP while the parent model is inactive, then return the terminal child result directly. No agent
calls `hub wait`, polls `hub jobs`, sleeps, emits a heartbeat, or invents work. Model family remains
provider configuration; process supervision is OMP.

**The safety bound is not the liveness bound.** `task.maxRuntimeMs: 0` removes elapsed wall time as
a reason to kill useful work. OMP's 200-request soft budget remains active and still forces a yield
at its hard multiple. Hours of legitimate tool execution and hundreds of model turns are different
failure modes; changing one does not disable the other.

**Every governed edge carries flow identity.** The first prompt line is exactly
`HARNESS-FEATURE: FEAT-NN-slug` or `HARNESS-FEATURE: BUG-NN-slug`. A later line, a missing line, or a
different id form is refused. The OMP adapter normalizes both batch and flat task input, runs the
existing dispatch guard for every item, and refuses the whole batch when one item fails. A batch
cannot start with only part of its checkpoint represented by claims.
The role marker comes from the system prompt, but the feature marker does not: OMP places the task
assignment in the run's first user message, and `before_agent_start` receives that message's text as
its `prompt` before the first tool call. The extension reads the one `HARNESS-FEATURE` value there;
two different values are refused. A restart or revival that carries no marker recovers its feature
only from the one live claim bound to its exact runtime id, searched across the owner checkout's
registry and every linked worktree's; none, several, or an unreadable registry is a refusal, never a
guess from persona, dispatch name, cwd, or session. Reading only `before_agent_start.systemPrompt`
was measured losing the feature and falsely treating concurrent features as one parent-child tree.


**Claims use schema version 2.** The registry is one explicit `claims` list. Every entry names
`claim_id`, `feature`, `agent`, `dispatcher`, `cwd`, `started_at`, and `runtime`; an OMP entry also
names its supervising PID. Main is not a Harness persona and remains outside persona policy, but
not outside target policy: a `harness-*` target is spawned through `task` only, whoever the caller,
and the extension's `before_subagent_spawn` refuses eval `agent()` and workpool routes to one, Main
included. The OMP adapter submits its top-level Harness task through dispatch preflight using OMP's
host-derived `Main` runtime id; this creates the orchestrator claim without constraining the user's
model choice. After dispatch preflight creates an OMP claim, a receipt, the parent extension
attaches its own host-derived runtime id to it before the task call returns. It never binds a
dispatch name, which is not the id OMP gives the child. **Every governed run claims at run start.**
Before its first tool call, a governed run presents OMP's actual child and parent ids to one locked
`run-start` step. That step reuses the live claim already bound to that exact id (a woken agent),
binds the unique unbound receipt its parent left, or creates a claim of its own; it never picks
from an ambiguous set. A run that cannot claim is held:

- the causes: another live holder of a single-flight persona, a lineage mismatch, an unreadable
  registry, no exact claim for a markerless revival, or missing runtime identity;
- the refusal names its cause and whether a retry can succeed;
- every tool except `yield` is refused, and only a BLOCKED digest may be yielded.

Before Write, Edit, or Bash the registry still verifies the exact child and parent pair; a
mismatch, ambiguity, missing identity, or registry error refuses before the mutation gate runs.
Single-flight is keyed by `(feature, persona)`, so
two PMs for one feature are refused while PMs for different features are legal. Only version 2 is read or
written: a strict reader refuses a version-1 persona-keyed object, or any other non-v2 object, as unreadable, and a
locked writer treats it as empty with a stderr warning, as it does a corrupt file. There is one
locked registry implementation, still `inflight_registry.py`.

**OMP liveness follows the supervisor, not elapsed time or child session id.** An OMP claim remains
live for any age while its recorded supervisor PID exists and becomes stale immediately when that
PID is gone. Parent and child sessions differ, so no session filter applies. A claim whose `runtime`
is anything but `omp` is expired (DEC-233).
Expiry is query-scoped. Looking up or dispatching one feature never sweeps a dead claim owned by
another feature; only that feature's query or an explicit targeted reconcile removes it. This keeps
crash recovery from changing an unrelated flow merely because both claims share one registry.


**Release is exact and idempotent.** A claim is released only by its feature plus its exact runtime
id or claim id. The release happens in the registry that `inflight_registry.feature_root` places
that feature in. That is the one resolver that dispatch preflight, the run-start step, and yield
validation share.

- **Task results.** Results are keyed by each row's own runtime id, never by array position. A
  settled row releases that id's claim wherever it lives.
- **Background children.** A background child's settlement arrives on OMP's
  `task:subagent:lifecycle`. The extension subscribes to it through `pi.events`, the session event
  bus; `pi.on` never delivers it. The settlement releases that id's claim, and a woken agent's
  turns settle the same way.
- **Dispatch receipts.** A receipt only holds a governed slot across the spawn gap. Once every
  child of a call has settled, or the call failed as a whole, the receipts no child bound are
  released. So a receipt only ever rolls back a child that never started.
- **Yield validation.** Yield validation releases the run's own claim as an idempotent second
  path. It requires both the feature and the exact runtime id: it releases nothing without them
  and refuses a non-BLOCKED return that lacks them. A lead or orchestrator `yield` is refused, and
  keeps its own claim, while any claim whose parent is its exact id remains live.
- **Recovery commands.** Recovery instructions and refusals print only commands that name one
  claim, by feature and runtime or claim id. They never print a persona-wide release or
  `release-all`, which remains an operator escape hatch and is not an automated remedy.

`agent_end` is notification-only.

**A process exit does not pretend detached work survived.** OMP sessions and transcripts persist,
but running jobs belong to the process. On `--resume`, a dead-PID claim is reconciled before a new
dispatch. The recovery order is checkpoint on disk, persisted `agent://`/`history://` result, then
landed commits. A transcript or claim never proves PASS. A valid terminal artifact is collected; a
recoverable regular agent with no terminal artifact may be revived; otherwise only the unfinished
checkpointed step is re-dispatched.

**GitHub mirrors durable transitions only.** The existing command ownership and write-first order
stand. Child runtime, wakes, and recovery generate no heartbeat traffic. On wake, the owner re-reads
`plan.yaml`, `feature.json`, and stored GitHub receipts before deciding whether a transition is due;
duplicate delivery is an idempotent no-op. OMP's Bash preflight now invokes `gh-close-gate.py`
before branch and write guards, so the direct-close rule in DEC-203 applies under the canonical host.

**Measured enforcement overturned the first design rather than being fitted to it.** With nested
agents left asynchronous, OMP forced the orchestrator toward `yield` while its lead remained live;
the digest hook refused it six times and OMP stopped the parent to avoid an infinite submit loop.
After marking the lead and member blocking, the same OpenAI hierarchy completed in 51.8 seconds:
the leaf held one five-second Bash call, wrote an unguessable token, the lead and orchestrator each
read that exact artifact, and the outer async result reached main. Their transcripts contain no
poll, sleep, wait, heartbeat, or keepalive call. The probe also found macOS OMP launching
`/usr/bin/python3` 3.9, where `-P` is invalid; gates now use portable `-I` where possible and a
`sys.path[0]` bootstrap where normal site-packages are required.
The provider control used the same three probe agents, prompts, tools, claims, and artifact shape
under the Anthropic overlay. Its Sonnet leaf held one Bash call for 900.06 seconds, its Opus lead
and orchestrator verified the exact token, and main received the terminal async result after 16m39s.
An OpenAI feature claim remained live concurrently; feature capture from the assignment kept it out
of every Anthropic parent-yield check.
The long control then held the OpenAI Terra leaf's single Bash call for 7200.07 seconds. The Sol
lead and orchestrator each resumed only when their blocking task result arrived, read the exact
token, and returned PASS; main received the outer result after 2h1m. Between task start and result,
each parent transcript contains no intervening model message or tool call.



The deterministic suites separately exercise these behaviours:

- per-feature PM isolation;
- live and dead OMP supervisors;
- run-start claiming, including wakes, markerless revivals and every held refusal;
- exact, feature-registry release;
- id-keyed settlement of mixed and reordered batches;
- schema migration and runtime identity;
- atomic batch refusal and flat/batch normalization;
- parent-yield refusal.

The port checker rejects drift in:

- async enablement and wall-clock configuration;
- nested blocking declarations and task preflight;
- a lifecycle listener registered anywhere but `pi.events`;
- the GitHub close gate.

This decision supersedes DEC-199 only for claim schema, key, liveness, and automated recovery. It
supersedes DEC-201's host-specific mechanics for OMP while preserving its no-wait conduct and
evidence standard. DEC-202 still owns canonical paths and provider overlays. DEC-203 still owns
issue/card lifecycle and command ownership.

## DEC-205 — This file states current truth: no amendments, supersession is deletion, and one mechanical check guards it

**The amendment convention is ended.** An entry states current truth directly. A correction rewrites
the entry it corrects; it does not append a dated sub-section beside it. A claim the tree has
falsified survives as one clause of that current truth, so it cannot be re-proposed as new. The cost
is recorded honestly rather than waved away: dated reasoning about how a decision *changed* is
recoverable only from `git log --follow` on this path, and for one block — the former DEC-145
amendment 3 — the reasoning existed only in the file, because its authoring commit message is an
unrelated write-up. That block's reasoning is therefore gone. It was accepted on 2026-08-20 as a fair
price for a file whose every sentence can be trusted as present-tense.

**Supersession is deletion.** The author of a superseding decision deletes the decision it replaces,
in the same edit. There is no `SUPERSEDED BY` marker and no code that can emit one. Nine superseded
entries had accumulated precisely because the deletion was somebody else's later problem: a marker is
cheap to write and nobody is ever dispatched to collect it.

**A struck decision is deleted only once a named successor exists that its citations can be
repointed to.** That is DEC-188's rule, as amended by this feature; its reasoning lives there and is
not restated here. One statement, one home.

**A deleted number is never reused.** Numbers are not renumbered either. Reuse would make every
historical citation actively wrong — pointing at a real entry about something else — rather than
merely dangling, and a dangling citation is the failure a reader can detect.

**The index generation contract, one clause only: a refs graph entry naming a `DEC-NN` with no live
heading is never emitted.** The evidence is the whole reason the clause exists. DEC-161 was deleted
outright; zero `## DEC-161` headings remain; and `DECISIONS-INDEX.md` still carried `DEC-161` in the
refs graph of two rows, regenerated on every run, because the generator scraped the id out of the
sentences that describe the deletion. Orphan detection guards a *row* whose entry is gone; it never
looked at a refs graph at all. This is one clause of issue 686 — the rest of that ticket, the full
generation contract, is deliberately not settled here.

**One mechanical check guards this file, and only one.**

1. **Anchor rot.** Every file-and-line anchor cited in this file must name a file that exists and a
   line within that file's length. This is deliberately existence plus range and **not** a stored
   snippet. Existence-plus-range earned its keep at zero authoring cost the first time it ran: at
   `7ebfc9e` three anchors in this file still named FEAT-03's execution-state file by its
   pre-DEC-191 YAML name, a path the tree no longer has — that state now lives in `feature.json`.
   All three were repaired by the feature that added this check.
   A stored snippet costs an author something on every anchor and still cannot see
   the failure that matters most: a line that still exists and now says something unrelated.

**What was considered and refused, recorded so a future scan does not re-suggest it.** A
**referenced-file watch** (M3) — flagging every entry whose cited files changed — was declined: it
hands over a review list and proves nothing, so its output is work, not verification. A **periodic
LLM audit of design claims** (M4) was declined as a gate: its judgement decays the moment code moves,
so it is worth running once as a sweep and worthless standing as a check. Neither becomes cheap
merely because the one check above is open rather than closed — that openness is exactly why
the one that is in is the mechanical one.

## DEC-206 — A harness lead may wrap a non-harness panel reader, and owns its shape but never its content

**Chose:** A harness lead MAY dispatch a non-harness subagent as a panel reader and normalize that
reader's return into the lead's own digest. A wrapped non-harness reader is a legal dispatch target
under lead authority, not an exception granted case by case. Origin:
`FEAT-45-adversarial-plan-panel`, whose plan-panel squad has the validator lead spawn a pinned agent
that is not one of the sixteen harness personas.

**It is a precedent needing a signature because the reader's return is structurally unvalidated.**
Three facts, in this order. One, only `harness-*` agent definitions carry a digest schema, in
frontmatter (BUG-2565); an external reader carries no canonical Harness schema, so its own return is not graded as a Harness
digest. Two, digest coverage therefore comes from the wrapping lead's yielded object, graded against
the lead schema: the reader's findings are validated as part of that object, or not at all. Three,
the compensating control is contractual rather than mechanical. The reader's prompt requires a
self-emitted severity on every finding, with the sentinel value `unrated` for a finding the reader
will not rate, and the lead TRANSCRIBES an absence rather than inventing a value.

**Shape versus content is the line the lead may not cross.** The lead owns SHAPE — schema
conformance, finding identity, de-duplication, ranking, and roll-up. The lead never owns CONTENT —
whether a defect exists at all — and never raises the severity the reader judged; it may lower a
finding to at most `med`, or drop it, only when the practicality rule (DEC-260) discounts it, with
a one-line reason beside the finding. A lead that supplies a severity
the reader did not emit has manufactured evidence and put its own judgement behind the reader's name,
which is the one failure an unvalidated return makes easy and invisible.

**An omitted severity fails closed.** `unrated` is treated as gating-equivalent to `high`. A reader
that declines to rate, or a normalization that loses a rating, therefore withholds rather than
passes, and the cheapest way out of a withhold is to rate the finding honestly.

## DEC-207 — STRUCK 2026-09-11

Held that a gate MAY fire in the plan phase on every plan, before any code exists and with no
threshold; that its findings enter the one batched signature pass (DEC-176) and never open a
pre-signature fix dispatch; and that a finding at high or worse withholds the presentation until
resolved or overruled. Origin `FEAT-45-adversarial-plan-panel`.

Struck under DEC-188 on the operator's word — the signed FEAT-59 brief, `## Constraints`. Measured
against it: BUG-285, a ~130-line fix, ran five plan-panel cycles and five goal-checks on a document
its fix never followed. A `patch` mission has no pre-build panel; a `plan` mission's panel runs inside
the one plan run and its findings are applied there, not routed to the signature pass; a
`proportionality` finding downgrades the mission. DEC-228 is the successor and holds the one clause
that survives — the code-reviewer's plan-target binding, `reviewed: plan:<path>` with
`code_grade: n_a`, accepted only while the plan is pending with no pinned `review_sha`.

**DEC-207's number is retired, not reused.** `validate-digest.py`, `check-state.py` INV-6,
`feature-schema.json` and their tests cite it for that binding, and DEC-209 cites it here.

## DEC-208 — A run's own record is enforced, not expected: an empty return is refused, a feature artifact is bound to its worktree on both governed write routes, a recorded digest cannot be replaced, and a lead's digest is resolved in the checkout the lead runs in

**Chose:** Five rules in one entry, because they are one failure — the harness trusted a run's own
record to arrive intact instead of enforcing that it did. Origin: `FEAT-50-run-artifact-integrity`.

**1. Presence, not truthiness, in the digest hook.** The live input is `digest_object` (DEC-237):
absent, null or non-object data is the persona's contract violation and exits 2, so an absent
digest is never passed. What remains OUR gap — a payload with no agent identity, a persona with no
schema, a missing claim registry — exits 0 visibly unavailable (DEC-100). The rule was first
written for the retired `last_assistant_message` text contract, where absence was our gap and
present-but-empty the persona's. Measurement: five structured returns came back empty or null in
FEAT-45, recovered only because leads re-measured by hand, because `or ""` collapsed all three
states into one branch. The script's posture is unchanged, but since BUG-2565 the yield is refused
on it: the operator reversed the earlier rejection of failing closed for the yield, because an
unchecked return reaching a dispatcher is worse than one child that stops naming the cause.
Refines DEC-127's fail-open inside the DEC-122 hook.

**2. A governed agent's feature-artifact write is bound to that feature's worktree.** The feature id
is derived from the TARGET PATH, and the target must sit in the checkout git has registered as that
feature's worktree, when one is registered. Two alternatives were rejected, one clause each: a
`worktree` key in `feature.json` is a schema change to the key set DEC-191 closed; a payload key is
present only on the routes that happen to carry it, while git's registry cannot drift. This NARROWS a
verdict already allowed and does not touch DEC-143's raw-then-stripped match — the consequence of that
match is that the main checkout's copy of a feature path is equally domain-legal, which is the hole,
not a defect in the match. It binds GOVERNED agents only, because the main session's post-merge write
to the main checkout is legitimate (DEC-95, DEC-193). Measurement: six such writes during FEAT-45,
three of the artifacts existing nowhere else, all recovered by hand.

**The registered worktree is found by PREFIX, not basename equality, and two candidates is a refusal
rather than a guess.** Measurement, from this repository's own source at
`.claude/skills/harness/bin/feature-worktree.py:236-248`: all four live worktrees were `FEAT-32` while
every feature directory was `FEAT-32-concurrent-write-merge`. Scope, stated honestly: the extraction
reads the domain route's RAW relative path, so the rule reaches a write aimed at the MAIN checkout and
does not reach one aimed at a sibling feature's worktree.

**3. A recorded run digest cannot be replaced, only extended.** A write to an existing non-empty
`runs/<runid>/digest.md` is refused unless the existing text is a verbatim PREFIX of the payload
(`.claude/skills/harness/bin/check-domain.py:1139-1151`). Content preservation rather than
run-directory allocation, because preservation is decidable from the payload and the file alone, while
directory uniqueness needs a notion of run identity no writer supplies and would refuse a lead
revising its own digest inside one run. The shape route and not the sweep, because the sweep runs
AFTER the write, where the prior text is gone, so a check there could only compare a file with itself
(DEC-154, DEC-156, DEC-180). Measurement: a lead reusing a run directory across cycles overwrote an
earlier lead digest and destroyed the cycle-0 record. Scope, stated honestly: enforcement sits on the
PRE payload route for Write and Edit. The Edit path reconstructs the candidate content before applying
the same preservation rule; NotebookEdit and shell redirects still reach no enforcement point. That
residual risk is accepted with the team playbook as its compensating control, not an oversight.

**4. The checkout binding is route-complete across both governed write surfaces.** Ruling 2's rule is
enforced on the governed Bash write route too, through the same
`harness_boundary.worktree_for_feature` seam that refuses an ambiguous match
(`.claude/skills/harness/bin/bash-write-guard.py:711-722`,
`.claude/skills/harness/bin/check-domain.py:727-741`). A refusal on the tool route alone is a signpost
to the shell, and that guard exists precisely because an agent routed around the other one (DEC-151,
DEC-174), so a divergence between the two surfaces is a bypass by construction. Scope: this closes the
CHECKOUT question only. Ruling 3's digest-preservation rule is NOT extended to Bash and stays on the
Write/Edit tool routes.

**5. A lead's digest file is located in the checkout the lead is running in.** A relative `artifact:`
path resolves against the FEATURE'S checkout via `inflight_registry.feature_root`, falling back to the
installed script's own root when the payload names no feature
(`.claude/skills/harness/bin/validate-digest.py:1413-1424`). Measurement: `_root_or_none()` resolves
from the INSTALLED script's location, which is always the main checkout, so for every lead running in
a worktree the digest file was not found, the DEC-156 file-shape check was SKIPPED, and the hook
printed a pass-through line nobody reads as a failure — three lead `digest.md` files in FEAT-50 itself
fail the DEC-156 contract and were passed for that reason. Fail-open-loudly is unchanged: a file still
not found exits 0 and prints its pass-through pointer (DEC-127, DEC-95); no check-state sweep
follows it, INV-15 being retired (DEC-263).

**A clean break, and what this entry does NOT do.** No compatibility path is kept for the permissive
behaviours these rules replace: each one's failure mode was passing silently, so a flag preserving it
would preserve the defect under a name. The digest hook keeps no retry bypass either: the former
`stop_hook_active` pass-through is deleted, so every yield meets these rules
(FEAT-2397-omp-native-cleanup, .harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml,
decisions[id=D-04]). This entry takes no position on INV-32's retroactive red across 32 approved
plans, a separate operator ruling.

## DEC-209 — Mechanical code-grade state is computed by the digest gate, not trusted from the reviewer

**Chose:** `validate-digest.py` COMPUTES the code-grade result for every ordinary code review and
rejects a `harness-code-reviewer` digest whose `code_grade` disagrees, naming the expected value.
Origin: `BUG-1081-code-grade-enforcement`. The reviewer keeps every judgement that is judgement —
findings, `must_fix`, severity, grade-2 reasons and the review policy, none of which this touches.
The four enum values `pass`, `fail`, `grade_2` and `n_a` and the existing grade bars are UNCHANGED:
what changes is WHO computes and verifies the result, never what a grade means.

**What the reviewer's enum became.** An audit claim — readable in the digest, and no longer evidence
of itself. Before this, only `n_a` was re-derived; `pass`, `fail` and `grade_2` were taken on the
reviewer's word, so a review passed when the grader was never run, crashed, or was misreported.

**The canonical range is derived by the repository, not named by a digest.**
`merge-base(<default branch>, review_sha)..review_sha`, resolved in the checkout that owns the
feature directory, with `review_sha` read from that feature's `feature.json`. A digest-chosen base
decides which functions get graded, so no digest supplies one. The digest's own `reviewed:` field is
still shape-checked and its HEAD is still bound to `review_sha`; its base can never change the
mechanical result.

**The availability consequence is a deliberate trade, not an oversight.** FEAT-43 exempted `pass`,
`fail` and `grade_2` from base derivation precisely so an unresolvable default branch could not brick
reviewer validation — and that exemption WAS the bypass, because nothing then ever ran the grader for
those three values. Every derivation or grading failure now refuses the digest and NAMES ITS REPAIR:
an unresolvable `origin/HEAD`, a `review_sha` that does not resolve, no merge base, a degenerate range
(`review_sha` already an ancestor of the default branch, empty by construction and therefore zero
evidence that nothing changed), a missing or malformed `test_kinds` policy in the graded checkout's
`.harness/harness.json`, and committed Python that does not parse. A review already requires
`origin/main` for the reviewer's own command, so the honest response is to repair the checkout or
re-pin the review and rerun — never to fall back to the base the digest names.

**Fail-closed, with no traceback.** A grading crash becomes a named refusal, because a crash escaping
that boundary leaves the claim ungraded, which is the state this decision exists to remove. A
refusal is the ordinary object-contract rejection DEC-237 puts behind YieldTool, never an acceptance
and never an ambiguous exit.

**A deletion-only Python range grades `pass`, not `n_a`.** `n_a` means the canonical range changed no
`.py` path at all. Where the only Python change is a deletion, a Python path did change; there is
simply no head-side function left to gate.

**No second grading implementation, and no CLI subprocess.** Re-execution is what proves the check
ran and catches a skipped run, a crash or a false report; semantic correctness of the one grading
implementation stays with its contract tests and mutation evidence, and a second grader would claim a
runtime independence nothing tests. The validator imports `code_grade.classify` rather than shelling
out to `code-grade.py`, on four grounds: the hook already imports `code_grade`; subprocess startup
would be paid on every reviewer stop; the CLI's exit 0 combines `pass` with grade 2; and the validator
would still have to parse a presentation-oriented record to recover the result.

**Plan reviews are untouched.** DEC-207's `reviewed: plan:<path>` target has no code diff and no
pinned `review_sha`, and never invokes the grader.

## DEC-211 — The suite runs in parallel, and no test mutates state another test can see

**The shared checkout is never a test fixture.** `test-check-domain.py` previously overwrote the
live `feature_schema.py` for about a 90ms window per run. In measurement, 5,105 of 1,032,849 polls
observed the broken module. The crashing-checker probe now receives a private copy of the complete
bin directory through `isolated_bin.py`; shortening or retrying the window is not a fix. Absence of
the hazard is the proof: while the defect was fully present it nevertheless went quiet for six
consecutive eight-worker runs.

**The repair scope is derived and not enumerated.** A build-time census finds every live-tree
mutation site and every reported site is fixed; none is allowlisted. Three enumerations became stale
within one planning cycle as sibling features merged, and two mutant basenames include
`os.getpid()`, so a fixed list could not describe the set. The census is bounded by
`.claude/skills/harness/bin/**`; a report outside that lane is escalated rather than silently
written. `test-suite-independence.py` then walks the repository for test files independently of
their layout and forbids writes through paths derived from `__file__`. It has no escape hatch.

**Scheduling belongs to Python and selection remains in bash.** `run_pool.py` receives the selected
script paths, runs them through a fixed thread pool, captures each subprocess's combined output, and
prints one contiguous attributed block per completed file. The worker rule is
`HARNESS_TEST_WORKERS` when explicitly set, otherwise `min(8, max(2, os.cpu_count() or 2))`. The cap
reflects the measured 36.7 second floor set by the slowest file: workers beyond eight add fork and
memory pressure for little possible wall-time gain.

**Static source inspection is necessary but insufficient.** `run_pool.py --mutation-check` snapshots
mode, size and nanosecond mtime for tracked and untracked entries beneath
`.claude/skills/harness/bin` before and after execution. It catches mutant scripts that appear
beside an original, symlink changes, and mutations hidden in a helper or subprocess.
The watched set is deliberately the bin directory, not the repository root: agents continuously
write `.harness/harness/features/**`, and a root-wide snapshot would redden a correct suite because
a sibling wrote a note. A legitimate hand or agent edit inside bin during a run still trips the
check, because it is indistinguishable from a test mutation.

**The coverage boundary is explicit.** The runtime snapshot sees nothing outside bin. There the
static scan is the only enforcement, with known blind spots: its taint begins only at literal
`__file__`, so a target built from a relative literal or `os.getcwd()` can evade it; and it does not
propagate taint through file content, so a target read from a manifest, config, or fixture is also
unseen. The content exclusion is deliberate because propagating it produced fifteen false
violations for writes beneath a tempdir and made a clean result impossible. A content-derived write
inside bin is caught only when it changes an entry's mode, size or observed nanosecond mtime. A
same-size rewrite that restores the original mtime is outside this metadata snapshot's coverage;
content hashing is deferred rather than falsely claimed. No broader coverage is claimed.

**The proposal of change-based test selection is REJECTED.** It makes coverage a function of the diff, allowing a
gate to pass by selecting nothing. The runtime floor is dominated by one file that most changes
reach indirectly, so selection does not remove the controlling cost. Finally, the dependency from
a bash gate script to the test that forks it is not statically knowable, making apparently precise
selection silently incomplete.

**Measurements:** on 2026-08-31 at `ea6f51f`, a 12-core M3 Pro ran 56 files in 247 seconds
serially, about 47 seconds with eight workers and 68.7 seconds with four; the single-file floor was
about 36.7 seconds. These observations explain the policy but do not replace its invariants.

## DEC-212 — A config-shape change is bound to the integration floor by a fixed predicate, closing the gap that let FEAT-41 T-01 ship a broken state gate green

**Chose:** a new fixed predicate, `touches_config_shape`, added beside DEC-35's three
(`touches_db_or_external`, `has_interaction_flow`, `match_bug_class`), and a `when` clause on the
`config` change type: `{"kind": "integration", "if": "touches_config_shape"}`.
**Over:** leaving `config.always: []` as the only rule (the status quo that let #1033 through);
widening `config`'s `always` to unconditionally require `integration` (over-broad — a config VALUE
edit, e.g. bumping a budget number, has no consumer blast radius and gains nothing from a forced
integration run); inventing new test infrastructure (unnecessary — `test-check-state.py` already
forks the real `check-state.py` against a real `.harness/harness.json` fixture, and
`test-factory-integration.py` already forks `board_lifecycle.py` against a real board built from
`factory_config`; both are already members of `test_kinds.integration.detect` and already run under
`--kind integration`).
**Because:** measured live during FEAT-41's build (2026-08-30, issue #1033) — `github.board.stations`
changed from a six-key mapping to an ordered list, one JSON value in one module. The task's own
`verify:` (a unit-kind test exercising the validator in isolation) passed 112/112 and the task shipped
committed green while `board_lifecycle.py`, `gh-sync.py` and `check-state.py`'s own INV-26 block threw
a `TypeError` against the changed shape — **the project's own state gate was down** for roughly twenty
minutes in one worktree. The matrix's `cross_module` floor exists for exactly this blast radius but
nothing bound a config-schema change to it: the change read as unit-scoped because nothing said
otherwise. `touches_config_shape` asks qa to judge, from the diff, whether an edit changes the
*container shape* of a value `harness.json` or `fleet.yaml` a gate script reads — a key's type,
required-ness, or structural nesting — as distinct from changing the value a key already holds. That
judgment is qa's, same as the other three predicates; fixing the name as data keeps it auditable
rather than letting it silently vanish as prose (DEC-35).
**Tradeoff accepted:** the predicate is a judgment call, not a mechanical diff rule — a boundary case
(e.g. adding a new optional key to an existing object) is qa's call, same latitude DEC-35 already
accepts for the other three. A separate, unfixed risk survives outside this decision's scope:
`gh-sync.py`'s `board_lifecycle.audit_findings` call site degrades a consumer-side shape crash to a
stderr line that `ship` does not fail on — hardening that swallow is future work, not part of this
matrix binding.

**Amended by the skills optimization pass (2026-09-18) — investigated whether `touches_config_shape`
could be made mechanical in `check-state.py`, not implemented it.** Triage row 62 asked for a
`config_shape` predicate in `check-state.py`, computed from `merge-base(origin/main, review_sha)..review_sha`
against the files this decision's own `harness.json`/`fleet.yaml` text names. This decision's own
**Tradeoff accepted** paragraph already answers the question: "the predicate is a judgment call, not
a mechanical diff rule — a boundary case ... is qa's call, same latitude DEC-35 already accepts for
the other three." A predicate DEC-212 itself declares non-mechanical is not a candidate for a
deterministic disk-diff check; building one would either narrow the judgment DEC-212 explicitly
preserves or silently diverge from it. No `check-state.py` change was made for this row; the
predicate stays qa-judged at gate time, exactly as chosen above, and `harness-verification-rules`'s
prose (SKILL.md:31-33) is left as prose because nothing enforces it mechanically.
## DEC-213 — Harness's own tests live under tests/**, the directory is the kind, and tests/** is control-plane

**Chose:** Harness's own executable tests live at the repository root under `tests/unit/**` and
`tests/integration/**`, like tests in any other project. `.claude/skills/harness/bin/` holds the
production scripts and their support modules. The directory containing a test is its kind; no
registration list assigns either membership or kind.

`tests/**` is a TARGET-side entry in `HARNESS_CONTROL_PLANE`.
`is_control_plane_glob("tests/**")` remains false. This distinction lets the harness checkout treat
its root test tree as control-plane while a product checkout's own test tree continues to resolve
inside that product base. The write grant belongs to `harness-qa`, `harness-backend-dev`, and
`harness-dev-ops`, and to no other seat. A test author therefore need not also hold permission to
rewrite the enforcement script that the test exercises.

**The kind criterion comes from issue 160.** A test is integration when an assertion depends on
behaviour observed in a process other than the test's own: the artifact is executed as a script,
the module is re-entered in a child, or the child exists to expose cross-process semantics. A child
that only builds a fixture does not change the kind: `test-code-grade.py` may invoke git while the
artifact remains in-process. A stub standing in for a dependency does not change the kind:
`test-gh-board.py` invokes fake-gh but tests its own in-process module. A shim that only re-enters a
test suite inherits that suite's kind: `test-omp-hooks.py` starts bun and remains unit. This rule
requires behavioural inspection; token searches cannot distinguish those cases.

**One predicate guards the shape.** `suite_layout.violations` runs before kind dispatch on every
runner invocation. It refuses an empty kind directory, the same basename in both directories, or
any test-shaped file left under bin. `tests/unit/test-suite-layout.py` drives the predicate
directly, while `tests/integration/test-run-unit-tests-layout.py` proves the runner presents each
refusal and discovers each directory. This single reader replaces parallel registration and drift
checks that could disagree without seeing one another.

`tests/manual/` contains probes and review instruments that no normal runner may execute and no
active test-classifying `test_kinds.detect` glob may match. The live-model probe belongs there
because CI has no credentials and its output is not deterministic test evidence. A static source
check that declares `classifies_tests: false` — `typecheck` (FEAT-2257 D-01) — may still match a
manual source, solely to check it statically: the compiler reads the probe and never runs it.

**What this does not do.** Bin is free of test-named files, not necessarily test support.
`layout_fixtures.py` is imported only by tests and remains in bin; nothing mechanical distinguishes
such a fixture module from production code. Purpose-level classification remains issue 979's
scope. The runtime mutation snapshot also remains limited to bin, so the static independence check
is the binding protection for test files now outside it.

**Considered and refused:** a third own-product base for Harness, because it adds a concept for one
directory; renaming `is_control_plane_target`, because the behaviour would be identical and the
enforcement-layer churn buys nothing; and retaining registration arrays as a directory
cross-check, because that recreates the two-readers failure one level lower.

**Amended by BUG-1286-test-tree-enforcement — the predicate's reach, not its principle.** This entry's "One predicate guards the shape" enumerates an empty kind directory, a duplicated basename, and any test-shaped file left under bin. `suite_layout.violations` now additionally refuses every tracked test-shaped file outside `tests/`, and the authoritative vocabulary FOR THAT CLAUSE is TWO pattern groups with deliberately different extension policies — `RESTRICTED_NAME_PATTERNS`, refused only at one of `SOURCE_EXTENSIONS`, and `AGNOSTIC_NAME_PATTERNS`, refused whatever the extension — all three defined in `.claude/skills/harness/bin/suite_layout.py`, which is the authority and is not re-listed here. The consequence differs per group, so it is stated per group: a record of a probe carrying a non-source extension is deliberately OUT of scope of the repository-wide clause, while a file matching the agnostic group is in scope at ANY extension. That extension restriction governs one group inside one clause — it is not a property of the whole vocabulary, and it does not hold in the other clauses. Governing semantics, because the whole claim rests on them (as amended by FEAT-2257 D-01): a kind's `detect` names the sources it covers, and only a kind that CLASSIFIES TESTS also says those sources are test code. `classifies_tests` is a boolean on a kind and defaults to true; a static source check whose `detect` selects production source — `typecheck` over every tracked `.ts` — declares it false. Two mechanical consumers read the classification. `code_grade._is_test_path` `fnmatch`-matches the FULL relative path against every `detect` pattern of every kind whose status is `active` or `locally_run` and that classifies tests, minus that kind's `exclude`, and `fnmatch` has no `**` operator, so a bare `*` crosses `/`; `tests/unit/test-suite-layout.py`'s `offenders()` and `select_control_candidate()` inherit that matcher. The same file's local `_running_kinds` filter honors the same flag, and `hygiene_uncertified` reads it. The clause is therefore a SUPERSET obligation across all running kinds that classify tests — it must refuse at least every tracked path outside `tests/` that this matcher counts — rather than a mirror of any one kind's `detect`, and it additionally carries the manual-probe source-name rule that no `detect` pattern expresses; a static-only source check carries no such obligation, and its `detect` is not narrowed to dodge one, because that would record false coverage. The superset property is ENFORCED BY AN ASSERTION rather than by a snapshot of a `detect` value: `tests/unit/test-suite-layout.py` case 11 reads `test_kinds` at test time, calls that same matcher, and requires every tracked path outside `tests/` the matcher counts to be judged test-shaped by `suite_layout.is_test_shaped` and to be no documented exception, so a counted-but-permitted file reddens the unit suite. One consequence of the running-kind scope that a future dev-ops task will meet: the invariant is stated over the kinds that RUN and classify tests, so ACTIVATING such a kind that carries no runner today extends the guard's obligation to that kind's discovery surface, and the remedy is to widen the vocabulary or to record the scope here; `suite_layout.py` stays the vocabulary authority. The bin clause is RETAINED beside the new one, unchanged and with its own deliberately unrestricted `probe-*` glob, because it reads the filesystem and so catches untracked plants that an index scan cannot see — a probe-shaped file under bin is refused whatever its extension, and a path the bin clause already reported is not reported twice. The bin-only enumeration above is superseded as a statement of the predicate's REACH, not as a rule. The authoritative tracked set is the Git index read in the root, active only under the three conditions `suite_layout.py`'s repository-wide clause tests (see that module); DEC-189 records why a product checkout is worked from a harness-rooted session, and that argument is not restated here. A root with no index at all keeps the other clauses and contributes nothing here, which is what the synthetic layout fixtures require, while an unreadable index in a root that claims to be a checkout is reported as a violation and never as a clean result. Exceptions are exact paths in one `DOCUMENTED_EXCEPTIONS` registry inside the predicate, and a glob, a duplicate, an untracked entry and an unnecessary entry are each themselves a violation; the registry is empty: its one former entry, the OMP extension `tests/manual/probe-omp-session-accessor.py` loads, now lives at `tests/manual/probe-session-accessors.ts`, where it needs no exception. The "What this does not do" paragraph above still holds for bin support modules such as `layout_fixtures.py`, which is not test-shaped and needs no exception.

## DEC-214 — Instruction paths take two anchors: an injected control-plane root for every read, and a dispatch-resolved feature-tree root for every write

**Chose:** TWO placeholders, because one value cannot serve both directions. The control-plane
placeholder `<HARNESS_CONTROL_PLANE_ROOT>` is injected into every harness agent's preamble by the
OMP extension's agent-start Expertise injection (request label `SubagentStart`) as the line
`HARNESS_CONTROL_PLANE_ROOT: <absolute path>` inside the delivered context
(`.claude/skills/harness/bin/inject-expertise.py`), and prefixes every READ of a Harness-owned
skill, rule, reference, decision or config. The feature-tree placeholder
`<HARNESS_FEATURE_TREE_ROOT>` is NOT injected, and prefixes every WRITE into a feature directory.
Origin: `FEAT-52-factory-control-plane`.

**The asymmetry is the whole ruling, and it is a consequence of who can resolve what.** A persona
that holds a shell resolves the feature-tree root from the FEAT id on the first line of its own
dispatch (DEC-204) with `inflight_registry.py feature-root --feature FEAT-NN-slug`, which returns
`worktree_for_feature(owner_root, feature)` or `owner_root` — the checkout that HOLDS the feature
directory. A persona that holds NO shell never resolves it: its dispatcher does, and passes it on a
`HARNESS-FEATURE-TREE-ROOT` line of the dispatch, which `dispatch-guard.py` refuses the dispatch
without, at exit 2. The predicate is the tool grant, never a name list, so a persona that loses its
shell is covered on the day it loses it. Reading anything under the control-plane root is permitted
and read-only, and no write grant is widened by it.

**Both spellings are enforced by `check-instruction-paths.py` over inline spans AND fenced code
blocks**, as a required step of the integration CI job, and a feature-directory path anchored to the
control plane is reported as a violation in its own right — not merely as an unanchored path.

**The reasoning.** The defect is that a relative path in prose resolves against the AGENT's working
directory, and until the factory that directory was always the harness checkout, so nothing ever had
to distinguish where the work is from where the control plane is. Two anchors rather than one
because measured at `e8e1b78be3379d4a669aa7e28aef8f76eb942471`, the then-current Claude Code
`settings.json` registered the MAIN checkout's copy of `inject-expertise.py` and
`harness_boundary.resolve_root` is script-directory-relative, so the injected root was the main
checkout even for an agent standing in a feature worktree — anchoring writes there sends a Harness
self-development agent's receipt and observations off the reviewed branch, while leaving them
relative sends a factory worker's into a disposable product workspace the next claim force-resets,
which issue 356 comment 1 ruled against. An environment variable is not the carrier because a
host's session variable (then `CLAUDE_PROJECT_DIR`) was measured UNSET in an agent's own tool shell,
so an agent cannot anchor its own paths with it. The injection signals through text and not an exit
code because its contract under DEC-101 is that it always exits 0 so it can never block a spawn,
which leaves the refusal to the agent, which returns `VERDICT: BLOCKED` when the injected value
reads `UNRESOLVED`. The three severities the defect
produced are why the check is mechanical rather than advisory: a denied write is loud, a wrong read
is silent and dangerous, and a missing skill read has no signal at all.

**Two alternatives were considered and refused, recorded because a future scan will re-suggest
both.** Injecting a SECOND resolved value from `inject-expertise.py` was refused because the hook
cannot identify the spawning agent's feature: `dispatch-guard.py`'s feature-marker comment records
that the task text, `tool_input.task`, exists only on the dispatch request and reaches no other hook, and DEC-64 fixes
the agent-start request's contract at the agent name (`agent_type`), so the hook would have to scan the inflight
registry of the control plane and of every linked worktree for a claim keyed on persona alone —
ambiguous whenever two spawns of one non-single-flight persona run on different features at once.
Granting the three shell-less leads `Bash` was refused because DEC-116 removes the shell
deliberately so a lead cannot do a member's work, and re-granting it would widen a capability in
order to repair a path-resolution defect.

**The spawn-time assertion.** The injection runs the same checker over the four instruction files
every agent receives — its own `.omp/agents/<agent_type>.md` and the three always-preloaded
skills — in process: `inject-expertise.py` imports `check-instruction-paths.py`'s function through
`harness_boundary.load_repo_module`, while that script keeps its CLI entry for CI. It reports
`HARNESS_PATH_DRIFT` as one of three states in the delivered context — `none`; drift, spelled as a
count of unanchored paths with up to five locations; or `unknown`, to which any import or execution
failure maps, never a clean or drifted answer — still
exiting 0 on every branch (FEAT-2397-omp-native-cleanup,
.harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml, decisions[id=D-01]).

**Scope of the originating ticket.** Issue 356 measured this class across five path families:
`.harness/harness.json`; `.harness/expertise/<agent>.md`;
`.harness/features/<FEAT>/observations/<agent>.md`;
`.harness/features/<FEAT>/notes/receipt-<agent>-<runid>.md`; and the read of
`harness-systematic-debugging/SKILL.md` from a product clone, which is the silent one. Issue 357 —
the `bin/` to `src/` source-location question — is neither upstream nor downstream of this: it fixes
the code half and leaves this half untouched.

**Amended by FEAT-1559-corpus-outside-worktree — a landed feature is READ at the control plane.**
A feature worktree now holds only its own feature directory; every other feature is read from the
main corpus at the owner root, which is the injected control-plane root (operator ruling B,
2026-10-04). So the anchor follows the feature NAME, not merely the `features/` segment. A path
naming a CONCRETE feature id (`FEAT-23-ship-flow-fixes`, `BUG-7-x`) is a read of one landed record
and takes `<HARNESS_CONTROL_PLANE_ROOT>/`; anchored at the feature tree it names a file a sparse
worktree does not hold. A path naming the feature by PLACEHOLDER (`<feat>`, `FEAT-NN-slug`) is
the active feature, where writes go, and keeps `<HARNESS_FEATURE_TREE_ROOT>/` — the write half of
this decision is unchanged, and a placeholder anchored at the control plane is still a violation.
`check-instruction-paths.py` enforces both directions; the one citation the narrower rule had
misplaced, `harness-simplify/SKILL.md`'s FEAT-23 source note, moved to the control-plane anchor.

## DEC-215 — Handoff completion boundaries are explicit, resolved when written, and stable afterwards

**Chose:** FEAT-54 adds `## Done when` as the fifth required handoff section. It describes the
completion boundary of the one immediate action in `## Next` with exactly one `Scope:` line and one
to four typed `Authority:` lines, all of which must be satisfied. The only legal authority types are
`plan-task:`, `brief-sc:`, `finding:`, and `approval:`.

**Every handoff note carries the section; there is no historical baseline.** The write gate
demands all five sections, `## Done when` included, of every handoff note while it is written, and
checks the section's shape and pointer grammar. No per-project list of notes predating this
contract exempts any note from fifth-section presence.

**Resolution is a write-time obligation with one implementation.**
`.claude/skills/harness/bin/handoff_done_when.py` is the single parser and resolver, serving one
gate, the write gate, and applying DEC-179's rule that a second implementation may not drift from
the governing one. The write gate calls it with target resolution enabled and resolves every
pointer. No persisted-corpus pass re-reads a note afterwards — INV-17 is retired (DEC-263) — so a
later target edit cannot invalidate an untouched note that was valid when written.

**The comprehension benchmark is a probe, not a release gate.**
`tests/manual/probe-handoff-comprehension.py` remains registered as `locally_run`: it can compare
successor comprehension with and without the section, while its credentialed, nondeterministic model
run cannot decide a release.

**Evidence:** FEAT-54 and
`.harness/notes/grilling-handoff-done-when-2026-09-02.md`.

## DEC-217 — Bugfix test kinds follow the changed surface instead of an unconditional unit label

**Chose:** replace `test_matrix.bugfix.always: [unit]` with two fixed conditional legs while
retaining `match_bug_class`: `unit` when `touches_runtime_code`, and `integration` when
`fix_confined_to_tests_and_contract_docs`.

`touches_runtime_code` means the bugfix diff modifies at least one file that is not under
`tests/**`, is not a `*.md` documentation or contract file, and is not under `.harness/`. This is
true for ordinary code fixes, so they retain the unit floor. `fix_confined_to_tests_and_contract_docs`
means every non-`.harness` change is either a `*.md` documentation or contract file or lives under
`tests/**`; that predicate requires integration, and DEC-35's presence rule still requires the diff
itself to contain the test exercising the change.

**Over:** retaining an unconditional unit test for every bugfix; adding a ceremonial unit test for
unchanged runtime code; or copying an already mutation-proven integration contract guard into
`tests/unit/**` solely to satisfy a directory label.

**Because:** BUG-1303 changes no runtime code. Its executable artifact is the red-capable guard that
checks the validator's documented contract across agent and skill markdown, placed by the signed
plan beside the existing severity-enum contract guard in `tests/integration/test-validate-digest.py`.
Relocating or duplicating it would add no discrimination. The prior unruled instance was BUG-1128.
The predicates keep code bugfixes on the unit floor while giving test-and-contract-only fixes the
integration kind their observable boundary requires.

**Record:** delegated Advisor ruling, 2026-09-05. Refs: DEC-35, DEC-212, DEC-213.

## DEC-218 — Exact OMP lineage binds governed writes through claim-set membership

**Chose:** EXACT RUNTIME LINEAGE is the OMP binding key. Before an inherited OMP child may use
Write, Edit, or Bash, the extension authorizes the tuple `(feature, agent_type, child agent id,
immediate parent agent id)` against one live claim. This includes the first orchestrator edge:
although Main is outside persona policy, its OMP task preflight creates the orchestrator claim and
attaches the host-authenticated `Main` parent id. On every edge, the parent id is attached
immediately after dispatch preflight; a task `name` may pre-bind the expected child, but OMP's
host-derived child id must still match before mutation. An unnamed child binds only when exactly one
live, parent-bound candidate exists. Mismatch, ambiguity, missing identity, and authorization
failure refuse; a child cannot borrow a same-persona sibling's or ancestor's claim.

For an authorized OMP writer, build $S$ from the matching live claims across every linked-worktree
registry and the owner-root registry, matching both runtime ids. Resolve each claim's own `feature` through
`harness_boundary.worktree_for_feature`; it contributes to $S$ only when that returns a real
worktree. An empty $S$ means the persona is unbound and the write is allowed. A non-empty $S$
permits a governed write only when the resolved destination lies inside a member of $S$; otherwise
both Write/Edit and Bash exit 2, name the members of $S$, and name the destination's proper home.
Origin: `BUG-1304-worktree-relative-path-guard`.

**Destination decides; spelling does not.** Relative and absolute paths, main-checkout copies, and
sibling worktrees receive the same answer after resolution. The predicate lives in DEC-193's shared
`harness_boundary.py` seam, and OMP contributes its child and immediate-parent ids to it. An
unresolvable or ambiguous assignment refuses rather than guessing. Scratch paths and unbound
Harness-checkout agents retain their prior behavior. Product-repository writes are governed
separately by DEC-250's repository-bound lineage. Control-plane Expertise distillation remains
carved out by its sanctioned merge route, not by a destination glob (DEC-153).

**The two persona residues are history, removed with the compatibility host.** On Claude Code,
persona P dispatched for feature A could still write into B's worktree while a concurrent P session
held B, and P holding a worktree-backed claim could still be refused when a concurrent P claim
without a worktree wrote the main checkout, because write payloads there carried no child or parent
runtime identity and only a persona-only match was buildable. That host, its persona-only matching
path and its residues are gone (DEC-233; FEAT-2397-omp-native-cleanup,
.harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml, decisions[id=D-04]). OMP's
inherited extension and host-derived context exclude both residues without trusting a prompt token:
forwarding a child id cannot change the immediate parent id OMP supplies.

An OMP process without the official `ctx.agent` identity gets no fallback path. The project
extension refuses Task before dispatch when `ctx.agent.id` was not supplied, and refuses every
governed Write, Edit, Bash, or nested Task when a Harness persona lacks either its child id or
`ctx.agent.parentId`. This keeps an older binary from looking installed while silently running
ungoverned.

**Liveness is one question over one stored claim.** A claim is live only when its `runtime` is
`omp` and `_omp_claim_live` proves its supervisor process — pid and start time — still owns it; a
claim whose supervisor identity cannot be proven ages out at the `OMP_UNVERIFIED_TTL_SECONDS =
86400` backstop, above the 7,200-second longest measured leaf run. A claim carrying any other
`runtime`, or none, is expired. The binding enumerator and the dispatch-side answers — single-flight
admission, the held-child read (exact-parent `live_claims`), and reconciliation counts — read that same rule. The former non-OMP
binding horizon and the separate 1,200-second dispatch TTL, `CLAIM_TTL_SECONDS`, existed only for
the compatibility host and are removed (DEC-233).

Past-backstop silent unbinding is accepted for an unproven claim, because a claim that never ages
out can hold its parent's yield forever through `validate-digest.py`'s held-child gate.

**An existing unreadable registry makes the claim set incomplete.** It is refused fail-closed,
names the file to repair, and is never read as “no claims here.” The listed JSON failures are
illustrative, not exhaustive: OSError and undecodable input are also unreadable. This refusal binds
exactly the governed writes the readable roots cannot place; a destination already proven inside a
worktree by a readable registry stays allowed despite an unrelated unreadable registry. Claim and
write paths retain their pre-existing treat-as-empty recovery behavior. An existing registry path
that is a directory refuses as unreadable. The former quarantine boundary and its fail-open
machinery went with the compatibility host (DEC-233). This scope was ruled by the Advisor and
authorized by the operator without overrule.

Lineage: DEC-100, DEC-110, DEC-153, DEC-174, DEC-189, DEC-193, DEC-204, DEC-205, and DEC-208.

## DEC-219 — Replace and drop are a second subcommand, `ops`, taking the contract's op objects as JSON

**Chose:** `replace` and `drop` reach an Expertise file through a second subcommand of
`expertise-merge.py`, `ops`, which takes the distill contract's `expertise_update` op objects
(DEC-66) as a JSON list on `--ops`. A target is keyed on **section plus entry id, both required on
every op** — an id is unique only inside its own section. Every op resolves against **one base
snapshot** taken under the same lock `apply` already holds, never against an earlier op's result, and
each affected section is then rebuilt in base order, so one proposal is one order-independent
rebuild: a replace rewrites its entry without moving it, and caps are checked once on the final
state. `merge`, the fourth verb DEC-66 named, stays an **authoring** concept with no mechanism
behind it: it is written as a `replace` on the surviving id plus a `drop` of the absorbed one, and
`op: merge` is refused with exactly that instruction. Three refusals join the existing set — `10
MISSING TARGET`, `11 AMBIGUOUS TARGET`, `12 MALFORMED OPS`. Origin:
`BUG-1308-expertise-replace-drop`.

**Over:** a directive verb carried inside the `apply --entries` markdown stream — a `DROP P-04` line
or a replace marker on an entry — which would have kept one subcommand and one payload format.

**Because:** that stream is not merely this tool's input. `check-expertise.py` parses the same
Expertise entry format, so a verb inside it changes a format **two** tools read, and a literal entry
whose text happened to look like the directive would be silently obeyed. The op objects are already
structured data in the DIGEST, so `ops` transports what the contract already produces instead of
inventing a second grammar. Until now the mechanism was add-only union merge (DEC-95's residue), so
the distillation dispatch that DEC-145 made the only writer of Expertise could add entries but never
correct or retire one — the reconciliation DEC-66 specified had no applier.

**Tradeoff accepted:** two payload formats for one file class — markdown entries for `apply`,
JSON ops for `ops` — and an author holding a YAML DIGEST must convert its ops to JSON by hand. An
add-only proposal keeps going through `apply --entries` unchanged, so the split is paid only by
proposals that rewrite or remove.

**Record:** documented at SPEC §5.3. Refs: DEC-66, DEC-95, DEC-145.

## DEC-220 — Signature opens the mirror and leaves a local receipt; Build requires it; Ship is post-merge terminal finalization only

**Chose:** immediately after initial approval or reapproval, the signature caller runs idempotent
`gh-sync.py open` and projects the station emitted by `sign-approval`. Ordinary `open` fills only
compatible missing receipts; it never repairs an invalid mapping. `github.build_entry` records
`opened`, `recovery-required`, `not-applicable` or `recovered-terminal`; absence means the
post-signature transaction did not complete. Build consumes the receipt rather than routinely
creating a mirror. Compatible absence or partial creation goes to main-owned `open`; an unproven or
wrong-repository mapping refuses and is corrected by hand. Invalid provenance
refuses before station changes or remote mutation, even if its old marker says `opened`.

**One binding and receipt predicate.** `feature_record.binding.resolve_binding` treats non-null
`factory.repo` as authoritative and requires a valid declared fleet entry plus the target's
default-branch `product_config`/`board_for`, with no ancestor/disk fallback. A bound target must
enable sync and declare the matching repository and valid board; failure never routes to Harness.
Unbound sync-off/null-board semantics remain legal. Active object numbers need matching
`github.repo`; `factory.claims` is not active provenance. An unbound feature's
pre-provenance mapping with absent `github.repo` is proven by construction: the owner binding that
created it is the one that resolves it, with no second destination, so
`feature_record.binding.effective_recorded_repo` reads that absence as the owner repository. A bound
feature's absence stays unproven, and an explicit mismatch is refused everywhere. Writers persist
`github.repo`; nothing backfills history. INV-37, merge,
sweep and lifecycle projection share this proof and the recovery command formatter. Legal
`not-applicable` receipts stay unchanged. No feature is exempt from the receipt by its age: there
is no era exception set, so merge and sweep apply the same receipt predicate to every feature, and a
feature without a valid receipt takes `open` or explicit recovery like any other.
`recovery-required` may continue compatible Build but still gates merge.

**No command repairs an invalid mapping.** No tool can prove which repository a recorded number
lives in. The refusal names the feature's `feature.json`, and the operator corrects its `github`
block by hand. `recover-terminal` remains compatible terminal adoption only. While a mapping is
invalid, merge refuses and sweep retains the worktree.

**Over:** making a remote mirror write failure a development gate (DEC-138); substituting an
owner's config when an authoritative target cannot resolve; running `open` after merge, which
would create historical task
sub-issues for finished work; and an age-based escalation of a stale `recovery-required` receipt,
which produces no behavior the state check does not already produce.

**Because:** FEAT-55 (issue 1390) was approved, built, reviewed and merged with `github.sync` true
and never opened its mirror; ship then exited 0 through its no-recorded-milestone skip with no
terminal station write, and no gate saw it. The retired doctrine phrase "mission ship, right after
the approval gate passes" misnamed the terminal phase; mirror opening now belongs immediately after
signature, and Build consumes the receipt that transaction leaves.

**Record:** the signed BUG-1309 plan, 2026-09-06. Refs: DEC-138, DEC-146, DEC-174, DEC-179,
DEC-191, DEC-203.

## DEC-221 — Onboarding is fleet registration plus one product-resident file

**Chose:** onboarding a repository is exactly three things: its own `.harness/harness.json` landed
on its default branch, its entry in `.harness/factory/fleet.yaml`, and its central per-segment tree
at `<control-plane>/.harness/<segment>/`. Nothing else is installed into a product repository, and
`.harness/products/` is created nowhere. The three are ordered: registration comes **after** the
config lands, because the failure of the reverse order has no symptom but an unattributed
`FleetError`. `factory_config.py --check-product-configs` remains an operator-run fleet check.
Bound-feature INV-37 and mirror/merge/sweep preflight additionally resolve the target's remote
default-branch config through the shared binding resolver; unavailable or invalid binding fails
closed, never falls back to the owner's config. This is a routing precondition, not a remote
station write or a new issue-discovery purpose. Other offline advisory reads retain their existing
best-effort transport behavior, but every Python read of `harness.json` validates it and refuses a
missing or invalid file (DEC-256); only DEC-198's advisory TypeScript budget fallback stays lenient.
That does not excuse an unresolvable bound target. The one exception is
INV-37 where gh is not authenticated (see the amendment below).

**Over:** issue 206 item 2's central `.harness/products/<name>/harness.json`, and the pre-existing
per-product scaffold that copied `team-config.yaml` into a project. Also over issue 203's scoped
deletion of `harness-init`: issue 206 asked for issue 203 to be reconciled before either was picked
up, and the reconciliation is a rewrite rather than a deletion — issue 203 is closed, the
`deploy.sh` premise behind it is gone, and `.claude/skills/harness-init/SKILL.md` remains the only
onboarding instruction of record, so the skill is rewritten to the central model and deleted by
nothing.

**Because:** `factory_config.product_config` reads a member's config from the remote at its
`default_branch` with no disk fallback, so a central copy would be read by nothing;
`check-domain.py` resolves policy only from the control plane's own manifest; features and
expertise already resolve centrally through `factory_config.features_root`; and the operator struck
the central placement on 2026-08-18. Reading from that branch also delegates trust: whoever can
push a member's `default_branch` controls everything the factory reads for that member, including
every `test_kinds.*.cmd`, which is a command the factory executes. A config that will not load
fails closed, blocking writes rather than widening them, but a well-formed hostile one is screened
by nothing — push access to a member's default branch is factory-level trust.

**Amended by BUG-2190-inv37-offline-binding (operator, 2026-11-08) — INV-37's remote read only.**
The operator ruled that CI need not verify gh-dependent state: "we're already running CI in gh so
any test in gh is superseded". So INV-37 resolves a bound target's remote config only where
`gh auth status` succeeds. Where it does not, as in tokenless CI, the target must still be a
`factory` mapping whose `repo` is a well-formed owner/name listed in `fleet.yaml`. The receipt and
provenance are graded against that repository, and an invalid target remains an invalid
authoritative binding. There is still no owner fallback. Where gh is authenticated, an
unreadable remote config still fails closed. gh-sync, mirror, merge and sweep preflight are
unchanged and stay fail-closed. Evidence: #2190 and the CI run on draft PR #2189.

**Record:** refs DEC-174, DEC-113, DEC-182, DEC-129.

## DEC-222 — Onboarding is two skills: `harness-init` configures a checkout, `harness-add-repo` registers a repository

**Chose:** onboarding is **two artifacts**, not one. `.claude/skills/harness-init/SKILL.md` is the
first-time configuration of a harness checkout — the eight prerequisites, the tracked hooks
directory, this clone's `.harness/`, its `team-config.yaml` and its own `harness.json` — and it
keeps `--upgrade`. `.claude/skills/harness-add-repo/SKILL.md` registers a repository into an
already-configured control plane: land that repository's own `.harness/harness.json` on its
`default_branch`, add its `repos:` entry to `.harness/factory/fleet.yaml`, then create its central
per-segment tree at `<control-plane>/.harness/<segment>/`. The seam is the old skill's own two
tracks: **Track A plus `--upgrade` stays** in `harness-init`, and **Track B moves** to
`harness-add-repo` **minus its BRIEF, approval and design steps**. Those three are `/harness-plan`'s
work — the first `BRIEF.md`, its approval and any design pass belong there, and a configured fleet
member that has no BRIEF routes to `/harness-plan`, never back into onboarding. Both are skills;
neither is a command. Command doors live only under `.omp/commands`; the generated `.claude/commands`
adapters this entry once required went with the Claude Code host (DEC-233;
FEAT-2397-omp-native-cleanup, .harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml,
decisions[id=D-04]).

**Over:** one combined onboarding skill with two tracks, which forced every reader of either half
through the other and made "am I onboarded?" a question with two different answers. Also over
leaving the first `BRIEF.md`, its approval and the design pass inside onboarding, where they
duplicated `/harness-plan` and made registration wait on a product conversation.

**Because:** the two jobs have different preconditions, different audiences and different failure
modes. Configuring a checkout needs templates, the tracked hooks directory and the OMP project
configuration (`.omp/`) in the checkout you
are standing in; registering a repository needs `gh`, push access to another repository's default
branch, and an already-configured control plane to register into — its preflight can only STOP and
route to `harness-init`. DEC-221 fixed what registration *is* but left it inside a skill whose other
half configures a checkout. DEC-06 is **not overturned** here: its conclusion — the runner is a
skill, not a command — is exactly what `harness-add-repo` conforms to, and only its distribution
premise expired, when `deploy.sh` was deleted in commit 45859123.

**Record:** refs DEC-221, DEC-06, DEC-120, DEC-174.

## DEC-224 — Squad isolation binds the build team; the plan, validate and fix teams host personas from other squads, and independence is persona-level

**Chose:** DEC-118's bound — a lead never dispatches outside its squad — holds for `build.yaml` and
nowhere else. The `plan` team (lead `product-lead`) hosts `harness-code-reviewer`,
`harness-ui-reviewer` and `fable-advisor` as read-only readers beside pm. The `validate` team (lead
`validator-lead`) hosts `harness-pm` for the goal-check beside its four readers. The `fix` team (lead
`validator-lead`) hosts the owning dev as a fix member and re-runs the readers over the new
`review_sha` in the same run. The `spawns:` lists in `.omp/agents/harness-*.md` widen exactly that
far, and a lead never spawns a lead. The independence that matters is between author and reviewer,
and it is held at the persona level: the dev that fixes and the reader that grades are distinct
personas whatever lead hosts them. Origin: `FEAT-59-proportional-flow`.

**Over:** every cross-squad step as an orchestrator-sequenced segment — three segments for the plan
phase, one squad at a time for review — which was DEC-118's shape for both.

**Because:** the segment boundary was the cost. FEAT-43 ran 49 runs and 29 cycles; 12 of its 18
rework triggers were genuine defects, found one per cycle across six separate "final" reviews because
the readers ran as sequential squad segments, and each defect cost about four runs plus a human
authorization. BUG-285, a ~130-line fix, ran 19 runs and about 6h20m of dispatch before a line of
code, five of them plan-panel segments. Median runs per feature moved from 10–16 (FEAT-01..50) to 40
(FEAT-51..56) while shipped diffs did not grow. What DEC-118 protected was never squad membership; it
was that an author does not grade its own work — and hosting a reader under a different lead never
made it more independent, it made its finding arrive one cycle later. The platform fact DEC-118
recorded — a lead cannot spawn a lead — is untouched and is still why a multi-squad lifecycle is an
orchestrator playbook of lead-owned runs.

**Tradeoff accepted:** a lead's spawn list now names personas whose Expertise it does not own; the
host lead owns the run dir and the consolidated digest, and the hosted persona's own output block is
what `validate-digest.py` grades, unchanged. A `build` run stays eng-only, so a defect found at
validate still crosses one boundary to reach its fix — accepted, because `build`'s serialization is
`mutates_repo`, not independence, and the `fix` team closes that boundary in one run.

**Lifecycle checkpoints leave the fix-team DAG unchanged.** On `must_fix`, the orchestrator sends
`Building` to the complete card set before dispatching the fix run. After that run returns it
re-pins the review SHA, then sends `Review` at the next validation boundary before it handles or
dispatches the subsequent validation pass. The owning dev still fixes under validator-lead, and
the independent reader wave still runs in parallel over the new SHA; no reader is serialized to
perform either station write.

**Record:** amends DEC-118, which now states the build-only bound. Refs: DEC-116, DEC-118, DEC-176,
DEC-226, DEC-228.

**One mechanism clause the lead skill now cites (FEAT-60).** `check-domain.py` keys every write on the persona, not on the host — a borrowed member's grant is exactly what it is under its own lead.

## DEC-225 — The `patch` mission: a known-cause bug is gated at validate on its diff, not at plan on a document

**Chose:** two missions, judged by the harness at the end of grilling and written to the grilling
artifact's `## Mission` block — `mission: patch | plan`, a one-line `reason`, and `confirmed-by:
operator` or `overridden-by: operator (<why>)` — then to `feature.json` `mission` by
`feature-record.py set-mission`. `patch` when the cause is known, the grilling can name the files,
and no new public interface, schema or enforcement surface is created; otherwise `plan`. A `patch`
mission's one product run writes a BRIEF of at most 120 lines and a `plan.yaml` holding exactly one
task (`T-01`, `execution_mode: team`, the owning dev, `traces:` every SC, `change_type: bugfix`
unless the grilling says otherwise), with no panel and no goal-check run; after signature it runs
build → validate → ship. Its gates are the ones that read a diff: qa's `fail_first` evidence and the
batched readers over one `review_sha`. `/harness-plan` and `/harness-patch` refuse to start without
the block. Origin: FEAT-59 SC-01 and SC-02 — SC-02 as amended at build: the signed text said "no
plan.yaml"; stations, `gh-sync`, `review_sha` pinning and the build team all key on plan tasks, so
one generated task keeps one lane.

**Over:** DEC-139's rejection of a lighter bug lane, on the grounds that "small" is a judgement that
drifts and a second path around the signature is an unenforced write path around a guarded surface.

**Because:** both grounds are answered by mechanism rather than trust. The judgement no longer drifts
silently: it is written down with its reason, INV-40 refuses a `mission` with no ledger entry, and
its overrule rate is the trust KPI (DEC-230). The lane is not around the signature: the operator
signs the one-task plan (DEC-120 untouched), and the gates it keeps — qa and review on the diff — are
the ones that find defects, while the gates it drops — a panel and a goal-check on a document — are
the ones BUG-285 spent 19 runs, ~57,000 words of planning artifacts and 9 of 10 cycles on before the
operator stopped it and the fix shipped by direct dispatch with the plan "left untouched and NOT
followed". Five of its eight re-cycle triggers were about document form. A gate that grades a
document a ~130-line fix will not follow is process, not verification.

**Tradeoff accepted:** the mission judgement can be wrong in both directions. Upward error — `plan`
where `patch` would do — is caught by the `proportionality` finding kind inside the plan run
(DEC-228). Downward error — `patch` on a change that needed design — is the residual risk; it is
bounded by the validate gates every mission passes and by the escaped-defect KPI, which fails the
feature if defects start escaping, because that would mean judgement was removed rather than
procedure.

**Record:** amends DEC-139, which keeps the investigation segment and the `BUG-NN` flow. Refs:
DEC-120, DEC-139, DEC-228, DEC-230.

**The qa pairing rule in prose (FEAT-60; previously only in `validate-digest.py` and `harness-handoff`).** qa's `fail_first` names, per `verify: automated` SC, the evidence its test failed before the fix; `PASS` with `matrix_ok: true` and an empty `fail_first` is rejected (FEAT-59 SC-17).

## DEC-226 — The batched signature review is also the one rework ruling; the orchestrator loops inside it without asking

**Chose:** at signature the main session records the operator's rework ruling in the same act as the
approval: `plan-merge.py sign-approval --rework rounds=N,minutes=M --decision <path>` writes
`feature.json` `rework: {rounds, wall_clock_minutes, decision}`. Inside that ruling the orchestrator
runs fix cycles without returning `awaiting_user`; it returns `awaiting_user` only on a new finding
class (a scope change, an emergent SC) or on budget exhaustion, recorded as a `continue` judgement
with decision `stop`. INV-39 enforces `cycles_used <= max_total_cycles` and refuses a
`max_total_cycles` above the harness.json default with no `budget_decisions` entry;
`feature-record.py raise-cycles` is the one route that writes both. Origin: FEAT-59 SC-15.

**Over:** a human ruling per fix cycle — which DEC-176 left standing, because it batched the
*signature* pass and said nothing about what follows it.

**Because:** DEC-176's evidence was arrival order — FEAT-03's seven serialized runs in which no
reviewer found anything, each existing because a new ruling arrived separately. The same shape
recurred after signature. FEAT-43 took 13 operator rulings, one per cycle, and `max_total_cycles`
was raised seven times, each raise following `cycles_used` and never leading it, with nothing
mechanical enforcing the bound DEC-157 declared. A ruling given once per cycle is not oversight; it
is the operator re-authorizing a loop they already authorized. The ruling worth the operator's
attention is the bound — how many rounds, how many minutes — and that is one question, answerable
at the moment the plan is already in their hands.

**Tradeoff accepted:** the operator does not see each cycle's must-fix list before the next fix goes
out; they see the ledger after. A round that should have stopped earlier costs its remaining rounds.
The per-cycle sight was bought at ~4 runs per defect and did not catch FEAT-54's five forbidden plan
paths, which four goal-check cycles and three panel cycles read; the record — `judgements[]`, per-run
spend, the `SPEND:` advisory — is what the operator audits instead.

**Record:** amends DEC-176, which keeps the one-pass signature rule and its no-escape-hatch clause.
Refs: DEC-157, DEC-176, DEC-227, DEC-230.

## DEC-227 — Spend is measured per run and never gates: `started_at`, `ended_at`, `tokens`, and one `SPEND:` advisory

**Chose:** every `runs[]` entry carries `started_at` and `ended_at`, written by `feature-record.py
run-start` and `run-end`, and `tokens` — an integer when the dispatch result carried one
(`details.results[i].tokens`, which a blocking dispatch does), `null` otherwise, never estimated.
`feature-record.py spend` sums them; the orchestrator reports the sum in every return; and the OMP
hook appends one `SPEND:` line on the orchestrator's wake when plan-phase minutes exceed
`budgets.plan_phase_warn_minutes` (90 in the template) or build-phase minutes exceed the recorded
`rework.wall_clock_minutes`. The line names spend, budget and phase. It advises; nothing reads it as a
gate. Origin: FEAT-59 SC-18, SC-19, SC-20.

**Over:** DEC-178's position that nothing replaces the removed cost line until a new measurement is
built — recorded there so the removal did not grow one.

**Because:** the measurement now exists and it is the one DEC-178 asked for. It is not a dollar
figure from a rate table; it is two timestamps the writer already has and a token count the platform
returns with the result. DEC-178 removed the meter because it saw a shrinking minority of the work
and fed a budget forbidden to stop anything; this signal sees every run the ledger records and is
not asked to stop anything either — DEC-134's shape, informational and flagged in the headline, is
the model on purpose. What was missing was not a stop but a sight: FEAT-54's 23 pre-code runs and
BUG-285's 6h20m of plan-phase dispatch were invisible to the successor orchestrator that inherited
them, so a successor could decide continue / downgrade / stop from nothing but the handoff's prose.

**Tradeoff accepted:** `tokens` is `null` for every non-blocking dispatch and for every
main-session-direct segment, so the feature sum is a floor and is labelled one. Per-run wall-clock
includes queue and wake time, not model time. An honest floor a successor can read beats a precise
figure nobody trusted. Historical `runs[]` entries are not backfilled; every new key is optional, so
no `feature.json` on disk changes validity.

**Record:** amends DEC-178, which keeps the removal of the money meter, the `cost_model` block,
INV-11 and the historical-figures rule. Refs: DEC-134, DEC-159, DEC-178, DEC-226, DEC-230.

**One mechanism clause (BUG-1724, 2026-09-15).** The figure is stamped by the HOST, never
transcribed by the orchestrator. Measured on BUG-285-canonical-reader, the first `plan` mission
carried through ship: 19 of 19 task results carried `details.results[i].tokens`, 0 of 26 `run-end`
calls passed `--tokens`, and every one of the 28 runs read `null` — the meter recorded nothing on
the feature it was built to see. The OMP hook that already runs `feature-record.py spend` on the
orchestrator's wake now first sums the integer `tokens` over that task call's results and runs
`feature-record.py stamp-tokens` on the one open run; a bare `run-end` preserves it. `run-end
--tokens N` remains only as the explicit override for a run whose host reported nothing, where
`null` stays correct. A prose rule asking a model to copy
a number the host already computed was a script's job (DEC-156).

**Elapsed-time clause (#2034, 2026-10-04).** "Sums them" holds for tokens and no longer for
minutes. `wall_clock_minutes` and `rework_minutes` are the union of the runs' `started_at`–`ended_at`
intervals, so runs that overlap share their clock. Summing durations counted BUG-1016's three
feature-close distill squads, 24 minutes side by side, as 72, and would have done the same to any
fix runs dispatched together against the rework ruling. Tokens stay a sum: each concurrent run
consumed its own. Nothing stores a computed figure, so every ledger reads the corrected minutes on
its next `spend`; briefings already written keep the figures they printed.

## DEC-228 — The pre-build panel is not universal: `patch` has none, `plan` runs it inside the one plan run, and a `proportionality` finding downgrades the mission

**Chose:** DEC-207's rule — a plan-phase gate on every plan, with no threshold, its findings routed
into the batched signature pass — is struck under DEC-188 on the operator's word (the signed FEAT-59
brief, 2026-09-11). What stands: a `patch` mission has no pre-build panel. A `plan` mission's panel
is three readers dispatched in one turn inside the `plan` team, after pm's `draft` and before pm's
`apply`: `scope` (`harness-code-reviewer` — orphan SCs, traces to nonexistent SCs, non-topological
deps, verify-versus-delete, and architecture per `harness-codebase-design`; there is no separate
eng-lead review at plan time), `should-not-exist` (`fable-advisor`, skipped and recorded when it does
not resolve) and `design` (`harness-ui-reviewer`, self-scoping out on non-UI). `apply` fixes every
`form` finding in place, applies `substance` findings, records the panel with `plan-merge.py
record-panel`, marks resolved with `plan-merge.py set-panel` each finding whose remedy it applied
in that step (BUG-2582; `resolved_by` names the carrying task where one exists, and a
`scope: mission` finding and any finding it did not remedy stay open), and runs `plan-merge.py
check`; then pm's `goalcheck` grades one result per
perspective. Every finding carries `kind: substance | form | proportionality`; `form` never re-gates.
A `proportionality` finding also carries `scope: task | mission`, and the validator and
`record-panel` refuse one without it. `scope: task` — one task over-builds — is pm's at `apply`,
trimmed like a substance finding against the plan text, and never moves the mission however many
there are. `scope: mission` — the plan lane itself exceeds the work — is the only finding that
downgrades: when no reader opposes it, the lead's digest says `recommend: downgrade patch`; the
orchestrator confirms both halves in the panel digest (the cited PF says `scope: mission`; no
reader's review says the mission fits), downgrades the mission itself, records a `mission`
judgement and returns the intake `pending`, so the operator sees the downgrade at signature and not
as a question. A reader who found the mission proportionate is dissent, and dissent is the
operator's to rule on at signature, never `set-mission`'s. A
re-cycle on a proportionality finding of either scope is a defect. The code-reviewer's plan-target binding —
`reviewed: plan:<path>` with `code_grade: n_a`, accepted only while the plan is pending with no
pinned `review_sha` and belongs to the checkout branch under review — survives unchanged as the
`scope` reader's digest form.

**Over:** the panel as two orchestrator-sequenced segments (FEAT-45 D-01) whose findings entered the
signature pass and reached `plan.yaml` through a separate pm transcription run.

**Because:** the universal panel cost more than the defects it found. BUG-285 ran five plan-panel
cycles and five goal-checks on a ~130-line fix, three runs that only transcribed findings, and five
of its eight re-cycles were about document form. FEAT-54 ran 23 runs before production code, and
its first build dispatch BLOCKED on five plan paths the layout gate forbids — "four goal-check cycles
and three panel cycles read it and none noticed; the first build dispatch found it in one member
spawn." A reader is never asked to find by reading what a script finds by running
(`plan-merge.py check`), and a panel that grades a document the fix will not follow grades nothing.
DEC-207's bound — the panel must never become a second approval loop — is kept by a stronger
mechanism than routing findings to the signature pass: they are applied in the same run, so there
is no second pass for them to open.

**Tradeoff accepted:** a `patch` mission's plan is read by nobody but the operator at signature. That
is the point, and the escaped-defect KPI is what says whether it was safe. A `should-not-exist`
reader that does not resolve is recorded as skipped rather than blocking the run, so a plan can be
signed without that reading, and the digest says so.

**Measured on the first FEAT-59 run (BUG-285-canonical-reader, 2026-09-13), and why `scope` exists.**
`should-not-exist` returned four proportionality findings, each about one task — narrative in a DEC
beyond the ruled update, one-shot scaffolding shipped as a durable CLI flag, a relocation with no
live caller until #1674, a route table promoted to tested API with no consumer. `scope` (the
code-reviewer) wrote "no proportionality downgrade is warranted; every element serves a live
requirement." The lead's headline read "recommend: downgrade patch because four unopposed
proportionality findings remain for operator ruling", and the orchestrator downgraded an eight-task
enforcement-layer plan to `patch` citing this entry — the inverse of the failure this entry exists
to remove: under-processing a large change instead of over-processing a small one. INV-32 would
have refused the signature (a patch is a one-task plan), so the record stayed safe, but one level
late. The rule as first written had one word for two findings; it now has two.

**Record:** strikes the universal rule of DEC-207, whose heading and strike record stay because the
digest validator, the state check and their tests cite that number for the plan-target binding this
entry now holds. Refs: DEC-176, DEC-188, DEC-207, DEC-209, DEC-225, DEC-229, DEC-230, DEC-237.

**One reader rule stated here (moved from `harness-brief` under FEAT-60).** An orphan SC — a criterion no task traces to — is a `substance` finding, because a criterion nothing builds toward is a promise nothing will keep.

## DEC-229 — `record-panel` and `record-amendments` are orchestrator-runnable verbs; pm still authors the plan

**Chose:** `plan-merge.py record-panel --digest <path>` writes the top-level `panel:` mapping from a
lead digest's `findings` and `readers` lists, carrying every finding already present byte for byte,
and the orchestrator may run it — as it already runs `set-task-station`. FEAT-45 plan D-03 (a
reader's findings reach disk only by the lead transcribing them, and pm alone writes `plan.yaml`) is
amended by that one key. On the same precedent, `plan-merge.py record-amendments --file <plan.yaml>
--digest <engineering-lead digest>` splices each `amendments:` entry's `now` over the named task's
`intent`, `files` or `verify` — compare-and-splice on `was`, only the named field's bytes
re-rendered, every other byte and the approval mapping preserved — and appends one `amendment`
judgement per entry to `feature.json`, all-or-nothing across both files (BUG-1716). At signature,
`sign-approval` writes `signed_task_hashes` (lowercase SHA-256 over canonical JSON of each task's
`{files, intent, verify}`) to `feature.json`, and no later verb revises them. Alongside: `apply`
replaces a changed field on an existing id, `set-lanes` gives `lanes:` a write route, and
`set-panel` keeps the bytes of every unchanged finding.
`sign-approval` stays the only writer of `approved`. **A task-set change atomically pauses the
active lifecycle at Plan and preserves what reapproval must restore:** the same locked plan update
sets `approval.status` to `pending`, records `reset_at`, `reset_reason` and transient
`approval.resume_station`, and writes the top-level feature phase as `plan`. The resume classifier
retains `Ready`, `Building` or `Review` according to the interrupted phase and resulting task
states. A receipt-gated caller projects the reset to `Plan`; a later `sign-approval` consumes the
transient metadata, removes it from the signed approval, and emits `RESUME: ready|building|review`
for the post-signature `open`-then-`status` transaction. Replacing text on an existing task still
leaves the signature standing and is INV-40's to grade against the signed hashes.

**Over:** a pm run whose only work is to copy the lead's findings into `plan.yaml`.

**Because:** that run existed three times in BUG-285 and about eight times in FEAT-54, each a cold
three-layer dispatch of about 21 minutes that produced no judgement. FEAT-54's 23 pre-code runs were
driven by the write mechanics themselves — `apply` refusing any changed field, `lanes:` with no write
route, `set-panel` re-wrapping findings — so pm needed a `/tmp` driver to use its own tools.
Authorship is a judgement; transcription is not. The signature (DEC-120) and the approval reset are
what protect the plan, not the identity of the hand that copies a finding into it.

**Tradeoff accepted:** two writers of `plan.yaml`'s non-task keys, and one builder-learned write to
a task's HOW. The task set stays pm's, every write goes through `plan-merge.py`, the approval reset
makes a changed task set unsignable by accident, and the signed hashes make an unledgered task-text
edit visible (INV-40). The safety case for builder-side amendments is independence from the HOW:
QA derives its coverage from the BRIEF with no source access; code-review Stage 1 is anchored on the
BRIEF's success criteria and the plan's decisions only; Stage 2 with `code-grade.py` is recomputed
from the reviewed diff by `validate-digest.py`; validate is never re-anchored on task text. DEC-174's
routing boundary and DEC-237's closed object rule are unchanged — `amendments` is a closed
five-key shape on the engineering lead's digest alone.

**Record:** amends FEAT-45 plan D-03. Refs: DEC-32, DEC-120, DEC-174, DEC-182, DEC-226, DEC-228, DEC-230, DEC-237.

## DEC-230 — The judgement ledger: every autonomous judgement is a `judgements[]` entry, and uncertainty asks once with a recommendation

**Chose:** every autonomous judgement the harness makes on a feature is appended to `feature.json`
`judgements[]` as `{at, by, kind, decision, reason}` by `feature-record.py judgement`, with a
one-line reason of at most 240 characters. The seven kinds are exhaustive: `mission`, `finding_kind`,
`regate`, `continue`, `succession`, `amendment` — the engineering lead's in-build change to a
signed task's `intent`, `files` or `verify`, written by `plan-merge.py record-amendments` with
`decision: T-NN.<field>` (DEC-229) — and `distill`, whose `decision: declined` records a declined
distill and is written by `gh-sync.py skip-distill` (DEC-263).

**Strike record under DEC-188.** This entry also chose a further kind, `reject`, and a `rejected`
terminal return carrying its own judgement mapping, status `rejected` and zero cycles, ending at the
`rejected` station, with `gh-sync.py reject`'s disposition rules, graded by INV-44. DEC-262 deleted
all of it, because nothing was ever recorded at `rejected`, and folded its one distinct behaviour,
the successor link, into `gh-sync.py abandon --superseded-by`. A ticket found wrong at first-run
intake is now an `awaiting_user` return asking the operator under this entry's asking rule. The
removed wording stays recoverable in git history. Successor: DEC-262.

INV-40 refuses a `mission` with no `mission` entry, a FAIL run followed by another run with no
`regate` entry, and a signed task whose current `{files, intent, verify}` no longer hash to
`signed_task_hashes` with no `amendment` entry naming that task. A successor run whose handoff has
no `succession` entry is refused at runtime by `feature-record.py run-start` (DEC-263). At ship the
briefing tables every amendment; the operator overrules one by its
exact `at` — `feature-record.py overrule-amendment --file <feature.json> --at <instant>` adds
`overruled: true` to that entry alone, absent otherwise and legal on no other kind — and
`overruled / total` over `amendment` entries (`0/0` when none) is the trust KPI for builder-side
amendments, derived from the ledger, never recorded beside it. A successor's first act after
reading the handoff is a `succession` judgement — continue, downgrade or stop, from the feature's
cumulative spend and the handoff's `## Next` — reported in its first return; it does not ask.
When a reader or the orchestrator cannot classify — a finding's kind, a mission's
proportionality, whether a finding is a new class — it returns `awaiting_user` with exactly one
question and its own recommendation, and it never resolves the doubt by choosing the heavier
route (re-panel, re-cycle, `plan` over `patch`) by default. The overrule rate over `judgements[]`
is the trust KPI, read at five features. Origin: FEAT-59 SC-03, SC-20, SC-21, SC-22; BUG-1716;
FEAT-1714.

**Over:** in-flight rulings — the operator authorizing each cycle, each mission, each successor —
which is how FEAT-43 accumulated 13 operator contacts on one feature.

**Because:** a judgement the operator cannot audit is indistinguishable from an accident, and a
judgement the operator must ratify in flight was never delegated. The ledger makes delegation
verifiable after the fact: the operator reads each judgement and its reason in one line, overrules
from the return, and the overrule rate says whether the delegation was earned. The asking rule exists
because the alternative default is how the loop grew — every gate added under uncertainty was a
heavier route chosen so nobody had to decide — and the brief's measurement is what that cost: median
runs per feature from 10–16 to 40 with shipped diffs unchanged.

**Tradeoff accepted:** a judgement is recorded after it is made, so the ledger catches a wrong one
only after its cost is spent, and the KPI needs five features of volume before it says anything.
INV-40's three triggers are the ones that leave a trace in `feature.json`; a `finding_kind` or
`continue` judgement that was never recorded is caught by no invariant, only by the operator's
reading. Stated so nobody claims the ledger is complete by construction. DEC-226 is the precedent
this extends: one later, auditable ruling in place of repeated in-flight authorization — there for
rework rounds, here for a builder's amendment of its own task text.

**Record:** refs DEC-32, DEC-134, DEC-157, DEC-225, DEC-226, DEC-227, DEC-228, DEC-229.

## DEC-231 — One statement of done: `## Done when — by perspective` replaces Goal and REQ, and every SC discharges a perspective

**Chose:** a BRIEF states done once, as `## Done when — by perspective`: one `**<name>** —` line of
one to three sentences per perspective that has something to say — `operator`, `code maintainer`,
`end user`, `reader`, `orchestrator`; a perspective with nothing to say is omitted, never written as
"none". Every SC is tagged `- SC-NN (<perspective>):` and carries `verify: automated  evidence:
<kind>`, `verify: inspection` or `verify: uat`. There is no `## Goal` and no `## Requirements` or
`REQ-NN`; plan task `traces:` cite SC ids; the goal-check grades one result per perspective, once at
plan exit and once at validate exit, never per cycle. A handoff's `## Done when` cites at least one
`brief-perspective:PATH#<name>` authority, which resolves to that perspective's line. INV-38 refuses
a new by-perspective BRIEF with a perspective no SC discharges or an SC with no perspective; INV-41
refuses an SC whose text invokes `check-state.py` or `check-domain.py` with no feature-scoped
argument. Pre-existing BRIEFs are not graded. Origin: FEAT-59 SC-09, SC-10, SC-11, SC-12, SC-16.

**Over:** three statements — `## Goal` prose, `REQ-NN`, and SCs — with REQ coverage computed through
`traces:` and a goal-check run every cycle.

**Because:** three statements of done disagree, and each disagreement was a cycle. Five of BUG-285's
eight re-cycles were about document form, and its goal-check ran five times against a plan the fix
never followed. Three of FEAT-54's six review cycles FAILed on SC-04, a repository-wide
`check-state.py` assertion red on other features' debris — a criterion no feature can discharge. A
perspective is what a REQ was reaching for: the reader for whom the feature is done, in that reader's
voice, which a goal-check can grade and a handoff can point at. A REQ was an implementation-neutral
restatement of the SCs, and its coverage was computed from the same `traces:` the SCs now carry.

**Tradeoff accepted:** the perspective vocabulary is five names and a feature may need a sixth;
INV-38 grades declared against discharged, not the name, so a feature may declare one. The old shape
stays on disk ungraded, so two BRIEF shapes coexist in the record until the pre-FEAT-59 features
close. DEC-132 and DEC-133 are unchanged: pm still authors, from the grilling artifact, and signs the
perspective block with the SCs.

**Record:** refs DEC-132, DEC-133, DEC-215, DEC-228, DEC-230.

**Why an empty perspective is omitted (moved from `harness-brief` under FEAT-60).** A perspective with nothing to say is omitted rather than written as `none`, because an empty promise is still a promise the goal-check has to grade.

**Amended by the skills optimization pass (2026-09-18) — added a sibling check-state.py invariant
for `harness-brief`'s own "record the gap" rule, not changed INV-38 or INV-41's own logic.**
Triage row 98 measured that DEC-163's BRIEF-authoring surfacing ("pm ... must record, where the
user signs, what is therefore NOT proven") had no mechanical check, unlike its check-state.py and
init-interview siblings. `check-state.py` INV-49 now runs in the same by-perspective SC loop as
INV-38/41 (same scope: old-shape and abandoned BRIEFs are skipped) and flags an SC whose `verify:
automated` names an `evidence:` kind harness.json does not declare runnable (`cmd: null` or
`status: excluded`), or whose method is `manual`/spelled `MANUAL —`, when `## Verification gaps`
names no line for that SC — violation-class, matching INV-41's own posture. INV-38 and INV-41
themselves are unchanged.

## DEC-232 — Plan anchors are symbols — `path`, `path#symbol`, `{path, quote}` — a line number is refused at write, and a stale anchor at build is the builder's

**Chose:** a plan task's `files:` entry takes one of three forms — `path`, `path#symbol`, or
`{path: <p>, quote: <q>}` — and `plan_anchors.py` refuses the line-number form `path:NN` on every
write route (`apply`, `amend`), naming every offending entry with its task in one refusal.
`plan-merge.py check --file <plan> --root <checkout>` resolves every anchor, every `files:` path
against the layout gate, every `execution_agent` route and every `traces:` id; it writes nothing, and
it runs at plan exit before the panel is recorded. A stale anchor at build entry is re-resolved by
the builder and is not a FAIL. Origin: FEAT-59 SC-07.

**Over:** line-number anchors — the form `check-decision-anchors.py` already grades for rot in this
file — and a build-entry gate that fails a plan because `main` moved under it.

**Because:** a line number is true for exactly one commit, and a plan is signed on one commit and
built on another. FEAT-54's first build dispatch BLOCKED on five plan paths the layout gate forbids;
four goal-check cycles and three panel cycles read them and none noticed, and the first build spawn
found them. That is a resolution question, and DEC-177's rule applies: measure before relaying.
`check` measures it once at plan exit, so no reader is asked to find by reading what the script finds
by running. A stale anchor at build is not the plan's defect — `main` moved — and the builder is the
one persona positioned to see it and the one whose re-resolution costs nothing.

**Tradeoff accepted:** a symbol anchor is looser than a line: `path#symbol` names a definition, not a
statement inside it, and a `quote` breaks on a rewording as a line number did on an insertion.
Accepted because a broken quote is a builder's re-resolution, never a gate. `check` cannot see a
symbol renamed after plan exit; the builder's re-resolution is the second and last line.

**Record:** refs DEC-177, DEC-179, DEC-205, DEC-228, DEC-229.

**The field-citation evidence beside the path evidence (moved from `harness-spec-driven` under FEAT-60).** Two failure shapes, both measured on the pilot host's FEAT-03 where four citations were stale before the build began: line 41 of the feature's `feature.json` was cited four times for `parent: none`, the orchestrator rewrote that file every run, and line 41 became `squad: eng`; and "check-state.py exits 1" went stale the moment the user signed the approval — the signature itself changed the answer, so a claim is written as `observed exit 1 at <sha>, BRIEF pending` so a later reader can tell drift from falsification. A bare number is unfalsifiable and therefore unverifiable. Nothing false is asserted when either rots, which is exactly why neither gets caught: the claim survives while the pointer dies, and both are `verify:` inputs, so a rotted anchor sends a doer to the wrong place with a correct instruction.

## DEC-233 — OMP is the only Harness host; the Claude Code compatibility layer is removed

**Chose:** Harness runs under OMP alone. Every file, script, test and protocol that existed solely so
Claude Code could host the organization is deleted, not retained as an unsynced fallback. Origin:
the operator's direct ruling, 2026-09-17, after the DEC-202 port had landed and run.

**What is removed, by category (DEC-174: the category governs, not the enumeration).**

- *Generated adapters.* `.claude/agents/harness-*.md` and `.claude/commands/harness*.md`. Their only
  reader was Claude Code's discovery; `.omp/config.yml` disables the `claude` provider, so under OMP
  they were inert.
- *Generators.* `sync-agent-adapters.py`, `sync-command-adapters.py`, `merge-settings.py` and their
  tests. The `SPAWNS` constant in the agent generator — a second copy of every lead's `spawns:`
  frontmatter — goes with it; the frontmatter is the one copy. The generator's one non-adapter check,
  that a role's `thinking-level` matches its `model` alias (`@deep`→high, `@strong`→medium,
  `@standard`→medium, `@review`→high), moves into `check-omp-port.py`, which already owns the alias set.
- *Host hook wiring.* `.claude/settings.json` and `check-state.py`'s INV-9, which graded that file. The
  scripts it named stay: they are the policy `harness-hooks.ts` adapts to OMP events (DEC-202); the
  OMP wiring is graded by `check-omp-port.py`. INV-9 is retired; the number is never reused (DEC-205).
- *The `VERDICT: SUSPENDED` turn-end.* DEC-210 gave a parent with live children a legal nonterminal
  return because Claude Code could not block on a child. The branch in `validate-digest.py hook_mode`
  is reachable from OMP's `yield` path too, but it names a state a blocking host never produces: under
  DEC-204 a parent's `task` call holds in the host until its children are terminal, so a parent that
  yields with a live child is a defect, not a suspension. The branch, its `awaiting` list, its tests
  and its doctrine in `harness/SKILL.md`, `harness-team/SKILL.md` and `runtime-handoff.md` are
  deleted. Such a return is now refused at exit 2 by the held-child gate that already refuses a
  terminal verdict with a live child. Every lead carries one supervision protocol.
- *The quarantine write boundary.* DEC-210's orphan-writer refusal fired only where a live claim's
  runtime was not `omp` (`inflight_registry.orphan_write`). With one host that condition is
  unreachable, and it was measured returning `False` on every OMP write. `quarantine.py`, the orphan
  branches in `check-domain.py` and `plan-sign-gate.py`, `orphan_write`, `quarantine_rel`,
  `canonical_artifact`, `CLAIM_TTL_SECONDS`, the compatibility session filter in `_visible`, the
  `.harness/*/features/*/quarantine/**` shared glob, and the orchestrator's wake-time
  `quarantine.py list / adopt / discard` step are removed. A claim's `runtime` field stays with the one
  value `omp`; a claim carrying any other value, or none, is expired. `dispatch-guard.py` has no
  `claude` runtime default: a dispatch payload without `harness_runtime: omp` and a `supervisor_pid`
  is refused with the existing non-omp message. Its `subagent_type` / `prompt` aliases are deleted
  too; it reads only the native `agent` and `task` fields.
- *Leftover Claude arms (FEAT-2397).* `validate-digest.py`'s `stop_hook_active` pass-through (the
  yield adapter no longer sends the field), `harness_yaml`'s `CLAUDE_CODE_*` identity environment
  arms, the `CLAUDE_PROJECT_DIR` root fallback in CI and test helpers (now `HARNESS_PROJECT_DIR`
  only), and the template `.gitignore`'s Claude settings lines are deleted
  (FEAT-2397-omp-native-cleanup, .harness/harness/features/FEAT-2397-omp-native-cleanup/plan.yaml,
  decisions[id=D-04]).
- *Docs and doctrine.* `CLAUDE.md`'s adapter section; `README.md`'s adapter rows and "To change a
  role" procedure; `.harness/README.md`; `SPEC.md`'s `paths.agents`; the `team-config.yaml` comment
  naming `.claude/agents/**`; `harness-init`'s "Restart Claude Code" note; the `harness-pm` and
  `harness-security-reviewer` Expertise entries that instruct agents to sync or diff both twins.

**What is NOT removed.** `.claude/skills/` stays the authored tree with `.agents/skills` linking to
it. DEC-202 measured the reverse direction failing only against Claude Code's discovery contract,
which no longer applies, so flipping the link is now possible; it is a separate decision because every
`.claude/skills/harness/bin/` citation in tests, `inject-expertise.py` and `check-state.py`'s
`core.hooksPath` would move with it. `.claude/worktrees/` stays the sanctioned development location
(DEC-193). `.omp/agents/**` stays unowned by every agent. `disabledProviders: [claude]` stays in
`.omp/config.yml` and `check-omp-port.py` still asserts it.

**The retained internal Python ABI is a contract, not Claude hosting.** The OMP extension adapts
native events to the policy scripts through a payload whose spellings predate the port and stay on
purpose: the request label `hook_event_name` takes `PreToolUse`, `PostToolUse`, `SubagentStart` or
`SubagentStop`; `agent_type` names the persona; tool names are capitalized (`Write`, `Edit`,
`Bash`, `Task`); and a gate that decides policy may still answer with a `hookSpecificOutput`
policy-decision object where the shared parser reads one. These are extension-to-Python contracts
that OMP never sees and that no Claude Code process reads, and renaming them is a separate decision.
One response has left that shape: Expertise injection answers with context only, one
`{"context": ...}` object (DEC-64). The authored `.claude/skills/` and `.claude/worktrees/`
directories, a Claude Code user's optional `CLAUDE.md` reading and concrete Anthropic model IDs in
provider overlays are likewise retained and are not host wiring.

**Why now.** Two hosts cost more than the second host earned. Every lead preloaded two supervision
protocols; every agent-file change was two files plus a generator run; two gates and one validator
carried branches reachable only under a host nobody runs, and each was a separately tested surface.
The compatibility layer was the port's safety net. The port landed; the net is weight.

**Cost accepted.** Claude Code can no longer host a Harness team. A user launching `claude` in this
repository gets `AGENTS.md` via `CLAUDE.md` and the skills tree, and no `harness-*` agents. Re-adding a
host means re-adding an adapter generator, the same work DEC-202 did once. The one behaviour change
under OMP is the SUSPENDED refusal above, and it is stricter, never looser.

**Execution.** Direct main-session work in a `.claude/worktrees/` checkout, per DEC-174, as six
verified units on one branch: record; adapters and generators; INV-9; SUSPENDED; quarantine and
registry; close. Each unit ends with the unit suite, `check-omp-port.py`, `check-state.py` and the
decision-index diff green, and each behaviour change carries a test recorded failing before the unit
and passing after.

**Supersession, applied in the same commit (DEC-205).** DEC-202 loses its `.claude/agents` /
`settings.json` adapter bullet and its "Claude Code stays usable" paragraph. Its reverse-symlink
measurement is preserved here: the authored tree at `.agents/skills` with `.claude/skills` a symlink
was tried and failed only because Claude Code's discovery requires the real directory at its native
path. DEC-210 is deleted whole: both of its rulings were compatibility-host behaviour. DEC-199's and
DEC-227's references to the SUSPENDED turn-end and to the compatibility host are rewritten to point
here. DEC-204 and DEC-201 are unchanged.

## DEC-234 — The hook bootstrap prologue is copied in five gate scripts and stays copied; no shared helper can exist before it runs

**Chose:** `branch-create-gate.py`, `gh-close-gate.py`, `merge-gate.py`, `plan-sign-gate.py` and
`run-unit-tests.py` each carry the same prologue — strip untrusted `sys.path` entries, insert the
script's own bin directory, import `harness_boundary` under suppressed stderr, resolve the root,
refuse at exit 2 when none resolves. It is accepted duplication (FEAT-61 D-09), not debt: each copy
carries a comment naming the other four and this entry, and nothing enforces the comment's wording.
In the three narrow command gates — `branch-create-gate.py`, `gh-close-gate.py`, `plan-sign-gate.py`
— a standard-library applicability check on the payload command runs before the prologue, so an
unrelated command exits 0 without meeting it (DEC-100); `merge-gate.py` and `run-unit-tests.py`
run it first. The prologue itself is unchanged and stays copied.

**Why it cannot be shared.** The prologue is what puts the trusted bin path on `sys.path`. A helper
holding it would have to be imported from that path — the path the helper is supposed to establish.
`exec(open(...).read())` of a vendored file would remove the textual duplication at the cost of an
exec-at-import pattern the tree uses nowhere and a file every hook must locate before it has a root;
that is a second bootstrap, not the absence of one. The same reasoning covers the 21 simpler
`sys.path.insert(0, dirname(abspath(__file__)))` lines in importable modules: a one-line seam has no
seam beneath it.

**What the record does instead.** The cross-reference comment turns five silent twins into one
declared set, so a change to how a hook finds its root is a five-file edit made knowingly rather than a
four-file edit made by accident — the fail-open shape FEAT-61's review found in the checkout guard,
which did have a seam and now uses it (`harness_boundary.feature_artifact_checkout_mismatch`). The
smell-rule wave that follows FEAT-61 is explicitly not to add a near-duplicate detector that would
flag these five; they are the reference case for "duplication with no available seam".

**Execution.** Recorded in FEAT-61 T-05 alongside the two lock-in checks that wave adds
(a feature-station literal outside `factory_config.py`; a second repo-local
`spec_from_file_location` under `bin/`), neither of which touches the prologues.

---

## DEC-235 — Engineering craft enters the org as `harness-craft`: a generated per-seat index over leaves read at the seam

Twelve engineering principles from Lauren Tan's pstack (MIT, cursor/plugins, `skills/principle-*`)
stand as leaves under `harness-craft/references/`, re-homed onto existing machinery the way
DEC-149 re-homed Pocock's design vocabulary. Five more pstack principles were **not** imported
because harness already carries them with teeth (prove-it-works → rule 7 and the receipt gates;
fix-root-causes → `harness-systematic-debugging`; guard-the-context-window, never-block-on-the-human,
encode-lessons-in-structure → rules 5/11/13 and the handoff/expertise skills), and four were folded
into their harness homes rather than duplicated: reader load, boundary discipline and
exhaust-the-design-space into `harness-codebase-design`; the undefined-return test into
`harness-code-review`'s canonical absence/subject/mutant block. `laziness-protocol` and
`subtract-before-you-add` merged into one leaf, `delete-first`, because a harness dev meets both at
the same moment, a task dispatch.

**Shape, and the three choices in it.** (1) Leaves live in `references/`, not as flat
`harness-principle-*` skills: OMP puts every discovered skill's name and description into every
agent's system prompt, so twelve flat skills would tax all sixteen seats on every spawn, and
`references/` is already the "read at the seam, never preloaded" idiom (DEC-158). The cost is that
a leaf is not `skill://`-addressable; harness reads everything by path already. (2) The index in
`harness-craft/SKILL.md` is **generated** from each leaf's frontmatter (`description` is the
trigger, `seats` is who reads it) by `bin/gen-craft-index.py`, and
`tests/unit/test-gen-craft-index.py` fails on drift. pstack keeps three hand-maintained copies of
each trigger and they had already diverged; the index here has one source. (3) The index is
grouped **by seat**, not by concern as pstack groups it: one pstack agent wears every hat, a
harness persona wears one, so a dev reads the dev section and a reviewer reads the finding shapes.

**The citation contract.** A principle that shaped a decision is named in the artifact under
`## Principles applied` with the choice it changed, and only a leaf read this run may be cited.
Two citations are falsifiable by construction and the reviewer checks them: Build the Lever
without a script in the diff is not applied; a test kept under Test Behavior that passes when every
import returns nothing is not kept. The heading is an artifact convention, **not a digest key**
(INV-16: growing the digest is a decision, and no reviewer consumes it mechanically yet).

**Who preloads it.** The five engineering specialists, pm, code-reviewer and qa. The five
specialists also now preload `harness-codebase-design` (previously eng-lead and code-reviewer
only), since three folded principles landed there and the reader-load axes are write-time
guidance. **eng-lead does not preload it**: it uses the index at exactly two cued seams — writing
a dispatch (`harness-zero-micro-management` step 2) and the post-PASS architecture review
(`harness-codebase-design` § Applying it) — and reads it by path there, the same route as
`harness-systematic-debugging` (DEC-158 move 2). Preloading it put eng-lead at 5631 words against
the 5500 budget with `harness-team` already cut to its resident core; the seat that reads craft
least often per spawn is the one to pay per read. Budget after the wave is in
`check-skill-weight.py`'s output on the landing commit; the optimization pass that preceded this
(57.2k → 50.7k) is what made room.

---

## DEC-237 — Live digests are closed YieldTool objects; only the validator renders durable fenced YAML

**Chose:** a Harness agent's live return is the mapping passed as YieldTool `data`, with exactly
`VERDICT`, `DIGEST`, and `artifact` at the top level. A string, `null`, list, missing `data`, wrapper,
assistant message, or serialized YAML/JSON block is not another spelling of the contract. It is
refused as a retryable tool error, and the same job must yield a valid object to complete. There is
no parser, template-echo selection, last-message fallback, issue-1676 hollow-yield repair, alias, or
deprecation window.

**Canonical schemas and the 2026-09-29 build ruling.** The sixteen closed persona schemas under
`.claude/skills/harness/schemas/digest/`, plus their external shared definitions, are the one
structural authority for Python validation and provider projection. Declared live properties are
required except the backend development schema's optional non-negative integer `DIGEST.cycles_used`:
DEC-174 main-session-direct receipts use that schema, and new/changed direct-run attribution
requires the explicit count, including zero. Ordinary backend returns need not report a count.
`none` for an inapplicable scalar and `[]` for an empty list remain the absence sentinels; JSON
null is forbidden. Conditional required fields still carry their sentinel when inapplicable.
Minimal list-entry forms remain closed objects with their required keys present and undeclared
keys refused. This narrow optional property restores neither optional Markdown tiers nor loose
live-return parsing.

**Agent definitions own schema delivery (BUG-2565).** Each Harness agent definition carries
`structured: true` and an `output:` generated from its persona schema plus `common.json` by
`.claude/skills/harness/bin/gen-agent-output.py`, never hand-edited, and `check-omp-port.py` fails
on drift. Global `task.structured` stays at OMP's default (off), so the task tool exposes no
schema parameter: a dispatcher has nothing to supply, copy or be refused for, and the task hook
neither refuses nor revises one. The BUG-2305 exact-copy exception is gone with the refusal it
qualified. Agent frontmatter cannot set strict mode, so the yield hook is the barrier: a yield
with no data is refused whatever its type, and the validator gates every other yield. A schema
that cannot be projected fails generation and the port gate; there is no loose fallback.
Non-Harness dispatches retain their own contract.

**Yield owns live validation.** The hook passes YieldTool `data` directly to
`validate-digest.py --hook`. The validator applies the canonical schema and then the existing
semantic and cross-file rules: verdict gates, member roll-up, claims and live children, artifact
ownership, task receipts, review pins and code grade, suite evidence and repository state. Invalid
shape or semantics refuses the tool call with the actionable violations; it does not inspect
assistant text or synthesize a replacement result. Since BUG-2565 a validator that cannot run
refuses the yield, never passes it: the refusal names the failure, says the object was not checked
and the fault is Harness's, and tells the child to yield the same object once more and then stop.

**Only the validator renders a durable digest.** A lead first writes its human assessment to an
existing regular `digest.md`. The hook binds its runtime child and parent ids to its exact feature,
checkout and sole open registered squad run. After live validation, `validate-digest.py` accepts only
that run's bound artifact under the lead's writable grants. It rejects another run, squad, feature
or checkout, traversal, a missing target, symlinks in any path component, a non-regular file, or a
read/write failure. The same opened file descriptor compares and appends deterministic fenced YAML.
An identical final mapping writes nothing; a correction only extends bytes. Agents never author
that fence. DEC-208's append-only ruling remains unchanged.

**Historical reads are deliberately weaker and read-only.** The sole `digest_record.py` reader
accepts a strict JSON object receipt, or scans a durable record from the end for its last safely
loaded YAML-labelled or unlabelled fenced mapping. Consumers use those structured keys without
retroactive live-persona validation, rewriting bytes or selecting by a `VERDICT` token.
Historical prose is never a live return. Authorized `record-cycle-evidence` and `record-refusal`
metadata binds unchanged original bytes and exact runs; it never appends a fake accepted fence.
For a newly refused close of an open run, only the validator's deliberate contract-refusal
status 65 authorizes `BLOCKED` refusal provenance. A crash, usage error, missing/unreadable
artifact or other exit cannot; a run already closed `BLOCKED` takes provenance only through
`record-refusal`.
Durable refusal is saved before later station, judgement and spend stages; its provenance in
`feature.json` distinguishes that evidenced execution completion from an accepted return (the
INV-15/INV-46 sweeps are retired, DEC-263). Live YieldTool objects, member
roll-up, signatures, budgets and validator-owned accepted fences remain unchanged.

**The deletion gate was live.** Removing the text and null-repair paths required a fresh,
credentialled OMP job to receive an error for explicit null and then complete the same job with a
valid object under the injected strict schema. Unit and integration tests cannot satisfy that host
settlement gate. A failed live run blocks the cutover and requires a design amendment; it cannot be
waived by a green local suite. The 2026-10-04 live probe observed native OMP's retryable schema-bound
terminal rejection after optional null was normalized to absence, then a conforming object completed
the same child. The receipt and sanitized transcript identify the invoked runtime and exercised sources.

**Host boundary and scope.** This digest path is OMP-native. Claude Code has no supported
YieldTool-object digest path here; DEC-233 already removed its compatibility adapters, and this
decision does not restore a `SubagentStop` or last-assistant-message route. Broader
provider-neutral hook wording and `AGENTS.md` policy are outside this feature and remain a separate
decision.

**Number allocation.** The fetched `origin/main` record ended at DEC-235. DEC-236 is allocated by
FEAT-1896. DEC-237 through DEC-548 appeared only on `feat/FEAT-46-decision-standard`, a stale,
divergent branch dated 2026-09-04 with no pull request. By the operator's 2026-09-29 ruling that
branch is not an allocation and must renumber against main if revived, so DEC-237 is the next
unallocated number. Any other allocation would have required amending the signed plan rather than
silently renumbering this decision.

**Record:** FEAT-1928. Refs: DEC-29, DEC-30, DEC-121, DEC-126, DEC-156, DEC-174, DEC-202, DEC-205,
DEC-208, DEC-233.
## DEC-238 — Run evidence is local and has a reader or no home: ship keeps no run evidence, the post-merge sweep and a pre-signature abandon remove it, and a checkout at a pin is disposable

A feature's `runs/<id>/` is a local working file (DEC-263), read while the feature is in flight
and by its distill, never at a shipped pin. It is the bulk of what a feature carries (FEAT-53's
`runs/` was 380 WebPs, 49 MB, riding on its successor's branch for a week after the feature was
abandoned; the branches around it held 64 trace ZIPs, 616 MB of `.git`). Cleanup is therefore a
function of the landed record, applied through one routine, `bin/working_files.py`, by the command
that finds the record durable, never by hand:

- **Abandon and the post-merge sweep remove the working files.** Before signature, once its reason
  comments and closes landed on GitHub, `gh-sync.py abandon --yes` removes the feature's `notes/`,
  `runs/`, `observations/`, `scratch/` and its claimed project notes and then deletes the worktree
  through `feature-worktree.py discard` (DEC-262); a failed cleanup keeps the worktree and names
  what was removed and the discard to run (exit 4). After signature abandon commits `abandoned` on
  the feature branch and removes nothing; once that merges, the post-merge sweep removes them, as
  it does for a shipped feature. The check-state sweep that graded an abandoned feature's leftover
  runs is retired (DEC-263).
- **Ship keeps no run evidence.** None is committed, so nothing is pruned at ship. The distill
  reads the local working files before `finalize` (DEC-262); once the merge lands and
  `gh-sync.py ship` has posted the ship review, the post-merge sweep removes them through
  `feature-worktree.py clean` before it removes the worktree. `gh-sync.py skip-distill` and
  `feature-worktree.py clean` remove a landed feature's files the sweep did not. The ship-time
  pruning script is deleted. Trace ZIPs are never committed at all; the gate reads them from disk.
- **A checkout at a pin is disposable and keyed to one reader.** A validator that needs the tree
  at `review_sha` takes it from `pinned-checkout.py add --feature --run-id --persona --sha`, under
  `.claude/worktrees/.pins/<FEAT>--<run-id>--<persona>/`, and removes it on return. The key is all
  three parts because one validate run dispatches five readers at once and run ids repeat across
  features; a bare run id let the first reader home delete a sibling's live tree.
  `worktree_terminal.classify` skips the pins root (a pin is not a feature worktree, so INV-29
  never reports it) and the control-plane post-merge sweep removes pins older than a day. A
  fleet repository has no hook: there, `remove` on return is the only cleanup.
- **Prototypes never install.** A prototype under `.harness/**` is served with a toolchain the
  repository already has; `.harness/**/node_modules/` is ignored and the post-merge sweep removes
  any that appears.

Refs: #1994 #1995 #1996 #1997; DEC-193 (worktree shape), DEC-203 (abandon's backlog rule),
DEC-156 (validate runs are the review record).

## DEC-250 — Product-repository write authority is exact OMP lineage bound to a validated fleet member

**Chose:** a factory dispatch may mutate one product repository only when one live claim matches the
tuple `(feature, agent_type, child agent id, immediate parent agent id, repository)`. The repository
comes from two trusted lookups: dispatch preflight validates the required `HARNESS-REPOSITORY:
owner/repo` assignment header against the repository-tier feature artifact and the canonical fleet,
and stores the normalized fleet segment on the dispatch receipt; the write guards classify each
target through DEC-189's shared two-base resolver, which reports the same segment for the selected
product base and for that product's control-plane segment `.harness/<segment>/` in the Harness
base: checkout membership is not segment membership. A wildcard domain grant is necessary but no
longer sufficient for Write or Edit. Every detectable Bash target receives the same repository
decision right after classification, ahead of the worktree and cache-noise carve-outs and the
existing product/outside-root continuation, so a worktree- or cache-shaped path that resolves into
a product is still that product's write. Authorization's unique-unbound fallback never selects a
repository receipt; those bind only at run start, so a released child cannot take a sibling's
receipt.

**The host supplies lineage; text supplies no authority.** Lineage is BUG-1898's run-start claim:
OMP's `ctx.agent` supplies the child and immediate-parent ids (DEC-204, DEC-218), and the run-start
step binds the child's id to the unique receipt its parent's dispatch left. The receipt carries the
repository, so binding the run carries it too. A run that bound no repository receipt holds a claim
without a repository and cannot write any product. Prompt prose, caller-authored payload fields,
environment variables, task names, and task-result details cannot create or change repository
authority; dispatch preflight refuses task input that authors runtime-lineage fields. A nested
dispatch gets its own receipt and run-start claim; it never inherits or forwards its parent's
repository authority.

**One fail-closed decision is shared by both guards.** `inflight_registry.repository_binding`
requires one exact live claim. Missing identity or claim, a child id held by another active
dispatch, parent or repository mismatch, stale or released claims, an unreadable registry, and
multiple exact claims each produce a distinct denial state and exit 2 without exposing registry
paths or claim ids. Two same-persona siblings may share one parent and repository because their
child ids and claims remain distinct. Repeated writes by one valid child remain valid. Release
tombstones a repository-bound claim, so a write racing its release is refused as released; no
cached guard verdict survives release.

**Scope is factory-only.** A missing fleet keeps the pre-existing non-factory behavior. Harness-base
self-development, scratch targets, the main-session exemption, `check-domain.py --resolve`, and the
Write/Edit zero-target refusal are unchanged. The Bash guard retains DEC-151's dev-ops recovery
exemption and DEC-193's product-domain pass-through; only exact repository ownership is now required
before that pass-through. A fleet entry is not a credential: it is the allowlisted locator against
which host-authenticated runtime lineage is checked.

**Why a bearer token was rejected.** The OMP task path persists revised task input and makes
assignment text visible to the child. A capability carried in the prompt, payload, environment, task
name, or result would therefore be copyable and forwardable. Runtime lineage is already available at
the mutation callback and cannot be rewritten by the child, so binding it to the dispatch receipt is
both narrower and simpler than inventing secret transport.

**Evidence and execution.** Deterministic integration cases cover two products, same-persona
siblings, repeated valid writes, cross-product and wrong-parent attempts, a run with no repository
receipt, every named fail-closed state, release revocation, and non-disclosure. The lineage was
proven live once, at FEAT-495; no standing live probe exists. BUG-1898's locally-run lifecycle
probe was retired by the operator, and #2000 had already retired Harness's own runtime pin and
lineage probe once upstream OMP shipped `ctx.agent`. This
enforcement-layer change was executed directly in a feature worktree under DEC-174.

Lineage: DEC-174, DEC-179, DEC-189, DEC-193, DEC-204, DEC-218, and DEC-233.

## DEC-251 — Governed OMP file-tool inputs are relative to the assigned feature worktree

**Chose:** a governed OMP agent's `read` of a relative path (for example docs/example.md, lines
20 to 40) executes against that path under its feature worktree, not the parent's checkout. The adapter silently
roots relative file-tool inputs through the existing `tool_call` revised-input channel before
file-domain policy. Origins: #1016 and #1570. This is an adapter change, not a change to OMP.

**Seven tools, six path-bearing interfaces.** `read`, `grep`, `glob`, `write` and `ast_grep`
use `path`; `ast_edit` uses `paths: string[]`, with each string array entry treated as a
semicolon-separated path list. It does not take a singular `path`, and absent `paths` is
not invented. `edit` instead rewrites hashline section headers `[filename#ABCD]` and `MV`
destinations, including quoted destinations; hashes, patch body rows and other input stay
unchanged. This corrects the signed task's singular-field description to the actual OMP
interface recorded by T-01. Since #2028, `ast_edit` is in the hook mutation set (`write`,
`edit`, `ast_edit`, `bash`): it needs run authorization, and each `paths` entry, rooted, is
judged pre and post by the same per-target decision as write and edit, BUG-2003's URI rule
included. A directory or glob entry is judged as given and refused when it falls outside the
agent's domain.

**The predicate is lexical, entry by entry.** The adapter trims surrounding whitespace and
removes a surrounding double-quote pair for classification. A nonempty, nonblank target is
relative only when `node:path.isAbsolute` is false, its first character is not `~`, and it
has no leading `[A-Za-z][A-Za-z0-9+.-]*://` scheme. It prefixes the root without normalizing
the remaining text. Explicit absolute, leading-tilde and scheme destinations, blank strings
and empty/whitespace-only list entries remain byte-for-byte unchanged. Semicolon separator
order, quoting, surrounding whitespace and tool selectors (line ranges, archive members,
SQLite queries and glob text) survive. Only omitted/undefined/null `path` defaults to the
root, and only for `grep`, `glob` and `ast_grep`; required arguments on other tools are never
invented. Calls with nothing to root require no rewrite lookup. There is no existence probe,
symlink remapping, new traversal restriction or absolute-path relocation.

**The claim selects the feature; the existing resolver selects the root.** After claim
readiness and existing mutation authorization, `registerHarnessHooks` calls
`inflight_registry.py feature-root` with the governed run's `HARNESS-FEATURE` identity and
runner checkout root. Discovery remains `harness_boundary.worktree_for_feature`, including
short-name prefix matching and ambiguity refusal. Dispatch checkout prose, environment
overrides and tool input cannot select or authorize a destination (DEC-250). No matching
worktree returns the runner checkout and leaves input unchanged. Ambiguity, resolver refusal
or error, and unusable output refuse by name: `feature-root refused`, `feature-root could
not run`, or `feature-root gave no single absolute root`, under the common
`Harness could not place this call in <feature>'s checkout` prefix. No fallback is invented.

**Caching is permitted, not required.** T-01 caches only a validated successful answer:
exactly one nonblank absolute root from the resolver. Its adapter-local key is runtime agent
id, feature and runner checkout root; run start and run end clear it. This confines authority
to one governed run and isolates sibling runs, feature identities, roots and runner instances.
Failures and inferred roots are never cached. A successful no-match answer may be cached,
but still causes no rewriting. Cache hits cannot bypass readiness or existing mutation
authorization, which are checked on every applicable call, or turn resolver refusals into a
fallback.

**Execution and guards agree.** The pre-write domain gate receives the rewritten ordinary
file targets, and the host executes that same revised input. Post-write checks for `write`
and `edit` reapply the idempotent transformation whether OMP returns original or revised
input, so pre, execution and post judge the same files. Existing refusals remain in force.
BUG-2003's downstream URI classification is unchanged: write/edit permit only `agent://`
and exactly `xd://report_issue`; other schemes and device destinations retain their named
pre/post refusals. An allowed URI never exempts another target in a mixed edit, including
an `MV` destination.

**Why not advisories or another resolver?** Per-call reminders would add noise while leaving
the tool executing against the wrong checkout. Silent revised input fixes the destination
itself. A new TypeScript worktree-discovery implementation would duplicate the existing
resolver's prefix and ambiguity rules and create a second authority; the adapter delegates
instead. Successful rewriting adds no tool-result advisory or notification.

**Boundaries and evidence.** Main-session and non-governed calls retain their inputs and
default-path behavior. Bash command, cwd and existing environment revision are unchanged,
with no feature-root rewrite lookup. OMP itself and Claude Code hosting are unchanged:
DEC-233 still makes OMP the only Harness host; no Claude adapter is restored. Under DEC-174,
T-01's enforcement code and tests were main-session-direct; this decision and index are
documentation only, and any new gate change requires a main-session-direct plan amendment.
Implementation: `.omp/extensions/harness-hooks.ts`, `registerHarnessHooks` and its rooting
helpers. Preserved evidence: BUG-1016's T-01 main-session receipts note, commit
`10f38a42`, and `tests/unit/omp-hooks.test.ts`'s OMP task lifecycle adapter cases. SC-07
requires inspection of the decision, index, implementation and tests at pinned `review_sha`;
the read-only index verification proves index consistency only, not adapter behavior.

Lineage: DEC-174, DEC-250 and DEC-233.

## DEC-252 — A shipped feature is checked for nothing

**Chose:** `check-state` performs no check on a feature that has shipped. A feature has shipped when
its own `plan.yaml` reads `done` and the default branch's snapshot of the same `plan.yaml` reads
`done` too: the remote-tracking default branch when it resolves, else the local one, and both when
both resolve (DEC-262). Each read takes exactly one column-zero `status:` line, never the strict
plan loader. A shipped feature leaves the audit's subject list where the list is built, so
none of its files is read up front and no per-feature row runs for it. `--feature X` for a shipped X
prints one note saying so and exits 0. Operator ruling, 2026-11-08 (#2206, FEAT-2206).

**Why.** Every check exists to keep work in flight honest; once a feature ships its record is
history, and re-grading history only produces findings nobody acts on. The concrete failure:
`prune-run-evidence.py`, since deleted, removed run digests at ship (DEC-238) while INV-7 kept re-verifying the
hash-bound cycle evidence those digests carried (DEC-157), so pruning a shipped feature turned
`main` red. The check guarded a budget that stops mattering the moment the feature ships.

**Why one line of text, not a parse.** A shipped plan never changes, but the parser and the plan
schema do. Deciding "shipped" through the strict loader would let a later tightening make a shipped
plan unreadable and drag the feature back into the audit. One line read leniently cannot be
invalidated that way. It fails closed: no plan, unreadable bytes, no such line, two of them, or a
status nested under another key all read as not shipped, and that feature keeps every check.

**Three comparisons still read shipped records, as data only.** INV-24 (two features claiming one
issue), INV-29 (a worktree outliving its terminal feature) and INV-52 (two landed features claiming
one branch) compare live work against history, so shipped records still feed them. A shipped record
is never graded on its own: INV-24 reads a shipped `factory` block for its usable claims and reports
nothing about the block itself.

**INV-28 and INV-30 are retired.** Both checked only shipped features: a recorded pull request
number, which nothing records since DEC-262, and a closed milestone, which `gh-sync.py ship` closes. The numbers stay retired
(DEC-205).

**What this gave up, and what the PR window keeps.** A feature at `done` that has not shipped is in
the PR window and keeps every check a feature at `review` gets (DEC-262). No handoff note is
demanded anywhere: INV-17 is retired, `finalize` and ship read the validate PASS from
`feature.json` (DEC-263), and the validate seam is recorded there and by the validator's digest.
And the strict loader no longer reports a shipped plan that stopped parsing.

**Unchanged:** `abandoned` has no check since INV-51 retired (DEC-263);
host, repository and layout checks never concerned a feature.

Lineage: DEC-157, DEC-174, DEC-200, DEC-203, DEC-205 and DEC-238.

## DEC-253 — Members apply their own Expertise in the feature worktree; receipts replay before serialized merge

**Chose:** every persona applies only its own accepted Expertise ops through caller-bound
`expertise_apply` under a distill dispatch, into `<HARNESS_FEATURE_TREE_ROOT>`, never the
control plane or global tier. All 16 retain `Write` and existing own-file grants. Leads keep no
`Bash` or `Edit`; reviewers keep no `Edit` or shell writes. This adds no direct file-tool denial.
The host binds persona, feature, live child/parent lineage and destination rather than accepting
identity/path authority from arguments. It wraps `expertise-merge.py member-ops`, not a second writer.

**Authority changes, supplied mechanisms do not.** DEC-199 supplies `harness_merge` locking and
atomic replacement; DEC-219 supplies section/id base-snapshot add/replace/drop semantics.
Both entries remain unchanged, as do DEC-18's capability limits and DEC-145's distillation timing
and member judgment. This decision governs their changed application route explicitly.
DEC-86's false write-less claim is struck under DEC-188; DEC-69's application clause,
DEC-87, DEC-106, DEC-125 and DEC-151 are corrected in place under DEC-205.
The missing-create diagnosis and conclusion that the scribe route has no reason to exist survive.

**Applied reports, not a pending queue.** Each accepted batch persists exact ops, originals,
before/after hashes, stable batch identity and runtime lineage in feature-local
`notes/expertise-receipt-<sha256-runtime-id>.json`, a local working file never committed and
deleted by the post-merge cleanup (DEC-263).
Mixed `expertise_update` items require `persona` and have no `state`; low-level ops still exclude
persona. The member reports only its applied ops; its lead reads each receipt and actual file,
preserves exact active mixed-persona consolidation and returns PASS absent a real refusal.
The orchestrator confirms, never applies another persona's or lead's ops. Missing, fabricated,
unreceipted or file-inconsistent evidence refuses live yield and replay/merge, and durable close
verifies against the default branch as the local repository records it.
Unreceipted content hidden by deliberately moving default-branch refs (`git update-ref`,
`git branch -f`, `git symbolic-ref`) is a stated close-time boundary, refused at
`merge-gate.py merge-distill` against the live remote; hardening is tracked in #2251.

**Reconcile while the worktree is live.** Fetch/rebase current main, reconstruct touched files
from that exact base through `expertise-merge.py replay`, check Expertise, and commit/push the
reconstructed Expertise and `feature.json`'s closed distill ledger before merge, never a receipt.
The replay reads this feature's local receipts.
Identical adds are preserved; different-text add collisions receive the first free positive
numeric id for their prefix/section, padded to at least two digits, with later references from
that runtime caller remapped. Repeated replay does not duplicate learning. Independent callers'
same-entry replace/drop, changed-main originals and cap overflow refuse without changing the
refused file. The lead returns exact persona/run/destination/section/id/batch evidence to the
original member for re-judgment or curation, never substitutes its own or main's judgment.

**Authorized replacement selects active replay, not rewritten history.** The same original persona
under trusted distill lineage, including a re-dispatched child with verified parentage, may submit
a replacement batch with exact earlier active batch identities in `supersedes` and a current-main
base. Reconstruction omits those whole batches and retains other active batches before applying
the replacement, including an explicitly judged empty withdrawal. Only successful authorized
replacement selects new active batches; historical receipts remain immutable in the feature's
local `notes/`.
Missing, cross-persona/feature/destination, cyclic or ambiguous supersession refuses. Receipt/file
integrity remains required at close, against the default branch as the local repository records it,
and replay; this is neither an independent ledger nor a queue.

**Serialize checks through merge.** Changed Expertise paths identify distill candidates; raw
git/gh distill merges refuse. `merge-gate.py merge-distill` holds one owner-root `harness_merge`
lock across fresh main/head checks, replay/check-expertise validation and synchronous internal
gh merge. Stale base/head, unknown changed paths or absent replay evidence refuse. It reuses
DEC-220's existing owner/binding/mirror-receipt predicate before that internal subprocess,
including wrong-repository, missing and recovery-required receipt refusals: the subprocess is not
a second host-hook event. Serialization covers Harness-controlled distill merges, not arbitrary
external main writers; ordinary non-distill merge behavior is unchanged.

**Verification limit:** no TypeScript typecheck is configured (`cmd: null`, unresolved); no
typecheck success is claimed. Executable host and boundary evidence belongs to the implementation
tasks, not this documentation ruling.

## DEC-254 — New drafts declare five-field decision dispositions; bounded draft checks and pinned pm grades prove the promised edits

**Chose:** every future writer-created plan, including a one-task `patch`, declares
`decisions_affected:` as a list. `[]` explicitly claims that no existing decision is affected; it
is not an omission exemption. Each row has exactly five fields:

| Field | Contract |
|---|---|
| `dec` | A `DEC-NN` identifier for the existing decision. |
| `disposition` | `keep`, `amend` or `strike`. |
| `clause` | Nonempty verbatim source text from that decision's own section. |
| `successor` | The string `none` for keep; a `D-NN` in this plan's `decisions:` or an indexed `DEC-NN` for amend/strike. |
| `reason` | One nonempty line explaining the disposition. |

**One record, existing machinery.** `harness_yaml.validate_plan_doc` validates the block's shape
when present; absence remains legal in the shared loader so legacy plans stay readable. Existing
`plan-merge.py` writers preserve the typed rows without a parallel write route. Its existing
`check` verb requires the block on eligible pending drafts, resolves each `dec` in the product
segment's DECISIONS-INDEX.md, rejects keep/amend of an already STRUCK entry (case-insensitively),
and finds `clause` as an exact substring within the named heading's section, up to the next
same-level or shallower heading. No whitespace or markdown normalization or neighboring-section
quote substitutes for the declared text. An amend/strike successor resolves to this plan's
decision id or an indexed DEC; a new D choice need not already be indexed. Each
amend/strike also needs a task whose normalized `files:` anchor owns that segment's DECISIONS.md.
The single-file owner is the remediation task, not a sixth row field or a D id in `traces:`.
Authority comes from the existing segment/root identity: Harness uses
`.harness/harness/docs/DECISIONS.md` and its index under `--root`; served products use their
central segment documents, never an unrelated decision corpus. Row failures name their list
index and DEC and retain the existing nonzero check result and unrelated anchor/route/trace checks.

**Creation, not signature, determines the era.** New-plan creation stamps `drafted_at` once from
the writer's UTC clock. Callers cannot supply it on creation or insert, rewrite, backdate,
forward-date or null it later through set-key or apply/merge; an unchanged existing stamp may be
preserved. Apart from one case, ordinary edits never stamp an undated legacy plan and never change
an existing stamp. The case (BUG-2582): when `apply` or `add-tasks` converts a station-only record
(`station_only: true`, empty `tasks:`, a non-finished station) into a task-bearing plan, that
conversion is plan creation — the writer drops `station_only`, seeds `approval: {status: pending}`
when absent and stamps `drafted_at` from its own clock when absent.
This decision adds the per-project `decision_dispositions_era_start` key in `harness.json`: a
timezone-qualified UTC activation instant. The drafting requirement applies when approval is
pending, the station is nonterminal, and the writer stamp is at or after activation, including
the exact boundary. New-install templates use `null`, meaning every newly stamped draft is in
scope; under the version-3 schema an absent key defaults to `null` as well (DEC-256), so omission
no longer preserves pre-adoption behavior. The eligible-draft path diagnoses malformed
non-null draft instants or configured era instants rather than treating them as exemptions.
Pre-activation stamped drafts and pre-writer undated plans are grandfathered without backfill;
approved and terminal history skip this new drafting rule because the quoted pre-change clause
may rightly disappear after signature. Neither signature date, mtime nor feature start substitutes
for creation provenance.

**Script versus judgment.** The plan team's scope reader independently searches touched surfaces
and their governing decisions, challenges omissions and unjustified empty lists, and applies
DEC-188: strike a flat contradiction; amend a merely dated, narrowed or partly overtaken ruling
unless the operator expressly authorizes a softer strike. The script handles resolvable defects,
not semantic completeness or strike justification. A patch carries the same block and check but
gains no pre-build panel. Canonical authoring and scope instructions live in
`.claude/skills/harness/teams/plan.yaml`; the patch contract is in
`.claude/skills/harness/references/patch-lane.md`.

**Landing is a separate falsifiable outcome.** At validate, canonical `harness-pm` Mode 2
(`.omp/agents/harness-pm.md`) grades every amend/strike row individually from DECISIONS.md as
committed at the supplied `review_sha`, never the mutable working tree; keep rows are skipped.
Existing `sc_status` rows carry `id` naming the DEC, `verdict: met | not_met | partial`,
`method: inspection`, and evidence naming the pin, decision-file path and pinned line. Multiple
clauses of one DEC retain plan-row identity in the durable research note. Clause, successor and
reason define what must land: amend means the intended current text replaced the clause; strike
means a strike record, or deletion justified by its named successor with citations repointed under
DEC-188/205. Merely mentioning the DEC or passing a suite proves neither. Missing/partial landing
fails goal-check; `.omp/agents/harness-validator-lead.md` routes it as `must_fix` to the named
DECISIONS.md-owning task. No owner is a plan/scope defect, not success.

**Tradeoff accepted:** forward-only declarations leave old undated work untouched and cannot prove
their own completeness. Human scope judgment and pm's pinned landing inspection remain necessary.
No general stale-decision detector, propagation check, reciprocal-link check, new validate script
or digest field is added. DEC-205's current-truth rewrite rule and sole decision-file anchor-rot
check remain intact: the new mechanical rule grades plans, not general decision freshness.

**Record:** amends DEC-188's human-only enforcement assertion. Refs: DEC-73, DEC-174, DEC-179,
DEC-182, DEC-188, DEC-205, DEC-227, DEC-228, DEC-229, DEC-232.

## DEC-255 — An unconditional qa PASS is verified against QA's own runner receipts, never by running the suite again

**Chose:** issue #919's check on a qa return claiming `VERDICT: PASS` with `suite: pass` and
`matrix_ok: true` reads the runner receipts QA recorded for its validator-lead run. It no longer
starts another whole-suite run per claimed kind inside `validate-digest.py`. That rerun, its
`RUN_UNIT_TESTS_BIN` seam and its pooled-output parser are deleted, with no fallback rerun. QA
running the matrix it is required to run is unchanged; the validator running it a second time is
what is removed.

**One receipt per claimed kind, written by the production runner.** Each satisfied claimed
active `unit` or `integration` kind needs `<feature dir>/runs/<run-id>/qa/manifest-<kind>.json`,
written from QA's managed checkout by
`python3 <checkout>/.claude/skills/harness/bin/run-unit-tests.py --kind <kind> --shard 1/1 --manifest <absolute feature-tree run dir>/qa/manifest-<kind>.json`.
The receipt's schema is `run-unit-tests.py`'s `_write_manifest`, and what makes it valid is
`check-integration-shards.py`'s `evidence_defects`; this entry does not copy their field lists.
Expected files come from that script's `discover_expected` at the receipt's tested commit —
git, never the receipt's own selection, HEAD or the working tree — the same implementation CI's
integration aggregation runs. Coverage must be exact and every exit zero. A claim naming no
satisfied unit or integration kind (`kinds: []`, or only unsupported kinds) is refused; an empty
claim never defaults to every kind. An excluded kind needs no receipt.

**Where to look comes from runtime identity, never from the digest.** The payload's exact
feature, QA's own live claim, its dispatching parent's live `harness-validator-lead` claim in the
same checkout, that lead's single open registered run, and the registered feature's `review_sha`
(a dispatch `HARNESS-REVIEW-PIN` must agree with it) choose the one file read. A digest
`artifact`, a receipt's own fields and an environment override never do. An unconditional qa
PASS is therefore accepted only from QA dispatched by a live validator lead with exactly one open
registered run: QA runs under the validate or fix team.

**Which commit counts.**

- **Validate run:** the receipt's `tested_commit` is `review_sha`, or a descendant whose every
  intervening commit touches only the feature's own directory. Merges count against each parent
  and renames on both sides, and a code change later reverted is still a change.
- **Fix run:** the registered run id has the shape `fix-c<N>-validator` and the dispatch-forwarded
  `harness_mission` is `fix`. Both must be present and agree, and neither is ever read from the
  digest, a receipt or anything the lead writes. `tested_commit` must equal the trusted
  checkout's own `git rev-parse HEAD` and descend from `review_sha`, and the working tree must be
  clean outside the feature's own directory: no tracked modification and no untracked, unignored
  file anywhere else. Dirt inside that directory is expected, because the live run record and
  notes sit there during the run, and it cannot change what the suite ran at HEAD. Code changes
  are allowed, because that fixed tip becomes the next pin. QA records the fix run's receipts at
  that tip, in the fix run's own `runs/<fix-run-id>/qa/`.

Coverage, exit, all-pass and empty-claim rules are the same in both.

**Invalid evidence refuses and names its repair.** A missing, symlinked, unreadable, malformed,
red, incomplete or stale receipt, or an identity that does not resolve, refuses the PASS at exit
2. The refusal names every problem file and prints the exact production command for each failing
kind. QA repairs by running that command; it never hand-edits a receipt green, and the validator
never falls back to a run of its own. An unexpected failure of the hook itself is still DEC-100's
visibly unavailable outcome, not a verdict.

**Receipts stay in the local run record.** QA writes each `runs/<run-id>/qa/manifest-<kind>.json`
into its run directory, a local working file never committed (DEC-263), and an accepted PASS is
checked at yield against it. QA's write grant is that path only:
`.harness/*/features/*/runs/*/qa/manifest-*.json` (the template's `.harness/features/...`), never a
run log, `state.yaml`, `digest.md` or another persona's artifact.

**Tradeoff accepted:** this trusts recorded execution checked against git. It does not resist a
deliberately fabricated complete receipt. PR CI, which runs the whole suite on the PR, is
unchanged and is the deliberate backstop against forgery. Nothing force-adds a receipt: an
accepted PASS is checked at yield against the local receipt, which cleanup later removes, so no
receipt is retained after the feature's working files go.

**Open question:** `validate-digest.py`'s `_head_is_pin_error` still requires a code reviewer's
reviewed head to equal the recorded pin, so a fix run's `code` step re-verifying the fixed tip is
refused. Receipt verification alone does not make a fix run pass end to end (#2356).

**Record:** new ruling (FEAT-2337 D-02). DEC-174 kept the change main-session-direct, and
DEC-234's copied prologues are untouched. Refs: DEC-100, DEC-127, DEC-174, DEC-187, DEC-205,
DEC-208, DEC-218, DEC-234, DEC-237.

## DEC-256 — harness.json is one validated version-3 contract

**Chose:** `.claude/skills/harness/bin/config-schemas/harness.json` (Draft 2020-12) is the sole
shape and default contract for `harness.json` version 3 and holds its default values and closed
vocabularies. The three runtime copies of a vocabulary (board stations, review policies, issue-type
override keys) are pinned to it by a drift test. Eight signed choices:

- **One loader (D-01).** Every ordinary Python config read goes through
  `artifact_accessors.load_harness_json(path | text, context)`: strict decode, the schema's defaults
  for absent keys, then validation. A missing or invalid file raises `ArtifactAccessError` naming
  the source; no reader keeps a private interpretation, and none disables its policy on a bad file.
- **Defaults only where absent (D-02).** Absent optional configuration takes the schema's template
  defaults, never live Harness project values; absent `schema_version` means 3 and absent
  `decision_dispositions_era_start` means `null`. A present invalid or legacy shape is refused,
  never repaired.
- **Closed shapes (D-03).** Structural keys, change types, matrix conditions, registered kind names
  and kind statuses are closed sets. A present kind, board or matrix record must be complete, and
  `github.sync: true` or a non-null board requires a pinned `github.repo`. Underscore-prefixed prose
  stays unchecked except the operational `_matrix_provenance`.
- **Two strict readers, no switch (D-04).** `load_harness_json` keeps its path/text/context API and
  `ArtifactAccessError`. Non-config JSON artifacts, and the raw inputs a repair or report must read
  before they can validate, use the strict `load_json_mapping`; the config loader has no permissive
  mode.
- **Explicit upgrade; recognize before refusing (D-05).** Version 2 becomes 3 only through
  `upgrade-config.py` (`--config-only` for a product checkout): a kind without `status` becomes
  `active` with a non-empty `cmd` and `unresolved` with a null one, project values are preserved,
  and the candidate validates before the atomic replacement. Bash gates recognize their governed
  command before loading config, and refuse a matched command on a missing or invalid file before
  consulting sync.
- **One fixture builder (D-06).** `tests/harness_config_support.py` builds every test config,
  TypeScript included through builder-generated fixtures; each superseded reader-specific test is
  disposed. Measured from the merge-base with main, the pre-existing affected test files shrink on
  net, and every new contract test, helper and fixture is enumerated with its line price.
- **Kaya by PR (D-07).** Kaya's configuration migrates through a validated payload in a dedicated PR
  to `mruangutai/kaya` main, landing only on the operator's review and explicit merge authorization.
- **The one lenient host read (D-08).** DEC-198's TypeScript `resolveBudgetNumber` fallback remains
  for advisory budgets only; Python advisory readers still refuse an invalid file. Implementation
  stays main-session-direct (DEC-174).

**Over:** each reader's private reading of `harness.json` — a missing file read as sync off, a
malformed era as an exemption, an absent budget as inactive counting, a broken board as a vacuous
INV-26 — and a permissive flag on the loader for callers that wanted less.

**Because:** one portable contract replaces duplicated reader checks and silent policy
disablement. New optional keys must not demand fleet-wide edits, but omission must not disguise an
invalid present structure. Typos become mechanical errors without treating prose as config, and
conditional requirements are signed rather than inferred. Non-config callers stay strict without
inheriting config defaults. Recognizing a governed command before reading config keeps repair,
report and unrelated commands reachable without an allowlist. Central validation earns the deletion
of duplicated tests, not a larger parallel suite. QA's `test_kinds` and `test_matrix` are the
reviewed code repository's contract at its review pin (below); every other `product_config`
consumer still reads a product's default branch.

**Tradeoff accepted:** a version-2 or hand-edited file now stops every reader until it is repaired
or upgraded. The hooks need an importable `jsonschema`; a gate or the post-merge sweep that hardens
its import path restores the interpreter's own path after its first-party imports so a user-site
installation still resolves. D-06's total-negative gate was replaced by pre-existing-negative plus
the enumerated price of new coverage: new central-contract coverage was mispredicted as free at plan
time. INV-13 is retired, because the loader now enforces what it checked: an absent `github` block
takes the default and sync without a pinned repo is invalid.

**QA review-pin exception (FEAT-2398, #2398).** Two choices, signed by Mike Ruangutai on
2026-11-23, amend where QA policy is read and how a misconfigured kind is enforced:

- **One pinned path (D-01).** `validate-digest.py` and qa read `test_kinds` and `test_matrix` only
  from `git show <review commit>:.harness/harness.json` in the reviewed repository: a feature bound
  by `factory.repo` reviews that registered fleet repository's code checkout, and an unbound Harness
  feature the repository holding it. `review_sha` and a trusted dispatch pin must name one commit
  there. A missing pin, binding, checkout or blob, or an invalid config, refuses by name every
  return that reports a kind, has started work or asserts the matrix met at PASS; a kind-free
  BLOCKED or ESCALATE still stands, because that is how qa stops to say the pin is missing.
- **Three gates (D-02).** Every reported kind is checked against its status under every verdict;
  an omitted `always` kind that is `unresolved`, or `active` with no `cmd`, refuses under every
  verdict whatever `matrix_ok` says; the full satisfied `always` floor binds only `PASS` with
  `matrix_ok: true`. `when:` applicability stays qa's judgment (DEC-212).

**Rejected:** the planning tree's config (it describes Harness, not the product under review); a
remote default branch's QA policy (it can disagree with the commit being reviewed); a separate
current-tree compatibility path for Harness features (a dirty tree could rewrite its own gate);
evaluating or unconditionally requiring every `when:` kind (the validator cannot read a diff's
intent); and a blanket non-PASS presence floor (it would make an early BLOCKED fabricate states for
kinds nobody ran).

**Tradeoff accepted:** the unified path is a compatibility break — a Harness feature with no review
pin, or a working-tree-only config edit, no longer governs QA, and existing validator fixtures
migrated to real commits and pins. The narrowed non-PASS rule leaves an early BLOCKED or FAIL free to
omit a runnable kind that has not run yet; such an omission is neither a skip nor coverage.

**Record:** FEAT-2297 (#2297); D-01 to D-08 approved by Mike Ruangutai on 2026-11-22, and the D-06
measurement amended under his delegation to the plan's advisor. Amends DEC-221 (offline advisory
reads) and DEC-254 (an absent era key). Retires INV-13 (DEC-138's mirror-limbo check). Refs:
DEC-138, DEC-174, DEC-187, DEC-198, DEC-212, DEC-217.

## DEC-257 — Retained run evidence is tracked like any artifact; only run UI is ephemeral

**Strike record under DEC-188:** struck because run records are now local working files, never
tracked, which flatly contradicts this entry's ruling that every run file except `ui/` is tracked
material. DEC-263 is the named successor; its consequences for `merge-gate.py merge-distill` and
`feature-worktree.py remove` are restated in DEC-263. The removed wording remains recoverable in
git history.

## DEC-258 — A governed lead's dispatch binds to its own runtime placement or is refused; the scope-reader route keys on that placement

**Chose:** two rules in `dispatch-guard.py`.

*Rule 1 (#2542).* A dispatcher in `LEADS` whose payload carries `harness_agent_id` is placed only
by its own runtime claim: `find_run_claim`, persona-matched. `_dispatcher_placement` runs once per
dispatch, after the direct-orchestration refusal and before any other preflight and before any
claim. Five denial states are each an exit-2 lineage refusal naming its cause token, the runtime
id, a remedy specific to that cause and the `find-run` inspect command:
- structured unreadable (`unreadable`): repair the registry in place, never delete it; an ok
  claim that names no feature (null or empty) is a malformed record, refused as unreadable too;
- an escaped `UnreadableRegistry` or `OSError` (`registry-error`): repair the named registry, or,
  when the exception names no file, reproduce it with `find-run` before repairing anything;
- `not-found`: re-dispatch the lead so its run start reclaims;
- `ambiguous`: the operator identifies the surplus claim per registry root with `list --root`
  and releases only it, in its own registry, with `--root`, never by persona; the guard never
  chooses;
- ok with a persona mismatch (`persona-mismatch`): a live claim of uncertain ownership is left
  alone; the work is re-dispatched from a correctly claimed lead run, or the operator releases a
  confirmed-stale claim in its own registry.

None of the five is ever the declared feature, and none is ever the unavailable outcome. An
unreadable registry is left as found. Unchanged: Main, non-lead dispatchers with or without
`harness_agent_id`, and a lead payload without `harness_agent_id` keep the declared-feature path.
The host already refuses an id-less governed nested Task (DEC-218), so the guard does not duplicate
that refusal.

*Rule 2 (#2532).* The `harness-product-lead` → `harness-code-reviewer` scope-reader rule in
`_mission_scope` holds unless that trusted placement resolves to the lead's one open registered
`distill-*` run, matched by `registered_destination` and `DISTILL_RUN_RE`. The route and the distill
preflight consume one dispatch-local answer, `_placed_distill_feature`, read once, so the exemption
and its enforcement cannot see different run state. A distill-placed start then flows into the
unchanged distill preflight, which enforces marker, feature and tree root. A distill-placed lead
declaring `plan` is still refused, so no relabeling works in either direction.

**Over:**
- the unavailable outcome for these states;
- the silent declared-feature fallback, which is the defect;
- an exemption keyed on the declared mission or any child-supplied field;
- a run-id or phase-field plan detector, since run records carry no phase;
- panel existence as the discriminator;
- reordering `_start_preflight` and `_distill_preflight`;
- reading the registered run separately for the route and for the preflight;
- relaxing `find_run_claim`'s any-unreadable strictness, which backs `release_run` and markerless
  revival.

**Because:**
- The measured base behaviour in FEAT-2542's characterization note: all seven failed-placement
  fixtures claimed, and the FEAT-2489 product distill dispatch was refused without consulting
  placement.
- The hook lets a governed lead dispatch only from a ready, claimed run, so a failed placement is
  an anomaly with no backstop.
- DEC-100's own text: a refusal outranks it.
- DEC-204: a run recovers its feature only from the one live claim bound to its exact runtime id,
  and release is exact.
- DEC-218: cannot-read is never no-claims.
- DEC-250: text supplies no authority.

**Tradeoff accepted:**
- A corrupt registry or a lost claim now stops that lead's dispatches until the operator repairs
  it.
- The escaped state is reachable only by fault injection, proven through a copied bin tree.
- Main and non-lead dispatches keep the claim step's DEC-218 treat-as-empty recovery.

**Record:** FEAT-2542 (#2542, #2532); D-01 and D-02 signed by Mike Ruangutai (delegated to
fable-advisor) on 2026-11-26. It amends none of DEC-100, DEC-174, DEC-204, DEC-214, DEC-218,
DEC-228, DEC-250 or DEC-253:
- DEC-214's `HARNESS-FEATURE-TREE-ROOT` prerequisite is enforced unchanged on a distill-placed
  child;
- DEC-253's registered-distill dispatch prerequisite is restored for a product distill, while its
  caller-bound apply and raw `Write` grants are unchanged.

Executed main-session-direct under DEC-174. Refs: DEC-100, DEC-174, DEC-204, DEC-214, DEC-218,
DEC-228, DEC-250, DEC-253.

## DEC-259 — A long file splits into a thin entry over its twin package, modules named by what they read; review enforces it, no lint

**Chose:** a long file splits where its functions' reads diverge, in the same change. The entry
keeps its name and path and only parses and dispatches. The code moves into one twin package named
for the entry, never flat siblings sharing a prefix. Modules are named for what their functions
read, never by subject or by kind. Each domain has one home. A split moves code without changing
it, migrates every caller in the same change and leaves no re-export shim. Size is judged in
review, never capped.

The rule has three homes:
- `harness-codebase-design`'s `## Layout — where a split lands`, language-neutral and binding in
  every repository Harness builds, with its review findings in that skill's `## Applying it` for
  eng-lead architecture review and code-reviewer stage two;
- `.claude/skills/harness/bin/LAYOUT.md`, the Harness Python mechanics: a hyphenated entry, an
  underscore package with an empty `__init__.py`, an entry that puts its own directory on
  `sys.path` and imports what it dispatches, flat modules serving one package moving into it, and
  cross-cutting ones such as `harness_boundary.py` staying flat;
- `AGENTS.md`, whose project map row locates `LAYOUT.md` and whose pathless Conventions bullet
  sends the main session to the skill before it writes code.

**Over:**
- a lint, length cap or ratchet: there is no evidence the prose fails, and FEAT-69 ruled
  prose first;
- flat prefixed siblings in the `check_state_*` style, and `utils`, `helpers` or `common` modules;
- the rule in `harness-digest-dev`, which is the dev return contract (DEC-126), not a writing
  rule;
- the rule only in `AGENTS.md`, which specialists never load; the main session loads no
  autoloaded skill, so it needs the `AGENTS.md` pointer as well;
- a size column in `LAYOUT.md`, since sizes rot and read as a target;
- a script catalogue in `LAYOUT.md`, since every script's docstring already says what it does.

**Because:**
- FEAT-69 (`d8b139de`, #1981) split `check-state.py` into `check_state/`, and FEAT-70
  (`a98451c5`, #1990) split `plan-merge.py` into `plan_merge/`, in this shape. FEAT-2581 (#2581)
  moved the `feature.json` domain into `feature_record/` and removed the last re-export,
  `plan-merge.py`'s `signed_task_hash`, by loading `plan_merge.approval` by name in
  `check_state/ctx.py` `_load_hash_module` (#2569).
- The convention's only full record was the FEAT-69 grilling note
  (`.harness/notes/grilling-long-file-check-state-package-2026-09-28.md`, readable with
  `git show d8b139de:<path>`). FEAT-71 (`a41f7cfc`) removed it, which left delete-first's one
  split bullet as the only written rule.
- `harness-codebase-design` is in the `autoloadSkills` frontmatter of every specialist that writes
  code and of eng-lead and code-reviewer, so a rule written there reaches each of them in every
  repository. DEC-149 brought the skill in, and DEC-235 keeps craft leaves unpreloaded.

**Tradeoff accepted:**
- Enforcement is a reviewer reading a diff; nothing mechanical catches a deviation.
- Test-code layout is not covered, and harness-qa does not load the skill.

**Record:** FEAT-2557 (#2557), plan decision D-01, signed by Mike Ruangutai on 2026-11-27.
Executed main-session-direct under the operator's INV-32 ruling. Refs: DEC-149, DEC-158, DEC-202,
DEC-205, DEC-235.

**Amended by #2699 (2026-11-28) — a shared domain gets one package with no entry.** The "Chose"
paragraph above names only one package shape: the twin of an entry. Code that one domain needs and
many entries use had no home under it, so five flat modules (`factory_gh.py`, `gh_cost_log.py`,
`gh_issues.py`, `gh_issue_types.py` and `gh_board.py`) stayed flat with a shared prefix, the
shape this entry rejects. When several modules serve one domain that many entries use, they now live
in one package named for the domain, with an empty `__init__.py` and no entry; `github/` is the
first. A cross-cutting module that stands alone, such as `harness_boundary.py`, still stays flat.
`LAYOUT.md` carries the mechanics. `gh_cost_log.py` did not move: its recorder had been off since
#676 (2026-11-22), so #2699 deleted it and its test instead. That deletion is the one behaviour
change in #2699: `try_gh` no longer wraps each call in a cost measurement, and
`HARNESS_GH_COST_LOG` no longer does anything. The other rules of this entry are unchanged: modules are named
for what they read, each domain has one home, code moves without changes, and every caller moves in
the same change with no re-export shim.

## DEC-260 — The practicality rule: every reader finding states its exposure, and a contrived finding no worse than today never gates

**Chose:** every reader finding carries `exposure`, recorded before it is rated. The digest
finding schema (`schemas/digest/common.json` `$defs.finding`) requires it, and `plan.yaml` panel
rows carry it.

- **The record (D-01).** `exposure` is a mapping of `trigger` (`routine`, `plausible` or
  `contrived`: how often its cause occurs in real use), `vs_today` (`regression` or `no_worse`:
  the consequence compared with the status quo) and `control` (`harness`, `chance`, `user` or
  `adversary`: who controls the trigger). The string `unrated` is legal only in a product-lead or
  validator-lead digest, where it transcribes a non-harness reader that gave none, and it is never
  discounted. The code, security and UI reviewers and the eng lead state their own.
- **The discount (D-02).** A finding is discounted when it is `contrived`, `no_worse` and not
  `adversary`-controlled. A discounted finding is at most `med`, DEC-31's non-gating band, so it
  never gates. `validate-digest.py` refuses one rated above `med`, and refuses a `must_fix` entry
  that names it by normalized summary or by a PF id prefix of at least eight hex characters. The
  predicate and the non-gating set live once, in `bin/panel_findings.py`.
- **The adversary exception.** An adversary-controlled trigger at a real trust boundary (external
  input, credentials, a gate meant to refuse) is not discounted by likelihood, because the
  attacker chooses the timing.
- **Lead triage (D-03; amends DEC-206).** The validator lead and the product lead apply the rule
  at collation, before routing. Each may lower a discounted finding to at most `med` or drop it,
  with a one-line reason naming the reader's severity, and never raise one. A remedy that touches
  signed text reaches the operator only if its finding survives the triage. In the plan team the
  lead lowers rather than drops, so the panel row exists.
- **Forward only (D-04).** What is validated enforces it: live yields and the run being closed. No
  era marker exists, and INV-15 never re-validates a historical digest against the live schema.
- **The panel row (D-05).** `exposure` is an optional key of a `plan.yaml` panel row, so legacy
  rows stay legal. `plan-merge.py record-panel` requires it on every row it newly writes and
  refuses a discounted finding above `med`.
- **The verdict (D-06; amends DEC-123).** A discounted finding never decides a verdict.
  `validate-digest.py` refuses a `severity_max` of high or critical that only discounted findings
  support. It also refuses a code, security or UI review FAIL whose every finding is discounted,
  with `must_fix` empty, a non-gating `severity_max` and no failed code grade. In DEC-123's
  plan-team carve-out, an open row discounted at a non-gating severity does not deny relief,
  provided the team digest carries a current finding with that id, discounted at a non-gating
  severity too, and the team's `must_fix` is empty; a stale discounted row never stands in for a
  re-rated or omitted finding.
- **Tests.** Tests target the code's plausible inputs. Adversarial and malformed-input tests
  belong only where input crosses a trust boundary (`harness-tdd-enforcement` and the QA
  guidance).

**Over:**
- reading a missing exposure as unrated-and-gating for every persona, which lets a reviewer skip
  the three questions at no cost;
- free-text trigger prose, which nothing mechanical can read;
- a structured `must_fix` of finding references, which changes every persona's `must_fix` and the
  validator lead's non-finding entries;
- a `low` ceiling, which makes an honest unlikely-but-real `med` unreportable at its true size;
- leaving the product lead unamended, which gives `record-panel`'s refusal of a discounted gating
  fable-advisor finding no lawful remedy;
- an era key or a digest `schema_version` bump, which defends a re-grade no reader performs;
- `exposure` required in the panel row shape, which reddens every live plan with a panel;
- letting a lead outrank a member verdict after its own triage, which DEC-123 refuses.

**Because:** #2622 measured the cost of rating by mechanism alone. BUG-2565's fix rounds 2–4 took
about 60 of 113 rework minutes chasing exotic YAML fed to a generator that only ever reads the
agent files Harness writes itself. BUG-2566 E-01 was rated high by one reader and med by another,
though its outcome was the pre-feature behaviour, never a bypass, and the operator judged it not
worth documenting.

**Tradeoff accepted:** a reader can misstate exposure, and only the lead's triage and the
operator's reading catch it. Eval is excluded, so the outcome (fewer contrived findings reaching
the operator) is unmeasured.

**Record:** FEAT-2622-practicality-rule (#2622), plan decisions D-01 to D-06, signed by the
operator on 2026-11-28. Executed main-session-direct (DEC-174). Amends DEC-206 and DEC-123. Refs:
DEC-31, DEC-123, DEC-174, DEC-206, DEC-228, DEC-230, DEC-237.

## DEC-261 — Verification output is scratch; only a local summary is kept

**Chose:** raw verification output is scratch: runner logs, measurement stores, divergence
ledgers, generated receipts, receipt scripts and captured stdout/stderr. It is written under the
feature's git-ignored `scratch/` (`.harness/<segment>/features/<id>/scratch/`), never committed,
and removed with the feature's other local working files (DEC-263). A feature keeps one short
summary per check in its local notes or receipts, also never committed (DEC-263): what ran, at
which commit, the verdict, the counts and any operator rulings.
PR CI is the independent proof that tests pass at merge. `runs/` records and QA manifests
(`runs/<id>/qa/manifest-*.json`) are local working files under DEC-263, never committed.

**Over:**
- committing it at the pin: nothing reuses it after its one verification;
- CI artifacts: still storage for data nobody reads;
- pasting logs into review notes: a review states the result, not the output.

**Because:** this output is read by one verification and never again. FEAT-2581's raw proof was
2.8 MB of a 3.4 MB feature directory; FEAT-2488 committed five QA notes of about 1 MB each. The
repository and the disk grew with data that has no reader.

**Tradeoff accepted:** a later reader cannot re-derive a verdict. The summary, and any operator
ruling it records on a divergence, is local and goes with the working files at cleanup; after
that only CI's run remains. What has already been committed stays in history.

**Record:** operator ruling, 2026-11-28. Refs: DEC-238, DEC-252, DEC-255, DEC-257, DEC-263.

## DEC-262 — Ship writes the feature's final records on its branch before the merge; shipped is derived from the default branch

**Chose:**
- **D-01, shipped is derived.** A feature has shipped when its own `plan.yaml` reads `done` and the
  default branch's snapshot of the same `plan.yaml` reads `done` too: the remote-tracking default
  branch when it resolves, else the local one, and both when both resolve. Each read takes one
  column-zero `status:` line (`bin/shipped.py`). There is no new station.
- **D-02, the pull request number is no longer recorded.** Nothing writes or reads `feature.json`
  `pr`; post-merge `gh-sync.py ship`, run by the sweep, is GitHub-only, writes no file, and refuses
  a feature that has not shipped. The clean-clone station PR is gone.
- **D-03, the final records are written on the branch.** `gh-sync.py finalize` records `done` and
  commits `plan.yaml`, `feature.json` and `backlog-issues.json` on the feature branch before the
  pull request. It refuses a detached HEAD, the default branch, a branch other than the one
  `feature.json` records, a station other than `review` or `done`, and a missing validate handoff.
- **D-04, distillation rides the one PR.** The feature-close distill runs in the feature worktree
  after the operator's ship instruction and before `finalize`.
- **D-05, the PR window.** A feature at `done` that has not shipped keeps every check a feature at
  `review` gets, and INV-17 owes `notes/handoff-validate.md` there.
- **The ship sequence.** Prune run evidence, `backlog` for each accepted residual, distill, commit
  the feature directory, `finalize`, push and open the one PR, merge (the user's call, through
  `merge-gate.py merge-distill` when Expertise changed), then `git pull` fires the sweep, which ships
  and removes the worktree.
- **D-06, one terminal outcome besides shipping.** `rejected`, `gh-sync.py reject`, INV-44, the
  `reject` judgement kind and the orchestrator's `rejected` return are deleted; `abandoned` is the one
  terminal outcome besides shipping. Abandon gains `--superseded-by`. Under `--yes` it runs only on
  the feature's own branch, the one `feature.json` records, refusing elsewhere before any GitHub
  write. With no Build-entry receipt, before signature, it refuses before any GitHub write when it
  would post no reason comment, when the discard target is not exactly its own checkout on the
  recorded branch, and on uncommitted or untracked work unless `--discard-uncommitted` is given; it
  then makes its GitHub writes and, only when every reason comment and close landed, deletes exactly
  that worktree and branch through `feature-worktree.py discard`, GitHub being the record. With a
  receipt it commits `abandoned` and the `runs/` prune on the branch, the pull request is restricted
  to the feature directory by a procedure step no gate enforces, and the merge and the sweep land and
  remove it. A ticket found wrong at intake is an `awaiting_user` question recommending abandon with
  `--superseded-by` and `--close-sources`, the main session first recording `feature.json`'s
  `branch` as the intake worktree's branch, then writing a station-only `plan.yaml` naming the
  ticket when none exists.

**Over:**
- A `shipped` station and a seventh board column — the operator rejected vocabulary plus a column
  on every repository and in every `harness.json`.
- Making `feature-worktree.py remove` tolerate the divergence (#2627, superseded).
- Keeping the clean-clone station PR (#1986).
- Reading directory presence or the tree at HEAD as landed: a PR merge-ref checkout tracks the
  feature before the merge, and a feature's records can land before its work ships.
- Recording the pull request number on the branch after the PR opens: it needs a second post-open
  commit whose silent failure leaves the merged record incomplete, for a field nothing reads.
- Keeping `rejected` as a second terminal outcome: it was never used, and its only distinct
  behaviour was the successor link.
- Committing a pre-signature abandon on its branch: DEC-220's receipt gate keeps such a branch from
  ever merging.
- Running abandon from any checkout: its record then never reached the default branch and its
  worktree was never removed.

**Because:** two writers made the worktree and `main` differ on every ship, which cost a clean
clone, a second PR and a manual sync on BUG-2565, BUG-2566 and FEAT-2581 (2026-11-27/28; #2643,
#2627, #2454), and abandon left its record uncommitted wherever it ran.

**Unchanged:** `done` is the final stored station; the six board columns and every `harness.json`
`github.board.stations`; ship as the sole writer of the `Done` card station (DEC-203); best-effort
GitHub writes (DEC-138, DEC-146); abandon's prune with its station after signature (DEC-238); the
shared Build-entry receipt predicate, so INV-37, merge-gate and the sweep refuse a record with no
receipt exactly as before (DEC-220); who writes Expertise and how (DEC-145, DEC-253); retained run
evidence (DEC-257); the 45 shipped features need no migration; `abandoned` keeps its check (INV-51).

**Record:** FEAT-2643 (#2643), plan decisions D-01 to D-06, signed by the operator; executed
main-session-direct under DEC-174. Refs: DEC-138, DEC-145, DEC-153, DEC-174, DEC-188, DEC-200,
DEC-203, DEC-205, DEC-220, DEC-230, DEC-238, DEC-252, DEC-253, DEC-257.

## DEC-263 — Feature working files are local: notes, runs and observations are never committed

**Chose:**

A feature's `notes/` (prototypes, mockups and screenshots included), all of `runs/`,
`observations/` and `scratch/` (raw verification output, DEC-261), and every project note under
`.harness/notes/`, are local working files. Five directory rules in `.gitignore` and
`templates/gitignore.snippet` ignore them, the tracked copies were untracked with `git rm --cached`
and history is never rewritten, and a committed guard test refuses any tracked one. The committed
feature record is `feature.json`, `plan.yaml` and `BRIEF.md`.

check-state retires INV-8, INV-12, INV-15, INV-16, INV-17, INV-18, INV-36, INV-43, INV-46, INV-47
and INV-51, and INV-40 clause (c); the numbers are never reused (DEC-205). INV-7 keeps only the
cycle arithmetic. The read-side evidence helpers in `feature_record/evidence.py` go with them.

No working file gets a committed home. Answers, UAT results, ship briefings, prototypes, research,
debug and review notes, handoffs, receipts and run records stay local. `feature-record.py`
`--decision`, `--evidence` and `--digest` keep their write-time checks and record path and sha256
as provenance of a file not retained after cleanup.

Expertise receipts stay at `notes/expertise-receipt-<sha>.json` as local working files.
`expertise-merge.py` reads every receipt in the feature's local notes with no base-tree exclusion,
`merge-gate.py merge-distill` replays them unchanged, and already-applied state is main's merged
Expertise plus the receipts' deletion by the post-merge cleanup. Distill runs stay registered in
`feature.json` `runs`: the distill, which runs before `finalize` (DEC-262 D-04), commits the
reconstructed Expertise files and `feature.json` on the feature branch, staged only after every
distill run is closed, while run directories, receipts and observation logs stay local and are read
at runtime by validate-digest and dispatch-guard.

One module, `bin/working_files.py`, owns cleanup and its path contract. It removes the feature
directory's `notes/`, `runs/`, `observations/` and `scratch/` recursively, unlinks each project
note listed in `feature.json` `project_notes`, refuses before removing anything when a listed note
is a directory or the `.harness/notes` parent is a symlink or resolves elsewhere, and never follows
a symlink.
Every caller runs it only once the record it closes is committed, so an uncommitted or refused
write leaves every file in place. The post-merge sweep runs it through `feature-worktree.py clean`
after `gh-sync.py ship` has run for a shipped feature (ship's ship-review note is the last read of a
working file) or for a landed `abandoned` record, and before it removes the worktree.
`gh-sync.py abandon --yes` runs it before signature, once every required GitHub write landed and
before it discards the worktree; `gh-sync.py skip-distill` after it commits the declined distill.
`feature-worktree.py clean` authorises itself from committed bytes on the default branch only:
`done` or `abandoned`, read as `bin/shipped.py` derives shipped (every default-branch ref that
exists, looked up by its exact name, must resolve and read it; a ref that exists but is dangling
or fails to read refuses, and only a ref with no exact entry is absent). A commit on the feature
branch never authorises it, so a post-signature abandon that never merges keeps its working files
until the operator deletes them. It reads the project-note claims from that same committed
record, and never reads a working tree, HEAD or the index for either. No terminal command
deletes before the merge:
`finalize` and a post-signature abandon commit their record on the feature branch and remove
nothing, and `merge-gate.py merge-distill` removes nothing, because ship reads the ship-review
note after it. A cleanup that fails names what was removed and the command that finishes the job
and never asks for the terminal command again: abandon and skip-distill exit 4, the abandon's
discard command printed with its authorised force flag and shell-quoted, and the sweep keeps the
worktree.

DEC-262 holds with these differences. `finalize` refuses a feature whose `feature.json` records no
validator PASS in place of a missing validate handoff, and nothing owes `notes/handoff-validate.md`
at `done`: INV-17 is retired and the handoff is a local working file no gate reads. The ship
sequence prunes no run evidence and commits the feature's record files, not the whole feature
directory, and the sweep ships, then cleans the feature's working files, then removes the
worktree. A pre-signature abandon removes the working files once its GitHub writes land and
before `feature-worktree.py discard`; a post-signature abandon commits `abandoned` with no `runs/`
prune, and only once the merge lands it does the sweep clean its working files and remove the
worktree; until then they stay. Of
what DEC-262 leaves unchanged, abandon's prune after signature (DEC-238), retained run evidence
(DEC-257) and the `abandoned` check (INV-51) no longer hold: nothing prunes or commits `runs/`,
DEC-257 is struck and INV-51 is retired.

`gh-sync.py skip-distill <feature-dir> --reason-file <path> [--yes]` records a declined distill and
then cleans. It reads the landed record in the owner checkout, refuses unless the feature has
shipped (DEC-262 D-01), appends one `feature.json` judgement of the seventh kind, `distill`,
decision `declined` (unless one is recorded), commits that `feature.json` alone without pushing,
and only then runs `feature-worktree.py clean --yes`. It runs before gh-sync's GitHub config and
auth preflight, so it never becomes a silent SKIP. A distill the operator declines during the ship
sequence is recorded as the same judgement through `feature-record.py judgement` before `finalize`
commits `feature.json`.

`feature.json` gains `project_notes`, a list of `.harness/notes/<name>` paths written only by
`feature-record.py project-note`; the orchestrator records the grilling artifact and every other
`.harness/notes/` path its dispatch hands it at its first cycle. Cleanup deletes only listed
project notes, never one no feature claimed.

`gh-sync.py finalize` and `gh-sync.py ship` read their validation precondition from `feature.json`:
each refuses, before any write, a feature with no validator-squad validate or fix run recorded
PASS unless every task is main-session-direct.

`feature-worktree.py remove` refuses, exit 4, while the feature directory holds any untracked file
under `notes/`, `runs/`, `observations/` or `scratch/`, naming each directory with its file count
and the clean command; the post-merge sweep therefore cleans before it removes, and keeps a
worktree whose cleanup failed. `bash-write-guard.py` refuses an unforced native
`git worktree remove` on the same condition, naming the same directories and counts and pointing
to `feature-worktree.py remove` (ruling E4).

BUG-2451, FEAT-2557, BUG-2565, BUG-2566 and FEAT-2581, shipped with no distill commit, are declined
with no preservation step: after this merges, `gh-sync.py skip-distill --yes` records each one's
committed `distill` `declined` judgement on main's new code.

harness.json `seam_era_start` stays declared in the schema, the template and this repository's
harness.json, unread once INV-43 retires, so no onboarded harness.json fails DEC-256's closed
schema.

**Over:** committing working files; rewriting history; committing receipts to a tracked path
outside `notes/`; keeping the retired invariants as local-only check-state rows, red in CI by
construction; deleting ship's precondition outright, which reopens BUG-1129.

**Because:** main gained 5,376 objects from 2026-10-08 to a55453f38d, about half of them notes and
runs, with Kaya prototype PNGs alone 12 MiB; deleting later never shrinks history. The operator
ruled notes exist only for distill and Expertise.

**Tradeoff accepted:** answers, rulings, receipts, UAT results and validate run records are not
retained after cleanup. Pulling the merged main deletes the untracked copies from every checkout's
disk; each stays readable through `git show` at an older sha. An in-flight branch still tracking
its working files must untrack them before merging. A feature's working files stay until its
record lands on the default branch, and a merged feature whose sweep kept them stays until the
sweep or a clean runs.

**Record:** FEAT-2641 (#2641); strikes DEC-257; amends DEC-44, DEC-46, DEC-130, DEC-131, DEC-150,
DEC-154, DEC-156, DEC-157, DEC-159, DEC-160, DEC-191, DEC-203, DEC-208, DEC-215, DEC-230, DEC-237,
DEC-238, DEC-252, DEC-253, DEC-255 and DEC-262. Integrated with FEAT-2643 (DEC-262) at merge:
the working-file cleanup moved from the terminal verbs to the post-merge sweep once records land
there. Refs: DEC-174, DEC-188, DEC-205, DEC-256.
