"""The GitHub mirror agrees with disk: INV-21/24/26/37. (FEAT-69)"""
import os, re
import artifact_accessors
import feature_corpus
import harness_boundary
# --- INV-21 (D-05): a mirrored feature whose task issues are recorded but whose
# container (parent) never was — `ship`/`abandon` cannot close it and `open` will not
# re-derive it (the mirror is write-only, DEC-138). Warn, not violation (D-05): the
# GitHub Issues sync is never a gate, and a re-run of `open` fixes it. Vacuous
# when github.sync is off — the check costs nothing then.
def _inv21_feature_doc(ctx, feat):
    """The feature's feature.json document behind the github.sync gate: (doc, findings).
    The doc is None when sync is off, the file is absent, or it does not parse — only the
    last of those is a finding."""
    bad = []
    fpath = ctx.fpath
    cj = ctx.cj
    if not (cj and (cj.get("github") or {}).get("sync")):
        return None, bad
    fy = ctx.path(feat, 'feature.json')
    if not os.path.isfile(fy):
        return None, bad
    e = ctx.record_error(feat)
    if e is not None:
        bad.append(f"{fpath(feat, 'feature.json')} does not parse, so INV-21 cannot be "
                   f"checked for it: {e}")
        return None, bad
    return ctx.record(feat)[0] or {}, bad


def _inv21_has_task_issue(gblk):
    """Whether the github block records at least one numeric issue under a T-NN key."""
    _issues = gblk.get("issues")
    return bool(isinstance(_issues, dict) and any(
        re.fullmatch(r"T-\d+", str(k).strip()) and str(v).strip().isdigit()
        for k, v in _issues.items()))


def _inv21_orphan_issues(feat, gdoc):
    """The finding for a feature whose github block records task issues but no numeric
    parent, if any."""
    gblk = gdoc.get("github") if isinstance(gdoc, dict) else None
    if not isinstance(gblk, dict):
        return []
    has_issue = _inv21_has_task_issue(gblk)
    has_parent = str(gblk.get("parent", "")).strip().isdigit()
    if has_issue and not has_parent:
        return [f"INV-21: {feat} has recorded task issues but no numeric "
                f"parent — ship/abandon cannot close the container and open "
                f"will not re-derive it (D-05). Re-run `open` to record it."]
    return []


def inv_21(ctx, feat):
    bad, warn = [], []
    H, root, fpath = ctx.H, ctx.root, ctx.fpath
    gdoc, bad = _inv21_feature_doc(ctx, feat)
    if gdoc is None:
        return bad, warn
    warn.extend(_inv21_orphan_issues(feat, gdoc))
    return bad, warn

# --- INV-24 (DEC-203): a feature that records factory state must name a repository the
# fleet declares, and no two features may claim one issue. The factory writes exactly one
# harness file — a feature's own `factory` block — so that block is the only place the
# harness can disagree with the board about what is in flight.
# The parent is counted alongside the task issues, not separately: gh-sync.py's `open`
# ALSO adopts or creates a container for the same feature in the same repository, so a
# container published beside one the factory created is D-12's collision, and comparing
# parents and issues in one list is the only place in this increment it becomes visible.
# A feature.json with no `factory` block contributes nothing and is not a violation.
def _inv24_factory_blocks(ctx):
    """Each feature's `(feature, factory block, shipped)`, in feature order. A feature with no
    feature.json, an unreadable one, or no block contributes nothing. Two features claiming one
    issue is a REPO-WIDE predicate, so the population is `ctx.population()`: in a sparse worktree
    that is every landed record plus this checkout's own (FEAT-1559), never just the one local
    record. Shipped records are in it as comparison data (FEAT-2206)."""
    for feat, fdoc, shipped in ctx.population():
        # (FEAT-63: `None` is also an ABSENT record, which an isfile check used to skip here.)
        if fdoc is None:
            continue  # the parse failure is already a violation elsewhere; do not double-report
        fac = fdoc.get("factory")
        if not isinstance(fac, dict):
            continue
        yield feat, fac, shipped


def _inv24_fleet_names(fleet):
    """The repository names the fleet declares."""
    # TYPES ARE VALIDATED, NOT ASSUMED (panel2 C1). A missing repository name must
    # not enter the allow-list, and invalid issue numbers are refused at the shared
    # feature reader before collision checks run.
    return [r["name"] for r in (fleet.get("repos") or [])
            if isinstance(r, dict) and isinstance(r.get("name"), str) and r["name"]]


def _inv24_repo(feat, fac, fleet):
    """The block's repository name when the fleet declares it, else (None, the finding)."""
    names = _inv24_fleet_names(fleet)
    repo = fac.get("repo")
    if not isinstance(repo, str) or not repo:
        return None, [f"INV-24 {feat}: factory.repo is {repo!r}, not a repository name — "
                      f"set it to an owner/name string the fleet declares, or remove the "
                      f"factory block if this feature claims no work."]
    if repo not in names:
        return None, [f"INV-24 {feat}: records factory repo {repo!r}, which the fleet does not "
                      f"declare — fleet names: {', '.join(names) or '(none)'}. Add it to "
                      f".harness/factory/fleet.yaml, or correct the feature's factory.repo."]
    return repo, []


def _inv24_numbers(feat, fac):
    """The (number, where-it-came-from) pairs a factory block records, and the finding for a
    container of the wrong type."""
    # Each number carries WHERE IT CAME FROM. Re-deriving the label later from
    # `n == fac.get("parent")` renders the duplicate message as "(parent and parent)" in
    # the exact container-equals-task case this check exists for, because both sides of
    # the comparison are then true.
    bad, nums = [], []
    issues = fac.get("issues")
    if isinstance(issues, dict):
        nums.extend((v, f"task {k}") for k, v in issues.items())
    elif isinstance(issues, list):
        nums.extend((v, "a task") for v in issues)
    elif issues is not None:
        # The CONTAINER type was assumed while its contents were validated: `issues: 42`
        # left nums empty, so no collision check ran and nothing was reported at all.
        bad.append(f"INV-24 {feat}: factory.issues is {issues!r}, which is neither a "
                   f"T-NN-to-number mapping nor a list of numbers — no issue in this "
                   f"block can be checked for collision. Re-run `factory publish` to "
                   f"rewrite it, or correct it by hand.")
    if fac.get("parent") is not None:
        nums.append((fac.get("parent"), "the parent"))
    return bad, nums


def _inv24_issue_number(n):
    """`n` as an int, or None when it is not an integer or a digit string int() can read."""
    # A DIGIT STRING IS A NUMBER HERE. INV-21 thirty lines above accepts `parent: "40"`
    # deliberately — gh-sync.py's reader was widened to it because bare-digits-only
    # read a quoted number as absent. Rejecting the same shape here would make one
    # legal feature.json pass one invariant and hard-block on its twin (D-03).
    # TOTAL (FEAT-2206): str.isdigit() also accepts strings int() refuses -- "²", or more
    # digits than int()'s conversion limit -- and those read as unusable (None) rather than
    # crashing INV-24. Digits int() does read, "٣" among them, keep their value.
    # Not feature_record.read.opt_int: that one raises on them by contract (#2151 reads the
    # raise as "unreadable record").
    if isinstance(n, bool):
        return None
    if isinstance(n, int):
        return n
    s = str(n).strip()
    if not s.isdigit():
        return None
    try:
        return int(s)
    except ValueError:
        return None


def _inv24_cross(first, second, repo, num):
    """The finding for two features recording one repository issue."""
    return (f"INV-24: {first} and {second} both record {repo} issue {num} — "
            f"two features claiming one issue means the board and the harness "
            f"disagree about what is in flight. Decide which feature owns it and "
            f"clear the other's factory block.")


def _inv24_collision(feat, repo, n, _src, _seen_here, _fac_pairs):
    """One recorded number against the feature's own block (`_seen_here`) and the
    cross-feature ledger (`_fac_pairs`); both are extended here."""
    num = _inv24_issue_number(n)
    if num is None:
        return [f"INV-24 {feat}: records issue number {n!r} for {repo}, which is not "
                f"an integer — re-run `factory publish` to rewrite the block, or "
                f"correct it by hand."]
    key = (repo, num)
    if key in _seen_here:
        return [f"INV-24 {feat}: records {repo} issue {num} twice within its own factory "
                f"block ({_seen_here[key]} and {_src}) — a container that is also a "
                f"task issue is D-12's collision. "
                f"Re-run `factory publish` after correcting the block."]
    _seen_here[key] = _src
    if key in _fac_pairs and _fac_pairs[key] != feat:
        return [_inv24_cross(_fac_pairs[key], feat, repo, num)]
    _fac_pairs[key] = feat
    return []


def _inv24_shipped_claims(feat, fac, _fac_pairs):
    """A SHIPPED feature's block as comparison data only (FEAT-2206): every usable repo/issue
    claim enters the cross-feature ledger, so another feature -- shipped or not -- claiming the
    same issue is still reported. Nothing about the shipped block itself is graded: an unnamed
    or undeclared repository, a malformed container, a non-integer number or a number repeated
    within the block is skipped, never reported."""
    repo = fac.get("repo")
    if not isinstance(repo, str) or not repo:
        return []
    bad = []
    for n, _src in _inv24_numbers(feat, fac)[1]:
        num = _inv24_issue_number(n)
        if num is None:
            continue
        first = _fac_pairs.setdefault((repo, num), feat)
        if first != feat:
            bad.append(_inv24_cross(first, feat, repo, num))
    return bad


def _inv24_collisions(feat, repo, nums, _fac_pairs):
    """Every number the block records, checked for collision."""
    # WITHIN a feature as well as across features (panel2 C2). The comparison used to be
    # `!= feat`, so a feature whose own parent equalled one of its own task issues never
    # fired — which is exactly D-12's container collision, in the one shape this check
    # was written to make visible.
    bad = []
    _seen_here = {}
    for n, _src in nums:
        bad.extend(_inv24_collision(feat, repo, n, _src, _seen_here, _fac_pairs))
    return bad


def _inv24_feature(feat, fac, fleet, _fac_pairs):
    """One feature's factory block against the fleet: the repository check, then the
    collision check of every issue number it records."""
    repo, bad = _inv24_repo(feat, fac, fleet)
    if repo is None:
        return bad
    bad, nums = _inv24_numbers(feat, fac)
    bad.extend(_inv24_collisions(feat, repo, nums, _fac_pairs))
    return bad


def _inv24_fleet(H, root, feat):
    """The parsed fleet declaration for an active feature's block: (fleet, findings). The fleet
    is None, and one finding names why, when it is absent or does not parse."""
    fleet_p = os.path.join(H, "factory", "fleet.yaml")
    if not os.path.isfile(fleet_p):
        return None, [f"INV-24 {feat}: records factory state but {os.path.relpath(fleet_p, root)} "
                      f"is absent — no fleet declares the repository it claims work in. "
                      f"Write the fleet declaration, or clear the feature's factory block."]
    try:
        return artifact_accessors.load_fleet(fleet_p) or {}, []
    except artifact_accessors.FleetError as _e:
        return None, [f"INV-24 {feat}: records factory state but the fleet file does not parse: "
                      f"{_e} — fix .harness/factory/fleet.yaml before any factory run."]


def inv_24(ctx):
    bad, warn = [], []
    _fac_pairs = {}
    try:
        _blocks24 = list(_inv24_factory_blocks(ctx))
    except feature_corpus.CorpusError as _ce24:
        bad.append(f"INV-24 CANNOT VERIFY factory claims across features: {_ce24}. A population "
                   f"that could not be read is not one without a duplicate claim.")
        return bad, warn
    for feat, fac, shipped in _blocks24:
        if shipped:
            bad.extend(_inv24_shipped_claims(feat, fac, _fac_pairs))
            continue
        fleet, findings = _inv24_fleet(ctx.H, ctx.root, feat)
        bad.extend(findings)
        if fleet is not None:
            bad.extend(_inv24_feature(feat, fac, fleet, _fac_pairs))
    return bad, warn

# --- INV-37 (BUG-1309): an enabled mirror must leave a Build-entry receipt.
# This deliberately runs regardless of station and task state. INV-26 correctly skips
# terminal and all-ready plans for board placement; neither condition proves a mirror ran.
# A BOUND feature's repository is verified remotely only where gh is authenticated (DEC-221 as
# amended 2026-11-08, #2190): tokenless CI cannot read the target's default-branch config, and
# the operator ruled CI need not verify gh-dependent state. Offline, the target still passes
# every local check — mapping, owner/name syntax, fleet membership — and its receipt and
# provenance are graded against it; there is never an owner fallback.
def _inv37_import():
    bad = []
    _fs37 = _rs37 = None
    try:
        _fs37 = harness_boundary.load_repo_module("feature_record.binding")
        _rs37 = harness_boundary.load_repo_module("feature_record.schema")
    except harness_boundary.RepoModuleError as _fs37e:
        failed = "feature_record/binding.py" if _fs37 is None else "feature_record/schema.py"
        _fs37, _fs37e = None, _fs37e.cause
        bad.append("INV-37 CANNOT RUN: %s did not import (%s: %s), so a missing "
                   "Build-entry receipt would go unreported." % (failed, type(_fs37e).__name__, _fs37e))
    return bad, _fs37, _rs37

def _inv37_local_repo(ctx, _fs37, doc):
    """The bound target's local checks only, in resolve_binding's own FleetError wording."""
    factory = doc.get("factory")
    if not isinstance(factory, dict):
        raise artifact_accessors.FleetError("invalid feature binding", "factory", "expected a mapping")
    bound = factory.get("repo")
    if not isinstance(bound, str) or not _fs37._REPOSITORY.fullmatch(bound):
        raise artifact_accessors.FleetError("invalid feature binding", "factory.repo",
                                          "expected a declared owner/name")
    fleet = artifact_accessors.load_fleet(os.path.join(ctx.root, ".harness", "factory", "fleet.yaml"))
    harness_boundary.load_repo_module("factory_config").repo_entry(fleet, bound)
    return bound


def _inv37_repo(ctx, _fs37, doc, bound):
    if bound and not ctx.gh_ok(os.environ.get("FACTORY_GH") or "gh"):
        return _inv37_local_repo(ctx, _fs37, doc)
    return _fs37.resolve_binding(doc, ctx.root)[0]



def _inv37_finding(_rs37, _feat37, _fp37, doc, repo, detail):
    return (f"INV-37 {_feat37}: github.sync is enabled but the feature has no usable "
            f"Build-entry receipt ({detail}) - "
            f"{_rs37.recovery_command_line(_fp37, doc, repo)}.")

def _inv37_feature(ctx, _fs37, _rs37, plan_docs, _feat37):
    bad = []
    _fp37 = ctx.feature_dir(_feat37)
    if _feat37 not in plan_docs:
        return bad
    doc = ctx.record(_feat37)[0] or {}
    bound = _fs37.has_repository_binding(doc)
    enabled = bound or bool((ctx.cj.get("github") or {}).get("sync"))
    if enabled:
        try:
            repo = _inv37_repo(ctx, _fs37, doc, bound)
        except artifact_accessors.FleetError as error:
            return [f"INV-37 {_feat37}: invalid authoritative repository binding: {error}"]
    else:
        repo = (ctx.cj.get("github") or {}).get("repo")
    provenance = _fs37.mirror_provenance_problem(doc, repo)
    if not provenance and (not enabled or _fs37.receipt_allows_merge(doc, repo)):
        return bad
    detail = provenance or "receipt absent or incomplete"
    bad.append(_inv37_finding(_rs37, _feat37, _fp37, doc, repo, detail))
    return bad

def inv_37(ctx):
    bad, warn = [], []
    H, root, fpath = ctx.H, ctx.root, ctx.fpath
    plan_docs = ctx.plan_docs
    _import_bad37, _fs37, _rs37 = _inv37_import()
    bad.extend(_import_bad37)

    if _fs37 is None:
        return bad, warn
    for _feat37 in ctx.features:
        bad.extend(_inv37_feature(ctx, _fs37, _rs37, plan_docs, _feat37))
    return bad, warn

# --- INV-26 BEGINS — the marker T-05's verify slices on. Without it the slice is EMPTY and
# every literal-absence grep below trivially passes, which is the vacuous-grep failure this
# feature exists to remove. The verify's positive control requires derive_station INSIDE the
# slice for exactly that reason.
# --- INV-26 (issue #277): the board must agree with the plan on disk.
#
# THIS INVARIANT CARRIES THE GUARANTEE. A failed station write is loud only on stderr, and
# the operator accepted that stderr inside a subagent run is not something they read — so a
# board that drifted is caught HERE or it is not caught at all. Every finding goes to `bad`:
# the operator's view of the factory being wrong is the condition the ticket opens with, and
# a warning is the same silence in a quieter font.
#
# THE IMPORTS ARE A VIOLATION WHEN THEY FAIL — INV-25's precedent, and for its reason: github.board
# and feature_record ship with the repository, so being unimportable is a defect in the tree,
# never a property of the environment. An offline, unauthenticated or unconfigured environment
# records NOTHING and never becomes a red gate; a board read that was ATTEMPTED and failed is a
# different fact — the answer came back wrong — and is CANNOT VERIFY for its features (#2180).
def _inv26_import():
    bad = []
    try:
        _gb = harness_boundary.load_repo_module("github.board")
        # artifact_accessors owns FleetError, so INV-26 can classify the error without importing
        # another domain module. github.board still imports factory_config for board validation.
    except harness_boundary.RepoModuleError as _gbe:
        _gb, _gbe = None, _gbe.cause
        bad.append("INV-26 CANNOT RUN: github/board.py did not import (%s: %s), so a board that "
                   "disagrees with the plan would go unreported. The module ships with this "
                   "repository — restore .agents/skills/harness/bin/github/board.py."
                   % (type(_gbe).__name__, _gbe))
    try:
        # feature_record.binding resolves a bound feature's own repository and board — INV-37's
        # resolver, so the two invariants can never disagree about where a feature's mirror lives.
        _fs = harness_boundary.load_repo_module("feature_record.binding")
    except harness_boundary.RepoModuleError as _fse:
        _fs, _fse = None, _fse.cause
        bad.append("INV-26 CANNOT RUN: feature_record/binding.py did not import (%s: %s), so no "
                   "feature's board binding can be resolved." % (type(_fse).__name__, _fse))
    return bad, _gb, _fs


def _inv26_repo(cj):
    _g26 = cj.get("github") if isinstance(cj, dict) else None
    _repo26 = (_g26 or {}).get("repo")
    return _g26, _repo26


def _inv26_load_board(_gb, root):
    # AN UNUSABLE BOARD IS A VIOLATION, NOT SILENCE — the exact inverse of the behaviour
    # this task removes. load_board used to return None for both "no board declared" and
    # "board declared and broken", so a typo made INV-26 vacuous and left the gate GREEN.
    # It now raises for everything except an explicit null, and the gate must COMPLETE
    # and report rather than abort: one entry, then the rest of INV-26 is skipped.
    bad = []
    try:
        _inv26_board = _gb.load_board(root)
    except artifact_accessors.FleetError as _be26:
        _inv26_board = None
        bad.append("INV-26 CANNOT RUN: %s — the board declaration is unusable, so a "
                   "card that disagrees with the plan would go unreported." % _be26)
    return bad, _inv26_board


def _inv26_declared_board(_gb, cj, root):
    bad = []
    _inv26_board = None
    _repo26 = None
    if _gb is not None:
        _g26, _repo26 = _inv26_repo(cj)
        if isinstance(_g26, dict) and _g26.get("sync") is True and _repo26:
            bad, _inv26_board = _inv26_load_board(_gb, root)
    return bad, _inv26_board, _repo26



def _inv26_github_numbers(_gblk26, _issues26):
    _numbers26 = set()
    if isinstance(_gblk26.get("parent"), int):
        _numbers26.add(_gblk26["parent"])
    for _n26 in _issues26.values():
        if isinstance(_n26, int):
            _numbers26.add(_n26)
    for _n26 in (_gblk26.get("source_issues") or []):
        if isinstance(_n26, int):
            _numbers26.add(_n26)
    return _numbers26


def _inv26_feature_numbers(ctx, _feat26, plan_docs):
    if not plan_docs.get(_feat26):
        return set()
    if ctx.is_finished(_feat26):
        return set()
    _fj26 = ctx.record(_feat26)[0] or {}
    _gblk26 = _fj26.get("github") or {}
    _issues26 = _gblk26.get("issues") or {}
    if not _issues26:
        return set()
    return _inv26_github_numbers(_gblk26, _issues26)


def _inv26_task_status_entry(_tstat, _t):
    if isinstance(_t, dict) and _t.get("id"):
        _tstat[_t["id"]] = _t.get("status") or "ready"


def _inv26_task_status(_pdoc):
    _tstat = {}
    for _t in (_pdoc.get("tasks") or []):
        _inv26_task_status_entry(_tstat, _t)
    return _tstat


def _inv26_projected(_gb, _feat, _pdoc, _fj, _issues):
    # ONE CALL, INSIDE THE TRY THAT ALREADY TREATS A github.board FAILURE AS A VIOLATION.
    # `rec` is the shape gh-sync.load_recorded returns, built from the feature.json this
    # loop already has. source_issues is empty because this invariant compares TASK
    # cards and the parent, and a source issue's card is the parent's station — already
    # covered by the parent claim above.
    bad = []
    try:
        _projected = _gb.project(
            _pdoc, {"issues": _issues,
                    "parent": (_fj.get("github") or {}).get("parent"),
                    "source_issues": (_fj.get("github") or {}).get("source_issues") or []})
    except artifact_accessors.FleetError as _pe26:
        # A VOCABULARY MISS IS A VIOLATION, NOT A SKIP. project raises FleetError
        # naming the task and the value, which is the defect this feature exists to
        # end — reporting it as silence would be the fail-open D-11 removes.
        bad.append(f"INV-26 {_feat}: the plan carries a station the vocabulary does not "
                   f"contain, so no card can be checked against it — {_pe26}")
        _projected = None
    return bad, _projected


def _inv26_accepted(_want, _tstat, _tid, _station, window=False):
    # D-24, on the operator's ruling 4 of 2026-08-23 (FEAT-33 T-22). Under
    # D-23 a done task's sub-issue is deliberately left OPEN so it can hold its
    # column through the whole Review phase.
    #
    # THE ORIGINAL JUSTIFICATION HERE WAS FALSE and is corrected rather than
    # deleted. It argued that GitHub's native `Item closed` workflow lands a
    # closed issue's card in the done column by itself, and cited board 3 never
    # having held a card at Review as the measurement. Measured 2026-08-25:
    # FEAT-34's thirteen sub-issues #818 through #830 are ALL CLOSED and ALL sit
    # at Review. A closed issue's card stays where it is.
    #
    # What is actually true, and what this widening rests on now: `ship` — not a
    # close — is what writes the done station (DEC-203). So while a feature's own
    # station is review, a done task's card may legitimately read the done, review
    # OR building station: done if ship has already run, and review or building
    # because those are what the review phase itself leaves behind.
    #
    # BOUNDED ON THAT STATION ON PURPOSE, unchanged in force: an unconditional
    # widening would silence the mis-columned done card the invariant was
    # extended to catch. The station is read from plan.yaml now (FEAT-41 T-07),
    # the same file `_pdoc` came from.
    _accept = {_want}
    if _tstat.get(_tid) == "done" and _station == "review":
        _accept |= {"review", "building"}
    # THE PR WINDOW (DEC-262): `ship` may already have run elsewhere while this checkout's
    # default branch is stale, so a card at done is accepted for every card.
    if window:
        _accept |= {"done"}
    _wanttxt = (_want if len(_accept) == 1
                else ", ".join(sorted(_accept)[:-1]) + " or " + sorted(_accept)[-1])
    return _accept, _wanttxt


def _inv26_task_card(_gb, _stations, _station, _feat, _tid, _num, _projected, _tstat, window):
    bad = []
    # THE FAIL-OPEN IS DELETED (D-11). This read `if _want is None: continue`, so a
    # recorded sub-issue that the placement rule did not place went unexamined. A
    # card project declines to place is now a violation naming the feature, the task
    # and the station the plan carries.
    _want = _projected.get(_num)
    if _want is None:
        bad.append(f"INV-26 {_feat} {_tid} (issue #{_num}): the plan carries station "
                   f"{_tstat.get(_tid, 'ready')!r} and no card placement follows from "
                   f"it, so the board cannot be checked against the plan.")
        return bad
    _accept, _wanttxt = _inv26_accepted(_want, _tstat, _tid, _station, window)
    _found, _reason = _gb.read_station(_stations, _num)
    if _reason:
        # CANNOT VERIFY, NOT CLEAN. A lookup that misses leaves both sides of
        # the comparison empty and every record then compares equal — which is
        # precisely the silence this invariant exists to break.
        bad.append(f"INV-26 CANNOT VERIFY {_feat} {_tid} (issue #{_num}): "
                   f"{_reason}. The plan says {_tstat.get(_tid, 'pending')}, so "
                   f"the card should read {_wanttxt}.")
    elif _found not in _accept:
        bad.append(f"INV-26 {_feat} {_tid} (issue #{_num}): plan says "
                   f"{_tstat.get(_tid, 'pending')}, so the card should read "
                   f"{_wanttxt} — the board reads {_found}.")
    return bad


def _inv26_task_cards(_gb, _stations, _station, _feat, _issues, _projected, _tstat, window):
    bad = []
    for _tid in sorted(_issues):
        _num = _issues[_tid]
        bad += _inv26_task_card(_gb, _stations, _station, _feat, _tid, _num, _projected, _tstat,
                                window)
    return bad


def _inv26_card_ok(found, want, window):
    """Whether a parent or source card at `found` agrees with the projected `want`; in the PR
    window (DEC-262) a card already at done agrees too."""
    return found == want or (window and found == "done")


def _inv26_parent_card(_gb, _stations, _feat, _fj, _projected, window):
    _parent = (_fj.get("github") or {}).get("parent")
    _parent_want = _projected.get(_parent) if isinstance(_parent, int) else None
    if _parent_want is None:
        return []
    _pfound, _preason = _gb.read_station(_stations, _parent)
    if _preason:
        return [f"INV-26 CANNOT VERIFY {_feat} parent (issue #{_parent}): "
                f"{_preason}. The plan projects {_parent_want}."]
    if _inv26_card_ok(_pfound, _parent_want, window):
        return []
    return [f"INV-26 {_feat} parent (issue #{_parent}): the plan projects "
            f"{_parent_want} — the board reads {_pfound}."]


def _inv26_source_card(_gb, _stations, _feat, _source, _projected, window):
    bad = []
    if not isinstance(_source, int):
        return bad
    _source_want = _projected.get(_source)
    if _source_want is None:
        return bad
    _sfound, _sreason = _gb.read_station(_stations, _source)
    if _sreason:
        bad.append(f"INV-26 CANNOT VERIFY {_feat} source (issue #{_source}): "
                   f"{_sreason}. The plan projects {_source_want}.")
    elif not _inv26_card_ok(_sfound, _source_want, window):
        bad.append(f"INV-26 {_feat} source (issue #{_source}): the plan projects "
                   f"{_source_want} — the board reads {_sfound}.")
    return bad


def _inv26_source_cards(_gb, _stations, _feat, _fj, _projected, window):
    bad = []
    for _source in (_fj.get("github") or {}).get("source_issues") or []:
        bad += _inv26_source_card(_gb, _stations, _feat, _source, _projected, window)
    return bad


def _inv26_window(ctx, _feat, _pdoc):
    """`(plan, station, window)` as INV-26 checks `_feat`, or None when it is finished.

    THE PR WINDOW (DEC-262). A finished feature -- abandoned, or done and shipped, i.e. done on
    the default branch too -- is exempt: `ship` moved its cards and the plan no longer projects
    them. A done feature NOT yet shipped is in the PR window: its branch wrote done before the
    merge, ship has not run, and its cards still sit where the review phase left them. It is
    checked exactly as at station review, and a card at done is also accepted, since ship may
    already have run elsewhere while the local default branch is stale."""
    if ctx.is_finished(_feat):
        return None
    _station = ctx.station(_feat)
    if _station != "done":
        return _pdoc, _station, False
    return dict(_pdoc, status="review"), "review", True


def _inv26_feature(ctx, _gb, _stations, plan_docs, _feat):
    _pdoc = plan_docs.get(_feat)
    if not _pdoc:
        # No plan.yaml, or one that did not load. Other invariants own both — the
        # load failure is already a violation above, and restating it here would
        # report one defect twice.
        return []

    # THE FEATURE.JSON READ STAYS — this block reads `github.issues`, `github.parent`
    # and `factory.issues` off `_fj` further down. Only the STATION moved to plan.yaml.
    _fj = ctx.record(_feat)[0] or {}
    subject = _inv26_window(ctx, _feat, _pdoc)

    # INV-26 only compares cards recorded by the GitHub mirror. A feature with no
    # mirrored task issue has no board projection to verify; mirror opening owns its
    # separate lifecycle obligation.
    _issues = ((_fj.get("github") or {}).get("issues") or {})
    if subject is None or not _issues:
        return []
    return _inv26_cards(_gb, _stations, _feat, _fj, _issues, subject)


def _inv26_cards(_gb, _stations, _feat, _fj, _issues, subject):
    """Every card finding for one checked feature, `subject` being `_inv26_window`'s triple."""
    _pdoc, _station, window = subject
    _tstat = _inv26_task_status(_pdoc)
    bad, _projected = _inv26_projected(_gb, _feat, _pdoc, _fj, _issues)
    if _projected is None:
        return bad
    bad += _inv26_task_cards(_gb, _stations, _station, _feat, _issues, _projected, _tstat,
                             window)
    # Parent and source cards are compared through the same projection as task cards.
    bad += _inv26_parent_card(_gb, _stations, _feat, _fj, _projected, window)
    bad += _inv26_source_cards(_gb, _stations, _feat, _fj, _projected, window)
    return bad


def _inv26_binding(ctx, _fs, _feat, _owner):
    """`((repo, board), None)` naming the board `_feat`'s cards live on, `(None, None)` when
    no board applies, or `(None, finding)` when its binding does not resolve.

    A BOUND FEATURE RESOLVES ITS OWN BINDING (#2180) — feature_record.binding.resolve_binding, as
    INV-37 does — and NEVER falls back to the owner board: its numbers are another
    repository's, and the owner repository answering for them was the live crash. An unbound
    feature keeps the owner declaration, so it is checked exactly where it always was."""
    doc = ctx.record(_feat)[0] or {}
    if not _fs.has_repository_binding(doc):
        return _owner, None
    try:
        repo, board, _types = _fs.resolve_binding(doc, ctx.root)
    except artifact_accessors.FleetError as error:
        return None, (f"INV-26 CANNOT VERIFY {_feat}: its repository binding does not resolve "
                      f"({error}), so no board can be read for its cards.")
    return (repo, board), None


def _inv26_groups(ctx, _fs, _owner, eligible):
    """Eligible features grouped by the (repository, board) their cards are read from.

    EACH GROUP CARRIES ONLY ITS OWN NUMBERS. Two repositories share issue numbers freely, so a
    union across bindings would ask one repository about another's issues and read a stranger's
    card as this feature's."""
    bad, groups = [], {}
    for _feat, _numbers in eligible:
        target, finding = _inv26_binding(ctx, _fs, _feat, _owner)
        if finding:
            bad.append(finding)
            continue
        if target is None:
            continue
        repo, board = target
        group = groups.setdefault((repo, board["owner"], board["number"]),
                                  {"repo": repo, "board": board, "numbers": set(), "features": []})
        group["numbers"] |= _numbers
        group["features"].append(_feat)
    return bad, groups


def _inv26_group(ctx, _gb, plan_docs, group):
    """One targeted read for the group's board, then each member compared against it.

    A READ THAT FAILS IS CANNOT VERIFY FOR EVERY FEATURE IT WAS READ FOR, never silence and
    never an abort: GhError carries GitHub's own answer (an issue that does not resolve is the
    record or the routing being wrong), and an empty map in its place would fabricate a
    missing-card finding for every card."""
    # THE PLACEMENT RULE IS NOT HERE ANY MORE (FEAT-41 T-06, D-11). The two lookup tables
    # that stood here are DELETED, not lowercased: the rule they encoded — which card
    # belongs at which station, and when — now lives in github.board.project and nowhere else,
    # so this file holds the COMPARE side only. It asks project where a card belongs and
    # reports the cards that disagree.
    #
    # What went with them: a status-to-COLUMN mapping, which was the last thing in this file
    # translating between two vocabularies, and a three-key lookup whose ready-to-backlog
    # exception D-11 removed outright. plan.yaml and the board now carry the same word with
    # the same meaning and nothing is derived between them.
    #
    # Their names are deliberately not written here. This task's verify greps the whole file
    # for both identifiers and fails on a COMMENT as readily as on code — a dead name in
    # prose is still a reader's next false lead.
    bad = []
    repo, board = group["repo"], group["board"]
    _transport = harness_boundary.load_repo_module("github.transport")
    try:
        _stations = _gb.board_stations_for(board, repo, group["numbers"])
    except (_gb.BoardError, _transport.GhError) as error:
        for _feat in group["features"]:
            bad.append(f"INV-26 CANNOT VERIFY {_feat}: the board read from {repo} "
                       f"({board['owner']} project {board['number']}) failed — {error}. "
                       f"None of its cards was compared.")
        return bad
    for _feat in group["features"]:
        bad += _inv26_feature(ctx, _gb, _stations, plan_docs, _feat)
    return bad


def _inv26_check(ctx, _gb, _fs, _owner, _gh_bin, plan_docs):
    # THE CANDIDATE SET IS BUILT FROM DISK FIRST, so the network is touched only if there is
    # something to ask about. That was the retired INV-30's posture too, and it is the one this
    # invariant was missing (issue #1541): the whole-board read downloaded every card the board
    # has ever held — 918 items over ten sequential `gh` processes, 11.25s of this script's
    # 14.3s — to answer questions about the handful of features actually in flight. Measured
    # 2026-09-09, that handful was FOURTEEN features carrying ZERO mirrored issues, so the
    # entire download was compared against nothing. A feature with no candidate number has no
    # card to compare either, so leaving it out here loses no finding.
    eligible = [(f, n) for f in ctx.features
                for n in [_inv26_feature_numbers(ctx, f, plan_docs)] if n]
    if not eligible or not ctx.gh_ok(_gh_bin):
        return []
    # Set before resolve_binding: a bound product's board is read from its remote harness.json.
    os.environ["FACTORY_GH"] = _gh_bin
    bad, groups = _inv26_groups(ctx, _fs, _owner, eligible)
    for group in groups.values():
        bad += _inv26_group(ctx, _gb, plan_docs, group)
    return bad


def inv_26(ctx):
    bad, warn = [], []
    _ibad, _gb, _fs = _inv26_import()
    bad += _ibad
    if _gb is None or _fs is None:
        return bad, warn

    # THE BINARY IS OVERRIDABLE OR THIS CANNOT BE TESTED. FACTORY_GH is the variable github.transport
    # already honours, so ONE fake serves both the module and this invariant. A third variable
    # name would be a third thing to get wrong.
    _gh_bin = os.environ.get("FACTORY_GH") or "gh"

    # The owner declaration binds every UNBOUND feature. Absent (sync off, no board) or unusable,
    # it removes only those: a bound feature carries its own binding and is checked regardless.
    _bbad, _inv26_board, _repo26 = _inv26_declared_board(_gb, ctx.cj, ctx.root)
    bad += _bbad
    _owner = (_repo26, _inv26_board) if _inv26_board else None
    bad += _inv26_check(ctx, _gb, _fs, _owner, _gh_bin, ctx.plan_docs)
    return bad, warn
