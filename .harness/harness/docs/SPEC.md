# Harness — Specification

> **What this is.** The harness as designed: what it is, present tense. No history, no rejected
> alternatives, no build steps. Rationale lives in [DECISIONS.md](DECISIONS.md); sequencing,
> migration and spikes live in [BUILD.md](BUILD.md).
>
> **Provenance.** Extracted 2026-07-26 from the design plan
> `~/.claude/plans/i-want-to-remove-tingly-dongarra.md` (1007 lines). That file is retained
> unmodified as the historical record. **This file is authoritative.**
>
> **How to use this file: load a section, not the file.** At ~28k tokens whole, and ~1.2k per section
> on average, reading it end-to-end to change one thing is waste. Use the index below.
>
> An earlier header claimed the property that mattered was being "short enough to re-read entirely
> after each change." **That was retracted**: the target was arbitrary, and a discipline built on it
> failed — ten statements went stale before an audit caught them. The checker that replaced it is
> itself struck (DEC-188); a decision the tree contradicts is now struck rather than marked, so
> nothing survives to go stale.

---

## Index — load only what you need

Line numbers drift; section numbers do not. Grep for `## <n>.` to jump.

| Looking for | § | Cost |
|---|---|---|
| `.harness/` file layout, the question round-trip, state-consistency matrix, writer ownership, commit policy | **2** | 1.3k |
| The 16-agent org, `team-config.yaml` manifest, `consult-when` routing, team conventions (Supabase/Astryx), the fleet — how a repository reaches the harness, the roster table | **3** | 2.5k |
| Agent frontmatter (what OMP parses, and what to avoid), tool grants per tier, the domain hook, reviewer verdict mapping, autonomy | **4** | 2.0k |
| Expertise — injection hook, entry IDs, update ops, the union-merge apply (`expertise-merge.py`), curation, CEO feedback, the global / project / repository tiers | **5** | 2.2k |
| Rules vs Expertise — which is which, who writes each | **6** | 0.3k |
| Rule delivery via native `autoloadSkills:` preload | **7** | 0.4k |
| **The handoff contract** — three-part return, normative DIGEST schemas, conditional routing, malformed returns, git/PR lifecycle | **8** | 1.1k |
| **Test guardrails** — the change-type matrix, `test_matrix`/`test_kinds`, the four resolution states, AI evals, sharded suites, QA's runner receipts | **9** | 1.1k |
| The orchestrator — loop, hierarchy and spawn depth, canonical flow, CEO briefing, consolidated DIGEST, escalation, `max_cycles` exhaustion | **10** | 2.7k |
| **Execution state** — `feature.json` (mission, judgement ledger, rework ruling, per-run spend), `state.yaml`, perspective/SC/FEAT/D/T levels, checkpoint-before-dispatch, success criteria and UAT | **11** | 2.3k |
| Team YAML schema and the runner algorithm | **12** | 0.7k |
| The v1 team catalog and the prototype gate | **13** | 0.8k |
| Composability — v1 scope and the post-v1 flattening plan | **14** | 0.2k |
| **Operating constraints** — single operator, one feature per worktree and the `feature-worktree.py` lifecycle, the HEAD-move refusal, your own hand edits, unmodelled costs | **15** | 1.6k |

**Schemas are inline, deliberately.** Extracting them to a separate file was measured and rejected:
it saves 378 lines but creates a second file for a decision to fail to land in, which is the defect
this project has already hit once. (That ruling came from an entry since struck under DEC-188 on
unrelated grounds; this half of it was never what was contradicted.)

**Runtime agents never load this file.** Rule skills, injected Expertise, and `BRIEF.md` and `plan.yaml` are
what the 16 agents read at spawn. SPEC is a build-time artifact, so its size costs harness *development*,
never harness *operation*.

---

## 1. Overview

The harness is a standalone workflow system hosted by OMP (oh-my-pi), the only Harness host
(DEC-233). It owns four things end to end:

| Concern | Mechanism |
|---|---|
| **State** | harness-owned files under `.harness/` (§2) |
| **Org** | 16 agents: `harness-orchestrator` (one per in-flight feature) + 15 in 3 squads under 3 domain leads (§3) |
| **Execution** | an orchestrator loop plus declarative teams (§10, §12) |
| **Discipline delivery** | each agent's rule skills preloaded by native `autoloadSkills:` (§7), its Expertise injected at agent start (§5.1), and policy scripts run by the OMP extension `.omp/extensions/harness-hooks.ts` (§4) |

**You are the CEO.** You define the goal, approve `BRIEF.md` and `PLAN.md`, and own the merge.
There is no CEO agent.

The system has no dependency on GSD (Get Shit Done): no `.planning/` root, no `agent_skills`
injection, no `gsd-*` agents, no `gsd-tools.cjs`. It is files-only apart from its enforcement: the
OMP extension and the policy scripts it calls, such as `bin/check-domain.py` (§4).

---

## 2. State model — root `.harness/`

Four files plus `harness.json` and one directory:

| File | Purpose | Read by | Written by |
|---|---|---|---|
| `.harness/features/<FEAT>/BRIEF.md` | The one statement of done (DEC-231): `## Problem`, `## Done when — by perspective` (one `**<name>** —` line per perspective with something to say), `## KPIs` (optional), `## Success criteria` (`- SC-NN (<perspective>):` with `verify:`), `## Verification gaps`, `## Constraints`, `## Out of scope`, `## Approval`. No `## Goal`, no `REQ-NN`. **The goal of record** — every goal-check grades it per perspective; INV-38 grades its shape. A `patch` mission's BRIEF is at most 120 lines | all personas | `harness-pm` (drafts) · **user approves** |
| `.harness/features/<FEAT>/plan.yaml` | The declaration (§11.2): `decisions:` (D-NN), `decisions_affected:` (five-field dispositions or explicit `[]`), writer-owned `drafted_at`, `tasks:` (T-NN: `files:` symbol anchors, `intent:`, `verify:`, `traces:` SC ids, `change_type:`, `execution_agent:`, `status:`), `panel:`, `lanes:`, top-level `status` (the station), `approval:`. Written only through `plan-merge.py`; any task-set change resets approval to `pending` | all personas | `harness-pm` authors; the orchestrator runs `set-task-station` and `record-panel` (DEC-229); `sign-approval` is the main session's |
| `.harness/logs/<YYYY-MM-DD>.md` | Append-only **cross-flow** stream, one file per day: flow started, escalation raised, question answered, briefing held. Per-flow detail lives in that feature's `plan.yaml`, `feature.json` and run dirs. **Not loaded at spawn.** Pruned on a recurring schedule. | on request only | **main session only** — kept single-writer by being the one thing above the flows (DEC-120) |
| `.harness/features/<FEAT>/DESIGN.md` | Visual design contract: palette, type scale, spacing, component direction, light/dark. Established by the design pass in `/harness-plan`; the authority UI work implements against. | frontend-dev, documentor, ui-reviewer | `harness-visual-designer` |
| `.harness/notes/` | Durable artifacts, **feature-scoped where they belong to a feature**: `research-<topic>.md`, `mockups/*.html`, `prototypes/<FEAT>/`, `review-<persona>-<runid>.md`, `uat-<FEAT>.md`, `ship-review-<FEAT>-<runid>.md`, `answers-<FEAT>-<runid>.md`, `feedback.md` (leads-only read), `history/`. | pm, documentor, reviewers, leads | pm, visual-designer, reviewers, orchestrator (`feedback.md`, `ship-review-*`) · **`answers-*` is main-session-only by contract** (§2.1, issue #671) though the manifest still carries a legacy orchestrator grant on it — the orchestrator never exercises it |

Also present: `.harness/harness.json` (config — gates, `test_matrix`, `test_kinds`,
`log_retention_days`), `.harness/team-config.yaml` (the team manifest, §3),
`.harness/expertise/` (§5), `.harness/features/` (§11).

**`harness.json` is one validated contract (DEC-256).** Its shape, defaults, conditional
requirements and closed vocabularies are written in
`.claude/skills/harness/schemas/harness.json`; this document names its boundaries and
never restates its values. Three runtime modules keep a copy of one vocabulary: the board stations,
the review policies and the issue-type override keys. `tests/unit/test-harness-config.py`
(`RuntimeProjections`) pins each copy to the schema. Every Python reader loads the file through
`artifact_accessors.load_harness_json(path | text, context)`: a strict decode, the schema's
`default`s for absent keys, then validation.

- A missing file, a decode failure (duplicate keys, non-finite numbers, a non-mapping root) or a
  schema violation raises `ArtifactAccessError` naming the file. The reader refuses; it never reads
  the failure as sync off or as an empty policy.
- Defaults fill only what is absent. An absent `test_kinds` or `test_matrix` takes the template map
  whole; a present one keeps exactly the entries it lists. A present kind without `status`, or a
  partial `github.board`, is invalid rather than completed. Conditional requirements, such as a
  pinned `github.repo` once sync or a board is declared, are the schema's own `if`/`then` clauses.
- Structural validity is not runner readiness. An `active` kind whose `cmd` is `null` validates,
  yet qa still returns BLOCKED for it (§9); a product's `unresolved` kinds, Kaya's included, are
  honest records of an undecided runner rather than config errors, and a required one blocks qa
  the same way. Only `status: excluded` with its signed record leaves the required set (DEC-187).
- Raw repair and report inputs, such as `upgrade-config.py`'s source file, are read through the
  strict `load_json_mapping`, which never applies the schema.
- The Bash gates recognize their governed command before reading config (§4.2): an unrelated
  command never reads it, and a matched one is refused on a missing or invalid file before sync is
  consulted.
- A version-2 file does not load. `upgrade-config.py` (run by `harness-init --upgrade`; in a product
  checkout, `--config-only --templates <control-plane templates>`) migrates it and validates the
  result before its atomic write.
- The one lenient reader is DEC-198's TypeScript advisory budget fallback.

### 2.1 The question round-trip

Subagents have no channel to the user; the main session does. Questions flow *up* and answers flow
back *down*:

1. **The main session takes the user's prompt** and spawns the orchestrator to work it.
2. **Members return questions** — the `open_questions` field in every DIGEST (§8) is the channel.
   Any persona may raise them; a member never blocks waiting on a human.
3. **The question reaches the orchestrator**, which works a three-rung ladder (answer it itself /
   route it laterally to the squad that owns it / escalate) and returns `awaiting_user` +
   `open_questions` only at the last rung — since DEC-120 the orchestrator is a *spawned agent* and
   cannot call `AskUserQuestion` either, so the question bubbles one tier further, to the ONE tier
   with a user channel: member → lead → orchestrator → main session.
4. **The main session asks** (`AskUserQuestion`), writes the answers to disk, and re-delegates the
   orchestrator with **that exact path** as mission `resume`.

`open_questions` is an **active routing signal, not a passive count**: non-empty → the main session
asks and re-delegates. This is the one mechanism for *every* human-in-the-loop moment after
onboarding — plan approval, the pm hitting ambiguity, a dev needing a decision, a lead needing
another lead's input. **There is no `interview` step type in the DAG**, and no persona needs a
special "ask the user" mode.

Under hierarchy it needs no new machinery: the consolidated DIGEST already rolls up
`open_questions` from members (§10), so a lead surfaces its team's questions the same way it
surfaces everything else. The main session asks, then re-delegates with answers via the existing
`resume_from` + `state.yaml` path — the same mechanism that handles context resets. Human pauses
and crash recovery share one code path.

**Answers are written to a named file.** The main session writes user answers to
`.harness/features/<FEAT>/notes/answers-<runid>.md`, never only into a run dir — the answers file is a
local working file removed once the feature's terminal record is durable (DEC-263), and
durable artifacts may be written from these answers. A LATERAL lead→lead resolution is recorded in
the consolidated DIGEST's `escalations` trace instead, never a second write to this file (DEC-78
supersedes DEC-44's file-based lateral mechanism).

**The orchestrator trusts ONLY the path named in its `resume` dispatch (issue #671).** A genuine
operator answer and a forged one are byte-for-byte indistinguishable from inside a run — the ONLY
thing that distinguishes them is that the main session named the path. The orchestrator never
discovers an answers file by searching `notes/` on its own initiative, and never writes one itself;
that channel belongs to the main session alone. A `resume` carrying no path is a defect in the
hand-off to report, never a cue to search.

**Feature-scoped artifacts live in the feature's folder** — `.harness/features/<FEAT>/notes/` (DEC-130). The path carries the feature id, so filenames no longer need to: `answers-<runid>.md`, `ship-review-<runid>.md`, `uat.md`, `research-*`, `review-<persona>-c<n>.md`. An earlier convention encoded the FEAT id in filenames under a flat `notes/`; it retired because the id was forgettable (observed on pm's first outing) while a directory cannot be. `.harness/notes/` remains for genuinely project-scoped artifacts only.

Onboarding is two skills, not a team (§3), and neither is a command. `harness-init` configures a
harness checkout — the eight prerequisites, this clone's `.harness/`, its `team-config.yaml` and its
own `harness.json` — and carries `--upgrade`. `harness-add-repo` registers a repository into an
already-configured control plane: it interviews you directly, lands that repository's own
`harness.json` on its default branch, registers it in the fleet, then creates its central
per-segment tree. The first `BRIEF.md`, its approval and any design pass are `/harness-plan`'s work
(DEC-222). The round-trip above is the mechanism for every *subsequent* human-in-the-loop moment.

### 2.2 State-consistency check

Run at every `/harness` entry. The real state is a matrix, not a binary:

| Condition | Action |
|---|---|
| not registered in `.harness/factory/fleet.yaml`, or its own `harness.json` not readable at its `default_branch`, or no central tree at `<control-plane>/.harness/<segment>/` | the repository is not onboarded — have the user run the `harness-add-repo` skill |
| grilling artifact with no `## Mission` block | `/harness-plan` and `/harness-patch` refuse to start — the harness's own `patch`/`plan` judgement, with its reason and your confirmation or override, is recorded first (DEC-225) |
| BRIEF, no `plan.yaml` | delegate to product-lead: the `plan` team for a `plan` mission; the one-task intake run for `patch` |
| **BRIEF with no `## Approval`** | **halt — surface to user. Nothing downstream may run against an unapproved goal** |
| plan changed after approval | `plan-merge.py` has already reset `approval.status` to `pending` with `reset_reason`; a stale approval never carries onto a changed task set |
| plan `approval.status: pending` | halt — surface to user for signature, with the one rework ruling (DEC-226) |
| `feature.json` `mission`, a re-gate or a succession with no matching `judgements[]` entry | INV-40 refuses it — an unrecorded judgement is indistinguishable from an accident (DEC-230) |
| PLAN task missing `change_type` | pm must fill it before the qa gate can apply |
| template `schema_version` gap in the control-plane clone's own manifest | tell the user to run `harness-init` with `--upgrade` |
| `.harness/harness.json` missing or refused by the loader | one violation naming the file and the loader's diagnosis; no config-dependent invariant runs on top of it — repair the file or run `upgrade-config.py` (DEC-256) |
| logs older than `log_retention_days` | prune opportunistically |

### 2.3 Writer ownership (concurrency safety)

- **Single-owner paths**, disjoint and therefore safe under parallel fan-out: source code → the eng
  specialist owning that domain (frontend / backend / ai / data, routed by eng-lead so two devs
  never share a file); test files → qa; `BRIEF.md` + `PLAN.md` → pm; docs → documentor;
  `DESIGN.md` → visual-designer; `notes/research-*.md` → pm. **Reviewer reports are namespaced**
  `notes/review-<persona>-<runid>-c<cycle>.md` so a parallel reviewer panel cannot collide **and a
  loop-back cannot overwrite the report that caused it** — without the cycle component, the PASS on
  cycle 2 destroys the FAIL evidence from cycle 1 (DEC-117).
- **Only the MAIN SESSION records user approval** — the one carve-out to pm's artifact ownership
  (DEC-120). pm authors pending `BRIEF.md` approval fields and a new `plan.yaml` proposal with
  `approval: {status: pending}`; sign-approval alone records the explicit user signature.
  Neither pm nor the spawned orchestrator self-approves: only main has the user channel.
  Legacy `PLAN.md` retains its main-owned `## Approval` section.
- **Each feature's `feature.json` is owned by that feature's orchestrator, its `plan.yaml` station
  is written only through plan-merge verbs**, and one orchestrator per feature is what keeps them
  single-writer under concurrent flows (DEC-120). Members return to the lead; the lead's
  consolidated DIGEST carries a **per-member log block**, so per-member granularity survives in
  the run digest without a second writer.
- **Persistent files are written in place; the run dir is for *transient* step outputs.** A persona
  whose deliverable is a canonical file (pm → `PLAN.md`) writes **directly** to `.harness/features/<FEAT>/PLAN.md`.
  Run-dir artifacts (`.harness/features/<feat>/runs/<run>/`) hold reports and intermediates only.
  Where a step *does* stage a canonical file in its run dir, the **promotion step (copy → overwrite
  persistent path) must complete before any consumer step dispatches** — otherwise the consumer
  reads the previous version silently.
- **Destructive operations are blocked by a real mechanism, not a flag.** An earlier draft claimed
  `delete: false` "everywhere" as a blanket safety rail; **no such field exists and nothing implemented
  it** — it was a sentence, not a guard. Deletion is restrained the same way out-of-domain writes are:
  `check-domain.py` matches `Bash` as well as `Write|Edit` and rejects destructive patterns (`rm -rf`,
  `git clean`, `> ` onto a tracked path outside domain) with `exit 2`. See §4.2 — this is the same
  script and the same limitation.
- **`HEAD` is shared mutable state and no governed agent may move it** during a run — one checkout
  re-points every file under every other agent standing in it. The refusal, its closed set, and what
  stays allowed are in §15.2.

### 2.4 Growth is handled by separation, not rotation

Live state files hold no history: `plan.yaml` carries the station, `feature.json` the run ledger,
and narrative goes to run digests and `notes/`.

- **The activity stream lives in `.harness/logs/<YYYY-MM-DD>.md`** — one file per day,
  orchestrator-written, appended as each DIGEST arrives. Never loaded at spawn; an agent reads a
  day's log only when its task explicitly requires history.
- **Pruning:** the orchestrator deletes logs older than `log_retention_days` (default **30**, set in
  `harness.json`) opportunistically at `/harness` entry, where the state check already runs — no
  scheduler. Because `logs/` is committed, pruning clears only the working tree; git history
  retains everything.
- **`PLAN.md`:** tasks with `status: done` are archived to `notes/history/plan-<milestone>.md` once
  merged; `PLAN.md` holds active + pending only. A fully-done `PLAN.md` is archived wholesale and a
  fresh one drafted. `BRIEF.md` persists across milestones (the north star); `PLAN.md` is
  per-milestone. Archiving is a **pm** task the orchestrator requests (pm owns the file).

### 2.5 Pause, resume, and commit policy

**Cross-session pause/resume needs no separate mechanism:** `plan.yaml` (station and approval),
`feature.json` (runs, the open run) and the latest accepted run digest's `open_questions` (as
§10.1 defines it) are the handoff artifacts, re-read at every `/harness` entry. A mid-team stop
leaves its run dir behind; the state check surfaces it and offers resume or discard.

**Commit policy:** `BRIEF.md` / `plan.yaml` (legacy `PLAN.md`) / `logs/` / `expertise/` are
**committed**, so reviewers auditing the PR diff see plan and state changes.
`features/*/feature.json` is **committed** — it is the record of what shipped. A feature's
`notes/`, `runs/`, `observations/` and `scratch/`, and project notes under `.harness/notes/`, are
local working files: git-ignored, never committed, removed by one routine once the feature's
terminal record is durable (DEC-263, DEC-261, §11.5 Retention).

---

## 3. The org — 16 agents: an orchestrator plus 15 in 3 squads

**You (CEO)** — sovereign. Define the goal, approve `BRIEF.md` and `PLAN.md`, own the merge.

**Main session** (layer 0 — not an agent) — your channel and nothing else. It spawns an
orchestrator per flow, relays that orchestrator's questions and briefings to you, and writes
`## Approval` blocks and the cross-flow log `.harness/logs/<date>.md` (DEC-120).

**Orchestrator** (`harness-orchestrator`, layer 1 — a **spawned agent**, one per in-flight feature,
DEC-120) — two jobs:

1. **Owns its feature end to end** — surfaces questions, escalations and briefings *upward to the
   main session*, which is the tier that asks you. An orchestrator cannot call `AskUserQuestion`.
2. **Delegates to and coordinates the three leads** — and routes an escalated question either **up
   to the main session** or **laterally to another lead** (eng-lead hits a product ambiguity →
   orchestrator routes it to product-lead, not to you). Lateral routing keeps you out of decisions
   your own team can answer.

| Lead | Squad | Owns |
|---|---|---|
| **`harness-product-lead`** | pm, visual-designer, documentor | *What* to build, how it looks, how it's explained |
| **`harness-eng-lead`** | frontend-dev, backend-dev, ai-dev, data-engineer, dev-ops | *How* it's built — hosts the `build` team |
| **`harness-validator-lead`** | qa, code-reviewer, security-reviewer, ui-reviewer | *Is it right* — hosts `validate` and `fix`, with pm's goal-check and the owning dev as hosted members (DEC-224), and **assesses the feedback** |

**Goal-checking is distributed, not centralized in one role:**

- **Feature-level goal** → `pm` (owns the "what"; grades each perspective of `## Done when — by
  perspective` from SC outcomes, at plan exit and at validate exit; at validate, also grades each
  declared amend/strike decision disposition from pinned evidence, §11.6)
- **Architecture goals** → the `scope` reader (`code-reviewer`, per `harness-codebase-design`) at
  plan time and `code-reviewer` at validate · **Coverage goals** → `qa` · **Security goals** →
  `security-reviewer`
- Each domain validates its own goals; the leads assess their squad's output; **you** hold final
  authority via BRIEF/PLAN approval and merge.

**One property of the system a builder must know — the author audits its own domain in exactly
one place:** `pm` authors `plan.yaml` *and* grades the feature goal. This is self-review, unlike the
other gates, and it is the weakest form: pm collects evidence qa and the readers produced and cannot
manufacture it (§11.6). Everywhere else authorship is separated from audit: `visual-designer`
authors `DESIGN.md` / `ui-reviewer` grades it · eng devs build / `code-reviewer` grades architecture
and code · `qa` writes tests / `validator-lead` assesses adequacy. `eng-lead` routes the build and
assesses its squad's output as every lead does; the plan-time architecture reading that used to be
its second self-review is the `scope` reader's (DEC-224). (Why the pm exception is tolerated: DEC-34.)

### 3.1 The team manifest — `.harness/team-config.yaml`

The org is **data, not prose**. The manifest makes team membership and routing a lookup.

```yaml
# The MAIN SESSION is the user channel and nothing else. Not an agent, so it carries no
# agent_type and check-domain exits 0 for it — which is what lets it maintain state at all.
main_session:
  writes: [.harness/features/<FEAT>/BRIEF.md ## Approval, .harness/features/<FEAT>/PLAN.md ## Approval, .harness/logs/**]

# The ORCHESTRATOR is a spawned agent, one per in-flight feature (DEC-120), so it IS
# governed by check-domain and therefore needs a real domain.
orchestrator:
  name: harness-orchestrator
  skill: .claude/skills/harness/SKILL.md   # the playbook it runs
  color: blue                              # NAMED colors only (§4.0) — hex is invalid
  domain:
    - { path: .harness/features/**,        upsert: true }
    - { path: .harness/features/*/notes/answers-*.md, upsert: true }
    - { path: .harness/expertise/harness-orchestrator.md, upsert: true }
    - { path: ".", read: true }

paths:
  agents: .omp/agents/
  teams:  .claude/skills/harness/teams/    # the repository's own team definitions — the default set
  team_overrides: .harness/teams/          # project-owned; resolved FIRST (DEC-113)
  features: .harness/features/
  expertise: .harness/expertise/

universal_rules:                            # preloaded by all 16 via `autoloadSkills:` (§7)
  - harness-handoff
  - harness-expertise

teams:
  - team-name: Product
    team-color: purple
    lead: { name: harness-product-lead }
    conventions:                            # BINDING for this team (§3.2)
      - id: astryx-design-system
        rule: >
          All UI work implements against the Astryx design system
          (`@astryxdesign/core`, pinned). Do not introduce a second component substrate.
        provision: npm dependency — dev-ops verifies/installs at init
        reference: https://astryx.atmeta.com/
    members:
      - name: harness-pm
        consult-when: Requirements, feature scoping, planning, task breakdown, codebase research, acceptance criteria, goal verification
        domain:
          - { path: .harness/features/<FEAT>/BRIEF.md,  upsert: true }   # pm drafts pending; main records user approval
          - { path: .harness/features/<FEAT>/PLAN.md,   upsert: true }   # legacy ## Approval remains main-owned
          - { path: .harness/notes/,    upsert: true }
          - { path: .harness/expertise/harness-pm.md, upsert: true }   # REQUIRED for §5.3 self-apply
          - { path: ".",                read: true }     # read anything, write nothing else
      - name: harness-visual-designer
        consult-when: Visual identity, palette, typography, spacing, component direction, mockups — plus UX research, personas, journey mapping, usability friction
      - name: harness-documentor
        consult-when: READMEs, guides, reference docs, user-facing explanation

  - team-name: Engineering
    team-color: cyan
    lead: { name: harness-eng-lead }
    conventions:
      - id: supabase
        rule: >
          Use the Supabase plugin for database, auth, storage and edge functions.
          Do not hand-roll what Supabase provides; do not add a second backend substrate.
        provision: host integration, not a Harness capability — dev-ops confirms availability and project linkage at init
    members:
      - name: harness-frontend-dev
        consult-when: UI components, styling, client state, accessibility, browser behavior
        domain:
          - { path: <project UI paths>, upsert: true }   # per-project, seeded at init
          - { path: .harness/expertise/harness-frontend-dev.md, upsert: true }
          - { path: ".",                read: true }
      - name: harness-backend-dev
        consult-when: APIs, services, business logic, auth, server-side integration
      - name: harness-ai-dev
        consult-when: LLM/agent features, prompts, model integration, evals, non-deterministic behavior
      - name: harness-data-engineer
        consult-when: Schemas, migrations, pipelines, data models, queries
      - name: harness-dev-ops
        consult-when: Infra, CI/CD, config, build tooling, deployment, scaffolding, test-runner detection

  - team-name: Validation
    team-color: orange
    lead: { name: harness-validator-lead }
    members:
      - name: harness-qa
        consult-when: Test coverage, writing and running tests, regression, E2E, test-matrix enforcement
      - name: harness-code-reviewer
        consult-when: Spec compliance, code quality, maintainability
      - name: harness-security-reviewer
        consult-when: Auth, secrets, input validation, injection, OWASP, threat modeling
      - name: harness-ui-reviewer
        consult-when: Visual fidelity against DESIGN.md, design-contract soundness, UI regressions
```

**`consult-when` IS the routing mechanism.** Each member declares what it's for; the lead matches
the request semantically at delegation time. There is no `domain:` field on a task —
`change_type` is *only* a test-obligation axis (§9), never an ownership axis.

**Routing edge cases:**

- **Two or more members match** → the lead delegates to each in turn (serial), then consolidates. If
  the work genuinely needs splitting into separate tasks, that is a plan-level change → escalate to
  `pm`.
- **No member matches** → the lead does **not** guess. It returns `open_questions` ("no specialist
  owns X") and the orchestrator surfaces it to you. A silently mis-routed task is worse than a halt.
- **Cross-team match** → the lead cannot reach outside its squad; it escalates and the orchestrator
  routes to the other lead.

**The manifest/frontmatter split is POLICY vs CAPABILITY** — nothing is declared twice:

| Manifest (org policy — what the org decides *about* an agent) | Frontmatter (agent capability) |
|---|---|
| team membership, lead | `name`, `description` |
| `consult-when` — what it's consulted for | `tools` |
| `domain` — what paths it may write | `spawns`, `model` (role alias), `thinking-level`, `blocking`, `autoloadSkills` |

**Not in the manifest:** agent `description` or `tools` (frontmatter owns those), and no file `path`
— OMP resolves agents by name from `.omp/agents/`.

**`universal_rules` stays minimal** — just `handoff` and `expertise`. Every entry is preloaded in
full into all 16 agents at every spawn (§7), so a long list reintroduces exactly the context bloat
the compact-return design exists to prevent.

### 3.2 Team conventions — binding technology choices

A team may declare **conventions**: standing technology decisions that hold for every task that team
touches, so they are never re-litigated per feature and never re-derived from prose.

| Team | Convention | How it is provisioned |
|---|---|---|
| **Engineering** | Use **Supabase** for database, auth, storage, edge functions | A host integration, not a Harness capability. `dev-ops` confirms it is available and confirms project linkage at init |
| **Product** | All UI implements against the **Astryx design system** (`@astryxdesign/core`, pinned) | An **npm dependency**, not a host capability — `dev-ops` verifies or installs it at init |

**Astryx is not globally available as a host capability.** It is an npm package (`@astryxdesign/core`,
React ≥19 peer, StyleX internal, runtime `defineTheme` with `[light, dark]` tuples) plus a reference
clone. "Ensure it's available" therefore means a real provisioning step per project, not an
assumption — `harness-add-repo` delegates the check to `dev-ops`, and a missing dependency is
reported, not silently worked around.

**How conventions bind:**

- They are **read by that team's lead and members** at spawn, from the manifest.
- A convention is **not** a rule skill (§6): rules are behavioral and identical everywhere;
  conventions are *technology choices* and vary by project and team. Keeping them in the manifest is
  what lets a project override one without forking the constitution.
- **Version pinning is the default.** A convention names a pinned version; an upgrade is a decision
  (`PLAN.md ## Decisions`), not a silent drift.
- **Deviating from a convention requires a `## Decisions` entry** and therefore your approval. An
  agent may not quietly choose a different substrate because it found one more convenient.
- The templates in this repository carry the default conventions, so a repository registered by
  `harness-add-repo` inherits them without configuration (§3.3, *The fleet — how a repository reaches the harness*).

### 3.3 The fleet — how a repository reaches the harness

**The harness is never copied into a product repository.** It lives in this repository, and it
reaches a product repository by *checking that repository out* and working inside the checkout.
There is no distribution step, no per-project copy of the skills, and nothing to keep in sync.

| Piece | Is | Where |
|---|---|---|
| **`fleet.yaml`** | the declaration — `repos:`, where each entry carries its `name`, `default_branch` and its OWN `board:` (`owner`, `number`, `station_field`, `stations`), plus `workspace_root`. There is no fleet-level board | `.harness/factory/fleet.yaml` |
| **`factory_config.py`** | the reader — resolves this checkout's root, holds `FLEET_PATH`, and exposes `load_fleet` / `repo_entry` / `board_for` / `board_station` / `workspace_path` | `.claude/skills/harness/bin/factory_config.py` |
| **`factory_workspace.py`** | the materialiser — `git clone https://github.com/<repo>.git` into `workspace_root/<name>`, then checks out the issue branch | `.claude/skills/harness/bin/factory_workspace.py` |

**Every factory tool takes its repository, board and workspace path from `factory_config.py` and
never parses `fleet.yaml` itself** — `factory_workspace.py:113`, `factory_land.py:46` and
`factory_decompose.py` all call `factory_config.load_fleet()`. A second derivation is how two tools
end up disagreeing about where a checkout lives. `FLEET_PATH` is absolute for the same reason: these
tools run *inside another repository's checkout*, where a relative path would resolve against the
wrong root.

**Onboarding a repository is three things, in order (DEC-221):** land that repository's own
`.harness/harness.json` on its `default_branch`; add a `- name: <owner>/<repo>` entry under
`repos:` in `.harness/factory/fleet.yaml` carrying its `default_branch` **and its own `board:`
block — `owner`, `number`, `station_field` and `stations`, all four required**; then create its
central per-segment tree at `<control-plane>/.harness/<segment>/`. The config lands *before* the
fleet entry, because the failure of the reverse order has no symptom but an unattributed
`FleetError` — `factory_config.py --check-product-configs` is what names it. An entry missing any
of the four `board:` keys makes `load_fleet` raise, and because `check-domain.py` then fails CLOSED
the symptom is not a failed onboarding but every agent write in this repository BLOCKED
(`.claude/skills/harness/bin/harness_boundary.py:711`). The first factory run against it
clones it under `workspace_root`; that `harness.json` on its default branch is the only file the
harness puts into a product repository.

**Templates** live at `.claude/skills/harness/templates/`: `team-config.yaml`, `harness.json`,
`BRIEF.md`, `PLAN.md`, `DESIGN.md`, `plan.yaml`, `gitignore.snippet` and the rest. They
carry the canonical schema plus the generic org, with **placeholders** where a project differs, and
`harness-init` and `harness-add-repo` read them from the control-plane clone they run in.

**Onboarding is two skills (DEC-222).** `harness-init` configures the harness checkout you are
standing in — the eight prerequisites, the tracked hooks directory, this clone's `.harness/`, its
`team-config.yaml` and its own `harness.json` — and it owns `--upgrade`.

**`harness-add-repo` is the registration interview:**

1. **Technical** — project type (web app / API / CLI / library / data pipeline), frontend framework,
   backend framework.
2. **Writes the three, in order** — that repository's own `harness.json` (`test_kinds` commands,
   `domain` globs, gates) on its `default_branch`, its `repos:` entry in
   `.harness/factory/fleet.yaml`, and its central per-segment tree at
   `<control-plane>/.harness/<segment>/`. `team-config.yaml` belongs to the control-plane clone
   alone and is written there by `harness-init`; no manifest and no scaffold is copied into a
   product repository.
3. **Then `/harness-plan`** — the first `BRIEF.md`, its approval and any design pass are
   `/harness-plan`'s work, never onboarding's. A registered member with no BRIEF routes there (§2.2).

Mechanical detection (test-runner discovery, source layout → `domain` globs) is delegated to
**`dev-ops`**; the interview itself runs in the **main session**, because only it can call
`AskUserQuestion`.

**The roster is NOT pruned per project.** All 15 squad agents are present everywhere; irrelevant ones
**self-scope** to "not in scope" at the cost of one cheap spawn. Team configs may still omit an
obviously-irrelevant reviewer from a specific panel.

**Template versioning handles org changes.** Templates carry a `schema_version`. When the harness
adds an agent, the template in this repository moves ahead while the project's own manifest stays
where it is; the state check notices the version gap and tells you to run `harness-init` with `--upgrade`,
which merges new entries while preserving your `domain` values.

### 3.4 The roster

**This table is the 15 squad agents — the org is 16.** `harness-orchestrator` (§10) is the
sixteenth and is deliberately absent here: it belongs to no squad. Its definition is
`.omp/agents/harness-orchestrator.md` (landed with BUILD task 14, DEC-128); its playbook is the
`harness` skill, which it preloads. Where a sentence
below says 15 it means this table; where it says 16 it means the org including the orchestrator.

| Agent | Squad | Type | Role | Tools |
|---|---|---|---|---|
| `harness-product-lead` | — | **lead** | Conducts product teams; routes work across pm / visual-designer / documentor by `consult-when`; assesses and consolidates their DIGESTs | Read, Glob, Grep, **Agent** (no Edit/Bash) |
| `harness-eng-lead` | — | **lead** | Conducts the `build` team; **routes each task to one of five specialists** by `consult-when`; consolidates DIGESTs. Architecture is graded by the `scope` reader at plan time and by `code-reviewer` at validate | Read, Glob, Grep, **Agent** (no Edit/Bash) |
| `harness-validator-lead` | — | **lead** | Runs the `validate` and `fix` teams — the four readers plus pm's goal-check in one turn over one `review_sha`, and the owning dev as a hosted fix member; **assesses and synthesizes** the feedback into one must-fix list with `kind` on every finding; the independence layer over `qa` | Read, Glob, Grep, **Agent** (no Edit/Bash) |
| `harness-pm` | product | doer | **Product manager — research + plan in one context.** (1) Research: explore code, resolve unknowns, web-research; (2) Plan: BRIEF + findings → `## Decisions` + specified `## Tasks` (with `change_type`). Greenfield mode drafts BRIEF. Checks the **feature goal**. Raises `open_questions` | Read, Glob, Grep, Edit, Write, Bash, Web |
| `harness-visual-designer` | product | doer | **Visual identity + design contract:** (1) `DESIGN.md` — palette, type scale, spacing, component direction, light/dark; (2) throwaway mockups for exploration; (3) **decides whether a feature requires end-user interaction, and if so builds the high-fidelity prototype you must approve** (§13.1) | Read, Glob, Grep, Edit, Write, Bash, Skill |
| `harness-documentor` | product | doer | Docs as user-facing communication — READMEs, guides, reference. Owns `.harness/README.md` | Read, Glob, Grep, Edit, Write, Bash |
| `harness-frontend-dev` | eng | doer | UI implementation against `DESIGN.md` | Read, Glob, Grep, Edit, Write, Bash |
| `harness-backend-dev` | eng | doer | APIs, services, business logic | Read, Glob, Grep, Edit, Write, Bash |
| `harness-ai-dev` | eng | doer | LLM/agent features, prompts, model integration. **Authors the eval** for any `ai_behavior` change — failure modes, rubric, reference dataset, threshold (§9.1). Does not gate it | Read, Glob, Grep, Edit, Write, Bash, Web |
| `harness-data-engineer` | eng | doer | Schemas, migrations, pipelines, data models | Read, Glob, Grep, Edit, Write, Bash |
| `harness-dev-ops` | eng | doer | Infra, CI/CD, config, build tooling, deployment, scaffolding. Catches the work that isn't feature code. Maps onto the TDD-exempt `config` / `scaffolding` change types (§9) | Read, Glob, Grep, Edit, Write, Bash |
| `harness-qa` | validator | doer | **Writes AND runs tests + assesses coverage.** Two phases: **(1)** derive expected coverage from BRIEF/PLAN with **no source access** (anti-bias); **(2)** read code, write/run tests incl. Playwright E2E, **run `ai-dev`'s evals**, enforce the `test_matrix` hard gate (§9.1), report gaps. Supplies the evidence pm's SC goal-check consumes (§11.6) | Read, Glob, Grep, Edit, Write, Bash, Skill |
| `harness-code-reviewer` | validator | reviewer | Two-stage: spec compliance, then code quality | Read, Glob, Grep, **Bash** (needs `git diff` — its own ground truth) |
| `harness-security-reviewer` | validator | reviewer | Self-scoping OWASP Top 10 + STRIDE; owns security goals | Read, Glob, Grep, Bash |
| `harness-ui-reviewer` | validator | reviewer | **(A)** pre-build: is `DESIGN.md` sound? **(B)** post-build: adversarial scored audit of built UI vs `DESIGN.md`. Self-scopes out on non-UI diffs | Read, Glob, Grep, Bash |

**Five eng domains, no catch-all.** `dev-ops` is a peer specialist, not a dumping ground: it owns
infra / CI / config / tooling / deploy, which is genuinely different work from feature code and
largely TDD-exempt. eng-lead routes each task to exactly one of the five.

**Discipline coverage:** `tdd-enforcement` → the 4 feature-code devs (dev-ops largely exempt via
`config` / `scaffolding` change types) · `systematic-debugging` → eng devs in debug mode ·
`spec-driven` → pm · `verification-rules` → qa · `code-review` → code-reviewer · `expertise` and
`handoff` → all 16 · `zero-micro-management` → the 3 leads · `distill` → any agent under a
distillation dispatch, **read by path, not preloaded** (DEC-158 move 2, like
`systematic-debugging`).

---

## 4. Agent definition schema

### 4.0 Supported frontmatter

OMP parses a fixed set of frontmatter fields in an agent `.md` file under `.omp/agents/`. Only
`name` and `description` are required; everything else is optional. The harness uses these.
`check-omp-port.py` grades every agent file's `tools`, `spawns`, `model`, `thinking-level` and
`blocking`; INV-42 in `check-state.py` checks that each `autoloadSkills` entry exists:

```yaml
---
name: harness-eng-lead
description: "Engineering lead — routes work to specialists, conducts the build team"
tools: [read, glob, grep, task, write, expertise_apply]   # leads: NO edit/bash (§4.1)
spawns: [harness-frontend-dev, harness-backend-dev]       # which personas `task` may spawn
model: '@strong'                     # a ROLE ALIAS; the provider overlay maps it to a concrete model
thinking-level: medium               # per-tier policy (DEC-152), matched to the alias by check-omp-port.py
blocking: true                       # the parent's `task` call holds until this child is terminal
autoloadSkills:                      # rule delivery — FULL content preloaded at spawn (§7)
  - harness-handoff
  - harness-zero-micro-management
  - harness-expertise
---
```

**There is no hook field.** Domain enforcement runs in the OMP extension
`.omp/extensions/harness-hooks.ts`, not in frontmatter (§4.2). Under the former Claude Code host,
agent-frontmatter `PreToolUse` hooks were proven not to fire for spawned subagents (DEC-110); the
`hooks:` blocks were stripped from all agent files, and none declares one today.

**A concrete model never lives in an agent definition.** `model` names a role alias (`@deep`,
`@strong`, `@standard`, `@review`); `.omp/providers/` maps each alias to a concrete model. A dispatch
never overrides it: `.omp/config.yml` pins `task.perCallModel: "off"` (DEC-155, §10.1).

**Capabilities the harness deliberately does not use:**

| Capability | Why not |
|---|---|
| native per-agent persistent memory | A close match for Expertise (§5), but it **auto-enabled Read/Write/Edit** for that agent when measured. That silently breaks the no-`edit` guarantee for the 3 leads and the read-only guarantee for the 3 reviewers, which are load-bearing (§4.1). Expertise is hand-rolled instead, and injected at agent start (§5.1, DEC-65). |
| per-agent worktree isolation | The fallback if domain enforcement fails (BUILD.md § 0a). Not used by default — it costs a worktree per agent. |

**Body sections** — `## Expertise` and `## Domain` are declarative *in form* but live in the
**body**, which becomes the system prompt; OMP parses only the frontmatter. They are **pointers**,
not mechanisms — the authoritative `domain` list is in `team-config.yaml`, and Expertise is
delivered at agent start.

**`## Skills` prose is gone.** Rules are delivered by the native `autoloadSkills:` field, which
preloads full content at spawn (§7). There is no prose section asking an agent to go read its rules.

Body template (indented to keep the outline parseable):

```markdown
  # Harness: Engineering Lead
  <one-line spawn summary>

  ## Expertise            ← POINTER; content is injected at agent start (§5.1)
  Your injected Expertise is read from the control plane; do not read it again.
  Under a distill dispatch, apply your own accepted ops with `expertise_apply` in
  `<HARNESS_FEATURE_TREE_ROOT>`, then report persona-bearing applied ops (§5.3).
  You retain Write and own-file grants, but no Bash or Edit; nobody scribes for you.

  ## Domain               ← POINTER; the authoritative list is in team-config.yaml
  Your writable paths are declared in `.harness/team-config.yaml` under your entry and
  enforced by the OMP extension, which runs `check-domain.py` on every governed write and
  keys it on your persona (§4.2). You may read anything; you may write only your domain.

  ## Role · ## Protocol · ## Inputs · ## Output Format
```

### 4.1 Tool grants per tier

| | tools | mutates repo |
|---|---|---|
| **doers** | read, glob, grep, edit, write, bash, expertise_apply | yes — only within its `## Domain` |
| **reviewers** | read, glob, grep, bash (for `git diff` — its own ground truth), and `write` scoped to its own report + Expertise | **never mutates the repo** — no `edit` |
| **leads** | read, glob, grep, **task** (limited by `spawns:`), and `write` scoped to its own run dir + Expertise | never — no `edit`, no `bash` |

**Why reviewers need `Write` — a contradiction now resolved.** An earlier version granted reviewers no
`Write` while §2.3 simultaneously listed them as writers of `notes/review-<persona>-<runid>.md`. A
reviewer with no `Write` **cannot produce its own artifact**, which the three-part return requires
(§8). The resolution is the same shape as the leads': `Write` is granted but the domain hook scopes it
to exactly two paths — its namespaced report and its own Expertise file.

**"Reviewers never mutate" survives intact**, because the guarantee that matters is about *source
code*, and it is now enforced two ways: no `Edit` at all, and a domain that contains no source path.
Writing your own findings is not mutating what you audit.

**Leads delegate, never execute — enforced by capability where possible.** No `Edit` and no `Bash`;
`Write` **scoped by the domain hook to its own run dir only**. The `zero-micro-management` skill is
the behavioral layer on top.

- **Why leads need `Write` at all:** each lead owns its squad's run bookkeeping (§11). Writing your
  own state file is not "executing"; writing deliverables is.
- **Consequence to accept:** a lead cannot run `git diff` to assess its squad's work. It reads
  members' **artifacts and DIGESTs** instead — the handoff contract working as designed.

> **Verified (DEC-101):** the domain gate blocks a subagent's write with `exit 2`, and the stderr
> reason reaches the agent — tested 5/5 cases including a lead's own run dir. Scoped lead `write`
> holds. Under the former Claude Code host the *agent-frontmatter* declaration site never fired
> (DEC-110); one global, identity-keyed gate did, verified live blocking a real out-of-domain write
> (DEC-110, DEC-112). The OMP extension keeps that shape.

### 4.2 Domain enforcement — the hook

`## Domain` declares single-owner paths. An earlier draft called this "the entire justification for
running agents in parallel" — that overstated it twice over, and both corrections matter.

**First, disjoint domains are not achievable for shared files.** A codebase does not partition cleanly
into frontend / backend / ai / data write globs: `package.json`, lockfiles, shared type and schema
files, route registries and env config are *legitimately* written by several specialists. So either the
globs overlap — and the disjointness claim is void even with a perfect hook — or they don't, and routine
tasks BLOCK on files nobody may touch. "Eng-lead routing guarantees two specialists never own the same
file" holds at the roster level and is false at the file level.

**Shared-paths policy (required):** the manifest declares a `shared:` path set — `package.json`,
lockfiles, schema and type barrels, route registries, CI config. Writes to a shared path are **always
serialized** and attributed to whichever specialist the lead routed, regardless of domain. No agent
"owns" them.

**Second, the enforcement is a guardrail, not a guarantee** — see the `Bash` limitation below.
Serialization (§8.5) is what actually makes fan-out safe. A `tools:` grant is all-or-nothing — an
agent with `write` can write anywhere — so prose alone would let two parallel doers clobber each
other with **no error**: one write silently wins, and the lost change surfaces later with nothing
pointing at the cause.

The mechanism is **one global gate in the OMP extension** `.omp/extensions/harness-hooks.ts`. Its
`tool_call` handler runs `check-domain.py` before every governed `write`, `edit` and `bash` call
(and `--post` after it), with no per-project registration and nothing declared in agent
frontmatter (DEC-202, DEC-233). The extension feeds the script the retained internal payload
(DEC-233), for example:

```json
{
  "hook_event_name": "PreToolUse",
  "agent_type": "harness-backend-dev",
  "cwd": "/abs/checkout",
  "harness_feature": "FEAT-NN-slug",
  "tool_name": "Write",
  "tool_input": { "file_path": "src/api/route.ts" }
}
```

Three details are non-negotiable, and getting any of them wrong makes the gate fail open:

1. **No agent-name registration and no agent-name argument.** One gate serves all 16 agents.
   Identity comes from **`agent_type` in the payload**, which the extension fills from the runtime
   persona. The script dispatches on it.
2. **Only a refusal blocks: `exit 2`, or a structured deny.** A script that exits 1 on violation
   permits every out-of-domain write while appearing to enforce — the exact silent corruption this
   gate exists to prevent. A gate's *own* failure is a third outcome, neither allow nor deny; see
   "Refusal, unavailable, allow" below.
3. **There is no `$FILE` variable.** The tool input arrives as **JSON on stdin**; the target path
   must be parsed from it.

`check-domain.py` is therefore **generic and stateless**: read the JSON from stdin, extract
`agent_type` and the target path, look that agent up in `.harness/team-config.yaml`, test the path
against its globs, and on violation write the reason to stderr and `exit 2`. Otherwise `exit 0`. It
contains no project-specific globs and is identical in every project; the *manifest* is what varies.

```bash
# shape only — the three things that must be right
agent=$(jq -r '.agent_type // empty' <&0)
[ -z "$agent" ] && exit 0    # no persona: nothing to govern
path=$(jq -r '.tool_input.file_path')
if ! in_domain "$agent" "$path"; then
  echo "harness: $agent may not write $path (see .harness/team-config.yaml)" >&2
  exit 2                     # 2, not 1 — anything else lets the write through
fi
exit 0
```

Two pass-throughs the single global gate must preserve, both tested:

- **The main session is never governed.** The extension runs no domain gate for the main
  session, which legitimately writes `## Approval` and `logs/`. Since DEC-120 the *orchestrator*
  is a spawned agent and therefore **is** governed, with its own `domain` in the manifest; this
  carve-out protects only the main session, which writes almost nothing.
- **Non-harness agents pass through** — any agent that is not a `harness-*` persona is unaffected.

The script resolves the project root through `harness_boundary`'s resolver (`HARNESS_PROJECT_DIR`,
never `pwd`): a gate's working directory is not guaranteed, and the `pwd` version failed open —
printing nothing, exiting 0 — whenever it ran from anywhere but the project root (DEC-110).

**The `Bash` bypass is the hook's real limitation, and it is not confined to `dev-ops`.** All **9
doers** hold `Bash`. A `matcher: "Write|Edit"` hook sees none of `sed -i`, `cat > f`, `tee`, or a build
script that writes files — and models reach for shell redirection constantly, so this is ordinary
drift, not malice. **A hook that guards `Write|Edit` alone does not make the parallel-safety claim
true.**

Matching `Bash` properly is unwinnable in general: you cannot reliably extract write targets from an
arbitrary shell command. So the honest position is:

| | |
|---|---|
| **The real mechanism for write safety** | **serialization** — §8.5 already forces repo-mutators strictly serial on one branch — plus `isolation: worktree` for the rare genuinely-parallel mutate |
| **What the domain hook is** | a **guardrail** that catches the common `Write`/`Edit` case and obvious destructive `Bash` patterns. Useful; not a guarantee |
| **What must therefore be dropped** | the claim that the hook is "the entire justification for running agents in parallel." Serialization is |

This inverts an earlier framing that treated the hook as load-bearing and serialization as a fallback.

> **Verified (DEC-101):** `exit 2` blocks; `exit 1` does not. `check-domain.py` is built and tested —
> in-domain allowed, out-of-domain blocked, own Expertise allowed, shared paths allowed with a warning.
> It also prints the agent's **permitted globs** on rejection, because a probe confirmed that naming only
> the rejected path leaves an agent no basis for choosing a valid alternative (DEC-100b).
>
> This does **not** rescue the parallel-safety claim — the `Bash` bypass above is unaffected by any hook.
> Serialization remains the mechanism.

**Refusal, unavailable, allow (DEC-100).** Under OMP the extension (`.omp/extensions/harness-hooks.ts`)
reads every gate run as exactly one of three outcomes:

| Outcome | What the gate does | What the agent sees |
|---|---|---|
| **Refusal** | `exit 2`, or a structured deny on stdout | the call is blocked, with the gate's reason |
| **Unavailable** | its own failure: one stdout line `{"decision": "unavailable", "gate": "<script stem>", "reason": …}` at exit 0; the extension synthesizes the same for an abnormal exit, a signal, a missing gate or interpreter, a spawn error, or a kill at the 30-second budget | the call proceeds (pre, post, dispatch), with passive context `Harness: <gate> (<phase>) could not run; nothing was checked. <reason>` on every occurrence, phase-tagged, never deduplicated, never an error result; a yield is refused, never passed (BUG-2565) |
| **Allow** | `exit 0` and nothing else | nothing |

A refusal outranks an unavailable line in the same output; omp discards `additionalContext` on a
blocked call, so beside a refusal the notices follow the denial in the refusal reason. The four gates that fire on every call
— `check-domain.py`, `bash-write-guard.py`, `dispatch-guard.py`, `validate-digest.py` — report
their own failure as **unavailable**. For the first three the call proceeds, because failing them
closed would wedge every agent on one gate's bug; the yield phase alone refuses on
`validate-digest.py`'s unavailable outcome, so a yield it cannot check is refused, never passed
(BUG-2565). Three narrow command gates — `gh-close-gate.py`, `branch-create-gate.py`,
`plan-sign-gate.py` — match their command first, with the standard library and before any
dependency loads; an unrelated command is untouched, and a guarded one whose gate cannot run —
an unreadable or malformed `harness.json` included — is **refused** by name, while a readable
config with sync off still exempts it (the extension's `narrowGateApplies` decides when the gate
cannot start or finish, so a timeout refuses only a guarded command).
`merge-gate.py` is the fourth narrow gate: bootstrap-first (DEC-234), it refuses its own caught
failures (a broken root at exit 2, for any command), and when its process cannot start or finish
— a timeout included — `narrowGateApplies`, a port of its `merge_ref`, refuses only a matching
`git merge` or `gh pr merge` (`--abort`, `--continue` and `--quit` exempt).

**Stale hook code (BUG-2566).** OMP imports `.omp/extensions/harness-hooks.ts` once, at process
start, so a long-running session keeps enforcing the code it loaded. At module load the extension
records a fingerprint, by content (sha256), of the hook modules the process loaded from
`.omp/extensions`, which is `harness-hooks.ts` alone (`HOOK_FINGERPRINT_MODULES`). The fingerprint is
resolved from the checkout the extension was loaded from (`import.meta.url`), never from the cwd. A
missing module is recorded as absent, and a path that is not a regular file is recorded by its kind
and never opened.

The digest schema directory and the agent definitions are not fingerprinted. The loaded hook reads
neither, and gate scripts such as `validate-digest.py` start as a new process per call. OMP
rediscovers agent definitions on every task spawn, so each new spawn receives the current digest
contract; this does not update a child already running.

Before any other check, every governed call re-reads the fingerprint. The governed calls are every
tool call of a Harness persona session, Main's task dispatch, and Main's Bash whose command names
merge (`MERGE_COMMAND_PREFILTER`). When the fingerprint differs from load, the call is refused with
one line that names the changed paths and tells the operator to restart omp
(`staleHookRefusal`). There is no warn-and-continue mode.

The one exception is a persona's yield of a BLOCKED digest. It proceeds to yield validation as it
does in a held run (DEC-204), so an in-flight child can still submit a BLOCKED digest recording why
it stopped. Yield validation still judges that digest normally, so the exception does not guarantee
that the run completes or releases its claim. A persona's refusal tells it that, while the process
is stale, it may yield only a BLOCKED digest. Main's other calls are never checked, so the operator
can always repair and restart.

These do not trip the check:

- a touched timestamp with unchanged bytes;
- an edit to a digest schema or an agent definition;
- a change in a different checkout, such as a feature worktree for a session started in the main
  checkout.

Restoring the original bytes clears the refusal. The baseline is taken at module load, so a session
started before this check shipped cannot detect staleness and must be restarted once.

**Asynchronous, bounded, parallel (DEC-100).** Every Python policy process — gate or helper — is
spawned asynchronously and awaited, so a pending process never freezes OMP's event loop and a
delayed helper is never an early authorization, release or injection. One named budget,
`POLICY_TIMEOUT_MS = 30_000` in the extension (no `harness.json` key, no override), kills a
process and its whole process group when it runs over; the timeout then resolves as the table
above says, and helpers keep their own non-blocking conventions. The five Bash gates
(`gh-close-gate.py`, `branch-create-gate.py`, `bash-write-guard.py`, `plan-sign-gate.py`,
`merge-gate.py`) start together as five independent processes, each with its own prologue and
applicability decision (DEC-234), and their outcomes combine in that declared order whatever
order they finish in.

**Spawn policy is omp's, plus one route rule (DEC-118, DEC-204).** Which personas a dispatcher may
spawn is its `.omp/agents/<persona>.md` `spawns:` list, enforced natively by omp on every spawn
route; `dispatch-guard.py` keeps no copy of it and checks only what omp cannot (a `name:`
parameter, authored runtime-lineage fields, the feature marker, run and claim state). A per-call
`model` is refused natively by `task.perCallModel: "off"` in `.omp/config.yml` (DEC-155), never
by the guard. A `harness-*` target is spawned through `task`
only: the extension's `before_subagent_spawn` handler refuses an eval `agent()` or workpool route to
one, for every caller including Main.

**Project constraints reach governed personas by rule, not by AGENTS.md.** omp gives task
subagents no AGENTS.md, so `.omp/rules/harness-constraints.md` (`agents: [harness-*]`,
`alwaysApply: true`) carries its hard constraints — worktree-only work, decision discipline,
verified claims, no shell wait loops, DEC-174 — to every governed persona and not to the main
session, which keeps reading AGENTS.md.

### 4.3 Reviewer verdict mapping

Reviewers are **advisory-only; no hard blocks on style or opinion.** Only substantive findings gate:

- `must_fix` non-empty **or** `severity_max ≥ high` → `FAIL` (gates, loops back)
- "Concerns Noted" / `severity_max ≤ med` with empty `must_fix` → **`PASS` (with notes)** — logged,
  surfaced, does not block

This prevents the non-convergence trap where a permanent minor nit loops forever to `max_cycles`.

### 4.4 Autonomy is scoped by reversibility

Stated once in the `harness-handoff` skill (`.claude/skills/harness-handoff/SKILL.md`) and shared by
all agents:

| Decision | Behavior |
|---|---|
| cheap and reversible (naming, local structure, test shape) | **decide autonomously**, record it in the DIGEST |
| expensive or hard to reverse (schema, API contract, new dependency) | **ask** via `open_questions` |
| changes scope, goal, or a `## Decisions` entry | **always ask** — yours by definition |

The tier that owns the human relationship (the main session, via the orchestrator) is never itself
"autonomous" — it asks; the members below it mostly don't need to.

---

## 5. Expertise — per-agent durable knowledge

Each agent keeps an **Expertise** file: durable knowledge it starts every task with. This recovers
what a stateless-subagent design otherwise discards at every spawn — eng-lead's sense of what works
in *this* codebase, qa's knowledge of which tests are flaky, pm's feel for where scope creeps.

Memory is **two-layered** (DEC-145). Mid-run, an agent appends granular, feature-specific
**observations** to `.harness/features/<FEAT>/observations/<agent>.md` — never injected, so detail
is free. The Expertise file itself is written **only at distillation** (feature close, a curation
note, or `/harness-curate`): the agent hot with an incident records specifics, and the durable rule
requires stepping back across incidents — a different job at a different time. The first field test
proved this: mid-run-written Expertise grew to thousands of words of incident narrative, taxing
every spawn.

> **One name.** This is called **Expertise** throughout: the file is `.harness/expertise/<agent>.md`
> and the governing rule is the `harness-expertise` skill. The terms "mental model" and
> "institutional memory" are not used — they described the same artifact and the drift was a defect.

**Location:** under `.harness/` (so it is per-project) and committed, so learned knowledge is
versioned and visible in PRs. Two tiers live there — craft and repository-specific — plus an
uncommitted global craft file on your machine; the paths and their budgets are in §5.2 and §5.6.

### 5.1 Delivery — injected, not read

Expertise reaches an agent at agent start. The OMP extension's `before_agent_start` handler runs
`inject-expertise.py` once per run with the retained internal request (`hook_event_name:
SubagentStart`, `agent_type`, `cwd`), and the script answers on stdout with one JSON object holding
the context only. The extension decodes it once and delivers the string unchanged as a hidden
`harness-expertise` message (DEC-64). A blocked, blank or empty answer delivers nothing and stays
retryable on the next start; any other output is a malformed response.

```
inject-expertise.py  ← {"hook_event_name": "SubagentStart", "agent_type": "harness-eng-lead", "cwd": "…"}
  → the agent's tiers (global, project, repository), each capped, plus the control-plane block
  → {"context": "<capped Expertise + HARNESS_CONTROL_PLANE_ROOT / HARNESS_PATH_DRIFT block>"}
```

The control-plane block carries `HARNESS_CONTROL_PLANE_ROOT` and `HARNESS_PATH_DRIFT` (DEC-214):
the drift check over the agent's own file and the three always-preloaded skills runs in process and
reads `none`, a count of unanchored paths, or `unknown` when the checker cannot load or run.

Two properties follow, and both matter:

- **No obedience dependency.** The agent does not have to remember to read its file — it starts with
  it. This is the same class of mechanism that makes `autoloadSkills:` reliable (§7).
- **No tool grant required.** A reviewer holding only `read`/`grep` still starts with its Expertise
  loaded. This is precisely why native agent memory was rejected (§4.0): it would deliver the same
  content but silently add write and edit capability to all 16 agents.

An agent reads **only its own** file. One bounded exception: a lead may read a member's file during a
curation pass (§5.4).

### 5.2 Structure — capped sections, stable entry IDs

Entries carry **stable IDs** so an update can name the exact entry it supersedes (§5.3). Without IDs,
reconciliation can only append.

```markdown
  ## Patterns (max 15)        durable truths about this codebase
  - P-01: Migrations fail if run before the seed script.        (2026-07-12)
  - P-02: Auth middleware is JWT at `auth/mw.ts:42`.            (2026-07-19)

  ## Gotchas (max 15)         traps that cost time before
  - G-01: The dev server caches env vars until fully restarted. (2026-07-20)

  ## Outcomes (max 10)        we tried X → result (so don't re-litigate)
  - O-01: Tried bundling with esbuild → broke source maps; reverted. (2026-07-15)

  ## Open (max 5)             unresolved uncertainties in my domain
  - Q-01: Unclear whether the queue guarantees ordering under retry.
```

IDs are assigned per section and never reused after a drop, so a dropped `P-11` stays gone rather
than being silently replaced by a different fact under the same name.

**Entries are rules, not stories** (DEC-145): `WHEN <situation> DO <action>` or a durable repo
fact, at most 50 words, naming no feature/task/issue IDs, no nested bullets or instance lists. The
four section names above are the only legal ones. Every Expertise file sits in one of **two
tiers**, told apart by its path:

- **craft** — `.harness/expertise/<agent>.md`: how that agent works, true wherever it works.
  A **150-line** budget.
- **repository** — `.harness/<repo>/expertise/<agent>.md`, one directory per repository segment:
  true of that repository and nowhere else. A **40-line** budget.

`bin/check-expertise.py` enforces the format and the tier's budget at authoring time, classifying
the tier from the resolved absolute path, and the injection hook re-applies the same 150-line and
40-line caps as a truncation backstop — loudly, naming the budget it applied, so a bloated file
cannot silently tax every spawn.

Craft entries naming a repository-specific token are reported by `bin/check-expertise.py` as
**ADVISORY only** — never a violation, never a change to its exit code. The token set lives in that
script; it is not restated here.

`bin/check-expertise.py` also reports an **ADVISORY** (never blocking) once a file is within 10%
of its own tier's budget — the only signal that fires while there is still headroom to displace an
entry rather than overflow into the truncation backstop above (issue #613).

The hook supplies **global craft, then project craft, then every repository tier present** (sorted by
segment name), and labels each block by scope alone. Precedence is repository over project over global, by specificity — and the hook says so in the injected text whenever a repository block is present. Because the hook cannot know which repository a spawn serves, a repository block whose segment is not the one the agent was dispatched against is **not authoritative** for that agent's work — the agent must read the segment name.

**Decision vs observation — a hard boundary:**

- **A choice** → `PLAN.md ## Decisions` (approval-gated). *"We decided on Postgres."*
- **An observation about how the codebase behaves** → Expertise. *"Migrations fail if run
  before the seed script."*

Without this boundary, Expertise becomes a shadow decision log that bypasses your approval.

- **A defect in the harness itself** (a hook that didn't fire, a validator that passed garbage) →
  `open_questions`, so it reaches the harness owner. Never Expertise: a bug report ages into a
  stale workaround the moment the bug is fixed. (DEC-145 am.)

**Content quality is ADVISORY, in three layers** — a hook can block a path, but cannot judge an
insight:

| Layer | Where |
|---|---|
| The rule | the `harness-expertise` skill — preloaded by all 16 agents via `autoloadSkills:` (§7): mid-run, observations only, and never touch the Expertise file outside a distillation dispatch. The rules for *writing* it — the six-spawns test, entry format, ops schema and caps — are in `harness-distill`, **read by path at distillation and not preloaded** (DEC-158 move 2). Most observations fail the test, and `expertise_update: []` is the usual DIGEST. |
| Visibility | every update rides the DIGEST as an already-applied, persona-bearing op with a `why`, checked against its receipt and resulting file |
| Correction | curation (§5.4) catches what slipped through |

### 5.3 Updating — distillation-time only; reconcile at propose time, then apply

Expertise updates happen **only under a distillation dispatch** (§5.4) — on a normal run the agent
appends observations and returns `expertise_update: []`. Appending is not enough even then: a
**contradicting or stale entry can land while well under the cap**, and a cap-triggered pass would
never catch it. So reconciliation happens **when the update is proposed**, by the agent that
already has the file in context from the injection hook.

Updates are therefore **ops, not appends**, and every op names its target:

```yaml
expertise_update:
  - persona: harness-backend-dev
    op: replace                 # add | replace | drop; merge is replace + drop
    target: P-01
    section: Patterns
    entry: "Seed script no longer required before migrations (removed in #418)."
    why: "observed migrations passing on a clean DB this run"
```

An op naming a nonexistent target is a **contract violation**: the applier rejects it and re-prompts
once, then records `BLOCKED (contract violation)` — reusing §8.3 rather than guessing.

**Who applies: every persona owns its pen** (DEC-253). All 16 retain `Write` and existing
own-Expertise domain grants: orchestrator, three leads, nine doers (including qa), three reviewers.
There is no write-less tier and no scribe route.

| Role | Applies | Checks |
|---|---|---|
| Member, including reviewer | its own accepted ops through `expertise_apply` | its receipt and resulting file |
| Lead | only its own accepted ops through the same tool | every member's receipt against the actual file; exact active mixed-persona consolidation |
| Orchestrator | only its own accepted ops through the same tool | confirms completion, never applies another persona's ops |

**Use the caller-bound host tool, not a shell CLI.** `expertise_apply` wraps the existing
`expertise-merge.py member-ops` engine over DEC-199's `harness_merge` lock and atomic replacement.
The host supplies persona, mission, feature, live runtime child/parent lineage and feature root;
tool arguments cannot override identity or authorize an arbitrary path. Destinations are the caller's
craft `.harness/expertise/<persona>.md` or repository
`.harness/<declared-repo>/expertise/<persona>.md`, beneath `<HARNESS_FEATURE_TREE_ROOT>`.
Control-plane, global, cross-persona, undeclared-repository and symlink-escape destinations refuse.
An absent own file is created from the skeleton. Leads still have no Bash/Edit; reviewers still
have no Edit or shell writes. Write and the existing grants remain; this is not a new direct
file-tool denial. Direct mutating `expertise-merge.py` shell calls are governed writes blocked in
favor of the caller-bound tool, including for dev-ops (DEC-151).

**Existing CLI core, changed application authority.** The low-level `apply --entries` add-only and
`ops --ops` JSON interfaces remain for the engine, not as governed personas' application instructions.
The host passes ordinary `add`, `replace`, `drop` objects to `member-ops`; persona is outside the
low-level op shape, whose unknown keys still refuse. DEC-219's section plus entry id is required:
one batch resolves against one locked base snapshot and rebuilds sections in base order, checking
caps on the final result. Replace does not move an entry; drop frees room for add. `merge` remains
an authoring concept expressed as replace plus drop, never an accepted verb.
The existing core refuses lock contention (6), conflicting text (7), cap overflow (8), invalid
destination (9), missing target (10), ambiguous target (11) and malformed ops (12).

**The DIGEST is an already-applied report, not a delivery mechanism or pending queue.**
Every `expertise_update` item requires `persona`, with no `state`; ordinary runs and rejected
candidates keep `[]`. The member reports only its own accepted ops after successful application.
The engine persists ordered exact batches, originals or absence, before/after hashes, stable batch
identities and caller lineage in feature-local
`notes/expertise-receipt-<sha256-runtime-id>.json`, a local working file never committed (DEC-263).
`verify-receipt` is read-only and checks the reconstructed final effect of active batches against
the actual file, not whether a superseded intermediate replacement still survives. Leads verify
these receipts and files, preserving exact mixed-persona ops; the orchestrator confirms, never applies.
Fabricated, missing, unreceipted or file-inconsistent evidence refuses live yield and replay/merge,
and durable close verifies against the default branch as the local repository records it.
Unreceipted content hidden by deliberately moving default-branch refs (`git update-ref`,
`git branch -f`, `git symbolic-ref`) is a stated close-time boundary, refused at
`merge-gate.py merge-distill` against the live remote; hardening is tracked in #2251.
Emitting an op alone is not completion.

**Replay before merge in the still-live worktree.** Fetch/rebase current main, rebuild touched files
from that exact main blob using `expertise-merge.py replay` with the feature root, feature and base,
run `check-expertise`, then commit/push the reconstruction and `feature.json`; the receipts stay
local. Replay reads every receipt in the feature's local notes; its `--check` mode is read-only.
Identical adds preserve their ids. Different-text add collisions receive the first free positive
numeric id for that prefix in that section, padded to at least two digits and excluding reserved
ids; later references from the same runtime caller follow the mapping. Repeated replay is idempotent.
Independent callers cannot silently overwrite each other. Same-entry replace/drop conflicts,
changed or vanished main originals and cap overflow refuse with the file unchanged; the refusal
names persona, run, destination, section/id and batch. The lead returns that evidence to the
original member for re-judgment/curation, not to a substitute lead or main-session editor.

**Recovery changes active batches, never historical receipts.** The original persona under a
trusted distill invocation may authorize replacement through exact active batch `supersedes`
references and a current-main base, including after re-dispatch with verified new child/parent
lineage. Reconstruction omits the referenced whole batches, retains other active batches and
applies the member's newly judged replacement; an explicitly judged empty withdrawal is allowed.
Only successful authorized replacement changes active replay selection. Earlier receipts stay
immutable inside the current PR. Missing, cross-persona/feature/destination, cyclic or ambiguous
references refuse; a failed replacement cannot retire history. Replay refusal is exit 13,
failed candidate format checking 14, and missing/mismatched/unauthorized receipt evidence 15.
Close, against the default branch as the local repository records it, and replay retain receipt/file
integrity after supersession; there is no independent queue.

**Harness-controlled distill merges serialize through `merge-gate.py merge-distill`.**
Changed Expertise paths identify candidates and raw git/gh distill merges refuse. One owner-root
`harness_merge` lock covers fresh main/head checks, replay/check-expertise and the synchronous
internal gh merge. Stale base/head, unknown changed paths, absent receipts or unresolved replay
refuse. Before its internal subprocess it reuses DEC-220's existing owner/binding/mirror-receipt
predicate, including missing, wrong-repository and recovery-required refusals; that subprocess
does not receive a second host Bash gate. This serializes Harness-controlled distill merges,
not arbitrary external main writers; ordinary non-distill merges are unchanged.

**Verification gap (narrowed by FEAT-2257):** a pinned, strict, no-emit compiler now checks every
tracked TypeScript source through `bun run typecheck`. The command is the active
`test_kinds.typecheck` kind and runs in the `checks` job under the required `integration` context
on every pull request. The hooks still type OMP's `pi`/`ctx` as `any`, so the typecheck cannot
validate calls into the real OMP extension API: implementation tasks keep supplying executable host
and boundary evidence there, and index generation alone does not prove these behavioral claims.

### 5.4 Distillation and curation

**The standing step is feature-close distillation** (DEC-145), run by the orchestrator in mission
ship, after the SCs pass and before the briefing: each lead is dispatched once to distill its
members' observation logs into candidates — cross-incident rules, feature IDs stripped. Each member
judges and applies its own accepted ops, verified with `bin/check-expertise.py`; each lead checks
receipts and files. The orchestrator recommends curation to leads, who self-apply, and distills its
own log. Observation logs stay under the feature dir, archived with the run, never injected. This
is the only point in a flow where project Expertise changes.

**On overflow the rule is condense, not truncate** — keep durable patterns, drop incidents;
per-section, so one bad prune cannot gut the file. Distillation IS the curation step, so the
distilling agent condenses under the caps itself; only if it cannot do so without losing durable
rules does it set `expertise_full: true` and stop, and then: **recommendation comes from the tier
above; application comes from whoever holds the pen.**

| File | Overflow recommender | Applier |
|---|---|---|
| **doer** | its lead — reads the file and recent DIGESTs; recommends `KEEP`/`DROP`/`MERGE` | the **doer**, which judges the concrete ops and self-applies through `expertise_apply` immediately |
| **reviewer** | its lead (same as above) | the **reviewer**, through `expertise_apply`; no shell writes |
| **lead** | the **orchestrator**, using its cross-lead view at the CEO briefing | the **lead**, re-dispatched immediately with the recommendation to judge and self-apply its own condense ops; orchestrator confirms, never prunes or scribes |

**Escalated curation happens IMMEDIATELY, not at the next natural spawn.** If the member is no
longer running, the lead **spawns it solely to apply the curation note** — a single-purpose spawn
that does nothing else. The recommendation is only as good as the context that produced it; a cheap
extra spawn is strictly better than a stale or re-derived recommendation.

**Curation triggers:** (a) the feature-close distillation step, always; (b) an `expertise_full`
flag from a distilling agent → escalate immediately per the table; (c) out-of-band, the
`/harness-curate` skill from the main session.

**Curation of leads is surfaced to you.** Because the three leads are your direct reports, the
briefing carries a compact curation block that **applies unless you object** — you can veto or edit
any line. It is written in **plain English with light technical detail**, not ID shorthand, so it
stays skimmable rather than becoming a review task (§10.3). Curation of *members* does not reach your
briefing; it goes to that member's next spawn.

### 5.5 CEO feedback from the briefing

The briefing is two-way: you give instructions *and* feedback. Feedback is classified, because the
three kinds persist differently:

| You say | Really is | Destination |
|---|---|---|
| *"we also need SSO"* | requirement change | `BRIEF` / `PLAN` via `pm` — **approval-gated** |
| *"eng keeps over-engineering the API"* | craft / behavioral | that **lead's** Expertise |
| *"redo the API step"* | course-correction | orchestrator's next instruction — no persistence |

Mechanism for the behavioral kind (you are not an agent, so you cannot write a lead's Expertise
directly). **This is the case that makes a lead write structurally necessary** — without it,
feedback either never becomes durable or `feedback.md` grows into the archive it is specified not to
be:

1. Orchestrator writes to **`.harness/notes/feedback.md`**, addressed:
   `@eng-lead: prefer the simplest thing that passes`. **Read by the 3 leads at spawn, not by the 12
   members.**
2. The addressed lead reads it at its next spawn and **acts on it immediately**, in how it delegates
   that run.
3. At a distill dispatch the lead judges and self-applies the durable part through `expertise_apply`
   (§5.3), returning persona-bearing applied ops plus `feedback_absorbed: [<entry>]`.
   The orchestrator confirms the receipt against the file and **clears the absorbed entry**;
   `feedback.md` holds only unabsorbed items. Ordinary runs do not write Expertise.

**Feedback addresses LEADS only**, never a member directly — the same rule as delegation. You say
*"frontend work keeps missing accessibility"*; `eng-lead` records it and enforces it in how it
delegates.

### 5.6 Where Expertise lives — global, project, repository

| | `~/.harness/expertise/<agent>.md` | `.harness/expertise/<agent>.md` | `.harness/<repo>/expertise/<agent>.md` |
|---|---|---|---|
| Holds | **craft that generalizes** — "vague specs cause loop-backs" | this checkout's craft — how the agent works here | facts true of **one repository** — "migrations fail before the seed script" |
| Scope | all your repos | one checkout | one repository |
| Budget | 150 lines | 150 lines | 40 lines |
| Committed | no, local to your machine | yes, versioned with the project | yes, versioned with the project |

All are injected at task start and written by the agent that owns them (§5.2).

- **Promotion is deliberate, not automatic.** An observation earns a place in the global file only
  after it has held in **more than one project**.
- **Precedence is by specificity, not by tier age or position** — see §5.2 for the rule as the hook
  states it, and for the caveat that a repository block may belong to a repository the agent was not
  dispatched against.
- **Global and project share one budget, because both are craft.** They hold heuristics about *how
  to work*, never facts about a codebase, so `bin/check-expertise.py` classifies both as the craft
  tier and gives each 150 lines. Only the repository tier is tighter, at 40 lines — it is the one
  that carries codebase facts, and the one that multiplies: every repository segment present adds
  another block to the same spawn.
- **Risk to accept:** a wrong global entry silently misleads every project at once.

---

## 6. Two knowledge tiers — rules vs expertise

| | rule skills (`.claude/skills/harness-<name>/SKILL.md`) | `.harness/expertise/<agent>.md` |
|---|---|---|
| Nature | the **constitution** — how agents must behave | **learned observations** about this codebase |
| Scope | generic, identical in **every** project | per-project |
| Writer | **you**, in the harness repo | the agent itself (or the orchestrator on its behalf, §5.3) |
| Delivery | `autoloadSkills:` frontmatter — preloaded at spawn (§7) | agent-start injection by the OMP extension (§5.1) |
| Lives in | this repository, one tracked copy | the project's own `.harness/` |
| Changes | deliberately, human-authored | continuously, self-maintained |

**Rule skills are static — agents never write them.** This is structural: they are the tool's own
source, held in this repository, so an agent editing one would be silently changing the constitution
every other repository is worked on under. No agent's `domain` in `.harness/team-config.yaml` grants
a path under `.claude/skills/harness-*/` — the two grants that reach into the skill tree at all are
`.claude/skills/harness/bin/**`, for the two agents that maintain the factory's scripts.

**The eight rules**, each a **flat** skill at `.claude/skills/harness-<name>/SKILL.md` and referenced as
`harness-<name>`:

| Rule | Loaded by | Why |
|---|---|---|
| `handoff` | **all 16** | the return contract and output discipline |
| `expertise` | **all 16** | when and how to update durable knowledge |
| `tdd-enforcement` | 4 feature devs (+dev-ops, exempt on config/scaffolding) | test-first |
| `systematic-debugging` | eng devs in debug mode | root cause before fix |
| `distill` | any agent under a distillation dispatch | how to WRITE an Expertise file — procedure, entry format, ops schema, caps |
| `spec-driven` | pm | requirements and decisions discipline |
| `verification-rules` | qa | the test-matrix gate |
| `code-review` | code-reviewer | two-stage review |
| `zero-micro-management` | the 3 leads | delegate, never execute |

Two are universal, so **they load on all 16 agents at every spawn — keep those two shortest.** An
earlier count said "seven" and omitted `systematic-debugging`, which §3.4 has always listed.

**Rules are uniform across all projects — there is no per-project rule overlay.** Project-specific
*values* still vary (`domain` globs, `test_kinds`, §3); project-specific *behavior* does not.

**Product guidance is read input, not a Harness rule overlay.** In the assigned PRODUCT checkout,
`docs/spec.md` describes requirements and behavior, `docs/decisions.md` adopted decisions and
rationale, and `docs/architecture.md` architecture and component relationships. Planning,
implementation and review consult relevant sections on demand before assumptions or escalation;
review judges conformance. Report missing paths and questions, unresolved sections and questions,
or both conflicting sources without inventing guidance or choosing precedence silently. Preserve
product-checkout identity and applicable pointers in actual task intent and nested member dispatch;
unchanged reference documents are not task-owned files. Neither Harness root supplies these product
paths by default. Harness governance, including its DECISIONS-INDEX/DECISIONS and SPEC, is unchanged
(DEC-70, DEC-158, DEC-214).

**How a rule improves:** an agent notices a recurring problem → records it in its Expertise →
surfaces at a CEO briefing → **you** decide → you edit the rule in this repository, and every run
after that commit reads the new rule. There is nothing to push: the harness is read from this
checkout, not from a copy inside each project.

---

## 7. Rule delivery — native `autoloadSkills:` preload

Each rule is a **skill**, and each agent declares the rules it is bound by in the `autoloadSkills:`
frontmatter field of its `.omp/agents/` definition. OMP loads the **full skill content** into the
subagent's context at spawn — not just the description (DEC-63).

```yaml
---
name: harness-backend-dev
autoloadSkills:
  - harness-handoff              # universal — all 16
  - harness-expertise            # universal — all 16
  - harness-tdd-enforcement      # role-specific
---
```

**This makes rule delivery a runtime guarantee rather than an act of obedience.** There is no
`## Discipline` step-0 instruction to skip, and no `<files_to_read>` belt-and-suspenders is needed —
the rule is in context before the agent takes its first action.

Consequences of the mechanism, stated plainly:

- **Rules load unconditionally.** `autoloadSkills:` has no "use-when" laziness — every listed rule
  costs its full length on every spawn of that agent. Rules must therefore stay short, and an agent
  lists only the rules that genuinely bind it.
- **Each rule needs a skill directory** with a `SKILL.md`, rather than being a bare `.md` file.
- **Agents can still reach unlisted skills** by reading them (`skill://<name>`); `autoloadSkills:`
  governs what is *preloaded*, not what is *reachable*.
- **No tool grant is needed** for preloading — the `autoloadSkills:` field is the mechanism.

Rules remain single-sourced and distributed (§6), so an agent's rule set is a declaration, not a
copy.

---

## 8. Handoff contract

**Handoff is by file path, never by conversation** — fresh-context subagents cannot inherit history
and should not. Each persona *writes* a durable artifact and *returns* a compact signal.

**Working return — one object through YieldTool, never serialized text:**

```js
yield({data: {
  "VERDICT": "PASS",
  "DIGEST": {
    "headline": "CLI reference now documents the --dry-run flag",
    "docs_updated": ["docs/cli.md"],
    "gaps": [],
    "stale_found": [],
    "open_questions": [],
    "files_touched": ["docs/cli.md"],
    "expertise_update": []
  },
  "artifact": "<HARNESS_FEATURE_TREE_ROOT>/.harness/<repo>/features/<FEAT>/notes/receipt-harness-documentor-<runid>.md"
}})
```

That is the complete `harness-documentor` shape. All sixteen Harness personas use the same closed
top level — exactly `VERDICT`, `DIGEST`, and `artifact` — with a persona-specific closed `DIGEST`.
`VERDICT` drives the DAG: `PASS` is done, `FAIL` means a retry or loop-back is meaningful,
`BLOCKED` means it is not, and `ESCALATE` surfaces a decision to the tier above. The orchestrator
routes on `VERDICT` and `DIGEST`; it does not open the artifact. A lead may read a member artifact,
and must when its assessment depends on it.

Every property declared by the persona schema is required (DEC-121, DEC-237). A conditionally
meaningful property stays present when the condition is false. Use the schema's explicit sentinel
— `none` for an inapplicable scalar and `[]` for an empty list — rather than omitting the key; JSON
null is never a sentinel. Minimal list-item variants are closed objects too: every required item key
must be present and undeclared item keys are refused.

The artifact is the focal, high-signal handoff document. Full content stays on disk for the
downstream consumer and is never pasted into the returned object.

### 8.1 Persona JSON Schemas are NORMATIVE

The one authored schema set is `.claude/skills/harness/schemas/digest/`:
`harness-<persona>.json` for each of the sixteen personas and `common.json` for shared definitions.
OMP reaches the same files through `.agents/skills`. These files — not a Markdown field table or
example — own field names, types, required sets, enums, alternatives, list-item shapes and closure.

`digest_schema.py` validates the canonical files for Python consumers. The OMP task hook resolves
their external references and projects the same files into the strict provider schema. Examples in
agent and skill prose show how to call YieldTool, but no parser extracts or echoes them and they are
never a compatibility contract. Read the target persona file before producing or consuming a live
object.

### 8.2 Conditional routing

- pm `flags: [security]` → orchestrator inserts `security-reviewer` before build
- pm `recommend: spike` → halt to user, don't build yet
- pm `feasibility: blocked` → halt
- qa `suite: fail`, or a `substance` finding in the validate must-fix list → one `fix` run over the
  named tasks, inside the rework ruling; a `form` finding never re-gates
- product-lead `recommend: downgrade patch` (an unopposed `scope: mission` proportionality finding) → the
  orchestrator sets the mission to `patch`, records the `mission` judgement, returns the intake
  `pending` — never a question to you (DEC-228)
- an unclassifiable finding, mission or finding class → `awaiting_user` with ONE question and the
  harness's recommendation; never the heavier route by default (DEC-230)

### 8.3 Dispatch, rejection and durable-record failures

**Dispatch:** each harness agent definition owns its structured-output configuration. It carries
`structured: true` and an `output:` generated from its persona schema plus `common.json` by
`.claude/skills/harness/bin/gen-agent-output.py` (`digest_projection.provider_bundle`), and
`check-omp-port.py` (`agent_output_errors`) fails when it drifts. Global `task.structured` stays at
OMP's default (off), so the task tool exposes no schema parameter; the task hook neither refuses
nor revises a dispatcher's schema controls and hands `dispatch-guard.py` one normalized target per
dispatch (`normalizeTaskDispatches`). A schema that cannot be projected fails generation and the
port gate. There is no loose schema fallback. Agent frontmatter cannot set strict mode, so the
yield hook refuses a yield with no data whatever its type, and a yield `validate-digest.py` cannot
check is refused, never passed (`validatorUnavailableRefusal`).

**Yield:** YieldTool `data` must itself be the object. Missing data, JSON null, a string, a list, a
wrapper around the object, undeclared properties, omitted required properties, and semantic or
cross-file violations all produce an actionable retryable tool error. The same job corrects the
object and yields again. The hook passes that mapping directly to `validate-digest.py --hook`
(`.omp/extensions/harness-hooks.ts:1108`; `.claude/skills/harness/bin/validate-digest.py:2200`); it
does not parse assistant prose, inspect a last message, select a template echo, or synthesize a
`BLOCKED` digest. A tool error is not permission for a host to record a substitute return. Every
yield is validated, a retry included: there is no `stop_hook_active` or second-attempt bypass, so an
agent that repeats a malformed object is refused again (DEC-127).

**Lead artifact:** before yielding, a lead writes its human report to the existing regular
`<run_dir>/digest.md`. The hook binds the lead's runtime child and parent ids to its exact feature,
checkout and sole open registered squad run; only that run's artifact within the lead's write grants
is authorized. After validation, the validator alone appends deterministic fenced YAML
(`.claude/skills/harness/bin/validate-digest.py:1827`). It refuses another run, squad, feature or
checkout, traversal, a missing target, a symlink in any path component, a non-regular file, or a
read/write failure. Comparison and append use the same opened descriptor. The operator fixes the
named path or filesystem problem and the same job retries; the validator never falls back to a
different file. If the final fenced mapping is structurally identical, it writes nothing. If the
validated object changed, it appends a new record rather than replacing history.

Historical readers scan from the end for the final safe fenced mapping
(`.claude/skills/harness/bin/digest_record.py:1`). They do not apply today's live persona schema,
rewrite old bytes, or mistake historical prose for a current return.

**Live cutover gate:** deleting the text and null-repair paths required a credentialled OMP run in
which explicit null was rejected and the same job then completed with a valid object; that earlier
probe ran under the then-injected strict schema. The current live gate is this route's own probe,
`.harness/harness/features/BUG-2565-digest-frontmatter-contract/notes/research-frontmatter-binding-probe.md`:
generated frontmatter hid both schema parameters, rejected an off-schema yield and accepted a
conforming one on OMP 19.2.1. Unit and integration tests do not substitute for this host
settlement probe. If that live gate fails for a future cutover, stop and amend the design; do not
waive it with a green local suite.

**Host boundary:** this object-only digest path is OMP-native, and OMP is the only host (DEC-233).
The request reaching `validate-digest.py` keeps the internal `SubagentStop` label as part of the
retained Python ABI; no last-assistant-message route is retained. That does not broaden the
provider-neutral hook policy or alter `AGENTS.md` (DEC-233, DEC-237).

### 8.4 Artifact output discipline — the `harness-handoff` skill

A **universal preamble read by every agent** (all 16), *in addition to* any role-specific rule:

- **BLUF** — lead with the conclusion or recommendation, not the process. No "I explored X then Y."
- **Claims + pointers, not payloads** — "Auth is JWT (`auth/mw.ts:42`)", never pasted code.
- **Explicit "Open Questions / Decisions Needed"** — the consumer's to-do, called out.
- **Bounded length** (≈ one screen) — the cap forces prioritization; length is the enemy of signal.

It also carries the autonomy-by-reversibility rule (§4.4). The file is
`.claude/skills/harness-handoff/SKILL.md` — a **flat** skill, like every rule (DEC-100).

### 8.5 Output classes

Two classes of doer output:

- **Document-producers** (pm): the artifact **is** the deliverable — consumed directly. They declare
  run-dir `outputs:`.
- **Repo-mutators** (eng devs, qa, documentor, visual-designer): the deliverable is
  code / tests / docs / `DESIGN.md` **on disk**. They declare `output_class: repo`, and their DIGEST
  carries `branch` + `files_touched` instead of run-dir files (the team `outputs:` field is
  meaningless for them).

Repo-mutators hand off via a pull request. One branch per feature; devs → code commits, qa → test
commits, documentor → doc commits, all to the same branch, **strictly serial** (a schema constraint,
not a convention — parallel writers on one branch would collide). Eng-lead routing guarantees two
specialists never own the same file.

### 8.6 Git and PR lifecycle

- **Branch creation:** the **orchestrator/host** creates `harness/<slug>` *before* the first
  mutating step. Not a member's job.
- **Ground-truth diff for reviewers:** `git diff <base>...<review_sha>` **locally** — no `gh`, no
  network, no auth dependency. Reviewers do **not** require a live PR to review.
- **PR creation:** a single **orchestrator step at the end of a passing team** (`gh pr create`), not
  per-member. If `gh` is unavailable or unauthenticated → the team still succeeds; report the branch
  and skip PR creation (soft skip, not a halt).
- **Merge is USER-GATED by default.** The orchestrator never auto-merges `main`. `harness.json` may
  opt into autonomous merge per-project, but the default is: gates pass → surface for approval.
- **Git failure modes** (dirty tree, no remote, branch exists, merge conflict, detached HEAD): the
  host halts the team with `VERDICT: BLOCKED` and reports the git state. **Never force, never
  auto-resolve conflicts.** The dirty-tree check uses a **whitelist**: harness-owned paths and
  in-progress staged work do not count as dirty.

---

## 9. Test guardrails

Owned by **`harness-qa`**, enforced against the PR diff. Discipline lives in
`rules/verification-rules.md`; the matrix data lives in `.harness/harness.json`.

**The matrix is a floor, not a ceiling.** The static change-type → required-test-kinds table sets
the baseline; qa may *add* requirements it infers from the diff. It never drops below the matrix.

| Change type | Unit (TDD) | Functional | Integration | UI / Playwright |
|---|:---:|:---:|:---:|:---:|
| logic / util / algorithm | ✅ | — | — | — |
| api (endpoint / service) | ✅ | ✅ | if touches DB/external | — |
| cross-module / data-flow | ✅ | ✅ | ✅ | — |
| frontend component | ✅ | component | — | if interaction flow |
| feature (UI + API) | ✅ | ✅ | ✅ | ✅ |
| bugfix | ✅ (regression reproducing bug) | if functional | if integration | if UI |
| config (shape change) | exempt | exempt | if touches config shape | exempt |
| scaffolding / docs | exempt | exempt | exempt | exempt |

`harness.json` carries both tables. Their row and record shapes, the closed change-type, condition,
kind and status vocabularies and the template defaults are defined only in
`schemas/harness.json` (`test_matrix`, `test_kinds` and their `$defs`), never restated here.
**Conditionals are structured predicates, not prose** — otherwise the table's "if touches
DB/external" cells silently vanish and high-risk changes ship untested: a row is
`{"always": [<kind>, …], "when": [{"kind": <kind>, "if": <condition>}]}`.

- **Predicate evaluation** is qa's judgment against the diff, but the *predicate names are fixed
  data* — the schema's closed `condition` set — so behavior is auditable. `touches_config_shape`
  covers a `config` change that alters a value's container shape rather than its value (DEC-212).
  The schema validates names only; nothing evaluates a condition mechanically.
- **`test_kinds` supplies what "missing required kind → FAIL" needs:** how to *detect* a kind's
  presence in a diff (`detect` globs), *what command runs it* (`cmd`, per project), and its
  `status`.
- **Owner: `dev-ops`.** During `harness-add-repo`, dev-ops detects the project's test runner and writes
  `test_kinds` into `.harness/harness.json`.
- **Status decides, never `cmd` (DEC-187).** Only `status: excluded` with its `excluded_because`
  and `signed` record soft-skips (`not_applicable`) or leaves the required set, and only a
  configured `locally_run` kind may be reported `locally_run`. A required kind that is
  `unresolved`, or `active` with a null `cmd`, is the distinct LOUD state `misconfigured` with
  `VERDICT: BLOCKED`, never folded into the soft skip: a silently no-op'd hard gate is worse than
  a halt.
- **Policy at the review pin (DEC-256).** qa reads `test_kinds` and `test_matrix` from the reviewed
  repository's `harness.json` at its review pin — a fleet-bound feature's product code
  repository, otherwise the repository holding the feature — with no current-tree,
  default-branch or planning-tree fallback. Without that policy every claim it would judge is
  refused; only a kind-free BLOCKED or ESCALATE stands. QA's steps live in the
  harness-verification-rules skill.
- **Three gates over the started tasks' `always` kinds.** Every reported kind is checked against
  its status under every verdict; an omitted `unresolved` or cmd-less one refuses under every
  verdict; the full satisfied floor binds only a `PASS` with `matrix_ok: true`. `when:` kinds
  stay qa's judgment (DEC-212).
- **Bug-class mapping:** a bugfix's regression test must match the bug's class — a functional bug
  needs a functional regression, a UI bug a Playwright one.
- **Change type per task:** pm tags each PLAN task with `change_type:` (§2); qa reads it and applies
  the matrix. A task missing `change_type` blocks the gate (§2.2).
- **No browser target is not a soft skip by itself:** `ui` is `not_applicable` only when the
  project excludes it with a signed decision; an unrunnable required `ui` is `misconfigured`.
- **Hard gate:** a missing required test kind → `VERDICT: FAIL`, loop back to the dev. Enforced
  against the PR diff, not a self-report.
- **TDD-coverage audit:** beyond running the suite, qa verifies every behavioral change in the diff
  has a test that covers it, written test-first.
- **UI/Playwright is in scope:** qa runs real browser-driven E2E for UI features.
### 9.1 AI/LLM behavior — `ai-dev` authors the eval, `qa` owns the gate

Prompt, model and agent changes are not covered by the ordinary change types — a prompt edit is not
logic, api, frontend or config. They get their own row and their own required kind, so an AI change
with no eval fails the qa gate exactly as a missing unit test does:

| Change type | Required | Notes |
|---|:---:|---|
| `ai_behavior` (prompt / model / tool-integration change) | `eval` | plus `unit` for any deterministic scaffolding around it |

**The scope is those three, and no wider (DEC-70).** A change to a markdown playbook an agent
preloads is graded by **conduct** — a UAT criterion reading a real dispatch — not by a dataset eval,
because for a playbook the dataset and the grader come from one hand and no live behaviour is read.

```json
"ai_behavior": { "always": ["eval"],
                 "when": [{ "kind":"unit", "if":"has_deterministic_wrapper" }] },
"test_kinds": {
  "eval": { "detect": "evals/**|*.eval.*", "cmd": "<project eval runner>" }
}
```

**The division of labour mirrors every other change type** — the specialist authors, the validator
gates:

| Who | Owns |
|---|---|
| **`ai-dev`** | **Authors** the eval: the failure modes that matter, the rubric, the reference dataset, the pass threshold. This is domain work — only the agent that wrote the prompt knows what "wrong" looks like for it. |
| **`qa`** | **Owns the gate.** Runs the eval, enforces its presence via the matrix, and reports the result in `suite` / `matrix_ok` like any other kind. qa does **not** author rubrics — it enforces that one exists and that it passed. |
| **`validator-lead`** | Assesses eval *adequacy* in its panel synthesis — "this eval passes but only covers the happy path" is a finding, not a gate. |

This keeps authorship separate from audit (§3) and makes the eval a hard gate rather than a
qualitative opinion.

**Honest limits, since a passing eval is weaker evidence than a passing unit test:**

- **Non-determinism means a threshold, not a boolean.** An eval passes at a rate against a dataset;
  `pass_threshold` lives with the eval, and qa reports the measured rate, not just pass/fail.
- **A green eval bounds only what the dataset covers.** Coverage gaps go in qa's `coverage_gaps` the
  same as untested code paths.
- **Production monitoring and guardrails are still out of scope for v1.** The gate proves a change did
  not regress the reference set; it does not watch live behavior.
- **The reflexive case remains awkward:** the harness building *itself* is an LLM-behavior system, and
  its own agents are now gated by evals its own `ai-dev` writes. That is an improvement over passing
  on judgment alone, not a resolution.

### 9.2 Repository suites — sharding and the required `integration` context

Run from the repository root. The first command runs integration shard 1 of 4 and records
its execution; the second is the unchanged, complete unsharded integration command:

```bash
python3 .claude/skills/harness/bin/run-unit-tests.py --kind integration --shard 1/4 --manifest /tmp/harness-integration-shard-1.json
python3 .claude/skills/harness/bin/run-unit-tests.py --kind integration
```

**A selected file is not proof of a completed test.** `--manifest` requires `--shard`, and its
path must be outside the watched `.claude/skills/harness/bin/` tree. A crash or cancellation
can leave no manifest; CI refuses missing evidence rather than inventing a successful run.

**Selection and execution** (`.claude/skills/harness/bin/run-unit-tests.py`):

- Unsharded `--kind unit`, `--kind integration`, `--kind all`, and no-argument execution
  retain complete discovery and failure propagation; no arguments selects `all`. Discovery
  uses the selected top-level `tests/unit/test-*.py` and/or `tests/integration/test-*.py` globs,
  not changed files or timing-table keys. Both suite layouts are validated before execution.
- `--shard i/n` applies to any selected kind. Both numbers must be unsigned positive decimal
  integers with `1 <= i <= n`; options may appear in either order. Missing shard/manifest
  values, malformed fractions, repeated options, a manifest without a shard, or combining
  shard/manifest options with `--check-layout` produce a diagnostic and exit 2 before tests.
- The deterministic longest-processing-time partition sorts discovered files by descending
  effective duration, breaking ties by repository-relative path. Each file goes to the
  least-loaded shard, breaking equal-load ties by lowest shard number. Every discovered file
  belongs to exactly one shard; each shard prints its selected paths in lexical order.
  An empty shard succeeds without starting the pool and can write an empty manifest; it
  does not bypass full-suite layout validation.
- `tests/integration/integration-durations.json` is checked-in schema-1 advisory data: the
  attributed per-file integration durations measured on sharded Actions runs: `source_run_url`
  and `source_commit` name the latest run, and an optional `source_runs` list names every run
  whose per-file median a weight is. Its `default_seconds` is the median of the weights. Unknown discovered files use that
  default; stale weight entries add no files. The runner validates the document and positive
  finite durations; CI does not rewrite it or rebalance from concurrent job state. Re-measure
  it from a passing run's shard logs when shard wall times drift apart.
- Attributed worker output, completion-order reporting, worker defaults/overrides, bin-tree
  mutation detection, and each test script's private temporary directory are unchanged
  (`.claude/skills/harness/bin/run_pool.py`). There is no shared-checkout mutation used to
  isolate shards.
- A schema-1 manifest records `tested_commit` from git HEAD, kind, shard index/count,
  `selected_files`, actual `completed_files` path/integer-return-code records from finished
  pool futures, and `runner_exit`. It is written only after started scripts terminate and
  mutation checking finishes. Failing completions and nonzero runner exits remain evidence.

**CI and branch protection** (`.github/workflows/tests.yml`):

- Four `integration-shards` matrix cells, indices 1–4 on `ubuntu-latest`, run the complete
  integration selection partitioned four ways. `fail-fast: false` lets each reach its own
  conclusion. Each uploads its manifest with `always()` under a run/index-specific artifact
  name; no manifest is fabricated when execution did not finish.
- The single non-matrix job ID `integration` remains the required check context; it has no
  display-name override. It depends on both `checks` and `integration-shards` and uses
  job-level `if: always()`. The `checks` job retains the Unit suite and every current gate:
  Validate feature execution state, Plan-route gate, Canonical-reader audit, Instruction-path
  gate, Layout gate, and Repository-state gate. Their command bodies, summary/discovery
  guards, feature-state semantics, and exit-code propagation remain required, not advisory.
- Aggregation checks out the same tested `github.sha`, downloads that run's shard manifests,
  and passes the actual `needs.checks.result` and `needs.integration-shards.result` to
  `.claude/skills/harness/bin/check-integration-shards.py`. Both must be exactly `success`;
  failure, skipped, cancelled, missing, or unrecognized results cannot pass. Download errors
  fail the job, and missing artifacts still reach validation.
- The validator independently enumerates the supplied tested commit with git `ls-tree`,
  filtering exactly top-level `tests/integration/test-*.py` paths. Neither the current
  working tree, duration table, nor partition/selected-file union defines expected coverage.
  It requires a nonempty expected suite and exactly one schema-1 manifest for each of the
  four shard indices, all for that commit, integration kind, and shard count 4.
- Within each manifest, normalized repository-relative completed paths must match selected
  paths exactly, without duplicates; every completed return code and `runner_exit` must be
  zero. Across manifests, every independently discovered expected file must have completed
  exactly once, with no unexpected files. Missing/extra manifests, wrong identities,
  malformed evidence, selected-only records, omissions, and duplicates fail closed.
  An empty individual shard is allowed only when total coverage is exact.

**Cancellation boundary:** shard-only cancellation is supported once the other dependencies
terminate: aggregation runs and refuses a cancelled upstream result or missing completion
evidence. This does **not** promise a conclusion after whole-workflow cancellation or
supersession of an old PR run. The existing `tests-${{ github.ref }}` concurrency group and
main's no-cancellation policy remain; PR re-pushes may supersede their own runs. Live Actions
cancellation behavior and timing require UAT; this contract does not assert a measured speedup.
The workflow cannot protect itself against a PR deleting its gates or dependencies; human
review of workflow changes remains necessary.

**Structure-audit guardrail:** the existing entry paths are the in-process public calls used
by `tests/integration/test-checker-structure-locks.py` and the
`.claude/skills/harness/bin/check-plan-routes.py` CLI's `--consolidation-audit` mode, not a
`check-state.py` hook. Each production invocation creates fresh per-file state, reading and
parsing each participating physical source at most once and indexing each physical/embedded
AST with one parent-aware breadth-first traversal shared by applicable rules. Finding order,
source-error behavior, and CLI verdicts remain unchanged. The structure-lock test retains
its content/filename-keyed test-process parse cache; syntax errors are not cached. That
test-only reuse does not permit production caches across invocations or roots.
`tests/integration/test-structure-audit-single-pass.py` independently checks one traversal
per parsed AST through both entry paths without installing the test-side parse cache.

### 9.3 QA's runner receipts — one recorded run, checked rather than repeated (DEC-255)

QA runs the matrix; `validate-digest.py` no longer runs it a second time. A qa `VERDICT: PASS`
with `suite: pass` and `matrix_ok: true` is checked against the runner receipts QA recorded:
one schema-1 manifest per satisfied claimed active `unit`/`integration` kind, at
`<feature dir>/runs/<run-id>/qa/manifest-<kind>.json` in QA's validator-lead run, written with
`--shard 1/1 --manifest` by the runner of §9.2 from QA's managed checkout. DEC-255 holds the
production command, the commit rule and the trust boundary; in short:

- **The same validator CI runs.** Expected files and exact coverage come from
  `check-integration-shards.py` (`discover_expected`, `evidence_defects`) at the receipt's
  tested commit, never from the receipt's selection, HEAD or the working tree.
- **Location from runtime identity.** The exact feature, QA's and its validator-lead parent's
  live claims and the lead's one open registered run choose the file; a digest artifact never
  does. `kinds: []` is refused, never read as every kind.
- **Which commit.** A validate run's receipt is at `review_sha` or a descendant changing only the
  feature's own directory; a fix run's (`fix-c<N>-validator` with `harness_mission: fix`) is at
  the trusted checkout's HEAD, a descendant of `review_sha`, with the tree clean outside the
  feature's own directory.
- **Refusal and repair.** An invalid receipt refuses the PASS at exit 2, naming every bad file
  and the exact command that rewrites it; there is no fallback run. QA's grant covers
  `runs/*/qa/manifest-*.json` only.
- **Local with the run.** The receipts stay in the local run record, a working file nobody commits
  (DEC-263).
- **Trust boundary.** This checks recorded execution against git; it does not catch a
  deliberately forged complete receipt. The PR CI suite of §9.2 is unchanged and is that
  backstop.

**Candidate versus installed.** When a feature changes these gates, the hooks enforcing its own
validate run are the installed control-plane copies, not the candidate source under review. Its
QA records the host launcher's path, version and hash and the candidate's source pin separately,
proves candidate behavior with tests run from `review_sha`, and never claims the installed hook
behaved as the candidate does. Candidate receipts are still produced in the local run record; the
host is not redeployed mid-run.

---

## 10. The orchestrator

**Definition:** the orchestrator holds one *feature's* context, delegates to the three leads,
receives their feedback, makes priority adjustments, and repeats. It plays a project-management
*function*, but it is **not** named "PM" — that belongs to the `harness-pm` persona. It is not a
domain persona and belongs to no squad.

**One orchestrator per in-flight feature (DEC-120):**

- **The orchestrator is a spawned agent**, `harness-orchestrator`, running at layer 1 below the main
  session and following the `/harness` playbook. It is *not* the main session. Several run
  concurrently, one per flow, each with a fresh bounded context — which is the whole reason it was
  moved off the main session, whose context is your entire chat and was the dominant cost line
  (DEC-114).
- **It has no user channel.** A subagent cannot call `AskUserQuestion`, so every approval, question
  and briefing bubbles one tier further, to the main session, which asks you and re-delegates. That
  is the existing `open_questions` → ask → `resume_from` mechanism (§2.1) applied one tier up — not
  new machinery.
- **"The runner" is not a separate actor** — it is the orchestrator's *delegate-to-a-team*
  subroutine (the `harness-team` skill). Delegating to one persona still goes through that persona's
  lead (§10.2); delegating to a team = run that team's DAG.

### 10.1 The loop

1. **Read context** — `BRIEF.md`, `plan.yaml`, `feature.json` and the latest accepted run digest's
   `open_questions`, held **on disk, re-read each cycle** (thin, resumable — recovers after a
   context reset). The latest accepted run digest is runs/<run-id>/digest.md of the last
   feature.json runs entry that is closed (its verdict is not PENDING) and not refused (it carries
   no refusal mapping and no legacy return_disposition: refused); a BLOCKED verdict without either
   marker is accepted. When no entry qualifies, no digest has been accepted: record that as none
   accepted, never as an accepted digest with no open questions.
2. **Decide next** — next task / persona / team per PLAN order + any pending adjustments.
3. **Delegate** — hand a whole team to its named lead, or a single task to the lead that owns the
   relevant persona. Never to a member directly (§10.2).
4. **Receive feedback** — collect each `VERDICT` + `DIGEST`.
5. **Adjust** — close the run in `feature.json`; route (loop-back, insert a gate, escalate, or send **pm** to
   re-plan).
6. **Loop** — until PLAN is done, blocked, or awaiting the user.

**Authority boundary:** the orchestrator makes *execution-time* adjustments (loop-back, insert a
review, reorder, escalate); *plan-level* changes (new tasks, changed decisions) are delegated to
**pm**. The orchestrator conducts; it does not re-plan. "Who owns `PLAN.md`" stays unambiguous.

**Model authority:** a dispatch never chooses a model. Each persona runs on its frontmatter role
alias, and `.omp/config.yml` pins `task.perCallModel: "off"`, so OMP refuses a per-call `model` from
every caller, the main session included. A task that seems to need a stronger model is an
escalation: raise it in `open_questions` with evidence, decided above the dispatcher and recorded
(DEC-155).

### 10.2 Org shape — hierarchical, three layers below the main session

> **Verified (DEC-100): hierarchical works. The flat fallback is not needed.** A subagent
> spawned three subagents in one turn and all three returned.
>
> **`task.maxRecursionDepth: 3` in `.omp/config.yml` encodes this org exactly** (DEC-120) — depth
> counts layers *below* the main conversation, and `check-omp-port.py` asserts the value:
>
> ```
> main session (user channel)   layer 0 — not counted
>   └─ orchestrator             layer 1   ✓ can spawn      one per in-flight feature
>       └─ lead                 layer 2   ✓ can spawn
>           └─ team members     layer 3   ✓ run, no task tool
>               └─ anything     layer 4   ✗ unreachable
> ```
>
> The original depth measurement was taken under Claude Code at cap 3: layer 1 spawned, layer 2
> spawned, layer 3 reported its spawn tool absent, layer 4 never ran.
>
> **"Members are always leaves" is enforced twice in the agent files and once by the host.** Every
> member's frontmatter carries `spawns: []` and no `task` tool, and OMP's recursion cap refuses a
> fourth layer even if one were granted. Who may spawn whom is native `spawns:` policy, and
> `check-omp-port.py` requires every agent to declare it as an explicit list.

- **orchestrator** (layer 1, spawned — one per in-flight feature, DEC-120): delegates a *whole team*
  to that team's named lead, or a *single task* to **the lead that owns the persona for that task** —
  never to a member directly.
  **There is no orchestrator→member path.** Even a one-task request enters through the relevant lead,
  which matches the task to a member by `consult-when` and delegates. This keeps one rule with no
  exception: the orchestrator talks to leads; leads run their squads.
  - *Why no shortcut:* a direct-to-member path would bypass the lead's routing, its assessment of
    the result, and its Expertise — the three things a lead exists for. It would also give the same
    work two possible shapes depending on how it was requested.
  - *Cost accepted:* one extra spawn for trivial single-task work. In exchange, the orchestrator sees a
    uniform stream of consolidated DIGESTs, and no work is ever unassessed.
- **Three domain leads** — `product-lead`, `eng-lead`, `validator-lead`. Each is granted the spawn
  tool. **The team's `lead:` field selects which one hosts that team's DAG** — there is no generic
  lead parametrized per team. The host lead preloads the `harness-team` skill, spawns its squad members, runs the DAG
  (gating and loop-backs within the team), and returns a **consolidated DIGEST** up.
- **Members** (doer and reviewer personas): spawned by the host lead. **Always leaves.**

**What the leads are FOR: they MANAGE.** A lead receives a request in its domain, identifies which
specialist should do the work, **spawns that member and delegates the task**, then assesses the
result and reports up. The canonical flow:

```
You: "change the UI so X"
  → orchestrator: recognizes this is engineering → delegates to eng-lead
      → eng-lead: identifies this as a UI task
          → SPAWNS harness-frontend-dev, delegates the task
          ← frontend-dev returns VERDICT + DIGEST + artifact
      ← eng-lead assesses the work, reports one consolidated DIGEST up
  ← orchestrator closes the run, decides next step (or briefs you)
```

The orchestrator **monitors** the leads; the leads **run their squads**. The orchestrator does not
reach past a lead into its squad.

**Each lead also reports out** — progress, assessment in its domain, its squad's `open_questions`,
risks and proposed next steps. That reporting feeds the CEO briefing.

**Constraints on the shape:**

- **Exactly one host per team.** The `lead:` field names it, and that host solely owns the run dir,
  `state.yaml`, cycle counters and the consolidated DIGEST. A team is never conducted by two leads.
- **A lead never spawns a lead, and squad isolation binds only `build`** (DEC-118, DEC-224). The
  `plan`, `validate` and `fix` teams host personas from other squads — read-only readers, pm's
  goal-check, the owning dev as a fix member — under one host lead; only the *host* lead spawns, so
  there is exactly one spawning tier inside a team run. A lead is never a step of another lead's DAG:
  the architecture reading at plan time is the `scope` reader's (code-reviewer), not eng-lead's.
- **All three leads exist as spawnable personas, spawned by the orchestrator.** Within a team a lead
  **hosts** — it is never also dispatched as a step of the DAG it runs. That is explicit for the
  panel: *"THE FAN-IN IS NOT A STEP. `validator-lead` hosts this DAG and does the assessment itself
  in its consolidated DIGEST"* (`teams/validate.yaml:3-6`) — a synthesis step would be the lead
  paying a spawn to do its own job. The flat variant — the orchestrator hosting a DAG itself — is
  dead (DEC-100), and since issue #83 the orchestrator does not even preload `harness-team`.
- **Keep user-approval steps at team boundaries, not mid-DAG inside a lead.** A subagent cannot call
  `AskUserQuestion`, so a lead can never pause to ask you. Questions ride up via `open_questions`
  to the orchestrator, which surfaces them to the **main session** — the only tier that can ask.
- **Parallel fan-out from inside a lead is VERIFIED** (DEC-100) — a subagent issued three spawn
  calls in a single turn and all three returned. `validator-lead` runs its reviewer panel in
  parallel, as one `task` call with several `tasks[]`; the serial fallback and the
  hand-the-panel-to-the-orchestrator workaround are both unnecessary. Size panels against OMP's
  `task.maxConcurrency`, which defaults to **32** concurrent subagents (omp 19.1.0) and which this
  repository does not override (DEC-81).

**Where the team-runner logic lives.** The algorithm is single-sourced in the `harness-team` skill
(`.claude/skills/harness-team/SKILL.md`) and hosted by **the team's named lead**. The flat variant —
the orchestrator hosting a DAG itself — is dead (§below, DEC-100), and since issue #83 the
orchestrator **no longer preloads this skill**; it reads it by path in the rare case it needs the
algorithm.
In hierarchical mode the orchestrator's context stays
tiny — member spawns and DIGESTs live in the lead's context, and the orchestrator sees one
consolidated DIGEST per team.

### 10.3 The CEO briefing

Three things trigger it — deliberately *not* every team completion:

| Trigger | Why |
|---|---|
| **`ship-feature` completes** | the natural ship decision |
| **A lead returns `BLOCKED`** | work cannot proceed without you |
| **On demand** — you ask "where are we?" | the main session relays to that flow's orchestrator; you never address a lead directly |

The `plan` run completing is **not** a briefing — it is the plan approval gate, where you sign the
plan, the prototype if any, and the one rework ruling together (DEC-226). The three user-facing
moments stay distinct: an **approval** signs an artifact, a **question round-trip** answers one thing,
a **briefing** is the consolidated cross-team view plus an instruction request.

How it runs:

1. **No report round is spawned (#80). The orchestrator reads every run's `digest.md` from disk**,
   including runs from phases it did not host — under DEC-159 it is a per-phase successor and never
   received those digests in context. `feature.json` `runs:` names them. A "report on your domain" quotes the retired phrase to forbid it
   spawn buys a re-narration of a file on disk; DEC-69 assumes exactly this in holding that the
   cross-lead view costs no extra spawn. A lead is spawned here **only** when a specific question
   its digest does not answer needs one, and then only that lead.
2. The cross-team picture is assembled from those digests: progress · assessment · each squad's
   `open_questions` · risks and proposed next steps. **Every squad that ran is represented, and the
   briefing cites the digest path each summary came from** — so "this squad had nothing to say" and
   "this orchestrator never saw that phase" stay distinguishable, which is the guarantee the report
   round used to provide. A squad that genuinely did nothing is recorded as such, not omitted.
3. Orchestrator assembles one briefing: each lead's summary, all open questions across teams,
   resolved escalations, proposed next steps, the goal-check result (one grade per perspective, with
   each SC's outcome under it), the feature's measured spend (§15.5), the judgements made since the
   last briefing (§11.3), the **UAT** if one is required, and the **Expertise curation** block.
4. Writes it to `.harness/features/<FEAT>/notes/ship-review-<runid>.md`.
5. **Returns it to the main session, which presents it to you and requests instructions.** The
   orchestrator writes the briefing but cannot deliver it — it has no user channel (§10). You
   decide: ship, fix first, re-scope, or stop — and give feedback (§5.5).

**Write it in plain English with light technical detail.** This is the one artifact addressed to a
human rather than to another agent, and the `handoff.md` bounded-length rule applies to it as much as
to a DIGEST. IDs and paths are available as supporting detail; they are not the summary. A briefing
that reads as ID shorthand has failed at its only job.

```
FEAT-01 · SSO login with Google                         branch harness/sso

Product     Plan delivered as scoped. One open question resolved with eng:
            Google-only for v1 (recorded as D-07, needs your sign-off).
Engineering Built across backend and frontend. Two fix cycles — both from
            the qa gate, both closed. No architecture concerns.
Validation  Tests pass, coverage complete. Security clean. One advisory
            note on the UI: focus ring is faint in dark mode. Not blocking.

Goal check  end user: partial — SC-02 met (sign-in flow test passes; fail-first shown);
            SC-05 needs you: it's a judgement about how the screen feels.
            operator: met — SC-07 met (no credentials in logs — checked).

UAT         Ready — 1 step, ~2 minutes.                      << BLOCKING
            Sign in with Google from a signed-out browser and tell me
            whether the screen feels consistent with the rest of the product.

Expertise   Applies unless you object:
            eng-lead — merging two overlapping notes about migrations needing
              the seed script on a cold database; dropping one about a folder
              that no longer exists.
            validator-lead — dropping an old note that a newer one replaced.
            product-lead — nothing to change.

Next        Ship, fix the focus ring first, re-scope, or stop.
```

**Merge is never automatic**; it follows your instruction here. And a feature with an unrun required
UAT cannot be shipped, whatever else is green.

### 10.4 The team digest (the up-channel contract)

**One artifact type at every tier.** A member reports a **digest** to its lead; the lead **collates
and assesses** those into its **team digest** and reports that to the orchestrator; the orchestrator
assesses across teams. There is no second document class — the lead's output is a digest of digests,
written to `<run_dir>/digest.md` (DEC-119).

```js
yield({data: {
  "VERDICT": "FAIL",
  "DIGEST": {
    "headline": "export build lands but QA found no fail-first evidence for SC-02",
    "team": "build",
    "steps_run": 3,
    "cycles_used": 1,
    "members": [
      {"step": "implement", "persona": "harness-backend-dev", "verdict": "PASS", "headline": "export endpoint streams CSV", "files_touched": ["src/export.py"]},
      {"step": "qa", "persona": "harness-qa", "verdict": "FAIL", "headline": "SC-02 lacks fail-first evidence", "files_touched": []},
      {"step": "advise", "persona": "fable-advisor", "status": "skipped", "reason": "agent not resolvable on this host"}
    ],
    "must_fix": ["record fail-first evidence for SC-02"],
    "files_touched": ["src/export.py"],
    "branch": "feat/export",
    "open_questions": [],
    "escalations": [],
    "expertise_update": [],
    "adequacy_notes": [],
    "sc_status": [],
    "needs_approval": "none",
    "severity_max": "none",
    "matrix_ok": false,
    "coverage_gaps": ["SC-02 has no fail-first evidence"],
    "findings": [],
    "readers": [],
    "amendments": []
  },
  "artifact": "<run_dir>/digest.md"
}})
```

**The object above is the lead's live return. The lead writes the human report first; only the
validator appends its fenced YAML record to `<run_dir>/digest.md`.**

The object is the machine channel: the orchestrator routes on `VERDICT` and `DIGEST` and never
opens the artifact (§8). The prose already in the artifact is the human channel: ranked `must_fix`
with its ordering reasoned, the assessment only the lead could make, dismissals with reasons, and
open questions. Once validation succeeds, the durable file holds both without asking the lead to
copy the object. The lead never authors the fence. A structurally identical final mapping is not
duplicated; a changed validated object appends a correction instead of rewriting history.

The persona schema requires every property shown, including the conditionally meaningful roll-ups.
A team that escalated nothing writes `escalations: []`; one that changed no repository writes
`branch: none`; one whose PASS needs no qualification writes `adequacy_notes: []`. Null and omission
are not alternatives. The canonical lead schemas, not this example, own the exact fields and enums.

Each member that ran uses the closed five-key shape `{step, persona, verdict, headline,
files_touched}`. Only the optional external `fable-advisor` may instead use the closed skipped shape
`{step, persona, status, reason}`. Skips do not enter worst-wins, but at least one member must have
run before the lead may claim a verdict. `validate-digest.py` rejects a team verdict better than its
worst member; reporting worse is allowed when the lead has evidence its members could not see. The
plan-team reader carve-out (DEC-123) is the one exception: in a feature with mission plan, a
`harness-product-lead` `team: plan` digest may rank a reader member's FAIL as PASS only when every
finding attributed to that reader is recorded in the feature's `plan.yaml` `panel.findings` with
`disposition: resolved`, checked on disk; the check fails closed, keeping worst-wins, on any open,
absent, mismatched or unattributable finding, a missing, duplicated or mislabelled reader step, a
non-plan dispatch or an unloadable plan.

`adequacy_notes` qualifies a PASS. It neither gates like `must_fix` nor reaches the user like
`open_questions`; it prevents a green verdict from being read more broadly than the work performed.

**Escalations are recorded, not just routed.** An `escalations` entry captures the question, the lead
that raised it, where it was routed, **and how it was resolved** — so a lateral lead-to-lead decision
leaves a durable trace instead of living only in one lead's context. Two rules follow:

- **A resolution that changes the plan must be promoted.** If the answer is a real architectural or
  scope choice, `recorded_as` names the resulting `D-NN` in `PLAN.md ## Decisions`, and it is
  approval-gated like any other decision. An escalation resolution is **not** a back door around your
  approval.
- **Resolutions are logged.** The orchestrator appends each to `.harness/logs/<date>.md`, so "who
  decided this, and when" is answerable later without replaying a run.

### 10.5 Escalation terminus

`lead → orchestrator → user`.

- A member returns `BLOCKED` / `ESCALATE`, or `max_cycles` is exhausted → the lead stops that branch
  and rolls it up.
- The orchestrator's rules on receiving an escalation:
  - **`BLOCKED`** → surface to the user (a blocked member cannot be fixed by retrying)
  - **`FAIL` with `must_fix`** → delegate a fix cycle
  - **plan-level defect** (wrong tasks or decisions) → delegate to **pm** to re-plan
  - **ambiguity or a needed decision** → surface to the user
- The orchestrator never silently retries past the team's `max_cycles`.

**When `max_cycles` is exhausted — exactly what happens.** Two counters exist, they bound different
things, and **they have different owners** (DEC-119):

| Counter | Lives in | Owned and written by | Bounds |
|---|---|---|---|
| step `cycles` | run `state.yaml` | **the lead** | retries of one step, within one run |
| `len(runs)` / `max_total_runs` | `feature.json` | **the orchestrator** | TOTAL runs, informational only (issue #79). Cycles count rework, so nothing counted runs — FEAT-03 ran 19 against a 6-cycle count and tripped nothing, and DEC-178 deleted cost, the other long-feature signal. `check-state.py` INV-22 NOTES a crossing and never gates: a long feature is fine when each run is efficient, resolves issues and advances the SCs. The count is a FLOOR — main-session-direct segments are not runs |
| `cycles_used` / `max_total_cycles` | `feature.json` | **the orchestrator** | REWORK across every run of the feature — FAILs routed back, unmet-SC re-dispatches, lead-reported send-backs. A clean first-pass run contributes zero (DEC-157) |

The split follows the file ownership that already exists (§11.3/§11.4) and is enforced by the domain
hook: a lead is **blocked** from writing `feature.json`, so it cannot increment the feature counter
even if told to. The lead reports cycles spent in its team digest; the orchestrator increments from
that. The tier that can see across runs is the tier that bounds them. Exhausting either terminates the loop, and the sequence is:

1. **Stop that branch.** No further retry of the failing step. Other independent branches of the DAG
   are allowed to finish — exhaustion fails a branch, not necessarily the whole team.
2. **Preserve everything.** The run's `state.yaml` keeps the per-step history; the branch and all
   commits stay; nothing is reverted or abandoned. The feature's `status` stays where it is — it is
   **not** moved to `done` or `abandoned`, because closing a feature out is your call,
   not the orchestrator's.
3. **Roll up `VERDICT: BLOCKED`** with the accumulated `must_fix`, the number of cycles spent, and
   **what was tried each cycle** — an exhausted loop is only actionable if you can see why it did not
   converge.
4. **Trigger the CEO briefing** (§10.3) — `BLOCKED` from a lead is one of its three triggers.
5. **You decide:** raise `max_total_cycles` (through `feature-record.py raise-cycles`, which records
   the `budget_decisions` entry INV-39 requires — DEC-157) and continue, re-scope the feature via
   `pm`, take the partial work, or abandon it. Inside the signed rework ruling (§11.3) the
   orchestrator never asks; exhaustion of that ruling is what brings the question to you.

**A `BLOCKED` feature is reported, not forgotten** — the state-consistency check surfaces it at every
`/harness` entry until you resolve it.

> ⚠️ **You may work another feature meanwhile — in another worktree.** A git worktree is the unit of
> concurrency (§15.2, DEC-95) and each worktree has its own `.harness/`, so a feature's station and
> open run stay singular *within* a flow while N flows run at once — which is exactly what DEC-120's
> one-orchestrator-per-feature shape exists to allow. What does **not** work is two flows sharing one
> checkout: mutator serialization is per-team rather than cross-feature, and committed Expertise
> files, daily logs and `PLAN.md` task statuses would then have two writers. So a `BLOCKED` feature
> blocks **its worktree**, not you.

### 10.6 Two orchestration modes, one contract

- **Team mode (declarative):** the team YAML fixes the step order; the host executes the DAG.
  DIGEST-predicate routing applies here too — the host may *insert* a gate (pm `flags:[security]` →
  add `security-reviewer`) or halt, but may **never** reassign step ownership or invent steps
  outside the team's personas.
- **Ad-hoc `/harness` mode:** the orchestrator reads `plan.yaml`, `feature.json` and the latest
  accepted run digest (§10.1), then routes the *next* persona using VERDICT + DIGEST.

In both, **the orchestrator routes; members never pick who runs next.**

---

## 11. Features and runs — the execution state model

Three tiers, each with exactly one writer. This exists because an LLM host cannot carry state across
turns: every counter, status and SHA is read from and written to disk, never held in memory.

```
.harness/
  BRIEF.md  PLAN.md              ← project: what & how (pm-owned, approval-gated)
  features/
    FEAT-01-sso/
      feature.json               ← feature: live execution state (orchestrator-owned)
      runs/
        2026-07-26-01-product/state.yaml    ← product-lead owned
        2026-07-26-02-eng/state.yaml        ← eng-lead owned
        2026-07-26-03-eng/state.yaml        ← eng-lead owned
        2026-07-27-01-validator/state.yaml  ← validator-lead owned
        2026-07-27-02-eng/state.yaml        ← eng-lead owned (fix cycle)
```

**A feature has N runs, and runs are per-squad.** `ls features/<FEAT>/runs/` is the complete
history of that feature, in order, with the squad visible in each name. This also makes every
`state.yaml` **single-writer** — a run belongs to one squad, so one lead owns its file.

**ONE branch and ONE PR per feature** — not per run. All runs for a feature commit to
`harness/<slug>`.

### 11.1 Declaration vs live state

| | `PLAN.md ## Features` | `feature.json` |
|---|---|---|
| Nature | **declaration** (intent) | **live state** (reality) |
| Owner | `pm` | **orchestrator** |
| Approval-gated | yes — part of what you sign | no — it is tracking |
| Holds | FEAT-01 is SSO, traces to SC-02, comprises T-04/T-05 | branch, PR, runs so far |

`feature.json` never restates the declaration; it references `FEAT-01`.

**A feature's station lives ONLY in `plan.yaml`'s top-level `status:`** (FEAT-41). It is one
lowercase vocabulary — `backlog`, `plan`, `ready`, `building`, `review`, `done`, `abandoned` —
shared with each task's own `status:`. The first six have board columns whose capitalised names
are derived from the lowercase values; the terminal station `abandoned` has no column.
`feature.json` holds no `status` key at all, and the schema refuses one because
`additionalProperties` is `false`.

This inverts what this section said until FEAT-41: that feature status lived only in
`feature.json`. The reasoning then was that a feature's progress is execution reality while a plan
is a contract. What that produced was two files recording one fact in two vocabularies, and the
drift was measurable — a board mapping, a validator and a plan disagreeing about the same feature.
The orchestrator still owns the transition; it now writes it through `plan-merge.py
set-feature-station`, the single validated write route to that file.

### 11.2 Four levels

| Level | Where | Question | Example |
|---|---|---|---|
| **perspective** | `BRIEF.md ## Done when — by perspective` | for whom is it done, and what do they see? | "**end user** — I sign in with my Google account in under three clicks" |
| **SC-NN** | `BRIEF.md ## Success criteria` | what observable outcome discharges that perspective, and how is it verified? | "SC-02 (end user): a returning user signs in with Google in under 3 clicks — verify: automated" |
| **FEAT-NN** | `plan.yaml` | what unit of work delivers it? | "SSO login with Google" |
| **D-NN** | `plan.yaml decisions:` | how, architecturally? | "Use Supabase social login" |
| **T-NN** | `plan.yaml tasks:` | what concrete steps? | "Configure Supabase Google provider" |

**The test: an SC survives changing your mind about implementation.** Swap Supabase for Auth0 and
SC-02 is unchanged, FEAT-01 is unchanged, but D-03 and several tasks change. A technical dependency
is therefore a **decision**, never a criterion. This matters because `pm` goal-checks **SC outcomes
per perspective** against the approved BRIEF (§13): if implementation choices were logged as
criteria, the goal-check would "verify" that you delivered your own technical decisions rather than
the outcomes you committed to — passing green while missing the point.

**There is one statement of done** (DEC-231): the perspective block, discharged by SCs, traced by
tasks. There is no `## Goal` prose and no `REQ-NN` layer between them. **Coverage is computed, never
tracked**: an SC is covered when at least one task `traces:` to it, and that task's `traces:` is what
the `scope` reader checks at plan time — an orphan SC, or a trace to an SC that does not exist, is a
plan finding, not a build discovery. `check-state.py` INV-38 refuses a BRIEF with a perspective no SC
discharges, or an SC tagged with no perspective.

```yaml
# plan.yaml — the DECLARATION, written only through plan-merge.py. REAL YAML (DEC-182).
# pm authors tasks and decisions; the orchestrator may run set-task-station and
# record-panel (DEC-229); files: anchors are path, path#symbol or {path, quote} (DEC-232).
schema: plan/1
feature: FEAT-01

approval:                          # sign-approval only (main session); any task-set change resets it to pending
  status: approved
  approved_by: <name>
  date: 2026-08-06

decisions:                         # pointers; reasoning lives in .harness/harness/docs/DECISIONS.md
  - id: D-03
    choice: Use Supabase social login rather than hand-rolled OAuth
    because: auth is not our differentiator and Supabase is already our DB
    dec: none                      # a plan-local choice that never became a repo ruling

decisions_affected: []              # explicit claim: no existing decision is affected (DEC-254)

tasks:
  - id: T-04
    title: Configure Supabase Google provider
    traces: [SC-02]                # SC only — D-NN lives in decisions:
    change_type: config
    execution_mode: team
    execution_agent: harness-backend-dev
    depends_on: []
    status: done
    files:                         # path, path#symbol, or {path, quote}; never path:NN (DEC-232)
      - supabase/config.toml
    verify: |                      # literal `|`, never folded `>` — a byte-exact contract
      supabase status
    intent: |                      # the LITERAL dispatch prompt, not narrative
      Enable the Google auth provider in supabase/config.toml, with client id and secret
      read from the environment rather than committed.
```

**Nothing in `plan.yaml` is prose for a human.** Human-facing intent lives in `BRIEF.md`. The one
long field, `intent:`, is the literal dispatch prompt the doing agent receives.

**Decision dispositions are part of the declaration, including a one-task patch** (DEC-254).
The shipped template, `.claude/skills/harness/templates/plan.yaml`, starts with
`decisions_affected: []`: an explicit claim that no existing decision is affected. Otherwise each
row has exactly `dec` (a DEC identifier), `disposition` (`keep | amend | strike`), `clause`
(nonempty verbatim source text), `successor` (the string `none` for keep, a plan-local D id or
indexed DEC for amend/strike), and `reason` (one nonempty line). The shared loader validates
shape whenever the block is present but permits absence for legacy readability.

New-plan creation alone stamps `drafted_at` from the writer's UTC clock; callers cannot supply,
change, null or insert it through later set-key or apply/merge operations. Ordinary edits preserve
the existing stamp or its absence, without backfill. The per-project `harness.json` key
`decision_dispositions_era_start` sets the creation boundary: a pending, nonterminal draft with a
writer stamp at or after that timezone-qualified activation instant must carry the block.
New-install `null` means every newly stamped draft; a missing key preserves pre-adoption
behavior. Pre-activation stamped drafts and undated legacy plans are grandfathered. Approved
and terminal history skip this drafting rule, since the quoted clause may disappear after
signature. On the stamped pending-draft path, malformed non-null timestamps produce diagnostics,
not exemptions; signature date, file mtime and feature start do not determine eligibility.

The existing `plan-merge.py check` requires the eligible draft's block, accepts `[]`, and resolves
each DEC against the product segment's index. Keep/amend cannot target STRUCK entries, with status
matched case-insensitively. Each clause must occur exactly in that DEC's own heading section,
not another section or normalized text. Amend/strike successors must resolve to this plan's
`decisions:` id or an indexed DEC, and a task's normalized `files:` anchor must own the segment's
DECISIONS.md. Row diagnostics name the list index and DEC and fail the existing check; malformed
shape is a loader error. These are plan checks, not a general decision-freshness detector or
DEC-205's decision-file anchor-rot check.

The scope reader independently searches touched surfaces and governing decisions for omissions
or an unjustified empty list, leaving mechanically resolvable defects to the script. Under
DEC-188, a flat contradiction is struck; merely dated, narrowed or partly overtaken decisions
are amended unless the operator expressly authorizes a softer strike. See the canonical draft
and scope prompts in `.claude/skills/harness/teams/plan.yaml`. The patch contract in
`.claude/skills/harness/references/patch-lane.md` requires the same block and check, without adding
a pre-build panel.

**Why not markdown, and why not a fenced block inside markdown.** The format this replaced was
markdown containing `key: value` lines — parseable by no YAML library, so three scripts hand-rolled
regexes and each invented its own rule for what a value may contain. `safe_load` over every task
block in the four live plans fails on 35 of their 36 blocks. 26 fail because `files:` begins with a
backtick, a reserved YAML indicator — four of those also carry a backticked `verify:`, and one is
also `execution_mode: **SPLIT`, which reads as an alias; they are the same blocks, not disjoint
sets. The other 9 fail because `execution_mode: <mode> — reason: …` puts a second `": "` inside a
plain scalar, and that cause matters more: a backtick is visibly decoration, but a sentence
containing a colon is just a sentence. A fenced `yaml` block was considered and refused — it is
the same mixture with a border round it, and an author who decorates a value today decorates it
inside a fence tomorrow.

**Both formats are legal, and the migration is forward-only.** Existing `PLAN.md` files are never
rewritten and never converted; a feature keeps the format it was planned on until it ships. Its
reader is a MIGRATION-WINDOW reader: it stays while any unshipped feature still carries `PLAN.md`,
and goes once none does. A feature carrying both plans is a half-finished migration and
`check-plan-routes.py` refuses it. DEC-182 records that an earlier draft of this paragraph called
that reader permanent, and that the claim was wrong and untested.

### 11.3 `feature.json` — orchestrator-owned, execution facts only

```json
{
  "feature_id": "FEAT-01",
  "branch": "harness/sso",
  "pr": 214,
  "review_sha": "def5678",
  "cycles_used": 2,
  "max_total_cycles": 10,
  "mission": "plan",
  "rework": { "rounds": 3, "wall_clock_minutes": 240, "decision": "notes/answers-FEAT-01-signature.md" },
  "judgements": [
    { "at": "2026-07-27T08:02:11Z", "by": "harness-orchestrator", "kind": "mission",
      "decision": "plan", "reason": "new public endpoint and a schema change; grilling could not bound the files" },
    { "at": "2026-07-27T10:41:03Z", "by": "harness-orchestrator", "kind": "regate",
      "decision": "T-04 only", "reason": "one substance finding names T-04; the form finding was fixed in place" }
  ],
  "budget_decisions": [],
  "runs": [
    { "id": "2026-07-27-01-validator", "squad": "validator", "agent": "harness-validator-lead", "verdict": "FAIL",
      "started_at": "2026-07-27T09:30:00Z", "ended_at": "2026-07-27T09:52:40Z", "tokens": 184210 },
    { "id": "2026-07-27-02-eng",       "squad": "eng",       "agent": "harness-eng-lead",       "verdict": "PASS",
      "started_at": "2026-07-27T10:44:12Z", "ended_at": "2026-07-27T11:20:05Z", "tokens": null }
  ],
  "max_total_runs": 20,
  "github": { "milestone": 7, "parent": 214, "issues": { "T-01": 215 } },
  "factory": { "repo": "acme/app", "parent": 214 }
}
```

**Fourteen keys, and no fifteenth.** `.claude/skills/harness/schemas/feature.json` is the authority
(DEC-191). **Seven are required** — `feature_id`, `branch`, `pr`, `review_sha`, `cycles_used`,
`max_total_cycles`, `runs`. **Seven are optional**: `max_total_runs` (omit to inherit harness.json);
`github` and `factory`, which appear only once a feature has been mirrored to GitHub or decomposed by
the factory; and the four FEAT-59 ledgers — `mission`, `rework`, `judgements`, `budget_decisions` —
whose absence means the feature predates them or has not reached that point. There is no `status`
key: the feature's station is `plan.yaml`'s top-level `status`, written by `plan-merge.py
set-feature-station`, so ONE file records it. The key set is **closed** —
`additionalProperties: false` at the top level and inside every object — and it is enforced **at
write time**, not by a human noticing a stray key in review. Every FEAT-59 key is written by
`feature-record.py` (`set-mission`, `set-rework`, `judgement`, `raise-cycles`, `run-start`,
`run-end`); `sign-approval --rework` on `plan-merge.py` writes `rework` from the signature.

Field notes that are not obvious from the sample: `feature_id` is a **join key ONLY** — no name, no
traces, no task list, because those live in the plan, which is what you approve, and duplicating
them here would let an agent redefine what `FEAT-01` means without your signature. `pr` is `null`
before a pull request exists. `review_sha` is pinned per validate round; the branch is
feature-level, so this is too. `cycles_used` counts a fix-loop budget that **spans runs**.
`max_total_runs` is INFORMATIONAL (issue #79). A run's `tokens` is the count the dispatch result
carried, or `null` when it carried none — `null` is never `0` and is never estimated, so a reader can
tell an unmeasured run from a free one (DEC-227).

**`mission` is the harness's own proportionality judgement**, `patch` or `plan`, made at the end of
grilling and confirmed or overridden by you in the same dialog (DEC-225). `patch`: one product run
writes a ≤120-line BRIEF and a one-task `plan.yaml`; after signature, build → validate → ship, with
no panel and no goal-check run. `plan`: the `plan` team runs first (§13). `/harness-plan` and
`/harness-patch` refuse to start on a grilling artifact with no `## Mission` block.

**`judgements[]` is the ledger of every autonomous judgement** (DEC-230): `{at, by, kind, decision,
reason}`, `kind` one of `mission | finding_kind | regate | continue | succession`, `reason` one line.
`check-state.py` INV-40 refuses a `mission` with no `mission` entry, a FAIL run followed by another
run with no `regate` entry, and a handoff with runs after it and no `succession` entry. You audit
the ledger after the fact and overrule from the return; the overrule rate is the trust KPI.

**One lifecycle field: `status`, recorded in `plan.yaml` and read from there. Its seven values are
lowercase and case sensitive.**

| `status` | What it means |
|---|---|
| `backlog` | filed, but not yet planned |
| `plan` | BRIEF and `plan.yaml` being authored — **not yet signed** |
| `ready` | plan signed, waiting to be dispatched |
| `building` | a build is running |
| `review` | validating **or** waiting on the operator |
| `done` | final records written on the feature branch; shipped once the default branch reads `done` too (DEC-262) |
| `abandoned` | stopped without shipping; nothing executable remains |

**There is NO `phase` field, and no lifecycle vocabulary other than these seven.** If you remember
a separate phase field alongside a four-value status, both are gone: they collapsed into this one
field, and nothing translates between the old values and these.

The first six values have GitHub board columns. `factory_config.station_column` derives their
capitalised board names, so `plan.yaml` records `building` while the board displays `Building`.
`abandoned` is the terminal station with no board column. A capitalised board name is
not a valid on-disk station.

The board retains one real collapse: `Review` cannot distinguish a review panel that is running
from one waiting on the operator. An abandoned feature stays distinguishable from a shipped one in
`plan.yaml` rather than being folded into `Done`.

**The cycle budget has teeth (DEC-157), and so does the rework ruling (DEC-226).** `max_total_cycles`
bounds *retries* and is **hard**: `check-state.py` INV-39 refuses `cycles_used > max_total_cycles`,
and exhaustion stops the flow as `BLOCKED`, because a runaway fix loop is a real failure mode with no
natural end. It counts **rework only** — a first-pass run is bounded by the plan's task list and adds
nothing (DEC-157); the default (10) lives in harness.json `budgets.max_total_cycles`, and a per-feature
raise is written only by `feature-record.py raise-cycles`, which appends the `budget_decisions` entry
INV-39 requires beside it. `rework: {rounds, wall_clock_minutes, decision}` is your one ruling at
signature: inside it the orchestrator loops without asking; it returns `awaiting_user` only on a new
finding class or on exhaustion, recorded as a `continue` judgement with decision `stop`.
`wall_clock_minutes` is also the threshold the `SPEND:` advisory reads after build entry (§15.5).

### 11.4 `state.yaml` — that squad's lead owns it

```yaml
schema_version: 1
run_id: 2026-07-27-02-eng
feature: FEAT-01
squad: eng
host: harness-eng-lead
status: running | awaiting_user | blocked | complete | failed
steps:
  - id: build
    persona: harness-backend-dev
    status: pending | dispatched | complete | failed | blocked | skipped
    mutates_repo: true                    # copied from team YAML
    dispatched_at: 2026-07-27T09:41:02Z   # written BEFORE the spawn
    completed_at:  2026-07-27T09:48:19Z   # written AFTER the return
    cycles: 1                             # per-step retries; the cross-run budget is feature-level
    verdict: PASS
    outputs: [reports/build-notes.md]
    digest_ref: steps/build/digest.yaml   # referenced, never inlined
    commits: [a1b2c3d]                    # attribution for resume
promoted:
  - { file: .harness/features/<FEAT>/PLAN.md, sha: 9f8e7d6, at: <ts> }
open_questions:
  - { id: Q1, step: build, question: "...", blocking: true }
```

### 11.5 Properties this model guarantees

- **Checkpoint-before-dispatch is the core discipline.** `dispatched_at` is written *before*
  spawning a step, `completed_at` *after* it returns. A step with the first and not the second is
  provably **in flight** — which is what makes every recovery case decidable.
- **Dead or malformed host → resume, do not re-prompt** (re-prompting re-runs the whole DAG and
  risks double-commits). Re-spawn the host with `resume_from: <in-flight step>`; it reads
  `state.yaml` for what was dispatched and **`git log` for what actually landed** (`commits:` plus a
  mandatory `[harness:<step-id>]` commit prefix gives per-step attribution). Side effects become
  derivable, not guessed. Honest scope: teams are resumable **at step boundaries**, not mid-step.
- **Retry budget is feature-level, not run-level.** A fix cycle spawns a *new eng run* plus a *new
  validator run*, so the loop spans runs; a counter inside one run's file cannot bound it.
  Exhaustion → `BLOCKED` → CEO briefing.
- **The diff target cannot move.** `review_sha` is pinned at review dispatch; reviewers diff
  `base…review_sha`, never `…HEAD`, so a later commit cannot shift what they are reviewing.
- **Parallel mutators are forcibly serialized.** `mutates_repo` is read during ready-set computation
  — mechanical, not aspirational.
- **Leads write their own run file and nothing else.** `check-domain.py` grants each lead exactly
  `features/*/runs/*-<its-squad>/**`.

**Retention:** a run's records under `features/*/runs/<id>/` are local working files, git-ignored
and never committed (DEC-263). One routine removes them, with the feature's `notes/`,
`observations/` and `scratch/`, only once the record that closes the feature is durable: the
post-merge sweep after `ship` (which reads the ship-review note) and before it removes the
worktree, a pre-signature abandon once its GitHub writes land, skip-distill, or
`feature-worktree.py clean` on a terminal record (`done` or `abandoned`) committed on the default
branch; a feature-branch commit never authorises it. `finalize`, a post-signature abandon and
merge-distill remove nothing. `feature.json` is **committed**, so the durable record of what
shipped (branch, PR, runs, verdicts) survives either way.

**Runner invocation contract:** the host is invoked with `(team, goal)` and optionally
`resume_from: <step-id>` + `answers: <path>`. The latter pair is how the orchestrator re-delegates
after asking the user a member's `open_questions`, and how it restarts an interrupted run — the same
parameters serve both.

### 11.6 Success criteria — the goal of record, and how it is verified

**`goal` resolves to a success-criteria set, not a sentence.** When a host is invoked with
`(team, goal)`, `goal` is the FEAT plus the `SC-NN` entries its plan's tasks `traces:` to. A team is
**not done when its steps complete — it is done when its success criteria are met.** A step DAG that
ran to completion with `SC-05: not_met` is a `FAIL` that loops back, not a pass.

This is what makes "keep working until the goal is met" mechanical rather than aspirational, and it is
bounded by two things you set once at signature: `max_total_cycles` (§10.5) and the rework ruling
`rework: {rounds, wall_clock_minutes}` (§11.3, DEC-226). Unmet SC + remaining budget → another fix
round, without asking you. Unmet SC + exhausted budget → `BLOCKED` → your call. A new finding class
— a scope change, an emergent SC — is the one other thing that returns to you mid-loop.

**Every SC names the perspective it discharges and declares its verification method when it is
authored** (DEC-231). `pm` writes the SC into `BRIEF.md` under `## Success criteria`, tagged with one
of the perspectives declared in `## Done when — by perspective`, with a `verify:` field the same way
tasks carry `verify:`. `check-state.py` INV-38 refuses a BRIEF with a perspective no SC discharges or
an SC with no perspective; INV-41 refuses an SC whose `verify:` invokes `check-state.py` or
`check-domain.py` with no feature-scoped argument, because repository-wide state is a merge-time
check, not a feature criterion. An SC with no method is not verifiable and blocks the goal-check.

```markdown
  ## Done when — by perspective

  **end user** — I sign in with my Google account in under three clicks and the screen looks like
  the rest of the product.

  **operator** — no credential ever reaches a log.

  ## Success criteria
  - SC-02 (end user): A returning user signs in with Google in under 3 clicks.
    verify: automated  evidence: e2e     # qa owns the evidence; the test kind proves it
  - SC-05 (end user): The sign-in screen feels consistent with the rest of the product.
    verify: uat                          # only you can judge this — goes in the UAT script
  - SC-07 (operator): No credentials are written to logs.
    verify: inspection                   # security-reviewer owns the evidence
```

| `verify:` | Evidence comes from | Who supplies it |
|---|---|---|
| `automated` | a named test kind's result — unit / functional / integration / component / ui(Playwright) / eval | **qa** |
| `inspection` | a reviewer's finding, cited by file and line | **code-** / **security-** / **ui-reviewer** |
| `uat` | **you**, executing a step in the UAT script | **you**, via pm's script |

**pm validates SC by collecting evidence, not by re-testing.** This is the mechanism that was
previously undefined: `pm` does **not** run tests or form its own opinion of quality. It assembles the
goal-check from what the validators already produced —

1. Read each `SC-NN` and its `verify:` method from the approved `BRIEF.md`.
2. For `automated`: read qa's DIGEST (`suite`, `matrix_ok`, `coverage_gaps`, `fail_first`) and the
   named test result. **A passing suite is not automatically a met SC** — pm must find the specific
   test that exercises that criterion, and qa's `fail_first` entry for it, the demonstrated failing
   state before the fix; a green suite with no fail-first evidence is qa's `FAIL`, not a met SC. If
   no test exists, the SC is `not_met` and the gap goes back to qa, not to you.
3. For `inspection`: read the relevant reviewer's report and cite the finding.
4. For `uat`: write a step into the UAT script (below). It stays `not_met` until you run it.
5. Emit `sc_status` with `met | not_met | partial` **plus the evidence pointer** for each, rolled up
   to **one grade per perspective** in `## Done when — by perspective`. This runs once at plan exit
   (against the plan) and once at validate exit (against the diff) — never per cycle.

Because pm authors the plan *and* runs this check, it is the one acknowledged self-review point
(§3) — but note it is the *weakest* form of self-review available here: pm cannot manufacture
evidence, only report what qa and the reviewers produced.

**At validate, pm also grades decision-disposition landing, independently of SC outcomes**
(DEC-254). Every amend/strike row is graded individually; keep rows are skipped. Canonical
Mode 2 in `.omp/agents/harness-pm.md` requires DECISIONS.md as committed at the supplied
`review_sha`, never the mutable working tree. It reuses `sc_status`: `id` names the DEC,
`verdict` is `met | not_met | partial`, `method` is `inspection`, and `evidence` names the pin,
decision-file path and pinned line. Multiple clauses of one DEC retain plan-row identity in the
durable research note.

The declared clause, successor and reason define what must land: amend requires the intended
current text to replace the clause; strike requires a strike record, or deletion justified by its
named successor with citations repointed under DEC-188/205. A DEC mention or green suite is not
landing evidence. Missing or partial landing fails goal-check like an unmet SC; pm names the
canonical task owning that DECISIONS.md for remediation. No owner is a plan/scope defect, not a
pass. The validator lead preserves these failures as `must_fix` against that task even with
clean QA (`.omp/agents/harness-validator-lead.md`, “The gate”). No new digest field or
validate-time script is involved.

**The UAT — `.harness/features/<FEAT>/notes/uat.md`, pm-owned.** Any SC marked `verify: uat` produces a step in
a UAT script for that feature:

```markdown
  # UAT — FEAT-01 SSO login with Google
  status: ready          # draft | ready | passed | failed  (pm sets ready; YOU set passed/failed)
  branch: harness/sso    # where to run it
  setup: `pnpm dev`, then open http://localhost:5173

  ## Steps
  - U-01 (SC-05): Sign in with Google from a signed-out browser.
    expect: you land on the dashboard, and the screen looks like the rest of the product.
    result:              # you fill this in
```

- **pm decides when the UAT is ready** — that is pm's call, not the orchestrator's and not a lead's.
  A UAT is `ready` only when every `automated` and `inspection` SC has already passed, so you are
  never asked to hand-test a feature whose tests are red.
- **It is a blocking gate inside the CEO briefing** (§10.3): a feature with any `verify: uat` SC
  cannot ship on an unrun UAT. Your pass/fail *is* the ship instruction — one user-facing moment, not
  two.
- **A failed UAT step is a `FAIL`, not a discussion.** It loops back through the orchestrator to the
  responsible squad with your `result:` text attached, and consumes a cycle from
  `max_total_cycles`.
- The file is a local working file, never committed (DEC-263); the ship briefing carries what you
  accepted and when.

---

## 12. Team schema and runner

**Config format: YAML, one file per team**, at `.claude/skills/harness/teams/<name>.yaml` — which
rides the existing skill distribution. Teams are DAG-shaped data, support comments, and are
LLM-parsed at runtime with no build step.

**A team is SINGLE-SQUAD by construction.** `lead:` is singular and required, a lead may only
dispatch its own squad's members, and a lead cannot spawn another lead to
reach across (that second lead would land one layer too deep with no `task` tool, and its members
at an unreachable layer below that). Multi-squad lifecycles are therefore **orchestrator playbooks that
sequence one team run per squad**, each with its own lead and its own run dir, not single teams
(DEC-118). §13 says this in `ship-feature`'s row; it holds for every team.

```yaml
name: ship-feature
purpose: One-line description (shown in listings).
lead: eng-lead                     # REQUIRED — which domain lead hosts this DAG (§10)
inputs: [goal]                     # team-level args, injected as {{goal}}
steps:
  - id: plan
    persona: pm                    # -> task call with agent: harness-pm
    depends_on: []                 # empty = root; DAG drives ordering + parallelism
    inputs: []                     # prior outputs, referenced as <step_id>.<filename>
    outputs: [.harness/notes/research-{{feat}}.md]
                                   # Paths in the PRODUCING AGENT'S OWN domain — never the run dir.
                                   # Members cannot write the run dir: it belongs to the lead
                                   # (`features/*/runs/*-<squad>/**`), so a step told to write its
                                   # output there is blocked by check-domain on dispatch (DEC-116).
                                   # Every member already owns a namespaced artifact path, which is
                                   # what makes step outputs disjoint under parallel fan-out.
    mutates_repo: false            # true forces serialization (§11.5)
    prompt: Produce a plan for {{goal}}. Write PLAN.md.
    on_fail: { action: halt|loop_back|continue, to: <step>, feed: [self], max_cycles: 3, then: escalate|halt }
```

- **`inputs: [goal]` resolves to a success-criteria set** (§11.6), not a sentence. The team is done
  when its SC are met, not when its steps complete: a DAG that finished with an unmet SC is a `FAIL`
  that loops back, bounded only by `max_total_cycles`.
- **Parallelism is implicit:** steps whose deps are all satisfied and that do not depend on each
  other are dispatched in one blocking `task` call, one `tasks[]` item per step. OMP's
  `task.maxConcurrency` bounds them at **32** concurrent subagents by default (omp 19.1.0); this
  repository does not override it.
- **State passing by file path only:** the runner resolves `plan.PLAN.md` →
  `<run_dir>/plan/PLAN.md` and injects the *path*; the persona reads it. Returns are control-flow
  only.
- **Gating loop-back:** a failed reviewer re-runs **the step that produced the failing
  `files_touched`** (with five specialists there is no single `build` step) with the review report
  injected (`feed: [self]`); the cycle counter lives in run `state.yaml`; on `max_cycles` →
  `escalate` / `halt`.

### 12.1 The runner

The runner is a **skill** at `.claude/skills/harness-team/SKILL.md` with the algorithm inline —
**not a command**, because commands do not distribute, and **flat, not `harness/team/`**, because a
project skill is exactly one level under `.claude/skills/` and a nested dir is undiscoverable
(DEC-100). Team *data* still lives under `.claude/skills/harness/teams/*.yaml` — that is a data
directory, not a skill, and is found by path rather than by discovery. Its host is the team's named `lead:`
subagent — the flat variant (the orchestrator hosting) is dead, DEC-100.

1. Resolve team YAML.
2. Create the run workspace `.harness/features/<feat>/runs/<date>-<seq>-<squad>/` + `state.yaml`
   (§11). **The run dir is the lead's own bookkeeping — state.yaml and collected DIGESTs, nothing
   a member writes.** Members write their outputs into their own domains (§12), so there are no
   per-step dirs for them to write into.
3. **Checkpoint-before-dispatch:** write `step X dispatched` to `state.yaml` *before* spawning, and
   `step X complete` after. Cycle counters are **read from and written to `state.yaml` on every
   iteration** — never held in the host's memory.
4. Loop: compute ready set → dispatch the whole ready set in one blocking `task` call (one
   `tasks[]` item per step, with `agent: harness-<persona>` and `task` = goal + resolved input paths
   + required output paths + discipline rule path; never a per-call `model`, §10.1) → collect
   returns → **evaluate `on_fail` against VERDICT *and* DIGEST predicates** → repeat until done or
   halt.
5. **Promotion is not needed for canonical files** — their owners write them in place (§2.3). Only
   if a team deliberately stages a canonical file in a run dir must it be promoted *before* any
   consumer step dispatches.
6. Report per-step verdicts + run dir.

**A lead host cannot timestamp its own run.** Leads hold `read, glob, grep, task, write` and no
`Bash` (§3.4/§4.1) — deliberately, so they cannot do a member's work — which also means no clock.
The lead therefore records monotonic ordering markers rather than wall-clock times (DEC-116).

**Invocation UX:** the primary entry is the team skill (triggers on "run the X team" / "assemble a
team to…", taking team name + goal). No team name → the runner scans `teams/*.yaml` and lists
`name` + `purpose` — the filesystem is the registry. **Team resolution precedence:** `.harness/teams/<name>.yaml`
(project-owned, and the only one a project may edit) overrides
`.claude/skills/harness/teams/<name>.yaml` (this repository's default set) — DEC-113.

---

## 13. Team catalog

Teams are the lifecycle. **Flat and standalone** — no sub-team composition. Each team names the lead
that conducts it. A lead hosts personas of another squad as read-only readers or as a fix member
(DEC-224); squad membership binds only `build`'s mutating members. ★ = core.

| Team | Conducted by | DAG | Gates / notes |
|---|---|---|---|
| ★ **plan** | **product-lead** | `draft (pm)` → in ONE turn `{scope (code-reviewer) ∥ should-not-exist (fable-advisor) ∥ design (ui-reviewer)}` → `apply (pm)` → `goalcheck (pm)` | **The whole plan phase is one run** for a `plan` mission (DEC-228). `scope` hunts orphan SCs, traces to nonexistent SCs, non-topological deps, verify-versus-delete, **and architecture** — there is no separate eng-lead review at plan time. `should-not-exist` is skipped and recorded when the advisor does not resolve; `design` self-scopes out on non-UI. Every finding carries `kind: substance \| form \| proportionality`. `apply` fixes every `form` finding in place, applies `substance` findings, runs `plan-merge.py record-panel` and `plan-merge.py check`. `goalcheck` grades one result per perspective into `notes/research-<FEAT>-goalcheck-plan.md`. An unopposed `proportionality` finding → the digest says `recommend: downgrade patch` and the orchestrator downgrades the mission. Returns `pending`; **you sign PLAN, prototype and the rework ruling together** (§13.1, DEC-226). A `patch` mission does not run this team: its one product run writes the ≤120-line BRIEF and the one-task `plan.yaml` (DEC-225) |
| **build** | eng-lead | An **expansion over the approved plan's eng-squad tasks, not a literal step list** — one step per T-NN, persona routed by `consult-when`, `depends_on` read from each task's own field ⟨`teams/build.yaml` `steps_from:`⟩ | **eng-squad only** (DEC-118) — the one team whose members mutate the repo, so the one where squad isolation still binds. `mutates_repo: true` serializes the steps. A stale plan anchor at build entry is re-resolved by the builder and is not a FAIL (DEC-232) |
| ★ **validate** | validator-lead | in ONE turn over one pinned `review_sha`: `{qa ∥ code ∥ security ∥ ui ∥ goalcheck} → validator-lead assesses` | **The fan-in is not a step** (`teams/validate.yaml:3-6`); the lead writes ONE consolidated must-fix list with `kind` on every finding and `severity_max`. qa is gate-only and writes `fail_first` evidence per `automated` SC — a green suite with none is `FAIL` (§9). `goalcheck` is pm grading each perspective against the diff. **Advisory: does NOT fix or merge** — it returns `must_fix`; the orchestrator owns remediation through `fix` |
| ★ **fix** | validator-lead | inputs `[feat, review_sha, must_fix_path]`: `fix (the owning dev, test-first, commits)` → ⟨orchestrator pins the new `review_sha`⟩ → the four readers over the new sha, same run | One rework round is one run: the dev the orchestrator names fixes as a hosted member and qa, code, security and ui re-verify in the same run. Author and reviewer stay distinct personas. Rounds are bounded by the signed `rework` ruling (§11.3) and `max_total_cycles` |
| ★ **ship-feature** | orchestrator playbook | `build` → `{qa ∥ code ∥ security ∥ ui ∥ goalcheck}` (the `validate` run) → `fix` (looped inside the rework ruling) → documentor → ⟨CEO briefing⟩ | **Not a team — the orchestrator sequencing lead-owned runs**, each with its own run dir (§11.4). **Precondition: BRIEF and plan both signed.** The orchestrator owns the branch, the `review_sha` pin, `cycles_used` and the judgement ledger (§11.3) |
| **debug** | orchestrator-sequenced segment | `specialist (debug mode)` → the plan or patch lane | An investigation in front of the normal flow for an **unknown cause** (DEC-139): reproduce, localize, root-cause with evidence, no fix. Its report seeds grilling's mission judgement. A known-cause bug skips it and runs the `patch` mission |
| docs-refresh | product-lead | `pm(research) → documentor → code-reviewer` | deferred |

### 13.1 The high-fidelity prototype gate

**Any feature requiring end-user interaction must have a high-fidelity prototype you have approved
before it can be built.** This is a hard precondition on `ship-feature`, not a suggestion.

| | |
|---|---|
| **Who decides it's needed** | `harness-visual-designer`, during the design pass of the `plan` mission. The design pass sits at the end of the product planning cycle, so the call lands *before* any build and *inside* what you approve |
| **What "high fidelity" means** | Interactive and real enough to judge the experience — built on the team's design-system convention (§3.2), not a static image and not a wireframe. Throwaway mockups remain a separate, ungated exploration tool |
| **Where it lives** | `.harness/notes/prototypes/<FEAT>/` — a local working file, never committed (DEC-263); the plan signature records what you approved |
| **How you review it** | Published as an Artifact where the project supports a single-file build, otherwise run locally with instructions in the team's report |
| **Approval** | Bundled with PLAN approval — one signature covers plan and prototype |

**Why one approval rather than two:** the prototype and the plan answer the same question from two
angles — *are we building the right thing?* Splitting them would interrupt you twice for one decision,
and would let a plan lock while its own user experience was still unsettled.

**Consequences to accept:**

- The `plan` run gets materially longer for user-facing features. Non-interactive features
  (`needs_prototype: false`) skip the design pass entirely and are unaffected.
- **The trigger is a judgment call, made by one agent.** visual-designer decides, which means it can
  be wrong in both directions. Mitigation: the decision and its reason are in the team's DIGEST and
  therefore in front of you at the approval gate, so you can demand a prototype it did not think
  necessary — or waive one it did.
- A rejected prototype loops back inside the `plan` team and consumes a cycle; it does not reopen the
  whole plan unless the rejection is about scope rather than execution.

**`validator-lead` assessment is the synthesis step.** Panels need no `harness-synthesizer` and no
generic lead to consolidate — running the panel and assessing its feedback is the validator lead's
defining job, so synthesis has a named owner by construction.

**Lead-to-lead escalation.** A lead that hits a question outside its domain returns it via
`open_questions`; the orchestrator routes it **laterally to the right lead** rather than to you:
eng-lead hits a product ambiguity → product-lead; validator-lead finds a spec gap → product-lead;
product-lead needs feasibility input → eng-lead. Only genuinely user-level decisions (goal, scope,
approval, merge) reach you.

**Domain responsibility:**

- **You (CEO)** → the goal. Define it, approve BRIEF/PLAN, own the merge.
- **product squad** → *what* to build (pm), how it looks (visual-designer), how it's explained
  (documentor).
- **eng squad** → *how* it's built (5 specialists), routed by eng-lead.
- **validator squad** → *is it right* — coverage (qa), spec + quality (code), threats (security),
  visual fidelity (ui).

**Goal-checking is graded per perspective, twice**, because prose "achieves the goal" is
unfalsifiable (DEC-231):

- **SC outcomes** — each `SC-NN` verified `met | not_met | partial` **with evidence**, rolled up into
  one grade per perspective in `## Done when — by perspective`. Proves the outcome landed for the
  reader it was promised to.
- **Trace coverage** — every SC has at least one task `traces:` to it; an orphan SC is the `scope`
  reader's finding at plan time, not a build-time discovery.
- **Decision-disposition outcomes at validate** — pm individually grades amend/strike rows,
  skipping keep, using the pinned landing-evidence and owning-task failure route in §11.6.

The check runs **once at plan exit** (`goalcheck` in the `plan` team, against the plan) and **once at
validate exit** (`goalcheck` in the `validate` team, against the diff). There is no per-cycle
goal-check. Feature goal → `pm` · architecture → the `scope` reader at plan time, `code-reviewer` at
validate · coverage → `qa` · security → `security-reviewer`. All anchor to the **user-approved**
BRIEF; an unapproved BRIEF blocks the check.

---

## 14. Composability

**v1:** personas are stateless and name-referenced, therefore reusable across teams and repeatable
within a team — e.g. `ui-reviewer` runs twice, mode A pre-build and mode B post-build. This is the
whole of composability in v1.

**Post-v1 (out of scope for v1, specified here so it is not re-litigated):** sub-teams resolve by
**flattening** the child DAG into the parent at load time — ids namespaced, edges rewired — never a
nested runner. That is what would remove the accepted panel duplication (§13). It is not built in
v1; the runner algorithm (§12.1) has no flattening step.

**Hard limit:** a team is launched by an orchestrator agent or conducted by a lead —
**never from inside a member persona.** Members are leaves — they hold no `task` tool, and OMP's recursion cap stops a fourth layer (§10.2).

---

## 15. Operating constraints

Every guarantee in this document assumes an operating envelope that was previously implicit. Stating it
is not a limitation admitted late — it is the difference between a constraint and a latent bug.

### 15.1 Single operator, one session per checkout

**The harness is single-operator by design.** Every "single writer" guarantee means *one operator
on one machine*. The unit is the **session-checkout pair**, not the session (DEC-120).

Inside one session, N concurrent orchestrators are the *design*, and they do not collide:
`plan.yaml`, `feature.json` and the run digests are per-feature, each feature has exactly one
orchestrator, and `logs/` is written only by the main session.

What is still unsafe is **two sessions over one checkout**. Two main sessions means two writers, and
the protection is uneven — which of the three matters depends on the file:

| Written by both | Protected by |
|---|---|
| Committed Expertise files | an exclusive lock, held across the read-modify-write by `bin/expertise-merge.py` |
| `logs/` | nothing |
| the `## Approval` mapping | nothing |

The core lock protects same-checkout updates; it does not alone reconcile separate worktrees.
Feature-tree receipt replay and serialized Harness-controlled distill merges (§5.3) preserve
concurrent learning. The other two paths still rely on the single-operator boundary.

Separate checkouts are fine (§15.2).

Two developers is out of scope for v1. If it is ever needed, the minimum is an advisory lock on
`.harness/` plus per-operator run-dir namespacing — not a small change.

### 15.2 One feature per worktree

An earlier draft said "one feature at a time." **That is wrong, and the archived pilot host already
disproves it** — it ran three concurrent `git worktree`s on three feature branches, which is how its
operator actually works.

The resolution is that **a git worktree is the unit of concurrency**, because each worktree has its own
working tree and therefore **its own `.harness/`**:

| | |
|---|---|
| **Within a worktree** | a feature's station and open run being singular is *correct* — one feature, one in-flight run, no ambiguity |
| **Across worktrees** | Features are genuinely independent. Mutator serialization is per-team, which is sufficient because the teams are operating on different checkouts |
| **At merge** | Ordinary git conflict resolution, no special machinery |

So: **one feature per worktree, as many worktrees as you like.** `.harness/` is per-worktree state, not
per-repository state.

#### The lifecycle is a CLI — `bin/feature-worktree.py`

Nothing about the worktree is done by hand or by prose. One CLI owns all four operations
(`_build_parser`, `feature-worktree.py:277-296`):

```bash
# create the tree for a flow, cut from that repository's own default branch
.claude/skills/harness/bin/feature-worktree.py create --repo harness --id FEAT-30
# where does a flow's tree live (computes the path; creates nothing)
.claude/skills/harness/bin/feature-worktree.py path   --repo harness --id FEAT-30
# every worktree of this repository — `<id> <branch> <path>` per line
.claude/skills/harness/bin/feature-worktree.py list   --repo harness
# remove it at a terminal state, run from OUTSIDE the tree
.claude/skills/harness/bin/feature-worktree.py remove --repo harness --id FEAT-30
```

**`--repo` takes exactly two forms** (`resolve_repo`, `:62-85`): the literal `harness` for this
repository (`owner_root` = `factory_config.harness_root()`, default branch `main`), or an `owner/repo`
name declared in `.harness/factory/fleet.yaml` (`owner_root` from `workspace_path()`, default branch
from that entry's `default_branch`).

**The destination is two segments below the worktrees root, not one** — `<owner_root>` /
`.claude/worktrees` / `<repo>` / `<id>`, computed in one place and never reconstructed by pattern
(`dest_for`, `:56-59`; the segment string is `harness_boundary.WORKTREES_SEGMENT`,
`harness_boundary.py:33`). The `<repo>` segment is what keeps two repositories' trees from landing in
one directory. `list` reports every entry under that root and nothing above it — the main checkout is
excluded because it is not under the root, and a legacy one-segment tree is still listed because it is
(the `commonpath` test, `:170-176`).

**Three acts, and two of them belong to the main session** — the rule the orchestrator is given in
`.claude/skills/harness/SKILL.md` ("The worktree lifecycle"):

1. **Created at flow start by the main session**, cut from the repository's default branch. The branch
   is `feat/<id>`, reused if it already exists and otherwise branched from the default (`:118-124`);
   the last line of stdout is the absolute path.
2. **The orchestrator works inside it for the whole run**, by absolute path and `git -C`.
3. **Removed at a terminal state by the main session, from outside the tree.** Never by the agent
   standing in it: `git worktree remove` succeeds at exit 0 from inside the tree it deletes, so an
   agent following that instruction deletes its own working directory.

#### `remove` has two refusals and no force flag

`remove` first refuses anything that is not a linked worktree of `owner_root` (exit 3, `:209-214`).
Then:

| Refusal | Reports | Exit |
|---|---|---|
| **Dirty tree** | one `WOULD DISCARD <path>` line per changed path, then the count (`:216-227`) | **4** |
| **Artifacts not on the default branch** | `MISSING ARTIFACT DIRECTORY`, or `MISSING` / `DIFFERS` / `VERIFIED` **naming every file** under `.harness/<repo>/features/<id>/`, compared by `git hash-object` against `<default-branch>:<path>` (`:229-263`) | **5** |

Both are asserted, in both directions, at `test-feature-worktree.py:342-434` — dirty-untracked,
dirty-tracked, and unlanded-then-landed, the last of which proves the same call exits 0 once the
artifacts are merged.

**There is no force flag, and no environment variable.** `REFUSE_ON_DIRTY` and `REQUIRE_LANDED` are
module constants (`:39-40`) reachable only by editing the source. A refusal means finish landing the
work.

#### HEAD is shared state — moving it is refused for all sixteen agents

A governed agent that tries to move `HEAD` during a live run is refused with a message naming the
worktree it should have worked in (`bash-write-guard.py:114-221`). This binds **every one of the 16
governed agents including the orchestrator, and including `harness-dev-ops`**: the rule sits *above*
dev-ops' write exemption (`:227`), and both halves of that ordering are asserted — dev-ops is refused
`git checkout main`, and its write exemption is proven still intact (`test-bash-write-guard.py:762-772`).

| | |
|---|---|
| **Refused** | `switch`, `rebase`, `merge`, `cherry-pick`, `revert` (`HEAD_MOVERS`, `:144`); `checkout` of a branch, and `checkout -b`/`-B`; `reset --hard`/`--keep`/`--merge`; the same commands behind a leading global flag such as `git -C <dir> checkout main`; and any `git` call whose subcommand the guard cannot determine |
| **Allowed** | a **pathspec** `checkout` (`git checkout -- <path>`, or operands that all name existing paths), `git status`, staging, a **pathspec** `reset` with no mode flag, `git show <sha>:<path>`, and everything else outside the closed set (`_moves_head`, `:167-188`) |

The allow half is not a courtesy — it is what makes the refusal discriminating, and it is asserted
case by case at `test-bash-write-guard.py:710-720`. **The main session is not governed** and is
unaffected: it carries no `agent_type`, so the guard returns before this rule (`:108-112`).

On the same route, a `git worktree remove` or `prune` carrying `-f`/`--force` is refused and told to
use `feature-worktree.py remove` instead; unforced, git decides for itself, because without `--force`
git already refuses a dirty tree (`:550-566`).

#### The honest residue, as it now stands

- **Concurrent feature-tree Expertise reconciles by recorded ops**, not manual file-conflict
  judgment: replay onto current main preserves independent adds with deterministic id renumbering,
  then `merge-distill` serializes fresh checks through merge (§5.3). Same-entry replace/drop or cap
  refusal returns to the original member, including authorized replacement batches after re-dispatch;
  retained historical receipts remain checked. The lock does not govern arbitrary external merges.
- **The global Expertise tier remains shared** (`~/.harness/`) but is outside `expertise_apply`
  and feature replay destinations; no new cross-session coordination of that tier is claimed.
- **`logs/` diverge** per worktree. Harmless, but the daily log stops being a single timeline.

A `BLOCKED` feature therefore blocks *its worktree*, and you may work another (§10.5).

### 15.3 Your own hands on the code — the day-one case

**You will edit a file directly, mid-feature.** Nothing in the design accounted for this, and two
mechanisms actively punish it:

- §8.6 halts a team with `VERDICT: BLOCKED` on a dirty tree — so **your uncommitted edit deadlocks the
  system**.
- A manual commit to the feature branch lands **unreviewed and unattributed** between pinned
  `review_sha` values, invisible to the reviewers and to the qa matrix gate, both of which work from
  the diff.

Human edits therefore get a **legal path** rather than being treated as corruption:

| Rule | |
|---|---|
| **Commit them, attributed** | `[harness:human]` prefix, mirroring `[harness:<step-id>]`. This makes hand edits visible to the same `git log` attribution that recovery already depends on (§11.5) |
| **The state check reconciles them** | at `/harness` entry, any `[harness:human]` commit on the feature branch since the last pinned `review_sha` is reported, and `review_sha` is re-pinned so the next review actually covers your change |
| **Never silently in-scope** | your edit does not inherit a passing review. It re-opens the reviewer and qa gates for the affected paths |
| **The dirty-tree whitelist is defined** | `.harness/**` plus any path you have staged. Unstaged edits outside `.harness/` still halt — that is the signal that something is mid-flight, and it is correct |

The one thing that must never happen is a hand edit being *ignored*: shipping on a green review that
never saw your change is worse than halting.

### 15.4 The claim, restated honestly

The design's value claim is "Claude executes reliably at each stage without constant supervision."
Given 4–8 blocking touchpoints per feature (§10.3, §11.6, §13.1, and the question round-trip in §2.1),
the accurate claim is **"without *mid-stage* supervision"** — supervision is batched at decision
boundaries rather than removed. That is a real improvement over continuous oversight, and it is not the
same as absence of oversight.

### 15.5 What is measured, and what is still not modelled

**Spend is measured per run and never gates** (DEC-227). Every `runs[]` entry in `feature.json`
carries `started_at`, `ended_at` and `tokens` — the token count the dispatch result returned, or
`null` when none was measured; it is never estimated. `feature-record.py spend` sums the tokens and
measures minutes as elapsed time, the union of the runs' intervals, so concurrent runs share their
clock (#2034); the orchestrator reports both in every return; and the OMP hook appends one `SPEND:` line on the
orchestrator's wake when plan-phase minutes exceed `budgets.plan_phase_warn_minutes` (90 by default)
or build-phase minutes exceed the recorded `rework.wall_clock_minutes` (§11.3). The line names spend,
budget and phase. Nothing reads it as a gate. The sum is a floor: main-session-direct segments are
not runs, and a non-blocking dispatch returns no token count.

Recorded as known-absent rather than left to be discovered:

- **No dollar budget exists anywhere, and no token budget stops anything.** Expertise is bounded by
  proxies, not tokens: a per-file line budget (150 craft, 40 repository), a per-section entry count,
  and a 50-word cap per entry, all enforced by `bin/check-expertise.py`. Every other "budget" in this
  document is a retry counter or an advisory threshold.
- Every spawn loads the **full CLAUDE.md hierarchy** (measured: ~19KB ≈ 5k tokens) plus all preloaded
  rule content plus injected Expertise plus `BRIEF.md`/`plan.yaml`, before doing any work.
- **Per-run wall-clock includes queue and wake time**, not model time alone, and historical runs
  recorded before the keys existed contribute zero minutes and a `null` token count.

**This no longer gates whether the org in §3 should exist** (DEC-99). The money meter that once
attributed spend per agent is removed (DEC-178); the measured per-run signal above is what replaced
the briefing's cost line.
