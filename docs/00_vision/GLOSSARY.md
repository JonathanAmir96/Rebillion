# GLOSSARY.md — Canonical Vocabulary (Tokens Are Law)

The only legal tokens for stats, resources, currency, and shared enums. Every doc, schema, and
content file uses these spellings exactly (snake_case, US spelling). Semantics live in each
family's **owner doc** — this file defines the token and one-line gloss only; never restate
rules here, and never restate this list elsewhere. Legacy genre terms are **banned**; the
canonical banned-token list lives in `docs/VALIDATION.md` §1 (the only file allowed to spell
them out).

New term needed? Add it under **Provisional** with an Open Question. Silent invention of tokens
anywhere else in the tree is a validation failure.

## Primary stats (owner: 10_systems/STATS.md)

| Token | Abbrev | Gloss |
|---|---|---|
| `might` | MGT | Melee/physical power stat |
| `finesse` | FIN | Ranged/precision stat |
| `focus` | FOC | Spell/essence stat |
| `fortune` | FOR | Crit, evasion, and drop-luck stat |

## Derived stats (owner: 10_systems/STATS.md)

| Token | Gloss |
|---|---|
| `life` | Survival resource pool; 0 = defeat |
| `essence` | Skill resource pool |
| `power` | Weapon attack rating |
| `spellpower` | Magic attack rating |
| `armor` | Physical defense rating |
| `warding` | Magic defense rating |
| `precision` | Accuracy rating (hit chance input) |
| `evasion` | Avoidance rating |
| `crit_rate` | Critical hit chance |
| `crit_power` | Critical hit damage multiplier |
| `haste` | Movement + attack speed rating |

## Meta tokens

| Token | Gloss |
|---|---|
| `shard` / `shards` | Currency (singular / plural) |
| `exp` | Experience points token |
| `level` | Character/monster level |
| `emberstone` | Enhancement material (10_systems/ENHANCEMENT.md); visual flavor may be reskinned by ART_BIBLE amendment |
| `raid_token` | Raid-earned currency spent on raid-exclusive rewards (per-raid variants; 10_systems/social/RAID.md, 10_systems/DROPS.md) |
| `party_drop_bonus` | Drop-chance multiplier from same-map party size (owner: 10_systems/DROPS.md; the loot analogue of PARTY.md §4's exp party bonus) |
| `guild_contribution` | Points a guild accrues from members' raids and party hunts, driving guild level/unlocks (owner: 10_systems/social/GUILD.md) |
| `party_finder` | The server-side listing board for forming parties/raids (owner: 10_systems/social/PARTY_FINDER.md) |
| `nickname` | Player-chosen unique character name (name law: 70_integrations/ACCOUNTS_AUTH.md §5; player-facing flow: 10_systems/ACCOUNT.md) |

## Entity tiers (owner: 20_schemas/monster.schema.md)
`normal` · `elite` · `boss`

## Rarity (owner: 10_systems/ITEMS.md; colors locked in 40_assets/ART_BIBLE.yaml `rarity_code`)
`common` · `uncommon` · `rare` · `epic` · `legendary`

## Elements (owner: 10_systems/ELEMENTS.md)
`neutral` · `fire` · `frost` · `nature` · `arcane` · `shadow`
(`frost` covers water/ice/cold; `neutral` is un-attuned physical.)

## Status effects (owner: 10_systems/STATUS_EFFECTS.md)
Debuffs: `burn` · `poison` · `chill` · `freeze` · `stun` · `root` · `silence` · `blind` ·
`sunder` · `weaken`
Buffs: `empower` · `fortify` · `swiftness` · `regen` · `clarity` · `veil`
Cleanse tags (promoted at B gate): `burn_type` · `poison_type` · `chill_type` ·
`control_type` · `sense_type` · `curse_type`

## AI profiles (owner: 10_systems/AI_BEHAVIOR.md)
`passive_wanderer` · `timid_grazer` · `aggressive_charger` · `territorial_guard` ·
`ambush_lurker` · `ranged_skirmisher` · `aerial_swooper` · `pack_hunter` · `support_caller` ·
`kamikaze_burster` · `stationary_turret` · `boss_scripted`

## Skill effect ops (owner: 10_systems/SKILL_EFFECTS.md)
`deal_damage` · `apply_status` · `cleanse_status` · `heal` · `restore_essence` · `recall` ·
`grant_shield` · `knockback` · `pull` · `dash` · `leap` · `taunt` · `summon_entity` ·
`passive_stat_bonus` · `on_hit_proc`

## Skill targeting (owner: 10_systems/SKILL_SYSTEM.md)
`melee_arc` · `line` · `projectile` · `aoe_circle` · `self` · `party`

## Animation states (owner: 40_assets/ANIMATION_STATES.md)
`idle` · `walk` · `jump` · `fall` · `climb` · `attack` · `cast` · `hit` · `die` ·
`telegraph` · `phase_shift` · `spawn`

## Map types (owner: 15_maps_system/MAPS_SYSTEM.md)
`field` · `dungeon` · `town` · `interior` · `arena` · `secret`

## Equipment slots (owner: 10_systems/ITEMS.md)
`weapon` · `shield` · `head` · `body` · `legs` · `overall` · `boots` · `gloves` · `cape` ·
`ring` · `amulet` · `earring` · `face_accessory` · `eye_accessory`

Fourteen slot tokens across thirteen worn positions — an `overall` fills the `body` **and** `legs`
positions at once (rule: 10_systems/ITEMS.md §2.1).

## Weapon types (owner: 10_systems/ITEMS.md; one to three per job line)
`blade` (might) · `spear` (might) · `bow` (finesse) · `crossbow` (finesse) · `armbow` (finesse) ·
`staff` (focus) · `wand` (focus) · `dirk` (fortune) · `claw` (fortune) · `knuckle` (might)

**Ten** types across five lines, hard-locked to their line (10_systems/ITEMS.md §3.1 — no
advancement or purchase ever grants another line's type) but **line-wide, never spec-locked**
(10_systems/JOBS.md §1.2). Routing is per **line**, so all of a line's types read the same primary
and feed the same rating. `knuckle` is the `ironfist` line's hand-wrap — worn in the existing
`weapon` slot, so an unarmed line adds no slot and no budget. No line weapon is equippable below
**Lv 8**, the 1st advancement (ITEMS §4/§7).

**Hands** (owner: 10_systems/ITEMS.md §2.4)
`one_handed` — `blade` · `armbow` · `wand` · `two_handed` — `spear` · `bow` · `crossbow` · `staff` ·
`dirk` (paired) · `claw` (paired) · `knuckle` (paired)

Only a one-handed weapon leaves the `shield` slot equippable. Every line except `ironfist` owns one
of each, so "shield or reach" is a choice inside every line.

## Shield classes (owner: 10_systems/ITEMS.md §2.3)
`buckler` (all lines) · `tower` (`bulwark` only)

The `shield` slot's two families — the tree's only class-locked worn piece. Both share one slot
weight and one affix budget; they differ in access and in the `armor`/`warding` split of their base.

## Size classes (locked by 40_assets/ART_BIBLE.yaml `sizing.size_classes`)
`tiny` · `small` · `medium` · `large` · `boss`

## Job lines (owner: 10_systems/JOBS.md; branching 2nd jobs)

| Stat | Line token | 1st job (Lv 8) | 2nd-job specializations (Lv 40, choose one) |
|---|---|---|---|
| `might` | `bulwark` | Bulwark | Ironbrand (`ironbrand`) · Stoneguard (`stoneguard`) · Warcaller (`warcaller`) |
| `finesse` | `keeneye` | Keeneye | Pathstalker (`pathstalker`) · Sureshot (`sureshot`) · Siegeshot (`siegeshot`) |
| `focus` | `weaver` | Weaver | Runeweaver (`runeweaver`) · Cindercall (`cindercall`) · Frostbind (`frostbind`) · Gravecall (`gravecall`) |
| `fortune` | `flicker` | Flicker | Duskstep (`duskstep`) · Wildcard (`wildcard`) |
| `might` | `ironfist` | Ironfist | Stormpalm (`stormpalm`) · Anvilhold (`anvilhold`) |

Five lines over four primaries — `ironfist` shares `might` with `bulwark`, which repeals the
earlier one-line-per-primary invariant (SCOPE.md). `novice` is the shared pre-advancement class
(Lv 1–7). The 2nd advancement (Lv 40) is a default-permanent choice of one specialization within
the line, re-choosable under 10_systems/JOBS.md §1.2. Skill IDs: `skill_<line>_NNN` plus
`skill_novice_NNN`.

### 3rd-tier jobs (owner: 10_systems/JOBS.md §0; **per spec**, named-and-reserved, rosters unauthored)

One capstone per specialization — **14** total. The 3rd advancement is a rename-and-deepen of the
spec already held, not a third branch point.

| Line | Capstone tokens, by spec slot #1 → #4 |
|---|---|
| `bulwark` | Vanguard (`vanguard`) · Aegis (`aegis`) · Warmarshal (`warmarshal`) |
| `keeneye` | Wildwarden (`wildwarden`) · Skypiercer (`skypiercer`) · Shieldbreaker (`shieldbreaker`) |
| `weaver` | Highweaver (`highweaver`) · Pyrelord (`pyrelord`) · Rimebinder (`rimebinder`) · Voidcaller (`voidcaller`) |
| `flicker` | Nightdancer (`nightdancer`) · Fatespinner (`fatespinner`) |
| `ironfist` | Worldbreaker (`worldbreaker`) · Mountainhold (`mountainhold`) |

Aegis / Skypiercer / Highweaver / Nightdancer were promoted earlier as per-*line* names and are
re-bound here to one spec each — no promoted token changed spelling. This run authors two arcs to
Lv 80 (Voidshore elites overshoot to 82); the game cap is 300 (initial design; see SCOPE.md).

## Guild crest shapes (owner: 40_assets/UI_ART_SPEC.md; data rules in social/GUILD.md)
`heater` · `round` · `banner` · `diamond` · `crest_ornate`

## Player sprite layers (owner: 40_assets/CHARACTER_COMPOSITING.md; owner directive)
`base` · `face` · `hair`, plus the eight visible equipment-slot tokens (`weapon` · `shield` ·
`head` · `body` · `legs` · `boots` · `gloves` · `cape`) reused verbatim as layer names;
`ring`/`amulet`/`earring`/`face_accessory`/`eye_accessory` render no layer (too small to read at
the locked 32px player frame), and `overall` renders through the `body` layer's `covers` mechanism
rather than a layer of its own. Z-order and part classes live in the owner doc, never restated.

## ID prefixes (ranges owned by docs/ID_REGISTRY.md)
`map_NNN` · `mob_NNN` · `item_equip_NNNN` · `item_use_NNNN` · `item_etc_NNNN` ·
`item_cosmetic_NNNN` · `skill_<line>_NNN` · `npc_NNN` · `quest_NNN` · `drop_mob_NNN` ·
`pool_equip_rNN` · `style_<category>_NN` (category ∈ `base`/`hair`/`face`/`skin`/`haircolor`;
40_assets/CHARACTER_COMPOSITING.md) · `season_NNN` (10_systems/BATTLE_PASS.md)

## Region slugs (owner: docs/WORLD_PLAN.md; five-island world)
`emberfoot` · `millbrook` · `verdant` · `tidewatch` · `gloomwood` · `ashfall` · `sunken` ·
`clockwork` · `frostpeak` · `arcane_reach` · `voidshore` (shorthand `r01`–`r11`, in that
order). Islands: **Emberfoot Isle** (r01), **Harthmoor Isle** (r02–r08), and the Arc-2 far
isles **Frostpeak Isle** (r09), **Arcane Reach** (r10), **Voidshore** (r11). Slug `rift` is
reserved for future expansions — invalid in this run's content.

## Raids (owner: 10_systems/social/RAID.md; replaces the retired "party quest"/`pq_*` family)
`raid_undervault` · `raid_mainspring` · `raid_deepfrost` · `raid_orrery` · `raid_voidtide`
(listed in band order; `raid_orrery` added to close the Lv 56–69 raid gap)

## Party-finder activity (owner: 10_systems/social/PARTY_FINDER.md)
`field_hunt` · `raid` · `quest` · `boss` · `social` — the listing categories on the
`party_finder` board.

## Terrain (owner: 15_maps_system/MAP_TRAVERSAL.md; foothold model)
`foothold` (walkable segment, arbitrary angle; the ground truth of platforming) ·
`terrain_chunk` (hand-painted ground art snapped to footholds; ART_BIBLE amendment AB-001)

## Transport (owner: 15_maps_system/MAP_CONNECTIONS.md)
`coach` (paid town-to-town portal kind, fares in shards per ECONOMY.md) · `coach_stop`
(arrival spawn id) · `coach_station` (the coach kiosk interactable;
15_maps_system/MAP_INTERACTABLES.md) · `coach_clerk` / `pier_officer` (transport-staff NPC
roles; 20_schemas/npc.schema.md) · the Harborwind Ferry (paid instant island crossing) ·
`from_ferry` (ferry arrival spawn id; MAP_CONNECTIONS.md §2) · the Deepway (free
Lv-40-gated underground passage, Cindershelf `map_125` → `map_201`–`203` → Frosthaven; owner
WORLD_PLAN.md/MAP_CONNECTIONS.md) · `longship` (paid
**scheduled** Arc-2 inter-island portal kind, 2–3 min real-time sail on a deck map) ·
`longship_deck` (deck boarding spawn id) · `longship_dock` (pier arrival spawn id) ·
`level_gate` (optional portal property: minimum `level` to pass; rules MAP_CONNECTIONS.md §9).
The earlier free-warp "waygate" mechanism is retired — that token is invalid in content.

## Provisional (pending promotion at a gate)
- `combo_momentum` — the player-only sustained damage-dealt multiplier built by chaining
  distinct damage sources (basic attack + `deal_damage` actives) inside the chain window ·
  `combo_burst` — the finisher reward for a three-distinct-source sequence. Owner:
  10_systems/COMBO_SYSTEM.md (which also owns all magnitudes/timing). Promote both at the
  next gate once content or schemas consume them as field values.
- `gleam` — premium cosmetic-only currency (real money; account-bound; never converts to or
  from `shards`). Owner: 10_systems/MONETIZATION.md (MON-001). OQ: promote or rename at the
  next gate.
- `raid_herald` — NPC archetype: the staging-area NPC that fronts a raid's entry
  (10_systems/social/RAID.md). Promote if content-pass NPC content uses it as a field value.
- `guild_level` — a guild's progression tier, raised by `guild_contribution`
  (10_systems/social/GUILD.md §9). Promote if it becomes a field value in guild content/schemas.
- Cosmetic categories — `title` (cosmetic display string; grants from collection milestones,
  10_systems/COLLECTIONS.md §7, and raid SKUs) · `dye` · `skin` · `crest_flourish`; owner
  10_systems/COSMETICS.md (§2), which is the character-display consumer `title`'s original
  promotion condition waited on. Promote all four at the next gate once the first
  cosmetic content batch consumes them. (`title` originally ported from the
  equipment/F-gate wave.)
- `req_line` — optional equip-restriction field (values = job-line tokens); owner
  10_systems/ITEMS.md. Reserved with the `shield`/`overall` roster but deliberately left
  unused: no authored piece carries an equip lock, so nothing consumes it as a field value
  yet. Promote if advancement-reward or boss-unique content ever does.
- Scroll vocabulary — `scroll_kind` (`aspect` · `temper`), `scroll_tier` (`steady` ·
  `bold` · `perilous`), `slot_family` (`weapon_family` · `armor_family` ·
  `accessory_family`); owner 10_systems/SCROLLS.md. Promote when content-pass scroll content
  lands.
- Raid-stage family (owner: 10_systems/social/RAID.md; added, promote at the next
  gate): `raid_run_timer` (the 30-min whole-run clock, RAID §4.1) · `raid_bonus_timer` (the
  90-s bonus-room clock, §6.E) · `raid_channel_claim` (the one-party-per-channel entry claim,
  §3 / 70_integrations/WORLD_CHANNELS.md §2.1) · `raid_signature` (a raid's single
  identity mechanic — `haul` · `beat` · `thaw` · `tide`, §4). Prose-only at this revision;
  promote before any of them appears in a content file's field.
- Charter family (owner: 10_systems/BATTLE_PASS.md; added, promote at the next
  gate): `charter` (the 30-day seasonal reward ledger — in-world the Wayfarer's Charter) ·
  `charter_free` / `charter_gilt` (track enum: free lane / `shards`-purchased gilt lane) ·
  `charter_mark` (charter progression point) · `season` (one 30-day charter cycle; IDs
  `season_NNN`, block in docs/ID_REGISTRY.md)
- Capsule family (owner: 10_systems/GACHAPON.md; added under pillar amendment
  PA-001, the bounded exception to MON-001): `capsule` (the Cogwork Capsule gacha machine /
  interactable kind) · `capsule_ticket` (one pull; item `item_use_0021`) · `capsule_pity`
  (the per-character guaranteed-cosmetic counter)

## Open Questions

- **None.** Every entry below is a landed ruling, kept for provenance; new unknowns are
  appended here per CLAUDE.md Law 4.
- **Resolved — `haste` stays one token.** The move/attack split was settled at the B gate:
  kept combined, conversion percentages owned by `10_systems/STATS.md` §5. Reopen only if
  animation breakpoints later demand independent control.
- **Resolved — Provisional is a settled state, not a pending question.** Every entry in the
  Provisional block names an owner and a concrete promotion trigger ("once content or schemas
  consume it as a field value"). Nothing is undecided: promotion is mechanical when the
  trigger fires, and the entries that will never fire are deliberate — `raid_herald` was ruled
  *not* to become a field value (`10_systems/social/RAID.md`), and `req_line` is reserved
  unused by design (`10_systems/ITEMS.md`). A token sitting in Provisional is usable in prose
  by its owner doc today; only content field values wait on promotion.
- **Resolved — engineering IDs stay out of the `## ID prefixes` list.** `op_NNNN` is a wire
  identifier, not player content; `docs/ID_REGISTRY.md` owns it and this list tracks content
  prefixes only.
