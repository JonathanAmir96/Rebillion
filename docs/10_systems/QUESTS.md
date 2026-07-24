# QUESTS.md — Quest Anatomy, Rewards & Log UX

References: 00_vision/GLOSSARY.md, 00_vision/PILLARS.md, 00_vision/SCOPE.md, docs/WORLD_PLAN.md,
docs/ID_REGISTRY.md, 10_systems/LEVELING.md, 10_systems/ECONOMY.md, 10_systems/DROPS.md,
10_systems/ITEMS.md, 10_systems/INVENTORY.md, 10_systems/JOBS.md, 10_systems/HUD.md,
10_systems/CONTROLS.md, 10_systems/PERSISTENCE.md, 10_systems/SPAWN.md,
10_systems/social/PARTY.md, 10_systems/social/RAID.md, 15_maps_system/MAP_INTERACTABLES.md,
15_maps_system/MAPS_SYSTEM.md, 20_schemas/quest.schema.md

Owner doc for **quests**: the fields every quest is built from, the four step types, how a
`collect` step sources its item, the `exp`/`shards` reward budget formulas, level gating,
abandon/retry/repeat policy, and the quest-log UX hook. `exp` curve math is
`10_systems/LEVELING.md`; `shards` faucet/sink balance is `10_systems/ECONOMY.md`; item
definitions are `10_systems/ITEMS.md`; kill-credit tagging is `10_systems/DROPS.md` §7. This doc
never restates those — it only sets the *quest-side* budget and shape. The authored quests and
their per-region ID blocks (arc-1 `quest_001`–`090`, arc-2 `quest_091`–`120`; owner-directed
arc-2 expansion to `quest_133`–`247` planned — Open Questions) are
`docs/ID_REGISTRY.md`'s; `docs/WORLD_PLAN.md` supplies region level bands. `20_schemas/quest.schema.md` formalizes field types; this
doc owns the anatomy and the numbers content copies.

## 1. Quest anatomy (fields)

| Field | Meaning |
|---|---|
| `id` | `quest_NNN` (`docs/ID_REGISTRY.md`) |
| `region` | Owning region slug (`docs/WORLD_PLAN.md`); scopes its `npc`/mob references |
| `quest_type` | `main` \| `side` (this doc's own enum — region critical-path/job-trainer vs optional) |
| `giver_npc` | `npc_NNN` who offers the quest |
| `turn_in_npc` | `npc_NNN` who accepts completion; defaults to `giver_npc` if omitted |
| `level_requirement` | Minimum character `level` to accept (hard gate) |
| `recommended_level` | Display-only guidance level (§6); usually equals `level_requirement` on `main` quests |
| `prereqs` | List of `quest_NNN` that must already be completed (§2) |
| `steps` | Ordered/unordered list of step objects (§3) |
| `rewards` | `exp`, `shards`, optional item lines (§4–§5) |

## 2. Prereqs — chains are just links, not a token

A quest chain is nothing but one quest's `prereqs` naming an earlier `quest_NNN`; there is **no**
separate "chain" step type or field. `level_requirement` and `prereqs` both gate *accepting* the
quest (both must hold). Job-advancement trainer quests (`10_systems/JOBS.md` §1) are ordinary
`main` quests: the 2nd/3rd-tier trainer quest's `prereqs` names the previous tier's trainer quest,
which is what actually enforces "already that line, already that tier" — no separate job-gate
field is needed. The four 1st-advancement trainer quests (one per line) are **mutually
exclusive by authoring convention**: completing one sets the character's line
(`10_systems/JOBS.md` §1) and the other three must stop being offered to that character from then
on; this doc fixes the exclusivity, the content pass wires it through each trainer NPC's quest list.
The designed **shape** of each advancement quest line (the Lv 40 two-quest Second Rite chain with
its Clockwork trial ground, and the reserved 3rd-advancement three-quest line `quest_121`–`132`)
is `10_systems/JOBS.md` §1.1's; to this doc and its schema they are ordinary chained `main`
quests.

## 3. Step types (four — fixed set)

| Step type | Target | Notes |
|---|---|---|
| `kill` | One or a short explicit list of `mob_NNN`, × count | Credit follows `10_systems/DROPS.md` §7 tag-eligibility (deal/take damage before death); no separate quest-kill-credit rule |
| `collect` | `item_etc_NNNN` (or `item_use_NNNN`), × count | Sourced per §3.1 below |
| `talk` | One `npc_NNN` | May be the giver, the turn-in NPC, or a third party |
| `reach` | `map_NNN` + a named trigger zone/waypoint | Zone declaration is `15_maps_system/MAPS_SYSTEM.md` §1's `trigger_zones` (named SPAWN-style rect; confirmed by owner ruling 2026-07-24), not defined here |

A step may optionally declare `requires_step` (another step in the same quest, same
prereq-linking pattern as §2) to force sequencing; default is **parallel** — all of a quest's
steps are open simultaneously and may complete in any order. Guideline: 1–3 steps per quest,
up to 4 for a chain-establishing quest (P1/P2 legibility — a quest log entry should read at a
glance).

### 3.1 Sourcing a `collect` step

Two sourcing mechanisms, no others:

- **Quest-flagged etc item.** The target is an ordinary `item_etc_NNNN` (`10_systems/ITEMS.md`
  §1) — either an existing regional material or a one-off item minted in that region's etc block
  — obtained through the normal monster-drop pipeline (`10_systems/DROPS.md` drop-table rows).
  It behaves like any other `etc` item while carried: normal `10_systems/INVENTORY.md` etc-tab
  slot/stack rules apply, it is not exempt from slot caps, and non-questers may loot the same
  material for its ordinary vendor/crafting value if it is a shared material.
- **Dedicated `quest_object` interactable.** For collect sources that should be a fixed
  world point rather than a kill (a lootable node, a chest, a corpse), the step targets a
  `quest_object` placed on a map. `15_maps_system/MAP_INTERACTABLES.md` owns the interactable's
  full mechanics (placement, respawn, visibility to non-questers); this doc only requires that
  interacting with a `quest_object` tagged to the step's quest grants the collect item (or
  increments the step directly) once.

Either way, the required quantity is **consumed automatically on turn-in** (§9) — no separate
"discard" action is needed, and a player who abandons before turn-in simply keeps whatever they
already picked up (it is an ordinary item with ordinary value).

## 4. Reward budget — `exp`

```
quest_exp = round( pct · exp_to_next(quest_level) )     # exp_to_next per 10_systems/LEVELING.md §1
```

| `quest_type` | `pct` band |
|---|---|
| `main` (incl. job-trainer) | 15%–30% |
| `side` | 5%–10% |

| `quest_level` | `exp_to_next` (`10_systems/LEVELING.md` §1) | `main` reward (15–30%) | `side` reward (5–10%) |
|---|---|---|---|
| 1 | 108 | 16–32 | 5–11 |
| 10 | 8,480 | 1,272–2,544 | 424–848 |
| 20 | 45,704 | 6,856–13,711 | 2,285–4,570 |
| 30 | 132,534 | 19,880–39,760 | 6,627–13,253 |
| 50 | 549,950 | 82,492–164,985 | 27,498–54,995 |
| 70 | 1,464,924 | 219,739–439,477 | 73,246–146,492 |
| 90 | 3,103,026 | 465,454–930,908 | 155,151–310,303 |
| 99 | 4,140,648 | 621,097–1,242,194 | 207,032–414,065 |

A region's total quest `exp` should land near **≈25%** of the `exp` needed to clear that region's
level band (`10_systems/LEVELING.md` §4 — cited, not restated); the content pass sums each region's
authored quests against that target and tunes individual `pct` within the bands above, per
`10_systems/LEVELING.md`'s own Open Question on this reconciliation. **Raid intro/handler quests**
(arc-1 `quest_087`–`090`; arc-2 `quest_099`–`100` and `quest_119`–`120`; `docs/WORLD_PLAN.md`,
`10_systems/social/RAID.md` §3) are authored as ordinary quests and pay **normal region-budget
`exp`** for their band (§4 above, `10_systems/LEVELING.md` §4) — the authored arcs top out at Lv 80
and there is **no post-cap zero-`exp` band** in scope (the `level` cap is 300,
`10_systems/LEVELING.md` §1/§6). The raid **clear** reward itself is the finale-boss `exp` and loot
(`10_systems/LEVELING.md` §3, `10_systems/social/RAID.md` §6), separate from these quests —
handler quests are **one-time** like every quest (§7); repeat-clear rewards route through the
raid's own clear mechanics, never a re-acceptable quest (`10_systems/social/RAID.md` §3, resolved
2026-07-24).

## 5. Reward budget — `shards`

Reuses `10_systems/DROPS.md` §3's existing tier multipliers rather than inventing new ones (P4):
a `side` quest pays the **elite-kill** `shards` mean at the quest's level, a `main` quest pays the
**boss-kill** mean — i.e., read the `elite`/`boss` column of that table directly.

| `quest_type` | `shards` reward |
|---|---|
| `side` | `= mean_shards_normal(quest_level) · 4` (`10_systems/DROPS.md` §3 `elite` column) |
| `main` | `= mean_shards_normal(quest_level) · 15` (`10_systems/DROPS.md` §3 `boss` column) |

| `quest_level` | `side` (×4) | `main` (×15) |
|---|---|---|
| 1 | 20 | 75 |
| 10 | 72 | 270 |
| 20 | 132 | 495 |
| 30 | 192 | 720 |
| 50 | 312 | 1,170 |
| 70 | 432 | 1,620 |
| 90 | 552 | 2,070 |
| 99 | 608 | 2,280 |

`10_systems/ECONOMY.md` treats this as a supplementary faucet, not the main one (its §1); it may
retune the multipliers above at the D gate if the total faucet drifts. **Item rewards** (an
`item_equip`/`item_use`/`item_etc` line in addition to `exp`/`shards`) are permitted and common for
`main` quests (e.g., a trainer quest's line-appropriate starter gear, or a boss-adjacent quest's
region material) — no separate budget cap is fixed here; the content pass authors them against
`10_systems/ITEMS.md`/`10_systems/ECONOMY.md` value bands.

## 6. Level requirement & recommended-level display

`level_requirement` is a **hard accept gate** — the giver NPC will not offer the quest below it.
`recommended_level` is **display-only** (shown in the quest log/tracker, §8) and carries no
mechanical gate; it exists for quests picked up early (a `side` quest offered below its "ideal"
level as a breadcrumb) so the player can judge fit before accepting. For `main` quests the two
values are normally equal.

## 7. Abandonment, retry & repeat policy

- **Abandon anytime**, no penalty: the quest leaves the active log, no `exp`/`shards` are lost
  (none were granted pre-turn-in), and any `collect`-step items already picked up are kept —
  they are ordinary items (§3.1), not clawed back.
- **Retry** is simply re-accepting from `giver_npc`; the §2/§6 accept gates are re-checked exactly
  as on first accept. There is no cooldown on re-accepting an abandoned (not-yet-completed) quest.
- **Repeatable policy — launch: none.** Every quest is **one-time per character**: once turned in
  it cannot be accepted again. There is no daily/weekly repeatable quest system at launch (see
  Open Questions).

## 8. Quest log UX hook

- **Full log** — the `frame_quest` window (`10_systems/HUD.md`'s frame-usage mapping; opened via
  the quest-log key, `10_systems/CONTROLS.md`) lists all active/available/completed quests and, per
  selected quest, shows giver, each step's progress (`x`/`y`), the reward preview (§4–§5), and
  Track/Abandon actions.
- **Compact tracker** — top-right, always visible while ≥1 quest is tracked (`10_systems/HUD.md`
  owns its position/frame/always-on-vs-toggle default). Shows up to **3** simultaneously tracked
  quests at once, each as a one-line name + current step's progress counter; which quests are
  tracked (of the player's active set) is a player choice made from the full log.
- **Concurrency cap.** A character may hold up to **20** active (accepted, not turned in) quests
  at once — generous enough to never bind normal region-by-region play (120 quests total, mostly
  cleared in sequence).
- Controller navigation of the full log follows `10_systems/CONTROLS.md`'s framed-UI rules.

## 9. Authority

Quest acceptance, step progress, prereq checks, and turn-in (including the `exp`/`shards`/item
grant) are **server-authoritative** in the live build (`00_vision/PILLARS.md` P6; contract
`10_systems/PERSISTENCE.md`); the solo client simulates and persists the same state locally
through the same authority model. No client may mark a step complete or grant a turn-in reward
without its accept gates (§2, §6) and step-completion criteria (§3) actually being met.

## Open Questions

- Quest kill/collect credit-sharing **among party members** (does a party member's kill/collect
  count for everyone nearby?) is resolved by `10_systems/social/PARTY.md` §4: a `kill`-step's credit
  shares across same-map members with that step active (mirroring `10_systems/DROPS.md` §7's shared
  tag), while a `collect`-step does **not** share — credit requires the item in hand. Raids inherit
  this same model for stage objectives (`10_systems/social/RAID.md` §4). This doc's §3 `kill` step
  defers there; no separate quest-side rule.
- **Resolved (2026-07-24 contradiction fix): raid handler-quest repeatability.** The handler quest
  is **one-time per character** — an ordinary §7 quest closing the raid's intro arc; all
  repeat-clear rewards flow through `10_systems/social/RAID.md`'s own clear/cooldown mechanics
  (its §5–§6 and `10_systems/LEVELING.md` §3.1), never a re-acceptable quest. §7 keeps zero
  exceptions; RAID §3's wording is synced.
- Exact per-quest `pct` within the §4 bands, and the regional ≈25% reconciliation, is content-pass
  authoring work per `10_systems/LEVELING.md` §4's own Open Question; not resolved to the exact
  quest here.
- **Resolved (2026-07-24 md audit): the quest-`exp` regen landed.** All 120
  `docs/50_content/quests/*.yaml` `exp` integers were regenerated mechanically by
  `tools/regen_quest_exp.py` against the ratified `exp_to_next`
  (`10_systems/LEVELING.md` §1): authored `pct`s preserved (round-trip-verified against the old
  curve), §4 bands unchanged with 0 out-of-band pcts, comments refreshed, two Phase-D authoring
  slips healed. `shards` rewards (§5) and monster `stats.exp` were never stale and are untouched.
  Report: `docs/wave_reports/MD_AUDIT_REPORT_2026-07-24.md`.
- `quest_object` full mechanics (respawn timer, whether non-questers can see/interact with it) are
  owned by `15_maps_system/MAP_INTERACTABLES.md`, not yet authored; this doc only fixes the
  grant-on-interact contract (§3.1).
- **Resolved (2026-07-24, owner ruling): the `reach`-step trigger-zone declaration landed** —
  `15_maps_system/MAPS_SYSTEM.md` §1 `trigger_zones`, exactly the SPAWN-style named rect this
  doc assumed. Validator wiring + map backfill are coding-pass items tracked there.
- ~~Daily/weekly/repeatable quests are explicitly **not** a launch feature (§7); if added later it
  is a new system referencing this doc's anatomy, not a change to it.~~ **Resolved 2026-07-24:**
  the Wayfarer's Charter (`10_systems/BATTLE_PASS.md`) is that system — its daily/weekly tasks
  reuse this doc's §3 step grammar and credit rules unchanged; quests themselves remain one-time
  (§7) and charter tasks never appear in the quest log (§8).
- **Owner-directed arc-2 quest expansion (2026-07-24) — planned, not yet authored.** Grow the
  authored set 120 → **~235** (+115 all-`side` quests), concentrated in arc 2 (Lv 40–82).
  Post-expansion arc 2 ≈ **145 quests ≈ 1.6× arc-1's per-level density and ≈ 0.4× its per-hour
  density** — deliberately between per-level and per-hour parity (arc 2 is ≈ 82% of the `/played` to
  Lv 80 — `10_systems/LEVELING.md` §1.1 — but only ≈ 25% of today's quests). The wave also **corrects
  an existing `10_systems/LEVELING.md` §4 undershoot** (see `exp` envelope). Design:
  - **All new quests are `side`** (§7 one-time still holds; **no new `main`**). The only mandatory
    quests remain the job-advancement trainer quests (`10_systems/JOBS.md`); raid handler quests are
    already `side` (elective, solo-fallback per `10_systems/social/RAID.md` §7). "Story spines" are
    prereq-linked `side` chains (§2), not `main`.
  - **Allocation & IDs** (`docs/ID_REGISTRY.md`): Frostpeak +36 / Arcane Reach +36 / Voidshore +32,
    Deepway seam +6, +5 flex = **+115** → new quest block **`quest_133`–`247`** (skips the reserved
    `121`–`132` 3rd-tier job block) and NPCs **`npc_121`–`150`** (reuse-first — the 36 existing arc-2
    NPCs host 2–3 each; ≈ 24–28 minted). `collect` steps **reuse existing arc-2 region materials**
    (`item_etc_0129`–`0176` — the `quest_107` pattern) or a `quest_object` node (§3.1); **no new
    `item_etc`** (`0177`–`0200` is fully minted/reserved — raid tokens + Emberstone I–V).
  - **Archetype variety (§3):** deliberately lift the under-used `talk`/`reach` steps —
    hunt / gather / investigate / **pathfind** / courier / scout / capstone: **narrative labels over
    the four unchanged step types** (`kill`/`collect`/`talk`/`reach`), so no schema change. **No
    "escort"** — the verb set is fixed and no escort/defend verb exists or is added
    (`10_systems/social/RAID.md` §4).
  - **`exp` envelope (§4; `10_systems/LEVELING.md` §4) — an *addition* that fixes an existing
    undershoot, not a trim.** Arc 2 currently pays only ≈ **6–9 %** of each region's band in quest
    `exp` (a ≈ 88/7/5 split, off §4's 70/25/5); the +115 side quests **raise** each region toward
    ≈ 25 % (required side-avg `pct` ≈ **6.8–8.2 %**, inside the 5–10 % band — feasible, no overshoot).
    Net direction is to **add** new side `exp`; `pct` trims only where a region's retained `main` load
    overshoots (**Arcane Reach**, whose 4 mains eat ≈ 24 % of its budget). Implement + gate with
    `tools/regen_quest_exp.py` extended to emit new `exp` and report each region's Σ-vs-25 %,
    reconciled against the **once-counted** arc-2 band (region bands overlap at the isle seams — use
    the traversed-once total, not the sum of the three, or the arc runs ≈ 2 pts hot).
  - **Endgame quest share stays 25 % (resolved: do *not* raise to 30–35 %).** A higher share is
    arithmetically blocked all-`side` (35 % needs side `pct` above the 10 % ceiling) and would perturb
    the frozen 0.70 hunting duty-cycle, drifting Lv 66–80 off the ratified 166 h `/played` anchor
    (`10_systems/LEVELING.md` §1/§4). "Worth doing at endgame" is met by keeping each quest
    **`exp`-positive** (time-cost < its hunting-equiv payout), not by inflating share.
  - **Repeatable endgame content — split correctly.** The **Wayfarer's Charter**
    (`10_systems/BATTLE_PASS.md`) provides repeatable *cosmetic/item* engagement but pays **no `exp`
    and no `shards`** (its §3/§5), so it does **not** close the *recurring-`exp`* beat the Lv 60+ grind
    wants (`docs/wave_reports/GAMEPLAY_LOOP_REVIEW_2026-07-24.md` §3.5). That beat — a rotating hunt
    bonus / first-kill-of-day / rested-`exp` — is a **deferred `10_systems/LEVELING.md` §4 owner
    item**, not resolved by this wave or the Charter. One-time "bounty-ladder" side chains (the
    `quest_018`/`quest_095` flavor) are in scope; a hub bounty-board, if wanted, would *surface*
    Charter tasks, not add a parallel engine.
  - **Kill-rate / MapleStory throughput alignment** is a separate `10_systems/LEVELING.md` §1 decision
    (ratified curve + `10_systems/COMBAT_FORMULA.md` §14 TTK + spawn density), **not** folded in.
  - **Open owner items (Law 4 — flag, don't guess):** (a) does §5 permit value-capped **item rewards
    on `side` capstones** (§5's item-reward text is `main`-scoped) — or are all-`side` capstones
    `exp`+`shards`-only? (b) §8's **20-active concurrency cap** and its "120 quests total" rationale
    need revisiting for the ≈ 3× arc-2 density. (c) the recurring-`exp` beat above.
  - **Required companion edits when content lands:** `docs/ID_REGISTRY.md` (quest + npc blocks with
    per-region sub-blocks); `tools/validate.py` `ID_RANGES` cap bump (`quest`→247, `npc`→150 —
    `item_etc` untouched); `tools/regen_quest_exp.py` (drop the hardcoded 120-file assumption, extend
    the exp table to the Lv 82 band); `docs/00_vision/SCOPE.md` quest count. Authored as region-scoped,
    exemplar-first, validator-gated batches (phase-report pattern).
- Whether a quest may ever require an equipped item level / job line beyond `level_requirement`
  (e.g., a line-specific side quest) is not modeled; default is any character meeting the level +
  prereqs may accept any quest.
