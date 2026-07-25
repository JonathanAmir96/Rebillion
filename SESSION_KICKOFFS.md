# Session kickoffs — four parallel tracks

Full spec lives in the **GitHub issues** (#29–#52, milestone *Coding readiness*).
Evidence and reproduction steps live in `grill-report-2026-07-25.md`.
These prompts stay thin on purpose — a fourth copy of the spec is a fourth thing
to keep in sync.

**Tracks own disjoint files, so all four can run at once:**

| Track | Owns | Issues |
|---|---|---|
| **D** — owner rulings | `ENGINEERING_STANDARDS.md`, `GACHAPON.md` | #29 #30 #31 |
| **A** — gates | `tools/`, `.github/` | #32 #33 #34 #35 #36 #37 #38 #39 #51 |
| **B** — truth layer | `docs/` (except `40_assets/`), `memory/` | #40 #41 #42 #43 #44 #45 #46 #49 #50 #52 |
| **C** — art | `docs/40_assets/`, `ART_GENERATION_RUNBOOK.md`, new `tools/art_check.py` | #47 #48 |

**Merge B before A.** A adds checks (#37 count assertions, #35 dangling-path)
that go red on content B is fixing. That redness is correct — it is the checks
working — but merging A first blocks everyone else's commits.

**Track D is the long pole for M0**: #29 and #30 both block the client coding
pass, and neither is agent-decidable. Both rulings are already made and written
into the issues; D is execution, not deliberation.

---

## Track D — owner rulings

```
Fetch the latest origin/main and work from there. Create a worktree:
git fetch origin && git worktree add .claude/worktrees/owner-rulings -b worktree-owner-rulings origin/main

Open GitHub issues #29, #30 and #31 (gh issue view 29 --repo JonathanAmir96/Rebillion)
and work them in that order. Each carries the full spec: the problem with file:line
evidence, the fix, what is deliberately skipped, and a done-when checklist.

Read grill-report-2026-07-25.md for the underlying evidence, and CLAUDE.md before
touching anything.

These are the three change-controlled / amendment-locked items. The owner has
already ruled all three — the decisions are written into the issues, so do not
re-open them:
  #29 seeded RNG        -> xoshiro128**, pseudocode is in the issue
  #30 error contract    -> ~10-row dev/prod table, recommended stances in the issue
  #31 gacha 10+1        -> the bonus is dispensed, not bought

CLAUDE.md Law 5: ENGINEERING_STANDARDS.md and GACHAPON.md are change-controlled.
Every edit needs an amendment entry (ES- / PA-) naming the directive that
authorized it, which is the issue itself. No dates in prose (Law 7).

Touch nothing outside those two files. Tracks A, B and C own the rest.
One concern per commit. Run tools/validate.py, oq_check.py and md_graph.py before
each commit. Comment on each issue with what landed, then open a PR.
```

## Track A — fix the gates

```
Fetch the latest origin/main and work from there. Create a worktree:
git fetch origin && git worktree add .claude/worktrees/fix-gates -b worktree-fix-gates origin/main

Act as ROLE_INTEGRATION_ENGINEER per docs/60_agents/roles/ROLE_INTEGRATION_ENGINEER.md.

Open GitHub issues #32, #33, #34, #35, #36, #37, #38, #39 and work them IN THAT
ORDER (gh issue view 32 --repo JonathanAmir96/Rebillion). Each carries the full
spec. #51 is M0 work — read it for context, do not start it.

Read grill-report-2026-07-25.md first, and CLAUDE.md.

The premise: tools/validate.py is the sole gate on 1,197 content files and it
treats "I could not check this" as "this is fine" in four code paths. Three
independent agents reproduced green builds over destroyed content. Until #32 and
#33 land, no other verification in this repo means anything — including the
verification that your own later fixes worked. That is why the order is fixed.

CONSTRAINTS
- Every fix re-runs its reproduction from the issue, and the REAL OUTPUT goes in
  the commit message. "Should now fail" is not evidence.
- Expect the tree to go RED once #32 and #33 land, and again on #37 and #35.
  That is success. Report what turns red; do not paper over it and do not fix it
  in docs/ — Track B owns those files and is fixing them in parallel.
- #38 (83 prose flags): land the check, post the hit list as an issue comment,
  and do NOT wire it into CI yet. It would block every other track's commits.
- CI already exists at .github/workflows/validate.yml and orders itself correctly
  (self-tests before content validation). Extend it; do not rewrite it.
- Do not touch docs/ or memory/. If you find a doc that is wrong, comment on the
  relevant Track B issue instead of fixing it.
- One concern per commit.

Comment on each issue as it closes, then open a PR. Flag in the PR that it should
merge AFTER Track B's.
```

## Track B — reconcile the truth layer

```
Fetch the latest origin/main and work from there. Create a worktree:
git fetch origin && git worktree add .claude/worktrees/reconcile-truth -b worktree-reconcile-truth origin/main

Act as ROLE_SYSTEMS_ARCHITECT per docs/60_agents/roles/ROLE_SYSTEMS_ARCHITECT.md.

Open GitHub issues #40, #41, #42, #43, #44, #45, #46 and work them in that order
(gh issue view 40 --repo JonathanAmir96/Rebillion). Then #49, #50 and #52, which
are design rulings that block M0. Each issue carries the full spec.

Read grill-report-2026-07-25.md first, and CLAUDE.md.

The premise: the design layer is strong — every load-bearing gameplay number is
ruled and cross-checks clean. The SUMMARY layer describes a tree that existed
before the Ironfist expansion, and every stale number is stale in the same
direction. Ground truth is in issue #40; use those numbers, not what a doc says.

#41 CONTAINS A HARD STOP. Three documents mint knuckle/armbow at three different
ID blocks, IDs are immutable under Law 3, and whichever is authored first
permanently forecloses the others. Present the three options with consequences and
STOP for an owner ruling. Do not pick one yourself.

CONSTRAINTS
- CLAUDE.md Law 2 (link, never restate): several findings exist BECAUSE a number
  was restated. Prefer DELETING a restatement over correcting it.
- CLAUDE.md Law 5: ENGINEERING_STANDARDS.md, ART_BIBLE.yaml, UI_ART_SPEC.md and
  GACHAPON.md are Track D's or change-controlled. Do not touch them.
- CLAUDE.md Law 7: no dates in prose. memory/progress.md currently violates it
  twice — fix those, do not add more.
- Do not touch tools/ (Track A) or docs/40_assets/ (Track C).
- Run tools/validate.py, oq_check.py and md_graph.py before every commit.
- One concern per commit; content commits separate from doc/rule commits.

Comment on each issue as it closes, then open a PR. This PR should merge BEFORE
Track A's — A adds count and dangling-path checks that go red until your fixes land.
```

## Track C — art correctness

```
Fetch the latest origin/main and work from there. Create a worktree:
git fetch origin && git worktree add .claude/worktrees/art-qa -b worktree-art-qa origin/main

Act as ROLE_ART_DIRECTOR per docs/60_agents/roles/ROLE_ART_DIRECTOR.md.

Open GitHub issues #47 then #48 (gh issue view 47 --repo JonathanAmir96/Rebillion).
Order matters: #48 builds a checker, #47 fixes the numbers it would check against.
Checking sprites against contradictory numbers is worse than not checking.

Read the "ART QA" section of grill-report-2026-07-25.md first, and CLAUDE.md.

The premise: the human QA gate is good (ART_GENERATION_RUNBOOK.md §5, exemplar-first
per region). Missing is (a) source numbers that agree with each other and (b) any
machine check. Five contradictions currently make generated art wrong in ways a
static QA screenshot cannot catch — the anchor-mirror off-by-one is the worst,
because it only shows up as jitter when the sprite turns.

CONSTRAINTS
- CLAUDE.md Law 5: ART_BIBLE.yaml and UI_ART_SPEC.md are change-controlled. Where
  a fix lands in either, write the proposal WITH the AB-/UA- amendment entry it
  would need and STOP for an owner directive. Everything else in docs/40_assets/
  is yours. No dates (Law 7).
- #48 is stdlib-only. No Pillow, no numpy, no new dependency under any
  circumstance. If the PNG pixel decode runs past ~150 lines, stop and say so —
  the header-only checks still carry real value.
- Do not touch tools/validate.py, oq_check.py, md_graph.py or wiki_gen.py. Track A
  owns those. tools/art_check.py is a new file, so no collision.
- Do not generate any art. This track makes generation trustworthy; it does not
  run it.
- Verify the anchor-mirror fix against a REAL sprite, not by reasoning about
  0-indexing.
- US spelling. Run tools/validate.py before each commit.

Comment on each issue as it closes, then open a PR.
```

---

## After these land — the client coding pass

M0 needs, and does not currently have: correct content counts (#40), a validator
that actually gates (#32–#33), the RNG ruling (#29), the production error
contract (#30), the resume-resync decision (#49 — it sets the snapshot format),
and the save-import provenance model (#50).

Then M0 itself is: the Godot project skeleton, the YAML→`.tres` `@tool` converter
with the lossless round-trip test (#51), and the four autoloads from
`CODING_PASS_BRIEF.md` §4 — plus the RNG service as a fifth, which #29 adds.
