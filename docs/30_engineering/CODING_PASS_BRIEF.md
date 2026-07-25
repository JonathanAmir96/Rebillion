# CODING_PASS_BRIEF.md — how the coding pass actually starts

References: `30_engineering/ENGINEERING_STANDARDS.md` (the rules — this doc never restates them),
`docs/VALIDATION.md`, `20_schemas/*`, `10_systems/PERSISTENCE.md`.

**What this doc owns:** the *order* the game gets built in, and the three concrete surfaces the
standards name but do not specify — the YAML→`.tres` build step, the autoload APIs, and the
schema→Resource mapping. **What it does not own:** any rule in `ENGINEERING_STANDARDS.md` (Law 5,
change-controlled, owner Agent-3) and any entity shape in `20_schemas/` — both are cited, never
copied (Law 2).

**Why it exists.** The tree is a few hundred thousand words of design across ~110 docs and ~1 200
content files that validate clean, and exactly one engineering doc. `ENGINEERING_STANDARDS.md` is a good
manifesto — data-driven, `CombatMath` pure and stateless, the collision-layer enum, the pixel
settings — but a manifesto does not tell an implementer what to build on day one, or what "done"
looks like at the end of week one. That is this doc.

## 0. Languages (settled — do not re-litigate at M0)

| Side | Language | Owner doc |
|---|---|---|
| **Client** | **GDScript, statically typed.** No C#. | `30_engineering/ENGINEERING_STANDARDS.md` (owner ruling confirms it) |
| **Server** | **Elixir/OTP on the BEAM**, Phoenix for socket/presence/channel tiers. The server does **not** embed Godot. | `70_integrations/BACKEND_ARCHITECTURE.md` §2 |
| Server hot paths | Rust NIF/port, **escape hatch only** — a coding-pass optimization, never the default | `70_integrations/BACKEND_ARCHITECTURE.md` §2 |

The client is GDScript-only. The repo's agent tooling carries C# guidance because that tooling is
general-purpose Godot advice, not a signal about this project; ignore it here. Mixing C# in would
change the Resource, signal, and `.tres` story for no benefit this project needs.

### 0.1 `CombatMath` crosses a language boundary — build for that from day one

`ENGINEERING_STANDARDS.md` requires the pure stateless `CombatMath` to be "**ported** server-side
against shared test vectors" (its wording since ES-006 — the older "move server-side untouched"
phrasing is gone from that doc, so do not grep for it). The reason is that the server is
**Elixir**: nothing moves, it is **re-implemented**, and the two implementations are held together
by those **shared test vectors**
(`70_integrations/GAMEPLAY_SIMULATION.md` §3; the Elixir port is `ROLE_BACKEND_ENGINEER`'s
deliverable and must pass the same vectors as the client's).

That changes how M2 writes it, so it matters now rather than later:

- `CombatMath` takes and returns **plain numbers and dictionaries** — no `Node`, no `Resource`, no
  Godot type in any signature. Anything Godot-shaped in the interface is a thing the Elixir port
  cannot mirror.
- The **test vectors are the artifact**, not the GDScript. Author them at M2 as language-neutral
  data (the §13 stat-budget checksums are the natural seed) so the port has a target the day it
  starts, and so a divergence is a failing shared test rather than a live desync nobody notices.
- The **seeded RNG service** has the same constraint — client and server must agree on a sequence,
  so the algorithm must be specified, not inherited from whatever `randi()` happens to do.

## 1. Prime rule: vertical slice before breadth

Build **one map, one monster, one player, end to end** before building any second of anything.
The tree's risk is not that 333 maps are hard to load — they are YAML, they load — it is that the
load-bearing couplings (`exp_to_next` ↔ TTK ↔ kills/hour, hit-frame ↔ damage, combat-state ↔ regen)
are only *provable* in a running loop. Every milestone below is therefore a **playable increment**,
not a layer. No milestone is "the inventory system"; M4 is "you kill a thing, it drops a thing, you
wear the thing."

## 2. The data pipeline (build step, not runtime)

`ENGINEERING_STANDARDS.md` fixes that `50_content/*.yaml` becomes `.tres` at build time and that
runtime loads `.tres` only. The concrete step:

1. **`tools/validate.py` runs first and gates.** It already implements `docs/VALIDATION.md` and
   currently reports **0 failures**. Warnings are advisory and do not gate — run the tool for the
   live numbers rather than trusting a figure written here. A failing validate must fail the
   build — never import unvalidated content.
2. **A Godot `@tool` script (`addons/` or `tools/`, editor-side, never shipped) converts** each
   YAML file to a `.tres` of the matching Resource class, preserving the content ID as the resource
   filename so `Database` can index by ID without parsing.
3. **`Database` validates references on load** and hard-errors on a broken ref, mirroring
   VALIDATION check 2. A broken reference must never reach gameplay as a silent `null`.
4. The conversion is **one-way and reproducible**: YAML is the source of truth and `.tres` is a
   build artifact — but a *committed* one, living in `data/` (see this doc's Open Questions), so a
   fresh checkout is runnable and a content regression shows up in review. Never hand-edit a
   `.tres`; regenerate it.

Do not write a runtime YAML parser. The whole point of the build step is that shipping builds never
see YAML.

## 3. Resource classes — one per schema, 1:1

Eight schemas, eight `Resource` subclasses. Fields, types, and required/optional status are
**exactly** what the schema doc says; this table owns only the naming and nothing else.

Counts are `ls | wc -l` on the content dir at the time of writing — they move whenever a content
batch lands, so treat them as scale, not as a target. The only count that gates anything is M0's,
and §5 computes that one.

| Schema (`docs/20_schemas/`) | Resource class | Content dir (`docs/50_content/`) | Count |
|---|---|---|---|
| `monster.schema.md` | `MonsterData` | `monsters/` | 234 |
| `map.schema.md` | `MapData` | `maps/` | 333 |
| `item.schema.md` | `ItemData` | `items/` | 17 files |
| `skill.schema.md` | `SkillData` | `skills/` | 133 |
| `quest.schema.md` | `QuestData` | `quests/` | 120 |
| `npc.schema.md` | `NpcData` | `npcs/` | 120 |
| `drop_table.schema.md` | `DropTableData` | `drop_tables/` | 240 |
| `job.schema.md` | `JobData` | (generated, not `50_content/`) | 20 |

Rules: every class declares `class_name`; every field carries a `##` doc comment naming its owning
schema section; content Resources are **immutable at runtime** (a live entity holds a reference plus
separate mutable state). If a schema and a Resource disagree, the schema wins and the Resource is
the bug — or the schema change goes through its own Open Questions channel first.

## 4. Autoload API surfaces

`ENGINEERING_STANDARDS.md` names the autoloads and says "few singletons"; it does not define their
APIs, and nothing else in the tree does either. These are the surfaces to write first, because
every later milestone calls them.

### 4.1 `EventBus` — pure signal declarations, zero logic

Zero logic is a hard rule: no state, no helper methods, no conditional emitting. If it needs an
`if`, it belongs in a system, not here. Start with the signals the vertical slice actually needs and
add only on demand — a speculative signal is dead flexibility (the standards' own directive 1).

Minimum set for M1–M6, grouped by owner doc:

- **Combat** (`10_systems/COMBAT_FORMULA.md`): `damage_dealt(source, target, amount, is_crit)`,
  `entity_died(entity, killer)`, `combat_state_changed(entity, in_combat)` — the last one drives
  §16 regen and the HUD tint.
- **Progression** (`10_systems/LEVELING.md`): `exp_gained(amount, source)`, `level_up(new_level)`,
  `rested_exp_changed(remaining)`.
- **Inventory/economy** (`10_systems/INVENTORY.md`, `ECONOMY.md`): `item_acquired(item_id, count)`,
  `item_equipped(slot, item_id)`, `shards_changed(new_balance)`.
- **World** (`15_maps_system/`): `map_changed(map_id, spawn_id)`, `portal_entered(portal_id)`.
- **Quests** (`10_systems/QUESTS.md`): `quest_flag_set(flag)`, `quest_step_advanced(quest_id, step)`.

Signal payloads pass **IDs and numbers, never node references**, so the same signal is emittable
server-side later (`10_systems/PERSISTENCE.md` boundary).

### 4.2 `Database` — content lookups, read-only

```
get_monster(id) -> MonsterData      get_map(id) -> MapData
get_item(id) -> ItemData            get_skill(id) -> SkillData
get_quest(id) -> QuestData          get_npc(id) -> NpcData
get_drop_table(id) -> DropTableData get_job(id) -> JobData
```

Every getter hard-errors on an unknown ID (fail loud in dev, standards directive 7) — a missing ID
is a content bug the validator should already have caught, never a runtime `null` to branch on.
Loads once at boot; never mutated.

### 4.3 `GameState` — the save facade

Owns the character record `10_systems/PERSISTENCE.md` §2 enumerates, and **is the only writer**.
Nothing else in the codebase touches save data directly.

**Tag every field `client` / `server` / `shared` at declaration.** That is the whole point of the
facade: `10_systems/PERSISTENCE.md`'s tag taxonomy exists so the later server split is a mechanical
move — delete the `server` fields, point them at the gateway — rather than an audit of every call
site. A field declared without a tag is the bug.

The field list below is a **name-and-authority contract, not a second copy of the schema.** Every
shape — types, ranges, semantics — stays in the cited section, and the server-side column names are
`70_integrations/DATABASE_PERSISTENCE.md` §3.1's, so a field named here is a field that already
exists on both sides of the split. Do not invent a name from prose; if something is missing, it is
missing from `PERSISTENCE.md` §2 and belongs there first.

| Field | Tag | Shape owned by |
|---|---|---|
| `nickname`, appearance picks, roster slot | `server` | `70_integrations/ACCOUNTS_AUTH.md` §2/§5; `10_systems/ACCOUNT.md` |
| `job_line`, `spec`, `spec_rechoice_available_at` | `server` | `10_systems/JOBS.md` §0/§1.2 |
| `level`, `exp_total`, `exp_into_level` | `server` | `10_systems/LEVELING.md` §1 |
| `rested_exp`, `last_logout_ts` | `server` | `10_systems/LEVELING.md` §4.1 — accrual is computed on login from the timestamp; the client never banks it |
| `life_current`, `essence_current`, `in_combat`, `combat_last_hit_ts` | `server` | `10_systems/COMBAT_FORMULA.md` §16. `in_combat` **persists across logout** — it is what stops quit-to-escape, so a session-only flag is a live exploit |
| Primary stats: the free-point allocation only | `server` | `10_systems/STATS.md` §7–§8. Derived stats are **never stored** — recompute from level + free points + worn gear on load |
| Inventory (3 tabs + bank), tab-expansion state | `server` | `10_systems/INVENTORY.md` §1/§7 |
| Equipment worn, per-slot | `server` | `10_systems/ITEMS.md` §2 — keyed by slot token, holding an **item instance**, never a bare item id (see below) |
| Per-instance equip state: `enhance_level`, soft-pity counter, rolled `rarity`, rolled affixes | `server` | `10_systems/ENHANCEMENT.md` §3/§6; `10_systems/ITEMS.md` §5/§10; storage shape `70_integrations/DATABASE_PERSISTENCE.md` §3.1 |
| `shards` wallet | `server` | `10_systems/ECONOMY.md`; `10_systems/INVENTORY.md` §3 |
| Quest flags, step progress, completed set | `server` | `10_systems/QUESTS.md` §3 |
| Skill ranks | `server` | `10_systems/SKILL_SYSTEM.md` §2/§3 — the point pool is derived, never stored |
| Skill cooldown timers, active status effects | `server` | `10_systems/SKILL_SYSTEM.md` §5; `10_systems/STATUS_EFFECTS.md` §1 — snapshot on save, in-memory at runtime |
| Bind point (`bind_map`, `bind_spawn`) | `server` | `10_systems/DEATH_PENALTY.md` §4 |
| **Location**: `current_map`, `spawn_point`, `transit` | `server` | `10_systems/PERSISTENCE.md` §2.2 — and §2.2's login ladder **reads all three**, so all three must be written |
| Charter state; capsule state | `server` | `10_systems/BATTLE_PASS.md` §7; `10_systems/GACHAPON.md` §7 — both excluded from `PERSISTENCE.md` §9's import |
| Collection log; cosmetic ownership + loadout | `server` | `10_systems/COLLECTIONS.md` §8; `10_systems/COSMETICS.md` §7 |
| Daily/weekly gate counters | `server` | `10_systems/PERSISTENCE.md` §2.1 |
| `save_version` | `server` | `10_systems/PERSISTENCE.md` §8 — written from the **first** save, not retrofitted |
| Position, velocity | `shared` | `10_systems/PERSISTENCE.md` §4 — client predicts, server reconciles. **Not persisted mid-run**: a restart resumes at the location fields above, never at the last pixel |
| Keybind map; camera mode/state; UI preferences (window layout, toggles, tracked quest, damage-number visibility) | `client` | `10_systems/CONTROLS.md` §5; `10_systems/CAMERA.md` §9; `10_systems/HUD.md`. Account-level, not per-character — rebinding a key is not a character edit |

Two consequences worth stating because they change code shape rather than field names:

- **An equip in inventory is an instance reference.** Two copies of the same `item_equip_NNNN` may
  differ in rarity, affixes and `enhance_level`, because a pool drop rolls them per instance
  (`10_systems/DROPS.md` §5.5). A design that stores bare item ids cannot represent that and gets
  found out at M4, not M6.
- **Store inputs, never outputs.** Free points and worn gear are saved; derived stats are not. This
  is the same rule that makes a client-recomputed derived stat untrusted server-side, and following
  it at M6 is what makes the migration a move rather than a rewrite.

### 4.4 `SceneManager` — map transitions

Owns unload → load → spawn-placement, and is the only thing that calls `get_tree().change_scene*`.
Map-scoped systems (spawn, loot) are **nodes inside the map scene** so they reset on transition
(standards); SceneManager must not keep per-map state.

## 5. Milestone ladder

Each milestone is playable, each ends with a runnable check, and each names the docs it implements.
Do not start a milestone until the previous one's Definition of Done is literally true.

| # | Milestone | Implements | Done when |
|---|---|---|---|
| **M0** | Project skeleton + data pipeline | §2, §3, `ENGINEERING_STANDARDS` structure | **Every** `docs/50_content/**/*.yaml` converts to a `.tres`, checked as a count equality in CI — `find docs/50_content -name '*.yaml' \| wc -l` must equal the converter's emitted-resource count, and the build fails if they differ. No literal target here: a number written into this doc is a number that goes stale the next time a content batch lands, and a wrong target makes the check unable to tell a duplicated file from a stale doc. Then: `Database` loads them at boot; validator gates the build in CI; `push_error`-free boot. |
| **M1** | One map, one player, movement | `15_maps_system/MAP_TRAVERSAL.md`, `MAP_LAYERS.md`, `CONTROLS.md`, `CAMERA.md`, `DISPLAY.md` | A hand-picked Emberfoot map loads from `MapData`; player runs at **8 tiles/s**, jumps the authored 5-tile gap and 3.5-tile apex, climbs a rope via the **one** first-class climb state; pixel-snapped camera, integer scale, borderless fullscreen. |
| **M2** | One monster, real combat | `COMBAT_FORMULA.md` §1–§12, `40_assets/ANIMATION_TIMING.md`, `AI_BEHAVIOR.md` | `CombatMath` is pure, stateless, and **Godot-type-free in its signatures** (§0.1); its **language-neutral test vectors** are authored here, seeded from §13's stat-budget checksums, and pass; damage fires off the **animation hit-frame**, never a duplicate timer; hurtbox/hitbox on the canonical collision layers; i-frames per §12. |
| **M3** | Pools, death, recovery | `STATS.md`, `COMBAT_FORMULA.md` §16, `DEATH_PENALTY.md` | `life`/`essence` from the STATS formulas; **§16 regen**: 0 %/s `life` and 2.5 %/s `essence` in combat, 6 %/s and 10 %/s out, combat flag clearing 5 s after last damage; death applies the graduated `exp` penalty with the no-de-level clamp and respawns at bind. |
| **M4** | Kill → drop → equip | `DROPS.md`, `INVENTORY.md`, `ITEMS.md`, `ECONOMY.md` | Drop rolls run through the **one seeded RNG service**; drops obey ownership timers; the 3-tab inventory holds them; equipping recomputes derived stats. |
| **M5** | Exp, levels, skills | `LEVELING.md`, `SKILL_SYSTEM.md`, `JOBS.md`, `COMBO_SYSTEM.md` | `exp_to_next` matches the ratified curve exactly (`exp_to_next(1) = 108`); kills pay §3 exp; level-up grants points; a first-job skill casts, costs `essence`, respects its own cooldown with **no GCD**; rested `exp` (§4.1) multiplies kill exp only. |
| **M6** | Save / load | `PERSISTENCE.md` | Quit and relaunch restores **every `server`-tagged field in §4.3's list** — that table is the DoD, so "restores the character" is checkable rather than a phrase. Includes the two that are easy to miss and expensive to add later: `in_combat` (it is the anti-quit-to-escape rule) and the location trio (`PERSISTENCE.md` §2.2's login ladder reads all three). `save_version` present from the first write (see §6). |
| **M7** | Second map + spawn + portals | `SPAWN.md`, `MAP_CONNECTIONS.md`, `MAP_INTERACTABLES.md` | Portal moves between two maps with correct arrival spawn; spawn density drives off `MapData` zones; off-screen-only respawn; monsters pooled, not instantiated in hot paths. |

**Slice complete** = M0–M7 running as one loop on Emberfoot Isle. Only then go wide (all maps, all
monsters, UI windows, quests, the social systems that are server-deferred anyway).

## 6. Known entry blockers

The design tree carries **no open questions** — every one was ruled and closed in its owner doc,
and `tools/oq_check.py` fails the build if a new one appears unresolved. What remains is not
ambiguity but **work whose rules are already fixed**, and these four are the ones that bite when
the slice goes wide:

- **Raid signature mechanics** (`10_systems/social/RAID.md` §4): the signature table was scoped
  down to what `moving_platforms` / `reactor` / `quest_object` express. The per-stage numbers are
  content authoring against that fixed table — not a mechanism to invent.
- **Portal `open_condition`** (`15_maps_system/MAP_INTERACTABLES.md` §2.1): the param exists and
  all 21 raid doors are gated with it. **Does not hit M7** — retagged as a go-wide / backend
  blocker. All three non-default values (`party_raid_entry`, `stage_objective_complete`,
  `raid_finale_cleared`) are party/raid concepts, raids are server-deferred,
  `20_schemas/map.schema.md` §78 makes the gate *server-evaluated and instance-scoped*, and all 21
  authored instances are Millbrook raid maps — while M7's slice is two Emberfoot maps. Implement it
  before the **first authored portal that depends on it**, which is a raid door, not an M7 portal.
  The hazard is unchanged and is why this is listed at all: absent = open, so an unimplemented
  check silently opens every raid door.
- **`save_version` migrations** (`10_systems/PERSISTENCE.md` §8, `ENGINEERING_STANDARDS.md`
  ES-005): **hits M6.** The framework's shape is fixed; write the version field and the v1→v1
  identity migration from the first save. That stub is cheaper than a format archaeology pass.
- **`70_integrations/OPERATIONS_RUNBOOK.md`** owns APM and the budget-breach contract
  `docs/60_agents/AUTONOMOUS_MAINTENANCE.md` §2 consumes. Its contracts are written; its
  *values* are a first-milestone backend deliverable, because they are measured against a
  running server rather than designed. Nothing in the client slice blocks on it.

## 7. Testing floor

Per the standards' GUT requirement, the slice ships with tests for exactly the things whose
breakage is silent: `CombatMath` against the §13 stat-budget checksums, the leveling curve against
`exp_to_next(1) = 108` and the ratified anchors, drop-roll distribution against `DROPS.md` §3,
status stacking, and content-load integrity (every ID in every content file resolves). Not a test
per function — a test per load-bearing number.

## Open Questions

- **None.** Every entry below is a landed ruling, kept for provenance; new unknowns are
  appended here per CLAUDE.md Law 4.
- **Resolved — the Godot version is pinned at M0, in `ENGINEERING_STANDARDS.md`.** "4.3+" is
  the floor the design tree targets; the coding pass pins the exact minor it builds against and
  records it there through that file's amendment channel (Law 5), because the animation and IK
  API drift between 4.3 and 4.7 is an engineering-standards fact, not a brief detail. This
  brief cites the pin rather than holding it.
- **Resolved — the "move server-side untouched" wording is corrected (ES-006).**
  `30_engineering/ENGINEERING_STANDARDS.md` now reads "ported server-side against shared test
  vectors", matching §0.1's Elixir server. The rule it protects — one pure stateless home for
  the formula — was always right; only the verb was wrong.
- **Resolved — no `player.schema.md`.** Player data lives in `GameState`
  (`10_systems/PERSISTENCE.md` §5) and its shape is engineering's, not a content schema: no
  `50_content/` file authors a player, so a content schema would validate nothing. §3's table
  stays at eight. The `entity_id` half that the art docs need is settled separately at
  `40_assets/CHARACTER_COMPOSITING.md` §6 (parts carry the IDs, the player as a whole needs
  none).
- **Resolved — `.tres` artifacts live in `data/` and are committed, not gitignored.** They are
  the build output of the content pass and the thing the client actually loads; gitignoring
  them would make a checkout non-runnable and hide content regressions from review.
