# memory.md — Generation State & Decisions Log

Read after `README.md` → `GLOSSARY.md` → `WORLD_PLAN.md`. Newest entries first.
Companion Memory Bank (distilled current state, coding-pass context):
`memory/projectbrief.md` → `memory/systemPatterns.md` → `memory/techContext.md` →
`memory/activeContext.md` → `memory/progress.md`.

## 2026-07-25 — job-lines mock-up: all 19 jobs, tabbed and animated (owner-directed)

Branch `worktree-jobs-mockup-2026-07-25`. Owner: "do mockup of all 1st jobs, 2nd jobs and 3rd jobs
with animation (can do tabs or something like that) so ill be able to see the jobs types."

**Landed:** `docs/mockups/job_lines_mockup.html`, the twelfth page in the mock-up set. Four
CSS-only radio tabs (no JavaScript on the page at all) over the whole advancement ladder:
`novice` · the 4 Lv-8 lines · the 10 Lv-40 specializations grouped by line · the 4 reserved
3rd-tier names. Nineteen cards, each carrying the job's token, primary, weapon, element lean,
home town, identity paragraph, full skill roster and `skill_<line>_NNN` ID block — all quoted
from `10_systems/JOBS.md`, nothing invented. A 640×164 ladder panel above the tabs draws the
gates (Lv 8 permanent line → Lv 40 re-choosable spec → reserved Lv 80) with the §1.2 fee and
cooldown, and the 3rd-tier panel carries the still-open one-capstone-per-line vs per-spec-capstone
question rather than resolving it.

**Sprites are placeholders, and say so.** Each figure is authored in the 32×32
`ART_BIBLE sizing.player_frame` content box from ART_BIBLE ramp values only (validator-checked:
zero off-palette hex), one dominant ramp + neutrals + ≤1 accent per kit, selective ink outline.
They are **not** the shipping composited paper-doll (`40_assets/CHARACTER_COMPOSITING.md`) and no
job has authored art — the page states this twice. Kit palettes are the design read, not art
direction: `bulwark` earth · `keeneye` verdant · `weaver` arcane (Cindercall ember, Frostbind
tide) · `flicker` neutrals+arcane, with Wildcard the one light flicker kit ("trades the shadows
for the spotlight"). Card backdrop is `#2e2033` rather than ink precisely so the shadow-ramp kits
keep a silhouette — on pure ink the flicker family disappeared.

**Animation:** every figure loops a 2-frame `idle` bob at the ART_BIBLE budget plus **one
signature clip drawn from its own roster** (Shield Bash, Piercing Shot, Firebolt, Shadowstep,
Charge, Stonewall+Retaliation, War Cry, Arrow Rain+Falcon, Aimed Shot, Elemental Harmony's
fire→frost→arcane swap, Meteor Strike, Frozen Ground→Entomb, Vanish→Backstab, Whirlblade+Coin
Toss), named in a caption under each sprite so the motion is legible as design, not decoration.
Clips share a 3 s cycle; reserved 3rd-tier cards pulse only, since they have no roster to draw
from. `prefers-reduced-motion` honored throughout.

Linked from `docs/mockups/index.html` (new "Characters & progression" section) and README's
mock-up list; `tools/md_graph.py` re-run — 126 files, one component, 0 unreferenced. No system
doc changed: this page reads JOBS.md, it does not amend it.

## 2026-07-25 — earring / face / eye accessory slots (owner-directed)

Branch `worktree-cleanup-and-lowlevel-equipment`, follow-on to the equipment entry below.

Owner: "i want earrings/face/eye inspire like maplestory, need update the mockup too." Landed as
three real equipment slots, not cosmetics.

**Roster: fourteen tokens over thirteen worn positions.** ITEMS §2 adds `earring` (the pair is one
item), `face_accessory`, `eye_accessory`. New **§2.2** records the whole genre-roster mapping in one
place so it stops being re-argued per wave: what maps by name, what was added (`overall`, `shield`,
these three), and what was **not** — extra `ring` slots (they multiply an existing line rather than
adding a decision) and belt/shoulder/medal/badge/pocket/android/totem (each needs a rule of its own
and none has one here; future-arc candidates, not refusals on principle).

**Owner call: small stats, folded into the existing budget.** §9's accessory primary is now a
**fixed pool** — `acc_primary_pool(L) = round(4 + 0.70·L)`, exactly what `ring` + `amulet` paid on
their own before — split `a[slot]`: ring .30 · amulet .30 · earring .20 · face .10 · eye .10, with a
`max(1, …)` floor so the two 0.10 slots aren't blank at T1. So **every ring and amulet base primary
was recomputed** (24 rows; T12 primary 29 → 18). Thirteen worn positions and eleven carry the same
accessory primary total. The three new slots carry **only** a primary — crit/evasion stay with
ring/amulet/cape, which is what those older slots buy with the larger share — and their §10 affix
eligibility is restricted to primary/`precision`/`essence`/`life`, no crit and no flat `power`, so
three more worn items can't multiply the high-leverage stats.

**Content:** 36 rows at `item_equip_0341`–`0376` (earring `0341`–`0352`, face `0353`–`0364`, eye
`0365`–`0376`), **T1–T12 each** per the standing rule that no slot is arc-2-only, in
`accessories.yaml`; 51 rows added to the drop pools so all three have a field faucet from Lv 1. IDs:
the category range was **extended** `0340` → `0400` (Law 3's extension case — nothing moved) and the
three slots blocked contiguously at `0341`–`0376`; `0377`–`0400` is the new growth tail.

**At 32px they are UI slots, not sprite layers.** A face or eye accessory is 1–3 px at ART_BIBLE's
locked `sizing.player_frame`; an earring is smaller. All three render **no layer** — the treatment
`ring`/`amulet` already get. Making them visible means enlarging the player frame, an ART_BIBLE
amendment and the owner's call (Law 5) — flagged in CHARACTER_COMPOSITING, not taken.

**Mockup rebuilt** (`inventory_character_windows_mockup.html`): the paper-doll now rings **13 worn
positions** (7 left rail, 6 right) with five new wireframe glyphs, and demonstrates the §2.1 rule
live — an `overall` occupies the body square while the legs square renders **disabled, not hidden**.
The old dashed "shield/overall reserved (provisional)" stub is gone. UI_WINDOWS §3's ASCII diagram
and slot list follow.

**Two Open Questions filed rather than guessed** (ITEMS): the residual **affix line-count** growth
(the primary pool is conserved but three more worn items roll three more lines — ≈23 pe at Lv 78 at
`uncommon`; the lever if it matters is a rarity ceiling on these slots, not the §9 pool), and a
pre-existing **half-integer rounding inconsistency** found while regenerating — §8/§9 break `.5`
ties half-up, §10's `u(50)` breaks down, and §9's `cape` column disagrees with itself across arcs
because the two arcs were authored in different batches. Every affected value is off by at most 1;
this wave matched each table's existing convention rather than imposing one.

`validate.py` 0/0; `md_graph` one component, 124/124.

## 2026-07-25 — four design holes closed + the coding-pass brief (owner-directed)

Branch `worktree-design-holes-and-coding-brief`. Owner asked whether the design is well-defined
or needs refining. Assessment: the design tree is strong (114 docs, 245 k words, 1 162 content
files, validator 0/0, real ownership discipline) and does **not** need more design prose — it
needed four unresolved load-bearing rulings and the one missing engineering doc. All from
`docs/wave_reports/GAMEPLAY_LOOP_REVIEW_2026-07-24.md` §3, whose §2 items had been fixed but
whose §3 items had not.

- **Pool recovery — `COMBAT_FORMULA.md` §16 (new).** Closes the review's "biggest hole in the
  tree" (§3.1, unowned regen) *and* the `essence`-sustain gap (§3.2) with **one** rule, and
  needed no new doc: COMBAT_FORMULA already tracks combat state for i-frames. Combat flag clears
  5 s after last damage; rates are **percent of max per second** so they are scale-free and need
  no per-level table — `life` 0 %/s in combat / 6 %/s out, `essence` 2.5 %/s / 10 %/s. 16.3 shows
  the worked Lv-50 sustain check (≈ 7.7 regen vs ≈ 8.0 `essence`/s burn): sustainable but tight,
  so tonics buy *burst*, never rent (P2). SKILL_SYSTEM §5 cost bands confirmed unchanged.
- **Spec re-choice — `JOBS.md` §1.2 (new).** Closes §3.3. The **line** stays permanent; the Lv-40
  **specialization** becomes re-choosable at the same instructor for `round(1000 · L)` `shards`
  (40 k at Lv 40 ≈ 2–3 h income) on a **7-day cooldown**. The cooldown is load-bearing, not
  flavor: specs of a line share primary and weapon, so gear carries over and the fee alone would
  not stop per-boss swapping. Outgoing roster's points refund to the free pool.
- **Rested `exp` — `LEVELING.md` §4.1 (new).** Closes §3.5 (P2's 20-minute session had no
  solo-viable recurring beat in arc 2 — the only one was raid first-clear-of-day, group-gated).
  Banks 5 % of `exp_to_next` per offline hour, caps at 150 %, pays ×1.5 on **kill exp only** (not
  quests/raids, which would skew the 70/25/5 budget). Chosen over first-kill-of-day and rotating
  bounties purely on cost: one integer on the character record vs per-species daily flags or
  authored bounty content. §1's `/played` anchors are the **unrested** baseline and did not move.
- **Consistency sweep for the above:** SKILL_SYSTEM §2 and `job.schema.md` rule 5 no longer say
  the sibling rosters are *permanently* locked; PERSISTENCE §2 gains the three new
  server-authoritative fields (rested credit + last-logout, held spec + `spec_rechoice_available_at`,
  pools + combat flag); ECONOMY's OQ takes ownership of the re-choice fee and the tonic re-pricing.
- **`docs/30_engineering/CODING_PASS_BRIEF.md` (new).** The tree's thinnest leg was engineering —
  one 80-line manifesto against 245 k words of design. The brief adds what the manifesto cannot:
  an **M0–M7 vertical-slice ladder** (one map/one monster/one player end to end before any breadth)
  with a per-milestone Definition of Done, the **YAML→`.tres` build step**, the **autoload API
  surfaces** (EventBus signal set, Database getters, GameState, SceneManager — none of which
  existed anywhere), and the 8 schemas → 8 Resource classes map. It is **not** change-controlled
  and cites ENGINEERING_STANDARDS rather than restating it (Law 2/5).
- **OQ triage — `tools/oq_index.py` + `docs/OPEN_QUESTIONS_INDEX.md` (new).** The
  "788 open questions" figure was misleading: 179 sat in the historical `PHASE_B_REPORT.md` and 77
  were already resolved. Real live backlog is **503** across 95 owner docs, now bucketed
  BLOCKS-CODE (42) / BLOCKS-CONTENT (53) / BLOCKS-ART (52) / OPEN-DESIGN (263) / TUNE (83) /
  FUTURE-ARC (10), with a curated "answer these first" list of the five that genuinely gate the
  coding pass. Generated, re-runnable, `--selftest` included.
- **`CLAUDE.md` corrected:** it still claimed the quest-`exp` regen was owed; it landed 2026-07-24
  (QUESTS.md OQ, values confirmed in the YAML). Map total also refreshed 324 → 333.

Checks: `validate.py` 0/0 · `md_graph.py` one component, 126/126, 0 orphans / 0 unreferenced ·
`oq_index.py --selftest` passes. Both new docs linked from README per the connectivity rule.
## 2026-07-25 — vintage-tag cleanup + the shield/overall and raid-gear equipment landing

Branch `worktree-cleanup-and-lowlevel-equipment`. Two owner asks: strip the misleading "v2/v3"
version tags, and make sure equipment covers **up to Lv 40**, not only Lv 40+.

**1. There is only one canon.** ~100 generation-wave vintage tags (`v2` · `v2.2` · `v2.3` · `v2.4`
· `v3` · `v3.1` · `pre-v3` · "equipment-v2 wave") were removed from every living doc — systems,
schemas, vision, maps, integrations, `ID_REGISTRY`, content YAML headers, `validate.py`, README,
CLAUDE.md. They read as if the tree had versioned editions; it does not. Where a tag carried
meaning it was reworded rather than dropped (`pre-v3 numbers` → `superseded numbers`, `at the v3
merge` → a date, `the v3 rename` → `the raid rename`). **Deliberately kept:** PixelLab's
`mode: "v3"` and `create_character`/`animate_character` v3 (real vendor API values),
MAP_TRAVERSAL's `v0` (jump velocity), BUILD_DISTRIBUTION's product `v1`, and the dated history in
`docs/wave_reports/` + this file — a log is a record, not a stale doc. `SYNC_AUDIT_v3_2026-07-23.md`
→ `SYNC_AUDIT_2026-07-23.md` (all inbound links fixed). README now states the one-canon rule and
explains what a "v3" in the history means, so the question does not come back.

**2. `shield` + `overall` landed, full ladder.** The equipment wave had been reverted at the arc-2
merge: GLOSSARY carried both tokens as Provisional, SCROLLS `armor_family` already listed them, but
ITEMS §2 was back to nine slots and the content was never authored — `ID_REGISTRY` said "6 planned"
each, which reads as one arc's worth. Now: ITEMS §2 carries **eleven slot tokens over ten worn
positions**, §2.1 the `overall` dual-position rule (fills `body`+`legs`, one item's affix budget —
that is the trade), §10 the eligibility rows; GLOSSARY promoted both out of Provisional;
`item.schema` + `validate.py` accept them. Content is **T1–T12 each** — `item_equip_0177`–`0188`
shield, `0189`–`0200` overall, Lv 1/8/15/22/29/36/43/50/57/64/71/78 — in `armor.yaml`, plus a
shield+overall row in every one of the 11 region drop pools so they have a field faucet from Lv 1.

**The §8 re-split is the load-bearing consequence.** `shield` was folded **into** `w[slot]`'s
`Σ = 1.0` (body .24 · legs .20 · head .16 · shield .14 · boots .13 · gloves .13; `w[overall]` =
0.44 = body+legs), not added on top — so the at-level set still targets `K(L)/3` and the roster
gained a *position*, not power. That moved every existing armor base line: **59 rows in
`armor.yaml` and 5 armor-slot boss uniques were recomputed** from the formula.

**3. Raid-exclusive gear authored** (`uniques.yaml`, where `flourish` lines are legal):
`item_equip_0223`–`0230` + `0301`–`0302`, two per raid. `req_level` = the **floor** of each raid's
band (15 · 32 · 45 · 56 · 70) — note `raid_undervault` and `raid_mainspring` are **sub-Lv-40**
raids, so this gear is not arc-2-only either. The ten pieces take the ten **non-weapon** slots
exactly once each (weapons are the one line-locked slot, so a class-agnostic catalog is usable by
everyone in the party that earned it); each carries one flourish keyed to its `raid_signature`.

**ID bookkeeping (Law 3, nothing renumbered).** 12 tiers × 2 slots needs 24 IDs where the old plan
reserved 20, so the block moved to `0177`–`0200`, shortening the accessories growth reserve to
`0157`–`0176`. `0157`–`0200` never held minted content — the same condition under which
`0231`–`0300` was legally re-blocked for arc 2. Also fixed two stale `validate.py` caps that would
have rejected already-registered IDs: `item_equip` 300→340 (`raid_orrery`'s `0301`–`0302`) and
`item_use` 60→100 (the registered scroll block `0061`–`0078`).

CHARACTER_COMPOSITING gained the `shield` layer — **anchored** (`offhand_px`), not animated, so it
costs ~2 images instead of ~34 frames; `overall` needs no layer at all, riding the existing `covers`
mechanism. Equip total ~170 → **~206** (SCOPE). `validate.py` 0/0; `md_graph` one component,
124/124, no new docs. Still open from the old wave: **scroll content** (`item_use_0061`–`0078`)
is registered but unauthored, and `req_line` stays Provisional and unused — no authored piece
carries an equip lock.

## 2026-07-25 — four wide junction fields on the Harthmoor ring (owner-directed)

Branch `claude/wide-junction-maps-2026-07-24`. Owner asked for a few very wide "intersection"
maps (7–8 screens) with heavy platforming. Delivered four new `field` maps, `map_330`–`map_333`,
one per ring region, each an additive three-way crossroads hung off three existing region roads
without rerouting any existing edge:

- **`map_330` Millbrook Cart-Road Junction** — Lv 9–11, 300×34, off `map_027`/`map_028`/`map_035`.
- **`map_331` Verdant Hollow Crossways** — Lv 12–14, 290×44 (canopy climbs), off `map_048`/`map_053`/`map_058`.
- **`map_332` Tidewatch Coast-Road Crossing** — Lv 18–20, 310×36, off `map_078`/`map_083`/`map_088`.
- **`map_333` Ashfall Dune Crossroads** — Lv 30–32, 300×34, off `map_130`/`map_136`/`map_140`.

Each has a lower yard + a mid terrace + an upper door reached by rope/ladder climbables, and 2
spawn zones reusing exactly one neighbor species per road (gradient law, ≤1 shared). Connectivity
is additive: the 12 neighbor maps each gained one `door` portal to the junction's matching arrival
spawn; no existing edge moved.

Bookkeeping: a **second map extension range** `map_330`–`map_333` (`ID_REGISTRY.md`; `validate.py`
`MAP_EXT_BLOCKS` + `ID_RANGES` map cap 329→333). World total **329 → 333 maps** (157 fields; the
four host regions each now own two disjoint map ranges). Recorded the **wide-junction width
sub-case** as an owner ruling in `MAPS_SYSTEM.md` §2 (junction fields may run 7–8 screens;
width-only exception, still authoring guidance, not a hard check). `validate.py` clean (0/0);
`md_graph` one component, no new docs.

**Rebased onto `main` @ `9686cb0`.** Caught mid-run: the raid-orrery wave (`0c773cb`) had taken
`map_329` for the fifth raid's bonus room, shifting these junctions off the original 329-plan to
`330`–`333`; the mock-up-expansion wave (`9686cb0`) followed. Neither wave touched a neighbor map,
so the additive connectivity held.

## 2026-07-25 — mock-up expansion: four new animated pages + a motion pass (owner-directed)

Branch `worktree-mockup-expansion`. Owner asked for "better perspective in game" from the
wireframes, with animation where it clarifies, covering combo / monsters / monetization /
mechanics. Delivered in `docs/mockups/`:

- **`combat_combo_mockup.html`** — the combo layer on one shared 8 s rotation clock (basic →
  Twin Fangs → Throwing Dirk = burst, ×2 more, window expiry): live counter, the 3.0 s chain
  window drawn as a *design instrument the player never sees*, momentum pips with the locked
  tier-III socket, burst ICD suppressing the second finisher, the `essence` refund on the
  gauge, plus the tier ladder × advancement gate, the COMBAT_FORMULA §2 pipeline with step 8
  highlighted, and the negative-rules table (what never links).
- **`monster_ai_bestiary_mockup.html`** — normal/elite/boss readouts side by side (real content:
  `mob_001`/`mob_011`/`mob_027`), the 8-state machine with a travelling token, aggro radius +
  `aggro_vertical_band` + leash geometry animating a charge → leash break → heal-on-home, the
  telegraph tier floors (0.4/0.6 s) as timing bars, and all 12 profiles as vignettes.
- **`core_mechanics_mockup.html`** — one 16 s run touching every traversal mechanic with its
  tile budgets, per-monster element affinities (×0/×0.5/×1.0/×1.5) plus the two-knob player-side
  routing, the 12-slot status row with radial wipes and hard-CC DR, and the hitstun/i-frame
  contract; closes with a one-table constants index.
- **`monetization_mockup.html`** — the Charter panel (dual lanes, daily stamps, and the
  **progressive gilt fee ladder**, 2,500 → 60,000 by `level` band), the Cogwork Capsule
  (published odds, 40-pull pity, the **account-wide** weekly cap, animated pull), the cosmetic
  appearance loadout with the four mints, and in-world billboards — each surface drawn beside
  its own guardrail band, and a closing table of the whole money surface.
- **`index.html`** — a launcher indexing all ten mock-ups, linked from `README.md`.
- **`gameplay_scene_mockup.html`** — motion pass on the field scene (6 s clock): floating damage
  numbers, crit/combo punch-scale, telegraph holding past its floor, cooldown wipe counting
  down, toast, `exp` creep, an untouched normal wandering, boss-bar drain.

House rules held: every new page is palette-legal against `ART_BIBLE.yaml` (checked
mechanically, 0 off-palette values), all motion is CSS-only and honors
`prefers-reduced-motion`, and each page repeats the non-binding disclaimer. **Flagged, not
made:** `UI_ART_SPEC.md`'s UA-003 amendment still enumerates only the original six mock-ups —
extending it is an owner-directed edit to a change-controlled file (Law 5), so `README.md`
carries the new list instead and names the gap.

**Rebased onto `main` @ `0c773cb`** (PR #13, the design-critic wave) mid-branch, which moved
three facts the monetization page had already drawn from the pre-#13 canon; all three
reconciled before landing: the gilt fee is no longer flat 6,000 but **ECONOMY §4.4's
level-banded ladder**, the capsule purchase cap is **account-wide (PA-002)** not
per-character, and prize containment is **bind on dispense** — non-vendorable *and* never
tradable *and* never listable — not vendor-value-0 alone. Worth remembering as a pattern: a
mock-up is a *rendering* of canon, so it inherits every canon change during a long branch and
has to be re-diffed against the owning docs at rebase time, not just at authoring time.
## 2026-07-25 — World Map / Island Map view (owner-requested, MapleStory-style)

Branch `worktree-island-world-map` (PR pending). New owner doc **`docs/10_systems/WORLD_MAP.md`**
for the zoom-out spatial UI: three tiers — the always-on in-map **minimap** (unchanged, `HUD.md`
§5), a new **Island Map** (every non-hidden map of the current island as a node-link graph, "you
are here"), and a new **World Map** (all five islands, current island highlighted). Rebased onto
`origin/main` (picked up `raid_orrery`/PA-002; the raid set is now **5**, bonus rooms
`map_325`–`map_329`, five finale arenas `map_042/200/244/284/324`).

- **Visibility = derived from `map_type`, not authored** (owner choice: derive + override). Show
  `field`/`town`/`arena`; hide `dungeon`/`interior`/`secret` — this exactly encodes the owner's
  exclusion list (no raid/hidden/dungeon/"home in city") with **zero per-map authoring**, since raid
  stages are `dungeon` and bonus rooms `secret` already. Optional per-map `world_map: hide|show`
  escape hatch added to `map.schema.md` (schema-local enum, `client` authority, like
  `layers_preset`). `MAPS_SYSTEM.md` §2 + `HUD.md` §5 gained pointers (no rule restated — Law 2).
- **View-only, no teleport** — the map never travels (no free warps, `WORLD_PLAN.md`); travel stays
  paid Coachworks/longship/ferry + free gated Deepway. **No fog-of-war, no new persistence** — all
  derived from static map data + live `map_id`.
- **Roast (owner-requested `grill:roast`) found two CRITICAL flaws, both fixed in-doc.** (1) The
  naive "link between two *shown* maps" fragments every island — 10/11 boss arenas and the whole
  12-map Sunken spur reach the overworld only *through* hidden dungeons → **hidden-contracted graph**
  (link shown maps across all-hidden intermediates; §5) + a proposed VALIDATION §5 connectivity
  invariant. (2) "nearest shown neighbor" was undefined → a **defined BFS** (all portal kinds,
  same-island guard, lowest-`map_id` tiebreak, fallback; §4). Also: bridging maps take their
  authored `region`'s island (§3); `world_map: hide` is validator-**rejected** on travel/instructor
  hubs (§2); World-Map island adjacency comes from WORLD_PLAN transit tables, not the visibility
  graph. Gates: `validate.py` **0/0**; `md_graph.py` **1 component / 0 orphans / 0 unreferenced**.

## 2026-07-24 — first standing design-critic pass + the three fixes it landed (owner-directed)

Branch `claude/autonomous-design-review-88i3fc`. The recurring Design Critic role ran its first
pass (`docs/wave_reports/design_reviews/REVIEW_2026-07-24_01.md`, HEAD `48484d6`), reviewing the
same-day charter/capsule wave and sweeping the ratified LEVELING curve against RAID banding.
Three proposals, **all owner-approved the same day**, then fixed by three parallel Opus agents on
non-overlapping file sets plus a fourth consistency sweep. Gates after landing: `validate.py`
**0/0**; `md_graph.py` **121 files / 1 component / 0 orphans / 0 unreferenced**, 121/121
README-reachable. `docs/wave_reports/design_reviews/` is now linked from README (it was the only
unreferenced dir). Supersedes, where they conflict, the live-canon numbers in the dated charter/
capsule entry below — that entry is left intact as history, per the newest-first law.

- **PA-002 (new owner amendment, MONETIZATION.md).** The capsule containment had two holes the
  amendment text itself already closed but the implementing doc did not. (1) MONETIZATION's PA-001
  block requires prizes be "never tradable"; GACHAPON asked only for a `no_vendor` flag. Since
  ≈42% of pulls (scrolls 10 / emberstones 20 / equip rolls 12) are ordinary tradable items,
  MARKET.md was a live real-money→`shards` route. GACHAPON §1.5/§3/§7 now specify **bind on
  dispense** — non-vendorable **and** never tradable **and** never listable, for prizes *and*
  tickets (free and bought tickets stack indistinguishably, so the bind covers all of them),
  enforced through TRADING §4's already-pending `tradeable` item-schema field, which must be
  **per-instance** (the same scroll SKU is tradable from a drop, bound from a capsule). No new
  mechanism invented. (2) The "10 per **character** per week" purchase cap was really 40/week once
  ACCOUNTS_AUTH §2.2 granted 4 slots the same day PA-001 landed — its own Open Question deferred
  this to "once accounts exist", and they did. Cap is now **account-wide**; logged as **PA-002**
  because PA-001 says changing a §1 cap is an amendment, not a tune. PA-002 only *tightens*.
- **Fifth raid `raid_orrery` — the Shattered Orrery** (RAID.md §2). The four bands (15–22, 32–40,
  45–55, 70–80) plus §3's hard both-ends gate left **Lv 56–69 with no raid: ≈53.7 `/played` hours**
  (LEVELING §1 cum 118.2 h @70 − 64.5 h @55) — 5.5× either other gap, ≈1.6× the whole of Arc 1,
  covering all of Arcane Reach, with no `raid_token` faucet and no §6.D daily group beat. Owner
  chose Option A: band **56–69**, party 3–6, stages `map_277`–`279`, finale `map_284`, boss
  `mob_206` (Aetheron) — **0 map IDs, 0 mob IDs, 0 boss slots minted**. Arc-2 now tiles 45–80 with
  no hole. `raid_stage_exp` 14,000 / `raid_clear_exp` 70,000, derived from §3.1's own structure
  (clear = 5× stage; ≈10.9% of `exp_to_next` at the band midpoint Lv 62); chaining invariant
  re-checked (269 K/h < 287 K/h solo hunting). **Design call:** unlike the other raids' dead-end
  stage chains, `map_277`–`279` sit on R10's main spine, so they are **dual-purpose** — open copy =
  ordinary dungeon, raid entry = private instance (the entry-context distinction every finale arena
  already carries, RAID §7); stripping portals would have stranded the `map_280` secret. ID blocks
  **extended, never renumbered**: `item_cosmetic` `0064`→`0080` (block was exactly full),
  `quest_133`–`134` reserved, raid equip pair at `0301`–`0302` (family deliberately discontiguous —
  `0231`–`0300` is minted arc-2 content). Owed: herald NPC (R10's `npc_097`–`108` is full — owner
  call), `quest_133`–`134` authoring, instanced stage spawn sets, the reserved SKUs.
- **Progressive Gilded Charter fee** (ECONOMY §4.4, owner directive: "fee like maple story… when
  amount increase the tax increased"). The flat 6,000 was ≈48 min of net income at Lv 10 but ≈14
  min at Lv 70 and <17 min of Lv-50 tonic spend (≈1.3% of a month's net) — so everyone bought gilt
  instantly and the free/gilt split carried no decision while still costing a `charter_gilt` token,
  retroactive-purchase rules, §5.2's parity clause and per-character season state. It was also the
  only unscaled recurring sink, contradicting §6's own "sinks scale with level" guardrail. Now a
  **level-banded ladder on §4.1's existing tonic bands** (Law 2, no new band scheme): 2,500 (Lv 1–9)
  · 5,000 · 10,000 · 15,000 · 21,000 · 28,000 · **60,000 (Lv 62+)**, each derived as a rising share
  (5%→24%) of that band's modeled season net income from §5. Lv 10 is **cheaper** than the old flat
  fee in both `shards` and minutes, so cozy improved (P2); the top bracket lands at ≈2½ h of at-band
  net. Charged **once at purchase against `level` at that moment**, never re-assessed (`level` never
  decreases, and billing a player for progressing is what P2 and BATTLE_PASS §6 forbid). Anchoring
  on §5's *printed* net column rather than band floors is deliberate — floors produce a
  **non-monotone** fee because of §5's already-flagged tonic-bite overshoot.
- **Consistency sweep (24 files)** so the tree holds one story: WORLD_CHANNELS instance count
  160→200 (arithmetic on its own per-token target), NETWORK_PROTOCOL `op_0203` enum, PARTY §6 /
  SPAWN §7 / COMBAT_FORMULA §13.3 / MAPS_SYSTEM §8 arena+boss lists, DROPS §5.4 + ITEMS §13 +
  COSMETICS §4 reward blocks, four schemas, the `memory/` Bank. Where a doc merely *restated* the
  raid roster it was replaced with a pointer to RAID §2 rather than a fifth copy (Law 2). Left
  deliberately alone: executed/superseded historical prompts and wave reports, and content files
  that mention a raid because they *are* that raid's content.
- **Rebased onto `main` @ `21ef1c6`** (PRs #10 raid-staged-runs · #11 quest expansion · #12 PixelLab
  library) and reconciled — `raid_orrery` predates main's much richer raid model and had to become a
  full citizen of it, not just a merged table row. Conflicts in SCOPE / WORLD_PLAN / RAID / CLAUDE /
  WORLD_CHANNELS all resolved as **unions** (main's bonus-room + claim + run-clock model *and* the
  fifth raid); one of the branch's Open Questions was dropped as superseded — main had already
  resolved the "raid herald term" entry. What the integration then owed:
  - **Bonus room `map_329` — The Orrery Reliquary** (`arcane_reach`, `secret`, opened from `map_284`
    on a raid-entry kill), appended to main's `map_325`+ raid-bonus extension range; plus
    `drop_raid_bonus_orrery`. **`tools/validate.py` needed three edits**, not one: `MAP_EXT_BLOCKS`,
    `ID_RANGES["map"]` hi 328→329, and the hardcoded `RAID_BONUS_TABLES` slug allowlist. Totals now
    **329 maps / 28 secrets / 5 bonus rooms**; WORLD_PLAN's region table carries the extension maps
    inside each raid region's row.
  - **Signature "the orbit"** (RAID §4) — phase-staggered shard platforms on fixed circuits, so
    routing is a question of *when* and the party is never all in the same phase. Deliberately
    distinct from `raid_voidtide`'s tide on mechanism (it is authored `moving_platforms` geometry,
    an **existing** map field — the tide still needs a new param and is flagged unbuildable in
    RAID's own OQs), scope (per-shard and staggered vs one global scalar), and effect surface
    (reachability only, coupled to no spawn rule). Stages: `map_277` kill gate · `map_278` puzzle ·
    `map_279` collect-and-deposit — three different patterns, satisfying §4's no-repeat law.
- **The two flagged items are now closed (owner-directed):**
  - **Herald.** `npc_106` **Vault Warden Iskrel** extended rather than a new NPC minted (no
    `npc_001`–`120` extension). Placement at Highrune Sanctum `map_266` verified legal — §3 delegates
    placement to WORLD_PLAN, and `raid_orrery`'s chain has no dedicated branch door, so §3's
    shared-stage carve-out gained one clause. Side finding: **`raid_herald` can never meet its
    GLOSSARY promotion condition** as the schemas stand — `npc.schema.md`'s `role` enum has no such
    token and all five heralds are `role: handler`. Flagged, not promoted.
  - **PA-002 storage.** New **`account_time_gate`** table (DATABASE_PERSISTENCE §3.1), the direct
    analogue of `character_time_gate` keyed `(account_id, gate_key)`. It **follows the account root**
    wherever the still-open account-store-placement decision lands, so it pre-empts nothing; the week
    boundary reuses PERSISTENCE §2.1's existing anchor rather than inventing one. PERSISTENCE §2.1
    now names the home instead of only noting the exception.
- **Filed, not guessed:** per-stage orbit numbers (paths, speeds, phase offsets) went to RAID's
  authoring-pass OQ. Under a separate `account` schema, that schema's write grant must widen past
  auth-service-only — folded into the open account-store bullet. Pre-existing and untouched:
  `item.schema.md` still has no trace of the `tradeable` field both TRADING §4 and GACHAPON §7 are
  owed, and INVENTORY §8's quick-vendor would try to sell a bind-on-dispense equip roll.
  One pre-existing false claim corrected in passing: RAID said `validate.py` enforces bonus-room
  `level_band` ⊆ region band; it only checks presence.

## 2026-07-24 — md-audit wave merged; the six audit calls ruled (owner-directed)

Owner approved: the audit branch merged to `main` (merge `4bba402`, 217 files) and all six
flag-don't-guess calls from `MD_AUDIT_REPORT_2026-07-24.md` §8 ruled the same day (branch
`claude/md-audit-followups-2026-07-24`): **(C3)** the `icon` field is **derived-implicit** —
never stored in content; asset id derives 1:1 from the entity `id` (item.schema rule 16 /
skill.schema rule 10 / VALIDATION §6; validate.py's unknown-field gate now enforces it, no tool
change needed). **(C15)** SPAWN §1 adopts map.schema's **absolute-count** spawn model
(`{mob, count}`, `target_count` = sum) — the shape all minted maps use. **(C20)** MAPS_SYSTEM §1
declares optional **`trigger_zones`** (named SPAWN-style rects) for quest `reach` steps;
validator wiring + map backfill deferred to the coding pass. **(C26)** Agent-3 operates **all three**
amendment channels (AB-/UA-/ES-), coordinating with the engineering roles on substantive ES-
entries. **(C29)** ECONOMY §7.1's 3+-segment coach tier stays as **explicit future headroom**
(no current pair spans 3+; 2-segment row carries the real longest hop, Mossmere ↔ Tidewatch
Port). Shield/overall (call 4) stays tracked debt for its integration wave. Gates clean.

## 2026-07-24 — repo-wide md audit, cleanup & consistency pass (owner-directed)

Branch `claude/md-audit-2026-07-24` — **presented for owner review; nothing merged to `main`
per the audit's merge policy.** Full report (the authoritative record of this wave):
`docs/wave_reports/MD_AUDIT_REPORT_2026-07-24.md`. Method: 8 read-only reviewer sub-agents
over all 117 md files (grill evidence contract) + producer adjudication; 6 mock-up authors;
validator + md_graph gated every commit (0/0 throughout).

- **Relevance pass:** dated supersession banners on 4 wave reports + the executed
  BACKEND_KICKOFF_PROMPT; ~10 stale already-landed Open Questions closed (ITEMS registry
  re-block, JOBS skill re-block + spec tokens, SPAWN filename, PARTY_FINDER tokens, PARTY HUD
  region, SKILL_SYSTEM bar count…); Law-2 restatement trims (ACCOUNT name law, README rules,
  PARTY drop-bonus ladder); this file's misplaced gameplay-loop entry relocated to
  newest-first order; GLOSSARY `coach_station`/`coach_clerk`/`pier_officer` promoted
  (C-gate condition met) + `from_ferry` formalized; last "(v2.3)/(v3)" vintage tags dropped.
- **Contradiction sweep:** ~27 rulings, owner doc wins every time — headline: ORG.md's
  "locked files touched by no one" → CLAUDE.md Law 5 change-controlled wording (swept through
  5 role files + 6 other docs); memory/techContext slots 3→4; TELEMETRY ≤3→≤4; NETWORK_PROTOCOL
  opcode count 103→106; BACKEND_ARCHITECTURE/CHAT_SOCIAL gain `party_finder` (§7 row + §3.7
  stub); DATABASE_PERSISTENCE gains the PERSISTENCE §2.1 time-gate table; RAID §5 wipe list
  gains the COMBAT_FORMULA §13.3 enrage trigger; SCOPE↔COSMETICS §3.1 reconciled;
  MAP_TRAVERSAL finally defines footholds (AB-001) + MAP_LAYERS bridge; WIKI_EXPORT
  acknowledges the landed wiki_gen.py; schema exemplars disclaimed/synced; FTUE §2 gap
  arithmetic fixed. **Flagged-not-fixed owner calls (5):** the schema `icon` law (required by
  item/skill schemas, absent from all minted rows, validator would reject it), SPAWN
  mob_pool weight-vs-count model, MAPS_SYSTEM reach-step trigger zones, ITEMS shield/overall
  integration pointer, the ES- amendment channel operator.
- **Connectivity:** true directed BFS exposed the 5-file `memory/` Memory Bank as unreachable
  (the CLI degree check reads 0) — linked from README/CLAUDE.md/memory.md; counts 98/98 →
  **117/117**; MD_CONNECTIVITY_REPORT regenerated with the BFS caveat.
- **Change-controlled amendments (owner-authorized for this audit):** UA-002 + ES-002
  (structural `## Open Questions` conformance), UA-003 (mock-ups referenced as non-binding).
  ART_BIBLE.yaml verified clean, untouched.
- **Quest-`exp` regen (the flagged Phase-D handoff) landed:** `tools/regen_quest_exp.py`,
  120/120 mechanically regenerated on the ratified curve, authored pcts preserved
  (0 out-of-band), two Phase-D authoring slips healed (quest_058 mis-computed integer;
  quest_097 e(54)=716 slip), comments refreshed. **FTUE §2 verified: Emberfoot quest sum
  3,804 ≥ 3,800 — the 60-min Lv-8 promise closes before one-time grants.** QUESTS/LEVELING
  stale-exp OQs closed; `shards` + monster `stats.exp` untouched.
- **Content hygiene:** grey→gray (31 flavor strings, the only US-spelling family tree-wide);
  banned-token sweep zero hits outside VALIDATION.md.
- **Mock-ups:** `gameplay_scene_mockup.html` refreshed to exact ART_BIBLE tokens; 5 new
  wireframes (entry/roster/creation · Millbrook hub · inventory+character windows · world
  map/travel · raid boss HUD) — all self-contained, palette-locked, README-linked.

## 2026-07-24 — unlogged waves, reconstructed by the md audit (retroactive entry)

Two landed waves carried no memory entry (found via `git log` during the audit; placement
here is approximate — times from git): the **`memory/` Memory Bank** (5-file distilled
context: projectbrief/systemPatterns/techContext/activeContext/progress, commit `1b28149`
@ ~07:24 UTC) and **`docs/70_integrations/SERVER_LOGGING_SPEC.md` + the ID_REGISTRY
log-event-code blocks** (commits `ec5e839`/`6370a72` @ ~10:57 UTC). Both were audited and
reconciled by the md-audit wave above (the Memory Bank was also unreachable + partly stale —
fixed there).

## 2026-07-24 — wiki generator + per-monster animation notes (owner-directed)

Branch `claude/monster-maps-design-review-d0sytf` (rebased onto main). Owner directives: (1) a
hiddenstreet-style reference wiki generated from the YAML; (2) per-monster animation
descriptions (attack/jump/etc., dodge visuals, boss multi-attack tells). Checked first: the
27-finding contradiction report (`DESIGN_REVIEW_CONTRADICTIONS_2026-07-24.md`) was already
fully resolved on main (§5 log) — nothing to fix; both gates clean before starting.

- **New tool `tools/wiki_gen.py`** — static HTML wiki from `docs/50_content/` (805 pages,
  cross-linked, zero broken links): per-monster pages (stats incl. `evasion` as dodge %,
  abilities + telegraphs + status effects, boss phases, animation notes, drops resolved to
  item names, spawn-map reverse index), per-map pages (portals, spawn zones, NPCs, layout
  brief), NPC/quest pages, item/skill catalogs, region indexes. Stdlib-only (reuses
  `validate.load_yaml`); output `wiki/` is gitignored build output. Asserts nothing of its own
  (law 2) — every number is read from the minted files.
- **`animation_notes` contract** — `20_schemas/monster.schema.md` gains optional
  `animation_notes` (map state → ≤1-sentence visual brief; keys ⊆ `animation_states`; motion/
  silhouette only — palette stays ART_BIBLE's, timing stays ANIMATION_TIMING's; new rule 11)
  and `abilities[].animation_note` (wind-up tell + release read). Enforced in
  `docs/VALIDATION.md` §6 + `tools/validate.py` (subset + non-empty). Worked example re-synced
  to minted `mob_011` in full (C-07 lesson).
- **Content: all 234 monsters authored** — R1 exemplar batch first (mob_001–012), then 10
  region-scoped author sub-agents (R2–R11, content-pass batch pattern) for mob_013–234. Machine-
  verified: 234/234 files, notes keys == declared states everywhere, all 143 elite/boss
  abilities carry `animation_note`, boss `phase_shift` notes sell each phase transition.
  Gates after landing: `validate.py` 0/0; `md_graph.py` 1 component / 0 orphans.
- **Open (owner calls, flagged not guessed):** (a) no evade/dodge visual exists — the 12-state
  set is closed, so a successful `evasion` roll is presentation-only; logged in
  `ANIMATION_STATES.md` Open Questions (13th `evade` state vs. reuse rule, frame budget needs
  Agent-3/ART_BIBLE blessing). (b) Owner's MapleStory-style 30 s skill-lock idea vs. the
  current `silence` framework (soft CC, authored ≤3 s on bosses) — a balance-pass call, not
  authored. (c) Batch agents noted pre-existing `animation_states` declarations that don't
  match some `ai_profile` expectations (e.g. two `kamikaze_burster` normals without
  `telegraph`: mob_079, mob_216) — pre-existing, untouched, for the schema/AI_BEHAVIOR owners.

## 2026-07-24 — composited character sprites + entry flow + display (owner-directed)

Branch `claude/customizable-character-sprites-gq2eq3` (merged origin/main mid-session — it had
moved to the v3 five-island world, so all of the below is reconciled against that state). Owner
directives: (1) MapleStory-style customizable player sprites motivated by PixelLab token economy;
(2) up to 4 characters per account; (3) Maple-style "check name" nickname-taken check at creation;
(4) game launches fullscreen.

- **New owner doc `40_assets/CHARACTER_COMPOSITING.md`** — player = paper-doll layer stack (10
  layers, fixed z-order), never one baked sheet. Animated parts (base body + body/legs/boots/gloves
  equips, full ~34-frame sets) vs **anchored parts** (hair/face/hat/cape/weapon: 1–3 stills placed
  per frame by the base body's anchor map; `grip_pose` selects among 3 weapon orientation rows).
  Per-part export reuses SPRITESHEET_SPEC verbatim (part ID in the `{entity_id}` position —
  resolves the export-naming half of the old player-`entity_id` question). Generation cost linear
  in parts: arc-1 wardrobe ≈ 1k frames vs ~34/look baked. **Spike before content-pass wardrobe
  authoring:** base body + 1 outfit + 2 hairs to validate pose-guided part alignment.
- **AB-002 (ART_BIBLE amendments[], owner-authorized)** — 5 skin ramps (only new colors) + 6 hair
  swatches reusing existing palette hexes; layer-restricted; composited export blessed;
  `part_layer`/`pose_ref` PixelLab injects. GLOSSARY: "Player sprite layers" section +
  `style_<category>_NN` prefix; ID_REGISTRY: "Appearance styles" block (base 1 / hair 12 / face 8
  / 5+6 swatches, growth reserved). SCOPE cosmetics line narrowed: creation appearance in scope;
  MONETIZATION §3.1's reserved cosmetic layer untouched. Distinct from `item_cosmetic`
  skins/dyes (COSMETICS.md) — relation flagged in the compositing doc's Open Questions, incl.
  pending `shield`/`overall` slot-integration wave (overall maps onto the `covers: [legs]`
  mechanism).
- **Entry flow** — new `10_systems/ACCOUNT.md` (player-facing roster + 3-step creation:
  check-name → appearance → confirm; always `novice`; availability answered through the
  `GameState` facade so solo/live share one code path). Quota **raised 3→4** in its owner
  `70_integrations/ACCOUNTS_AUTH.md` §2.2 (+ §2.4/§4.1/OQ mirrors) and PERSISTENCE §6; nickname
  law stays ACCOUNTS_AUTH §5's (not restated). `nickname` meta token added to GLOSSARY.
- **New `10_systems/DISPLAY.md`** — borderless fullscreen default, largest-integer-factor scaling
  of the locked 640x360 base, `ink` letterbox, `display_mode` client setting (frame_system +
  Alt+Enter). Resolves CAMERA/HUD's "once a target resolution is fixed" flags.
- **Backend wiring (follow-up, same directive):** DATABASE_PERSISTENCE §3.1 `character` gains the
  four appearance columns (style ids, range-checked on write). NETWORK_PROTOCOL mints: §9.2
  `op_0105`/`op_0194` name-check pair (full §5 gate, session-scoped reservation), `op_0103/0193`
  extended with appearance picks + `invalid_appearance`, `op_0191` roster corrected 3→4 slots +
  per-entry appearance descriptor for roster-screen compositing; §9.5 `op_0401` player spawns
  carry the appearance descriptor (`style_*` + `worn_visible` ids only — clients resolve to local
  atlases, no pixels on the wire), new `op_0406 appearance_delta` re-broadcast on visible-slot
  equip change (§9.9 rows cross-cite). COMPOSITING §10 documents the peer-render path.

## 2026-07-24 — combo layer + HUD stance + advancement quest lines (owner-directed)

Branch `claude/game-hud-combo-system-9n1wim` (rebased onto main). Owner directives: (1) HUD is
MapleStory-*inspired*, never a copy; (2) add a skill-chaining combo system (basic attack + distinct
offensive skills → higher sustained damage); (3) confirm passives + multi-target offensive
coverage (deliberately not every spec); (4) real quest lines for the 2nd and 3rd advancements.

- **New owner doc `10_systems/COMBO_SYSTEM.md`** — `combo_momentum` (chain counter; links grow
  only on source *change*, 3.0 s window; tiers ×1.05/×1.10/×1.15 at 3/6/10 links, tier cap gated
  by job tier: novice I / 1st job II / 2nd job III / 3rd reserved) and `combo_burst` (three
  distinct consecutive sources incl. ≥2 actives → ×1.25 on the bursting cast + 5% max `essence`
  refund, 8 s ICD). Not a status (no 12-cap slot, uncleansable), player-only, per-instance (AoE
  finishers burst on every target). Consumed at COMBAT_FORMULA §2 step 8 (`damage_dealt_mult` =
  `empower` × `weaken` × `combo_momentum`); the whole ≈+15% envelope lives **inside** §15's
  `mult m`, so §14 TTK bands are untouched (non-comboer ≈5.2 s, still in band). Input model =
  sequences on existing bindings, no chords (CONTROLS §3.1; owner's `Ctrl+X+V` chord idea mapped
  deliberately to sequenced presses for gamepad/rebind parity). HUD §7.1 owns the counter
  drawing. New GLOSSARY Provisional tokens `combo_momentum`/`combo_burst`. Backend citations
  synced (GAMEPLAY_SIMULATION §5.1/§5.2).
- **HUD §0 design stance** — classic side-scroller shell grammar (bottom bar, exp strip, minimap)
  as *inspiration*; zero copied layout/art; everything resolves through the locked
  UI_ART_SPEC/ART_BIBLE tokens; named deliberate divergences (Dodge slot, phase pips, combo
  counter, party column). Mirrors UI_WINDOWS's original-identity stance.
- **JOBS §7.1 roster coverage law** — every kit keeps 2 passives; every *line* keeps ≥1
  multi-target offensive active per authored tier, but multi-target depth is a spec identity
  axis (Sureshot and Duskstep are the deliberate single-target outliers). 3rd-tier rosters
  inherit both invariants.
- **Advancement quest lines (JOBS §1.1)** — 1st = the four minted First Rites (011/025/037/059).
  2nd = the two-quest Second Rite chain (First Rite prereq → minted 012/036/038/060), now with a
  canonical per-line **trial ground** in the Clockwork Ruins (`<line>_trial_ground` zones;
  chambers fixed in WORLD_PLAN §Job instructors: bulwark map_186 · keeneye map_190 · weaver
  map_177 · flicker map_180) and a designed solo gauntlet (3 waves of Lv 38–40 constructs + one
  6-link tier-II chain; death-free retry). Content fixes: quest_012/036 zones standardized;
  **quest_060 gained its missing Clockwork `reach` leg** (was Ashfall-only — contradiction with
  JOBS §1's "trial routes through the Clockwork Ruins"). 3rd = reserved three-quest line
  `quest_121`–`132` (ID_REGISTRY extension, 3/line: Calling → Pilgrimage → Naming rite),
  unauthored until the 3rd-tier arc (with `skill_<line>_028`–`045`).
- Gates clean after all edits: `validate.py` 0/0; `md_graph.py` 1 component / 0 orphans
  (114 files). Open: gauntlet scripting mechanism owner (MAP_INTERACTABLES/AI_BEHAVIOR/SPAWN),
  combo magnitudes to the balance pass, 3rd-tier momentum cap with the future arc.

## 2026-07-24 — gameplay-loop review + owner-directed fix pass

Branch `claude/game-design-review-mockup-yemsgl`. (Relocated here 2026-07-24 by the md audit —
this entry sat unheaded at the file tail, violating the newest-first law; content unchanged.)
Critical review in `docs/wave_reports/GAMEPLAY_LOOP_REVIEW_2026-07-24.md`; visual mock-up
(field HUD, boss variant, depth stack, windows) in `docs/mockups/gameplay_scene_mockup.html`.
Owner decisions landed: COMBAT_FORMULA §10 move speed synced to 8 tiles/s (128 px/s); SPAWN §2
density re-anchored to per-20-walkable-tiles (zoom-independent, dynamic map sizes); FTUE keeps
the 60-min Lv-8 promise via front-loaded scripted grants; raid handler quests are one-time
(repeat rewards via RAID's clear mechanics); new HUD §6.1 non-boss life bars beneath the
sprite; HUD wallet placed bottom-bar-right; HUD §4.1 party-frame region reserved; new
`10_systems/UI_WINDOWS.md` (Inventory / Character paper-doll / Party / Guild window
layouts, classic framed-window family, original identity). Still-open design items are
listed in the review's §6 resolution log.

## 2026-07-24 — full-tree contradiction sweep (post social/cosmetics merge)

Six-cluster parallel review of `main` (commit `0b1a632`), every finding hand-verified; report:
`docs/wave_reports/DESIGN_REVIEW_CONTRADICTIONS_2026-07-24.md`. Mechanical gates clean
(`validate.py` 0/0, `md_graph.py` 1 component / 0 orphans); **27 semantic contradictions found**
(C-01…C-27): 15 high (two live ECONOMY fare tables; tonic + T11/T12 prices vs minted content;
`mob_151`–`160` summon-template claim colliding with the Frostpeak block; COMBAT_FORMULA `life`
formula vs its checksum table; schema worked examples off-registry/off-curve in all four schemas;
GUILD weekly +10% vs DROPS ×2.73 hard ceiling; guild hall `map_022`→`map_024`; stale
day-boundary and tile-scale-lock claims; ITEMS §4 weapon-ID layout vs minted; ferry/Millbrook
spawn-target defects) + 12 low (citation/label/pointer drift). Resolutions are **owner-directed**
(law 4) — nothing was changed in owning docs; the report routes each finding and proposes a
landing order (registry facts → schema exemplars → ECONOMY → ceiling call → drift batches).
Also confirmed consistent: all 2026-07-24 social-balance numbers, cosmetics blocks, world
arithmetic, LEVELING curves, banned-term sweep, UI/animation numbers (report §3).

**Fix pass (same day, owner-directed "fix"):** 25/27 resolved on the branch — resolution log in
the report's §5. Sides chosen: ECONOMY §7.1 fares win (§4.3 → pointer); ECONOMY prices win over
minted content (tonics 1,200/1,500; T11/T12 bases 10,500/13,000 — 26 content rows re-minted);
registry/minted IDs win over prose and schema exemplars everywhere (all four schemas' worked
examples now mirror minted rows); GUILD's weekly +10% lift kept, DROPS ceiling restated ×2.73
baseline / ×2.86 lift week; `life` checksum table's round-to-5 rule stated; 16 px tile-scale lock
consumed by CAMERA/INVENTORY/SKILL_SYSTEM; arc phrasing standardized ("two arcs to Lv 80,
Voidshore elites overshoot to 82"); ferry/Millbrook spawn targets re-minted per MAP_CONNECTIONS
§2 (`from_ferry` spawn added to map_001). The two change-controlled-file findings landed as
**owner-directed amendments**: UA-001 (UI_ART_SPEC icon grids 16/24/32 → 16/24, matching
ART_BIBLE; nothing used 32 px) and ES-001 (ENGINEERING_STANDARDS component `Health` → `Life` per
the `life` token). **CLAUDE.md law 5 updated (owner-directed):** "Locked files — do not edit" →
"Change-controlled files" — agent-initiated edits still forbidden; edits land only on explicit
owner direction and are logged in the file's `amendments` section (`AB-`/`UA-`/`ES-` ids).
Post-fix gates clean (`validate.py` 0/0; `md_graph.py` 1 component / 0 orphans).

## 2026-07-24 — Wayfarer's Charter battle pass + Cogwork Capsule gacha (PA-001), merged with main

Owner-requested live-ops pair, designed on `claude/battle-pass-design-y4ierq` and reconciled
with main's v3 world (arcs 1–2, raids, cosmetics system, MON-001) at this merge.

**The Wayfarer's Charter** (`10_systems/BATTLE_PASS.md`, new owner doc): 30-day seasons
(`season_001`–`050` reserved), 30 charter levels × 70 `charter_mark`s (2,100). Marks come only
from tasks reusing QUESTS.md §3 step grammar: 3 daily stamps × 25 (expire daily) + 3 weekly
trials × 70 (unlock days 1/8/15/22, never expire); max 3,090 ⇒ ≈68% participation completes,
all-dailies-only finishes day 28. Two lanes: free, and gilt bought with **shards** (6,000 flat,
ECONOMY §4.4 — a monthly sink; real money never touches the charter). **Cosmetics are the gilt
lane's headline offer** (owner): up to 6 `item_cosmetic` IDs per season from the Event/charter
sub-block (`0033`–`0048`), granted through COSMETICS.md's appearance layer. No purchasable
levels/marks; no `shards` rewards; item-lane vendor value capped 1,500; unclaimed rewards
auto-claim at season end. Charter state server-authoritative (PERSISTENCE §2), excluded from
the offline→online import; solo build runs a per-install season calendar. Resolves QUESTS.md's
daily/weekly Open Question. Owed: `season.schema.md` (C), `season_001.yaml` (D), HUD panel row.

**PA-001 + the Cogwork Capsule** (`10_systems/GACHAPON.md`, new owner doc): owner explicitly
chose "small pay2win" — twice: once pre-merge, and again when shown the direct conflict with
main's MON-001 §2.4 ("no paid randomness"). **PA-001** is therefore a bounded exception to
MON-001 §2.1/§2.3/§2.4, logged in PILLARS.md and MONETIZATION.md, for this single SKU. Caps
(amendment-locked, not tunable): power ≤ ordinary-play items — equip `pool_equip_rNN` rolls
≤ `rare`, gear-modification scrolls (SCROLLS.md `aspect`/`temper` — the owner's "chaos-scroll
equivalent"), emberstones; never epics/legendaries/boss uniques or capsule-only stat items.
Tickets (`item_use_0021` Capsule Ticket, minted) earnable free: charter 4 free / +8 gilt per
season + world drop ≈ 1 per 6–8 h at-level (owner-set band); real-money packs (1/5/10+1)
live-build-only, ≤ 10/week/character. Odds 55/20/10/12/3 (consumables/emberstones/scrolls/
equip-roll/cosmetic), 40-pull cosmetic pity, odds always displayed. Capsule-exclusive
cosmetics: `item_cosmetic_0049`–`0064` (reassigned from growth). No real-money↔`shards`
bridge: tickets never shards-priced, all prizes vendor 0 (needs per-instance `no_vendor`
flag — the schema pass). Capsule state server-authoritative, excluded from import; solo build has no
store. Owed: `capsule_pool.schema.md` (C), pool content + ticket drop rows (D), `capsule`
interactable kind (MAP_INTERACTABLES), compliance/legal review + real-currency pricing before
live-ops.

**Merge reconciliation notes:** pre-merge branch history had charter/capsule vanity as
`item_equip_0231`–`0340` vanity equipment — invalid against main (arc-2 minted `0231`–`0300`)
and superseded by the cosmetics system; re-homed as above. Pre-merge `item_use_0017` ticket
collided with Sovereign Life Tonic; re-minted at `0021`. Provisional tokens: charter family
(`charter` / `charter_free` / `charter_gilt` / `charter_mark` / `season`) + capsule family
(`capsule` / `capsule_ticket` / `capsule_pity`) — promote at the next gate.


## 2026-07-24 — social-package balance pass + cosmetics system (owner-directed follow-ups)

The two follow-ups left open by the social package (below) are done; all first-pass magnitudes are
now **balanced numbers with the arithmetic shown in the owning docs**, and the cosmetics ID block
has an owner doc.

**A — Balance pass (magnitudes locked against the retuned curve):**
- **Raid `exp` retuned** (`LEVELING.md` §3.1): the first-pass values missed the 10–15%-of-a-band-
  level target badly (undervault full clear ≈ 83% of a mid-band level; voidtide ≈ 8%). New
  structure `raid_clear_exp = 5 · raid_stage_exp` (full clear = 8 × stage ≈ 11% of band-midpoint
  `exp_to_next`): undervault 500/2,500 · mainspring 3,000/15,000 · deepfrost 8,000/40,000 ·
  voidtide 25,000/125,000 (9–18% across each band). First-clear-of-the-day 2× + bonus token
  unchanged. **15-min clear cooldown confirmed** (`RAID.md` §5): even back-to-back chaining pays
  less `exp`/h than at-level hunting.
- **`party_drop_bonus` locked** (`DROPS.md` §4.1): 1.00/1.05/1.10/1.16/1.22/1.30 final. Combined
  ceiling `m·party·guild` = ×2.73 theoretical / ×1.77 realistic; 0.95 clamp binds only on `common`
  rows at the theoretical max; aggregate item supply +30% over six solos (shards untouched).
- **Widened exp-share band confirmed** (`PARTY.md` §4): 0–15/16–20/21–25/26+ is safe — the pool's
  anchor-keyed `exp_diff_mult` craters down-farming, and a max-gap passenger earns ≈ 47%/h vs
  ≈ 108%/h self-hunting.
- **Guild numbers set** (`GUILD.md`): raid clear +10 / party-hunt milestone (100 kills) +5
  `guild_contribution` (≈ 24 pts/h/member either way); guild levels 1–5 at 0/2k/6k/15k/30k
  (modeled active guild → L5 in ≈ 4–5 months); levels 2–5 unlock further **paid** +10 roster steps
  to a ceiling of **100**; grouping buff locked flat **+5%/+5%** (no guild-level scaling; stacked
  exp ceiling ×2.10); weekly goal alternates 25 raid clears / 60 milestones, reward = next week's
  buff at +10%/+10%.
- **Raid Quartermaster prices locked** (`ITEMS.md` §13): equip **10** · title **15** · cosmetic
  effect **20** `raid_token`s (full per-raid catalog 55 ≈ 4 weeks of daily first-clears).
- Open Questions in each doc resolved or narrowed to telemetry-only retunes. VALIDATION untouched
  (producer-owned).

**B — Cosmetics system authored:** new owner doc **`10_systems/COSMETICS.md`** — categories
`title`/`dye`/`skin`/`crest_flourish` (GLOSSARY Provisional, owner COSMETICS), the
`item_cosmetic_NNNN` row shape (unlock entries: no price/stats/effects/stack), earn channels
(raid Quartermaster / guild levels / events), the 5-slot zero-stat appearance loadout
(MON-001 §3.1's reserved seam now anchored), and the server-deferred boundary (collection titles
solo-live; raid/guild cosmetics dormant with their sources). `ID_REGISTRY.md` cosmetic block now
owner-assigned and sub-blocked (0001–0008 raid / 0009–0032 guild / 0033–0048 event / 0049–0064
growth); pointers updated in ITEMS/GUILD/COLLECTIONS/MONETIZATION/RAID/PERSISTENCE/item.schema.
Ownership falls under ROLE_SYSTEMS_ARCHITECT's blanket `10_systems/*` charter (no ORG.md change
needed). A VALIDATION zero-stat check on `item_cosmetic_*` rows is **proposed** in COSMETICS
Open Questions. `md_graph.py`: 1 component, 0 orphans; `validate.py`: clean.

## 2026-07-24 — social package: encourage party hunting + raids (owner-directed)

Owner goal: **encourage grouping (party hunting + raids) to build in-game social play** —
carrots, not solo penalties (the design keeps solo viable; grouping is the *better*, not the
*only*, path — P2/P3). Builds on the existing 2× party exp bonus (`PARTY.md` §4). Spec (all
first-pass, tunable; flagged in each doc's Open Questions):

**A — Raids as the social centerpiece** (`social/RAID.md`, `LEVELING.md` §3.1, `ITEMS.md`,
`DROPS.md`, `ID_REGISTRY.md`):
- Raid tokens `item_etc_0177`–`0180` (undervault/mainspring/deepfrost/voidtide), guaranteed to
  each eligible member on finale clear; spent at a **Raid Quartermaster** vendor.
- Raid-exclusive gear `item_equip_0223`–`0230` (2 per raid, token-bought, aspirational
  side-grades) + a raid-exclusive **cosmetic/title** per raid (reserved cosmetic note).
- Clear exp ≈ doubled: stage/clear = undervault 3k/20k · mainspring 6k/40k · deepfrost
  10k/60k · voidtide 16k/100k (a full clear ≈ 10–12% of a band-level).
- **First-clear-of-the-day 2× bonus** (per character, per raid) + a bonus token — daily social
  rhythm, no weekly lockout. Clear cooldown 30 → 15 min.

**B — Party-hunting sweeteners** (`PARTY.md` §4, `DROPS.md`):
- **`party_drop_bonus`** (same-map eligible members): 1/2/3/4/5/6 → 1.00/1.05/1.10/1.16/1.22/
  1.30× on drop *chances* (owned by DROPS; stacks with `fortune`'s multiplier, both capped).
- Widen full-credit exp-share band: 0–15 gap = 1.00 (was 0–10); 16–20 = 0.66; 21–25 = 0.33;
  26+ = 0. Mixed-level friends hunt at full credit.

**C — Party-finder / LFG + hubs** (new `social/PARTY_FINDER.md`): server-authoritative board;
post/browse listings by activity (field_hunt/raid/quest), region, level band, open slots;
request-join → leader accept; town hangout hubs (Millbrook plaza + port towns). Server-deferred
like the other social systems.

**D — Guild incentives** (`social/GUILD.md`): `guild_contribution` from raids/party hunts →
guild level/unlocks; a small **guild grouping buff** (+exp/+drop) when 2+ guildmates same-map
party; a rotating **weekly guild goal** → guild-wide reward.

New GLOSSARY tokens: `party_drop_bonus`, `guild_contribution` (derived quantities); raid-token
item names; `party_finder` mechanism. IDs use existing reserved blocks (no renumbering).

## 2026-07-24 — single-canon consolidation + pacing retune (owner-directed)

`main` is the single source of truth: the **five-island / two-arc world** (11 regions,
324 maps, 234 monsters, 11 bosses, 4 raids, branching 2nd-job specializations, cap 300) is
the one design. A parallel two-island reconciliation had briefly been merged in and is now
**reverted** — its docs, decision-contract framing, and wave report were removed so the
tree no longer carries competing "versions." Owner rulings this session:

1. **Pacing retune.** Too fast before. New ratified `/played` anchors: **Lv 40 ≈ 30 h ·
   Lv 80 ≈ 166 h · Lv 100 ≈ 300 h**. Curve: `exp_per_kill_normal(L) = round(4·L^1.3)`
   (unchanged) · `kills_per_level(L) = round(20 + 6.6·L + 0.20·L²)` frozen through Lv 100,
   provisional linear softcap past 100 · `/played = kills_per_level / (480×0.70)`. Owner doc
   `10_systems/LEVELING.md`. Per-kill exp, monster stats, economy, drops, and TTK are
   curve-invariant. **Follow-up owed:** the authored `50_content/quests/*.yaml` `exp` rewards
   (pct × exp_to_next) are now stale and need a mechanical regen pass; FTUE Lv-8
   gate now lands ≈1.1 h, flagged for the intro owner.
2. **Raid naming** stays as the tree already had it: "raid" / `raid_<name>` / `social/RAID.md`
   for the instanced co-op runs; "party quest" / `pq_*` is retired notation. (The mode remains
   MapleStory-inspired; only the term differs.)
3. **De-labeled** the version-soup: stripped "(v2)/(v3)/(v2.2)/(v3.1)" tags from doc
   titles/headers and the WORLD_PLAN/ID_REGISTRY version intros so the tree reads as one
   design. Dated amendment logs and this history remain.

## 2026-07-24 — markdown connectivity graph + BFS audit (session: markdown-connectivity-graph)

New tool `tools/md_graph.py` (stdlib) builds the whole-tree link graph — edges from markdown
links *and* inline `path/FILE.md` mentions (how this tree actually cross-links) — and BFS-checks
it. Report: `docs/wave_reports/MD_CONNECTIVITY_REPORT.md`. **Undirected graph was already one
connected component, 0 orphans** (98 files after adding the report; ~1,208 edges). The real gap
was **directed reachability**: 10 files linked out but nothing linked *to* them, so a reader
following links from `README`/`CLAUDE`/`memory` could never reach them — the 5 role charters
`ROLE_PRODUCER/WORLD_BUILDER/CONTENT_AUTHOR/GAMEPLAY_DEVELOPER/ART_QUARTERMASTER`, the F/G/H phase
reports (merged in from parallel sessions, never indexed), `50_content/README.md`, and
`tools/README.md`. Closed by adding a "Role files (index)" to `ORG.md` and enumerating the
phase-reports / tools / content-README paths in `README.md` — no content restated (law §2). After:
**1 component, 0 orphans, 98/98 directed-reachable.** Also refreshed `CLAUDE.md` with a phase-status
line and a re-run-`md_graph.py`-after-merges note. **Phase check (owner asked "need re-run?"):**
A/B/C/D + F/G/H/I are all complete and reconciled to v3.1 (SYNC_AUDIT 0/0) — nothing to re-run;
only forward work remains — the coding pass (coding-pass briefs), the art pass, and the balance pass.

## 2026-07-23 — full-tree markdown sync vs v3.1 (session: markdown-sync-check)

Audited every markdown doc against v3.1 canon and fixed the stragglers the merge waves
missed — report: `docs/wave_reports/SYNC_AUDIT_2026-07-23.md`. Headlines: DEATH_PENALTY
rebuilt from its untouched v1 state (brackets, canon bind towns incl. the three arc-2
ports, raid deaths via social/RAID.md); STATUS_EFFECTS/AI_BEHAVIOR off the deleted
PARTY_QUEST.md; job.schema rebuilt to the branching 15-job model and the other schemas
re-counted to v3 (324/234/120/120, pools r01–r11, T1–T12, no Rift-raid quartet);
COLLECTIONS/AUDIO_DESIGN/WORLD_LORE/MAP_LAYERS/WIKI_EXPORT/ART_GENERATION_RUNBOOK extended
to the 11-region world; ENHANCEMENT/ECONOMY re-banded to the T1–T12 ladder + seven-tonic
table; VALIDATION §5 gained the WORLD_PLAN-promised monotonic-gradient warn; PILLARS P3 and
SCOPE counts to five islands/234; GLOSSARY gained a Deepway entry. `tools/validate.py`
strict: 0/0 before and after. Known debts left by design (shields/overalls/scrolls +
COLLECTIONS/AUDIO/FTUE deep hooks; WORLD_CHANNELS capacity targets; validate.py item_use
ceiling — flagged in VALIDATION OQs). New OQs: arc-2 WORLD_LORE expansion; Emberstone
VI for T11–T12; ECONOMY §5 tonic-bite retune past Superior.

## 2026-07-23 — the backend wave: backend-design suite (session: backend-kickoff-prompt) + v3 merge

**I (backend-design suite) ✅** — see `docs/wave_reports/BACKEND_WAVE_REPORT.md`. Executed
`docs/60_agents/BACKEND_KICKOFF_PROMPT.md`: the full `70_integrations/` authoritative-server
suite authored and gated (14 architect/QA passes) — BACKEND_ARCHITECTURE + ACCOUNTS_AUTH
(revised), WORLD_CHANNELS, DATABASE_PERSISTENCE, NETWORK_PROTOCOL, GAMEPLAY_SIMULATION,
CHAT_SOCIAL_BACKEND (new). ID_REGISTRY gained the engineering-side packet-opcode block
(`op_0001`–`op_9999`, 13 domain ranges; 103 opcodes minted in NETWORK_PROTOCOL §9).

**Decisions (owner-delegated to the session by the kickoff — decided, not open):** server stack =
engine-independent Elixir/OTP + Phoenix (headless Godot, Go rejected); storage = one PostgreSQL
database with `char`/`wallet`/`social` schemas + least-privilege roles (separate databases
rejected — value transfers must commit without 2PC), append-only off-Postgres RNG audit log,
Redis/ETS never truth; tick model = 20 Hz sim / 10 Hz snapshot, per-map parked loops, queued
deterministic combat drain, timestamp timers, 20 Hz accept-if-plausible reconciliation (resolves
PERSISTENCE §4's deferred flag by delegation); wire = WSS + MessagePack, positional envelope,
protocol_version handshake, 15 s heartbeat inside ACCOUNTS_AUTH's 90 s reconnect grace; auth =
Argon2id, opaque 60-min tokens + 30-day rotating refresh, fail-closed re-derive+range-check
import (answers PERSISTENCE §9); channels = demand-driven, cap 5/map, 150/60 occupancy caps,
2,000/node; boss arenas are shared reset-when-empty maps — only raid gates allocate per-party
instances; `intent` is a NETWORK_PROTOCOL wire-role annotation, deliberately NOT a fourth
PERSISTENCE tag. Open-questions rollup: BACKEND_WAVE_REPORT.md §4.

**v3 merge at landing:** the suite was authored against the v2 world and merged into the v3.1
line at PR time. Same policy as the prior reconciliation: v3 wins world facts; the suite is
net-new and kept, **retargeted** — `pq_*` → `raid_*` (stage/finale map IDs unchanged for arc 1),
`PARTY_QUEST.md` → `social/RAID.md` (party-size floor now RAID §2/§3), world-shape claims updated
to five islands / 324 maps / four raids (the two arc-2 raids ride the same instance-worker and
opcode machinery; no new opcodes needed). Residue: the suite's capacity targets (§ WORLD_CHANNELS
§7) were sized against the v2 two-island world — still valid as launch targets since world nodes
scale horizontally, but re-check at the balance pass; ACCOUNTS_AUTH's import bounds now cite the
authored-arc cap via SCOPE/WORLD_PLAN rather than a hardcoded level.

## 2026-07-23 — main merge reconciliation (after content-pass completion)

Merged `origin/main` (phases F/G/H from parallel sessions: 70_integrations backend/
accounts/telemetry docs, AUDIO_DESIGN/COLLECTIONS/ONBOARDING_FTUE/WORLD_LORE/
WRITING_STYLE/SCROLLS/SKILL_ANIMATION, ROLE_ART_QUARTERMASTER, the integrations/equipment/consistency wave reports) into
the v3 line. Policy: **v3 wins co-modified design files** (it is the owner's latest
directive, backed by the minted 50_content tree); main's net-new docs all kept. Semantic
fixes at the merge: PARTY_QUEST.md deleted (superseded by social/RAID.md), pq_*/party-
quest/waygate refs in the incoming docs retargeted to raid_*/coach; equipment-v2's
shield/overall ID blocks **re-homed** from 0231–0250 (collides with minted arc-2 equips)
to the never-minted 0181–0200 reserve; scroll block item_use_0061–0100 ported; new
provisional tokens (title, shield, overall, req_line, scroll vocabulary) carried in
GLOSSARY. **Open debt:** integrating shields/overalls/scrolls + COLLECTIONS/AUDIO/FTUE
hooks with the v3 systems docs and content (they were written against the v2 world) —
see ID_REGISTRY Open Questions; main's variant of tools/validate.py was dropped in favor
of the v3-aware one (diff it from git history if its extra checks are wanted).

## 2026-07-23 — v3 owner revision + Arc-2 the content pass (session: maps-levels-40-80)

**State now:** design tree is at **v3.1** (five islands, two authored arcs Lv 1–82, cap
300, backtracking law + reserved cross-arc boss-connectivity hook). **The content pass is COMPLETE
for the whole world:** `docs/50_content/` holds every content file — 324 maps, 234
monsters, 234 drop tables + 11 pools, 120 NPCs, 120 quests, 98 skills, all item tables
(T1–T12, uniques 0201–0222, consumables 0001–0020, Emberstone I–V) — and the **strict**
`tools/validate.py` run (no allow-missing, entry map_001, global reachability) passes
with 0 failures, 0 warnings. Remaining known reconciliations: raid_undervault band 15–22
vs Millbrook ceiling 14; `spec_trial_gate` zone token; the Open Questions rollups in the
wave reports. Next waves: art pass (PixelLab briefs), coding-pass briefs
review, arc-1/arc-2 balance pass.

**v3 decisions (owner + producer):**
- Arc 2 = Frostpeak Isle (40–55) / Arcane Reach (53–68) / Voidshore (66–80); `rift`
  still reserved. Access: the Deepway (Cindershelf `map_125` → `map_201`–`203`,
  `level_gate: 40`) + the paid scheduled `longship` network from Tidewatch Port.
- 2nd job (Lv 40) **branches**: bulwark Ironbrand/Stoneguard/Warcaller · keeneye
  Pathstalker/Sureshot · weaver Runeweaver/Cindercall/Frostbind · flicker
  Duskstep/Wildcard. Skill re-block `skill_<line>_001`–`060` (specs at 007/014/021).
- "Raid" replaced "party quest" everywhere: `raid_undervault`/`raid_mainspring`/
  `raid_deepfrost`(45–55)/`raid_voidtide`(70–80); owner `10_systems/social/RAID.md`;
  party 3–6; solo open-arena fallback kept.
- Items: 12-tier equip ladder (T7–T12 = Lv 43–78, `item_equip_0231`–`0300`), uniques
  0201–0222 (11 bosses), Sovereign/Mythic tonics (`item_use_0017`–`0020`).
- LEVELING: Lv 1–80 rows frozen; provisional linear softcap continuation past 80;
  arc-2 ≈ 90 played hours. Debt cleaned: v1 Rift-raid model (PARTY/SPAWN/DROPS/
  COMBAT_FORMULA/QUESTS) and the retired `waygate` (now `coach`/`longship` everywhere;
  new tokens `coach_station`, `coach_clerk`, `pier_officer` in GLOSSARY Provisional).

**Batch pattern that worked (reuse for arc-1):** producer fixes ID/token decisions →
exemplar-first (one real file per schema, conventions in `50_content/README.md`) →
per-region parallel agents (maps+npcs+quests / mobs+drops+materials) + horizontal
item/skill batches → each batch runs `python3 tools/validate.py --allow-missing` and
fixes its own failures → producer commits per batch, one concern each → final full-tree
gate expecting only cross-arc boundary warnings. Route bosses/formulas to Opus-tier,
map/quest/NPC batches to Sonnet-tier, per `docs/60_agents/roles/ORG.md`.

**Known dangling (closed by the arc-1 batch):** `map_071`/`map_125` reciprocal portals,
`item_use_0011`, `item_etc_0193`–`0197` (enhancement.yaml), arc-1 equip rows 0001–0216,
pools r01–r08, novice/first-job/spec-#1-era skills 001–006. Open Questions live in the
owning docs; rollups in `docs/wave_reports/ARC2_PLAN_REPORT.md` and
`CONTENT_WAVE_ARC2_REPORT.md`.

