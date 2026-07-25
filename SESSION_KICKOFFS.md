# Session kickoffs — three parallel tracks

All three read `grill-report-2026-07-25.md` for evidence. They do not collide:
**A owns `tools/` + `.github/`, B owns `docs/` + `memory/`, C owns `docs/40_assets/`
+ one new file `tools/art_check.py`.** Run each in its own worktree.

**A is the prerequisite for trusting B and C's verification** — until the gate
fails on unvalidatable content, "validate.py passes" means nothing. Start A first;
B and C can begin immediately after A's Phase-1 commit lands.

**Not in these three:** the client coding pass (M0). It unblocks when A and B land,
plus your two owner rulings below.

---

## Owner rulings — nobody else can make these

Three items are change-controlled (CLAUDE.md Law 5) or amendment-locked. An agent
cannot land them on its own initiative. Each needs your directive and an amendment
entry.

| # | Ruling | File | Blocks |
|---|---|---|---|
| 1 | **Seeded RNG algorithm.** Pick xoshiro128\*\* or PCG32. Needs: seed derivation, stream separation (hit/crit/variance/drop), and the int→float construction for `uniform(a,b)`. Currently specified nowhere — zero grep hits tree-wide. | `ENGINEERING_STANDARDS.md` (`ES-`) | M2 + the entire Elixir port |
| 2 | **Production error contract.** "safe in prod" is the whole of it today. Needs a ~10-row table: {unknown content ID, broken ref, missing scene, failed save write, server timeout} × {dev, prod}. | `ENGINEERING_STANDARDS.md` (`ES-`) | M0 — every `Database` call site bakes in the choice |
| 3 | **Gacha 10+1 vs the 10/week cap.** The pack sells 11 against a hard cap of 10. Either the bonus stops counting, or the pack becomes 9+1. | `GACHAPON.md` (`PA-`) | live-ops |

A fourth is a ruling B needs from you mid-track: **`knuckle`/`armbow` sit at three
different ID blocks** across `ITEMS.md` and `ID_REGISTRY.md`. IDs are immutable
(Law 3), so whichever is authored first is permanent. B will stop and ask.

---

## Track A — Fix the gates

*Worktree: `git worktree add .claude/worktrees/fix-gates -b worktree-fix-gates main`*
*Owns `tools/`, `.github/`. ~2 days. Highest leverage in the repo.*

```
Act as ROLE_INTEGRATION_ENGINEER per docs/60_agents/roles/ROLE_INTEGRATION_ENGINEER.md.

Read grill-report-2026-07-25.md first — it has the reproduction steps and line
numbers for everything below. Your job is Phase 1.1-1.3 and Phase 2.1-2.4 and
Phase 3.1 of its Fixing Plan.

The premise: tools/validate.py is the sole gate on 1,197 content files, and it
treats "I could not check this" as "this is fine" in four separate code paths.
Three independent agents reproduced green builds over destroyed content. Until
this is fixed, no other verification in this repo means anything.

Do these in order. Commit after each numbered group.

1. INTAKE PATH (30 min) — tools/validate.py:1303-1322
   - The `except Exception as e: continue` at :1308 discards `e` and drops the
     file from the corpus with zero output. Make it rep.fail. Same for the
     `if not isinstance(data, dict): continue` on the next line.
   - A missing `schema:` key hits `if sch is not None:` at :1317 and produces NO
     output at all. A typo'd one produces rep.warn, and :1405 is
     `return 1 if rep.has_fail() else 0`, so warnings never gate. Both become
     rep.fail. Move the report outside the `if sch is not None` guard.
   - ART_BIBLE.yaml is the one legitimate schema-less YAML (1197 of 1198
     validate). Allowlist it by path, not by a general escape hatch.

2. ANCHOR IDS (30 min) — tools/validate.py:970-1000, tools/wiki_gen.py
   - check_id validates only the prefix and the trailing digits. Nothing checks
     the middle, so an id can carry an arbitrary payload. wiki_gen.py:682
     interpolates it raw into a single-quoted attribute and :226 raw into an
     href; esc() at :201-203 does not escape `'`. This is stored XSS in the
     generated wiki, and the same unanchored id is joined into a filesystem
     path at wiki_gen.py:443/504/536/582 (path traversal — reproduced writing
     five levels above --out).
   - Root fix, one line in check_id:
     `if not re.fullmatch(r"[a-z0-9_]+", idv): rep.fail(...)`
   - Then defense in depth: realpath assert in wiki_gen.page(), and escape `'`
     in esc().

3. TEST THE INTAKE PATH (1 h) — tools/test_validate.py
   All nine existing fixtures call validate_* functions directly. NOTHING tests
   main()'s intake path, which is exactly where 1 and 2 live. Add three fixtures:
   an unparseable file, a schema-less file, and a typo'd-schema file must each
   produce a FAIL. These are what stop the fix from regressing.
   Then re-run every reproduction in the report's table and confirm each now
   exits 1. Paste the real output in your commit message.

4. oq_check.py, three fixes (1.5 h)
   - :55 `def open_questions(root=".")` and :93 trust cwd. From /tmp it scans
     zero files and prints "no open questions", exit 0. REPO-anchor the default
     like every other tool, and print the scanned-file count so zero and clean
     stop looking identical.
   - :31 BULLET `(?!\[-*\] |#)` — an indented bullet starts with a space, so a
     nested question under a `- **Resolved —` parent is absorbed as a
     continuation and scored closed. Use `(?!\s*[-*] |#)`.
   - :68 SECTION.search catches only the first `## Open Questions` per file.
     Use finditer. Also fail on a doc with no section at all — two docs have
     none (ART_GENERATION_RUNBOOK.md, PIXELLAB_PROMPT_LIBRARY.md), against
     VALIDATION.md:86.
   - NEW CHECK, highest value here: fail when a `Resolved` bullet cites a file
     path that does not exist. Eleven docs currently resolve open questions into
     70_integrations/OPERATIONS_RUNBOOK.md, which was never written, and the
     guard scores every one of them as a landed ruling.

5. GATE COVERAGE UNDER BATCH FLAGS (3 h) — tools/validate.py
   - :1049 `if scope is None and not allow_missing:` wraps BOTH the dead_end
     reconciliation and the open_condition raid-door check. tools/README.md:50
     documents --allow-missing as the normal staged-batch flag, so the working
     invocation never checks the doors. Gate only dead_end on scope; run
     open_condition always.
   - validate_map() at :767-773 checks only `kind` and `open_condition` inside a
     portal — no ALLOWED_PORTAL set. Only 2 portals in the tree carry
     `level_gate` (map_125 Lv 40, map_318 Lv 70 arc-2), and a one-character typo
     on either passes green. Add allowed-key sets for portals, interactables,
     spawn_zones, and monster abilities, mirroring the ALLOWED_ROW you already
     have at :838 (whose comment makes exactly this argument for item rows).
   - RAID_BONUS_ROOMS = set(range(325, 330)) hardcodes five map ids. A new raid
     stage elsewhere escapes the check. Make it data-driven.

6. THE STRUCTURAL FIX (3 h) — this is the one that stops the rot recurring
   - Nothing in the repo checks a stated count against `ls | wc -l`. That single
     gap produced most of the report's findings: docs/ID_REGISTRY.md:118,130-146
     marks 84 equipment IDs (0401-0472, 0473-0484) as "Authored" and zero exist;
     the brief says 98 skills and 15 jobs where disk has 133 and 20; it says
     1,162 content files where there are 1,197. Add a pass asserting the
     ID_REGISTRY "Authored" column against real file counts.
   - tools/md_graph.py:93 records an edge only when the target resolves in the
     fileset, so a link to a nonexistent file is silently dropped and it reports
     "Dead-ends: 0". That is why OPERATIONS_RUNBOOK.md went unnoticed across 11
     citations. Report unresolvable targets instead of dropping them.

7. SURFACE THE PROSE FLAGS (1 h) — tools/oq_check.py
   83 forward-references to unresolved items live in doc BODIES across 45 docs,
   where the guard cannot reach: "flagged, unresolved", "unowned", "(Open
   Questions)". Meanwhile every OQ section says "None. Every entry below is a
   landed ruling." Fail on those markers outside an OQ section. Expect ~83 hits
   on the first run — do NOT triage them, just land the check and report the
   list. Triage is a separate decision.

8. REMAINING SKIPS (1.5 h)
   - :625-629 scan_banned continues on UnicodeDecodeError with no output.
   - :1111-1113 a missing entry map disables the whole §5 world-graph
     reachability check as a warning, exit 0. Fail when scope is None.
   - :173-188 the §2 reference scan is digit-count-anchored (mob_\d{3}), so
     npc_9999 matches nothing and is never checked against `defined`.
   - :596-605 walk_strings re-expands aliased nodes into a tree: a 507-byte YAML
     alias bomb produces ~3.5e9 strings at flat 16 MB RSS, so it reads as a hang.
     Memoize on id(node). Add a timeout to the CI step.

CONSTRAINTS
- CI already exists at .github/workflows/validate.yml and orders itself correctly
  (self-tests before content validation). Extend it; do not rewrite it.
- Every fix needs its reproduction re-run and the real output pasted in the
  commit message. "Should now fail" is not evidence.
- Do not touch docs/ — Track B owns those. If you find a doc that is wrong,
  write it down and hand it over; do not fix it.
- One concern per commit (CLAUDE.md).
- Expect the tree to go RED once 1 and 2 land, because real problems become
  visible. That is success. Report what turns red; do not paper over it.
```

---

## Track B — Reconcile the truth layer

*Worktree: `git worktree add .claude/worktrees/reconcile-truth -b worktree-reconcile-truth main`*
*Owns `docs/` (except `40_assets/`), `memory/`. ~2 days.*

```
Act as ROLE_SYSTEMS_ARCHITECT per docs/60_agents/roles/ROLE_SYSTEMS_ARCHITECT.md.

Read grill-report-2026-07-25.md first. Your job is Phase 1.6, 2.5, 3.3, 3.5, 3.9
and the doc items in Phase 4 of its Fixing Plan.

The premise: the design layer is strong and the summary layer describes a tree
that existed before the Ironfist expansion. Every stale number is stale in the
same direction. Your job is to make the docs an implementer reads first agree
with the docs that are actually right.

GROUND TRUTH — established against disk, use these numbers:
  5 job lines (bulwark, keeneye, weaver, flicker, ironfist)
  14 specs -> 20 JobData resources (1 novice + 5 first + 14 spec)
  133 skills (bulwark 27, keeneye 27, weaver 34, flicker 20, ironfist 20, novice 5)
  14 slot tokens across 13 worn positions (overall occupies two)
  10 weapon types
  1,197 content files
  validate.py currently: 0 failures, 26 warnings
  109 markdown docs, 236,662 words
Authorities: docs/00_vision/SCOPE.md:22-23 and docs/10_systems/JOBS.md:828 are
current canon. docs/ID_REGISTRY.md is the Law-3 ID authority. Where a schema and
a system doc disagree, the system doc wins and the schema is the bug.

1. THE ROSTER (1 day)
   - docs/20_schemas/job.schema.md is a full wave stale: :10 and :37-38 say 15
     jobs / 4 lines / 10 specs; :62 line enum omits ironfist; :64 lists 10 specs;
     :66 and :88 say one weapon per line. Rewrite against JOBS.md:141-151.
     Note this is the ONE schema with zero content files and zero validator
     coverage (validate.py:204 documents why), so nothing will catch you.
   - docs/20_schemas/skill.schema.md:11 says "94 line skills + 4 novice = 98".
   - docs/20_schemas/item.schema.md contradicts ITSELF: :93 says 14 slot tokens,
     :131 says 9, and :290 — the copyable authoring template a dev pastes —
     lists 9, omitting shield, overall, earring, face_accessory, eye_accessory,
     which the same file mints ID ranges for at :41-42. Also :105 attributes a
     quote to ENHANCEMENT §2 ("any single equip, all nine slots") that does not
     appear there; ENHANCEMENT.md:39 reads differently.
   - docs/30_engineering/CODING_PASS_BRIEF.md §3 table: skills 98 -> 133, jobs
     15 -> 20; :12 "114 docs / 245k words" -> 109 / 236,662; :64 and :159
     "1 162 content files" -> 1,197, AND :64's "0 warnings" -> 26.
     For :159 (M0's Definition of Done) do not just correct the literal — make
     the DoD cite validate.py's own count, so it cannot go stale again.
   - memory/: projectbrief.md:63-64 (4 lines, 10 specs), :55 (one primary per
     line), :89 ("six laws" — there are seven); progress.md:46 (98 skills, 235
     drop tables), :66 ("E — Coding-pass briefs ⬜" while the brief is landed and
     gates both coding passes), :12 vs :68 (contradicts itself on tile-scale lock
     56 lines apart — it IS locked at 16px), :3 (mangled empty bold from Law-7
     date-stripping), :57/:62 (dates, against Law 7), :35 ("pre-v3" version tag,
     against CLAUDE.md); techContext.md:37 (103 opcodes, actual 106);
     activeContext.md:26 (amendment roster reads ES-001/002; tree has ES-001..006,
     UA-001..006, AB-001..003, PA-001..003).
   - THE BANK CONTRADICTS ITSELF ON WHETHER TO PROCEED: systemPatterns.md:139-143
     says flags S4/S6/S9/P9 are all ruled; activeContext.md:49-59 lists the same
     four as active gaps to resolve before coding that area; progress.md:32-37
     lists them as open. Two files say go, one says stop. Resolve it.
   - README.md:50 describes the job_lines mockup as "19 jobs, the 4 lines, 10
     specs"; the mockup itself says 5 lines / 14 specs.

2. THE 84 PHANTOM EQUIPMENT IDS — STOP AND ASK (ruling required)
   docs/ID_REGISTRY.md:118,130-146 marks 6 weapon types x T1-T12 (0401-0472) and
   the tower shield class (0473-0484) under a column headed "Authored". Zero
   exist on disk; the highest minted equip id is 0376. SCOPE.md:25 propagates it
   as 316 equip items where disk has 232 — the gap is exactly 84.
   The content file was honest: weapons.yaml:19-23 says "STILL TO AUTHOR
   (flagged, not silently skipped)". Law 4 held at the content layer and broke at
   the summary layer.
   WORSE: knuckle and armbow are minted at THREE different blocks —
   ITEMS.md:339-343 (0025-0036, T1-T6), ID_REGISTRY.md:141,144 (0425-0436 /
   0461-0472, T1-T12), and ITEMS.md:355 (0303-0314, arc-2 halves). IDs are
   immutable under Law 3, so whichever is authored first permanently forecloses
   the others. Present the three options with their consequences and STOP for an
   owner ruling. Do not pick one yourself.
   Once ruled: either mark the range Reserved-unauthored, or author the 84 rows.

3. THE SERVER SCHEMA CANNOT STORE FIVE THINGS THE CLIENT CALLS TRUTH (3-4 h)
   docs/70_integrations/DATABASE_PERSISTENCE.md:113 claims "Every row of
   PERSISTENCE.md §2 lands below." Grep counts in that file: ironfist 0, spec 0,
   current_map 0, in_combat 0, rested_exp 0.
   - :124 job_line enum omits ironfist — 1 of 5 lines cannot be stored.
   - No column for spec_rechoice_available_at (PERSISTENCE.md:39, the permanent
     Lv-40 branch + its 7-day cooldown).
   - No column for current_map / spawn_point / transit (PERSISTENCE.md:51,318) —
     and PERSISTENCE.md §2.2's login-resolution ladder keys rule 1 on `transit`
     being non-null, so that ladder has no server home at all.
   - No column for rested_exp or last-logout timestamp (:38).
   - No in_combat column, though PERSISTENCE.md:254 says the flag "survives
     logout" SPECIFICALLY to stop quit-to-escape. That is an exploit, not a gap.
   - Naming drift: nickname/name, exp+exp_into_level/exp_total, and
     GLOSSARY.md:91 face_accessory/eye_accessory vs :183 face/eye.
   - :271 ledger reasons omit `longship` though ECONOMY.md:277 has three fare modes.
   Also: item rarity/affixes are per-definition in item.schema.md:81,100 and
   rolled per-instance at DATABASE_PERSISTENCE.md:179. Those are different data
   models for the same thing — rule which, it decides the M4 inventory shape.

4. GameState HAS NO FIELD LIST (3-4 h)
   CODING_PASS_BRIEF.md §4.2 gives Database eight exact signatures. §4.3 gives
   GameState three sentences of prose and no fields, while M6's DoD requires
   restoring "rested credit, and spec cooldown" — names that appear only in
   PERSISTENCE.md prose. Write the field list into §4.3, each tagged
   client/server/shared per PERSISTENCE.md, using the names you settled in 3.

5. THE MISSING DOCS (1 day)
   70_integrations/OPERATIONS_RUNBOOK.md does not exist and eleven docs resolve
   open questions INTO it — APM and the budget-breach contract that
   AUTONOMOUS_MAINTENANCE.md §2 consumes, anti-cheat thresholds
   (GAMEPLAY_SIMULATION.md:547), the gacha store kill-switch (GACHAPON.md:201),
   hotfix/rollback/GM tooling, chat-escalation precedents. INCIDENTS.md and
   LIVE_OPS.md are also cited and missing.
   Write a stub that owns those surfaces, or demote all eleven citations back to
   open questions. Do not leave them resolved-into-nothing. (Track A is adding a
   check that will fail the build on exactly this pattern — coordinate.)

6. BACKEND MILESTONE LADDER B0-B7 (0.5 day) — the deliverable you were asked for
   Nine docs in 70_integrations/ share ONE binary gate, repeated near-verbatim:
   "Implemented when: the interim solo build has shipped and the owner greenlights
   a live server; nothing here blocks or precedes the solo build"
   (BACKEND_ARCHITECTURE.md:22-24, DATABASE_PERSISTENCE.md:24,
   NETWORK_PROTOCOL.md:31, WORLD_CHANNELS.md:311, CHAT_SOCIAL_BACKEND.md:26,
   GAMEPLAY_SIMULATION.md:35, ACCOUNTS_AUTH.md:414, SERVER_LOGGING_SPEC.md:24).
   The only ordering in the directory is doc-authoring order, explicitly not a
   build order. That is why the backend pass has no day one.
   Append a B0-B7 section to BACKEND_ARCHITECTURE.md — a NEW SECTION, not a new
   file. Mirror the client ladder's discipline: each B is a runnable increment
   with a Definition of Done, not a layer. Model it on CODING_PASS_BRIEF.md §5,
   which is the best-shaped doc in the tree.
   Only 3 of 12 integration docs are load-bearing for the client (ACCOUNTS_AUTH
   §7, BUILD_DISTRIBUTION save_version policy, GAMEPLAY_SIMULATION §3) — say so,
   so the client pass knows what it can ignore.

7. SMALLER RULINGS (2 h)
   - monster.schema.md:71 (bare snake_case ability ids, matching all 234 content
     files and 143 authored abilities) contradicts its own landed ruling at :290
     (mob_ability_<mob_NNN>_NN). Pick one; fix the loser.
   - GAMEPLAY_SIMULATION.md:207-209 tells the M2 dev the rounding convention is
     unratified pending an owner ruling. It was ratified at COMBAT_FORMULA.md:61
     (round-half-up), whose own ruling at :460 then mis-cites its location as
     "§12" — §12 is i-frames, the rule is §2.
   - 0 of 133 skill files carry a `spec` key, so JobData.skills is not
     reconstructible from content; the mapping exists only as prose ID windows at
     JOBS.md:146-149. Either add `spec` to skill.schema.md and regenerate the 84
     second-tier files, or accept window constants in the generator with a comment
     saying why. Recommend the second — it is 30 min against 1 h and no content churn.
   - CODING_PASS_BRIEF.md §6 tags the open_condition blocker M7, but all three
     non-default values are party/raid concepts (server-deferred) and all 21
     authored instances are Millbrook raid maps, while M7's slice is two Emberfoot
     maps. Retag as a go-wide/backend blocker.
   - ES-006 wording residue — "move server-side untouched" survives at
     CODING_PASS_BRIEF.md:32, BACKEND_ARCHITECTURE.md:144,248,
     GAMEPLAY_SIMULATION.md:227, systemPatterns.md:113, though
     ENGINEERING_STANDARDS.md:48 now reads "ported ... against shared test vectors".
   - Save CONTENT drift is unruled: PERSISTENCE.md §8 versions the save's SHAPE
     well, but no doc rules on a save holding a retired item/skill/quest/map id.
     Database.get_item() hard-errors, so those characters become unloadable, and
     §6 forbids the workaround ("the game never quietly discards a character").
     Pick one: drop-with-telemetry, quarantine, or refuse the load.
   - Phase 4 doc items in the report: ECONOMY.md's three internal conflicts,
     MONETIZATION/COSMETICS bind scope, the capsule interactable kind, ITEMS.md's
     stale OQ and item_use_0021 collision, LEVELING.md:15 vs WORLD_PLAN.md:65.

CONSTRAINTS
- CLAUDE.md Law 2: link, never restate. Several findings exist BECAUSE a number
  was restated. Prefer deleting a restatement over correcting it.
- CLAUDE.md Law 5: ENGINEERING_STANDARDS.md, ART_BIBLE.yaml and UI_ART_SPEC.md
  are change-controlled — you do not touch them. The RNG and error-contract
  rulings live there and are the owner's, not yours.
- CLAUDE.md Law 7: no dates in prose. progress.md currently violates it twice.
- CLAUDE.md Law 3: IDs are immutable. Item 2 is a ruling, not an edit.
- Do not touch tools/ (Track A) or docs/40_assets/ (Track C).
- Run python3 tools/validate.py, oq_check.py and md_graph.py before each commit.
  If Track A has landed, expect these to be stricter than the report describes.
- One concern per commit; content commits separate from doc/rule commits.
```

---

## Track C — Art correctness

*Worktree: `git worktree add .claude/worktrees/art-qa -b worktree-art-qa main`*
*Owns `docs/40_assets/`, `docs/70_integrations/ART_GENERATION_RUNBOOK.md`,
and one new file `tools/art_check.py`. ~1.5 days.*

```
Act as ROLE_ART_DIRECTOR per docs/60_agents/roles/ROLE_ART_DIRECTOR.md.

Read grill-report-2026-07-25.md — the "ART QA" section — first. Your job is
Phase 2.10 and Phase 3.2 of its Fixing Plan.

The premise: the human QA gate is good (ART_GENERATION_RUNBOOK.md §5, plus §3's
region-scoped exemplar-first order where one asset must pass before the bulk run
opens). Two things are missing — the source numbers disagree with each other, and
nothing checks a generated PNG mechanically. Both must land BEFORE any bulk
generation, because each is a number set once in import settings and never revisited.

PART 1 — THE FIVE CONTRADICTIONS (3 h)

Each of these makes generated art wrong in a way that is expensive to discover
late. ART_BIBLE.yaml and UI_ART_SPEC.md are change-controlled (CLAUDE.md Law 5) —
where the fix lands in one of those, write the proposal and STOP for an owner
directive. Where it lands elsewhere, fix it.

  A1  PIXELLAB_PROMPT_LIBRARY.md:276-283 generates the base body at the 32px
      object floor; ART_BIBLE.yaml:17 sets player_frame at 32x32. There is no
      resolution that leaves the body at size_class: small. This one probably
      needs an ART_BIBLE amendment — propose, do not land.

  A2  CHARACTER_COMPOSITING.md:41 gives the anchor mirror as `cw - x`;
      PIXELLAB_PROMPT_LIBRARY.md:485 gives `cw - 1 - x`. Off by one. Every
      anchored part shifts 1px on facing-flip — the classic "weapon jitters when
      you turn" bug, and nearly invisible in a static QA screenshot. `cw - 1 - x`
      is correct for 0-indexed pixels; verify against a real sprite before ruling.

  A3  ART_BIBLE.yaml:30 says ramp_steps: 4; the same file at :23-27 has ramps
      carrying 5 hexes. Decides the post-generation indexed remap.

  A4  `shield` is an anchored layer at CHARACTER_COMPOSITING.md:61 but missing
      from EVERY anchored-parts enumeration — :101, PIXELLAB_PROMPT_LIBRARY.md:257,
      and .claude/skills/pixellab-art-pass/SKILL.md:85. An operator following the
      recipe generates no shield art at all, and shield is a real equip slot with
      T1-T12 content minted at item_equip_0177-0200.

  A5  CHARACTER_COMPOSITING.md:45 says an 11-layer stack;
      PIXELLAB_PROMPT_LIBRARY.md:210 says "ten-layer". ART_BIBLE.yaml:13 gives
      scale factors 2x/3x/4x; DISPLAY.md:24,45 gives 1x and 6x.

  Also fix, same pass:
  - ART_BIBLE.yaml:155 carries two live `open_questions:` entries, one of which
    UI_ART_SPEC.md:135 closed as UA-005. Invisible to the gate because
    oq_check.py only scans markdown sections, not YAML keys. (Track A is adding
    the YAML-key case — coordinate, do not duplicate.)
  - PIXELLAB_PROMPT_LIBRARY.md has no `## Open Questions` section at all,
    against VALIDATION.md:86. So does ART_GENERATION_RUNBOOK.md.
  - .claude/skills/pixellab-art-pass/SKILL.md:80 tells the operator "the art docs
    carry no `## Open Questions` section" when six of eight do. That file is
    README-reachable, so md_graph.py requires it, yet it sits outside
    validate.py's scan set — the one doc driving the art pass is ungated for
    banned tokens. Fix the claim; propose adding it to the scan set.

PART 2 — tools/art_check.py (1 day)

A machine pre-filter for the §5 human gate: the art director reviews only assets
that already pass. Everything below is checkable from the PNG plus ART_BIBLE.yaml.

STDLIB ONLY — no Pillow, no numpy, no new dependency. `struct` reads the IHDR for
dimensions; `zlib.decompress` plus the PNG scanline filters gets pixels. If that
turns out to be more than ~150 lines, say so and stop rather than pulling in a
dependency; a check that only reads the header still catches most of the value.

  1. Frame dimensions match the size_class the brief declared.
  2. Sheet width == frame_count * frame_w; height a whole multiple of frame_h.
  3. Distinct color count <= palette size, and every color is in the ART_BIBLE
     ramp set. (Catches PixelLab returning off-palette or anti-aliased output —
     the single most common bad return.)
  4. Ramp step count per hue matches ramp_steps.
  5. The pivot row (feet-center) is non-transparent. Catches a floating sprite.
  6. The corner pixel is fully transparent. Catches an accidental opaque background.
  7. Frame count matches ANIMATION_TIMING.md's budget for that state.
  8. For anchored parts: the anchor pixel exists, and mirrors correctly. This
     catches A2 forever, which is the point — a doc fix decays, a check does not.

  Checks 1-3 and 5-6 catch the overwhelming majority of bad returns before a
  human looks. Ship those first and land them; 4, 7, 8 can follow in a second
  commit if the PNG decode gets awkward.

  Leave one runnable check behind: a demo()/__main__ self-check with a
  hand-built good PNG and a hand-built bad one, asserting pass and fail. No
  framework, no fixtures directory.

  Then wire it into ART_GENERATION_RUNBOOK.md §5 as the pre-filter step, and
  into .claude/skills/pixellab-art-pass/SKILL.md so the operator runs it before
  submitting an exemplar.

CONSTRAINTS
- ART_BIBLE.yaml and UI_ART_SPEC.md are change-controlled. Propose with an
  AB-/UA- amendment entry and the directive that would authorize it; do not land
  without one. Everything else in docs/40_assets/ you own.
- Do not touch tools/validate.py, oq_check.py, md_graph.py or wiki_gen.py —
  Track A owns those. tools/art_check.py is a new file, so no collision.
- Do not generate any art. This track makes generation trustworthy; it does not
  run it.
- US spelling. Run python3 tools/validate.py before each commit.
```

---

## After A and B land — the client coding pass

M0 needs, and does not currently have: correct content counts (B), a validator
that actually gates (A), the RNG ruling (owner), and the production error
contract (owner) — the last because every `Database` call site bakes in the
choice, so it is cheaper to rule than to retrofit.

Two more that must precede M0's `GameState` freeze, both from the report's
Phase 2: the **resume-resync decision** (H8 — it sets the snapshot format) and
the **save-import provenance model** (C9 — plaintext unsigned saves, ~9.2 years
of farming per text edit).

Once those are in, M0 is: Godot project skeleton, the YAML→`.tres` `@tool`
converter with the lossless round-trip test (H9 — load each `.tres` back,
re-serialize, deep-equal against source YAML; one test, all 1,197 files, every
schema), and the four autoloads from `CODING_PASS_BRIEF.md` §4.
