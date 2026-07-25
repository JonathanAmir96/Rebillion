# CODING_PASS_BRIEF.md — how the coding pass actually starts

References: `30_engineering/ENGINEERING_STANDARDS.md` (the rules — this doc never restates them),
`docs/VALIDATION.md`, `20_schemas/*`, `10_systems/PERSISTENCE.md`, `docs/OPEN_QUESTIONS_INDEX.md`.

**What this doc owns:** the *order* the game gets built in, and the three concrete surfaces the
standards name but do not specify — the YAML→`.tres` build step, the autoload APIs, and the
schema→Resource mapping. **What it does not own:** any rule in `ENGINEERING_STANDARDS.md` (Law 5,
change-controlled, owner Agent-3) and any entity shape in `20_schemas/` — both are cited, never
copied (Law 2).

**Why it exists.** The tree is ~245 k words of design across 114 docs with 1 100+ content files
that validate clean, and exactly one engineering doc. `ENGINEERING_STANDARDS.md` is a good
manifesto — data-driven, `CombatMath` pure and stateless, the collision-layer enum, the pixel
settings — but a manifesto does not tell an implementer what to build on day one, or what "done"
looks like at the end of week one. That is this doc.

## 0. Languages (settled — do not re-litigate at M0)

| Side | Language | Owner doc |
|---|---|---|
| **Client** | **GDScript, statically typed.** No C#. | `30_engineering/ENGINEERING_STANDARDS.md` (owner ruling 2026-07-25 confirms it) |
| **Server** | **Elixir/OTP on the BEAM**, Phoenix for socket/presence/channel tiers. The server does **not** embed Godot. | `70_integrations/BACKEND_ARCHITECTURE.md` §2 |
| Server hot paths | Rust NIF/port, **escape hatch only** — a coding-pass optimization, never the default | `70_integrations/BACKEND_ARCHITECTURE.md` §2 |

The client is GDScript-only. The repo's agent tooling carries C# guidance because that tooling is
general-purpose Godot advice, not a signal about this project; ignore it here. Mixing C# in would
change the Resource, signal, and `.tres` story for no benefit this project needs.

### 0.1 `CombatMath` crosses a language boundary — build for that from day one

`ENGINEERING_STANDARDS.md` says the pure stateless `CombatMath` exists "so it can move server-side
untouched." Read that as intent, not literally: the server is **Elixir**, so it cannot move — it is
**re-implemented**, and the two implementations are held together by **shared test vectors**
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

1. **`tools/validate.py` runs first and gates.** It already implements `docs/VALIDATION.md` and is
   currently clean (0 failures / 0 warnings across 1 162 content files). A failing validate must
   fail the build — never import unvalidated content.
2. **A Godot `@tool` script (`addons/` or `tools/`, editor-side, never shipped) converts** each
   YAML file to a `.tres` of the matching Resource class, preserving the content ID as the resource
   filename so `Database` can index by ID without parsing.
3. **`Database` validates references on load** and hard-errors on a broken ref, mirroring
   VALIDATION check 2. A broken reference must never reach gameplay as a silent `null`.
4. The conversion is **one-way and reproducible**: YAML is the source of truth, `.tres` is a build
   artifact, and `.tres` files are **gitignored**. Never hand-edit a `.tres`.

Do not write a runtime YAML parser. The whole point of the build step is that shipping builds never
see YAML.

## 3. Resource classes — one per schema, 1:1

Eight schemas, eight `Resource` subclasses. Fields, types, and required/optional status are
**exactly** what the schema doc says; this table owns only the naming and nothing else.

| Schema (`docs/20_schemas/`) | Resource class | Content dir (`docs/50_content/`) | Count |
|---|---|---|---|
| `monster.schema.md` | `MonsterData` | `monsters/` | 234 |
| `map.schema.md` | `MapData` | `maps/` | 333 |
| `item.schema.md` | `ItemData` | `items/` | 17 files |
| `skill.schema.md` | `SkillData` | `skills/` | 98 |
| `quest.schema.md` | `QuestData` | `quests/` | 120 |
| `npc.schema.md` | `NpcData` | `npcs/` | 120 |
| `drop_table.schema.md` | `DropTableData` | `drop_tables/` | 240 |
| `job.schema.md` | `JobData` | (15 job resources) | 15 |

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
Tag every field `client` / `server` / `shared` at declaration per that doc, so the later server split
is a mechanical move rather than an audit. Nothing else in the codebase touches save data directly.

### 4.4 `SceneManager` — map transitions

Owns unload → load → spawn-placement, and is the only thing that calls `get_tree().change_scene*`.
Map-scoped systems (spawn, loot) are **nodes inside the map scene** so they reset on transition
(standards); SceneManager must not keep per-map state.

## 5. Milestone ladder

Each milestone is playable, each ends with a runnable check, and each names the docs it implements.
Do not start a milestone until the previous one's Definition of Done is literally true.

| # | Milestone | Implements | Done when |
|---|---|---|---|
| **M0** | Project skeleton + data pipeline | §2, §3, `ENGINEERING_STANDARDS` structure | All 1 162 content files convert to `.tres`; `Database` loads them at boot; validator gates the build in CI; `push_error`-free boot. |
| **M1** | One map, one player, movement | `15_maps_system/MAP_TRAVERSAL.md`, `MAP_LAYERS.md`, `CONTROLS.md`, `CAMERA.md`, `DISPLAY.md` | A hand-picked Emberfoot map loads from `MapData`; player runs at **8 tiles/s**, jumps the authored 5-tile gap and 3.5-tile apex, climbs a rope via the **one** first-class climb state; pixel-snapped camera, integer scale, borderless fullscreen. |
| **M2** | One monster, real combat | `COMBAT_FORMULA.md` §1–§12, `40_assets/ANIMATION_TIMING.md`, `AI_BEHAVIOR.md` | `CombatMath` is pure, stateless, and **Godot-type-free in its signatures** (§0.1); its **language-neutral test vectors** are authored here, seeded from §13's stat-budget checksums, and pass; damage fires off the **animation hit-frame**, never a duplicate timer; hurtbox/hitbox on the canonical collision layers; i-frames per §12. |
| **M3** | Pools, death, recovery | `STATS.md`, `COMBAT_FORMULA.md` §16, `DEATH_PENALTY.md` | `life`/`essence` from the STATS formulas; **§16 regen**: 0 %/s `life` and 2.5 %/s `essence` in combat, 6 %/s and 10 %/s out, combat flag clearing 5 s after last damage; death applies the graduated `exp` penalty with the no-de-level clamp and respawns at bind. |
| **M4** | Kill → drop → equip | `DROPS.md`, `INVENTORY.md`, `ITEMS.md`, `ECONOMY.md` | Drop rolls run through the **one seeded RNG service**; drops obey ownership timers; the 3-tab inventory holds them; equipping recomputes derived stats. |
| **M5** | Exp, levels, skills | `LEVELING.md`, `SKILL_SYSTEM.md`, `JOBS.md`, `COMBO_SYSTEM.md` | `exp_to_next` matches the ratified curve exactly (`exp_to_next(1) = 108`); kills pay §3 exp; level-up grants points; a first-job skill casts, costs `essence`, respects its own cooldown with **no GCD**; rested `exp` (§4.1) multiplies kill exp only. |
| **M6** | Save / load | `PERSISTENCE.md` | Quit and relaunch restores level, exp, stats, inventory, equipment, position, quest flags, rested credit, and spec cooldown; `save_version` present from the first write (see §6). |
| **M7** | Second map + spawn + portals | `SPAWN.md`, `MAP_CONNECTIONS.md`, `MAP_INTERACTABLES.md` | Portal moves between two maps with correct arrival spawn; spawn density drives off `MapData` zones; off-screen-only respawn; monsters pooled, not instantiated in hot paths. |

**Slice complete** = M0–M7 running as one loop on Emberfoot Isle. Only then go wide (all maps, all
monsters, UI windows, quests, the social systems that are server-deferred anyway).

## 6. Known entry blockers

From `docs/OPEN_QUESTIONS_INDEX.md` (499 live questions, triaged). Almost none block
M0–M7 — the slice is deliberately routed around them — but these bite the moment you go wide:

- **Raid signature mechanics** (`10_systems/social/RAID.md`): four of five are not expressible with
  the current interactable set. Blocks raid stage content, not the slice.
- **Portal state conditions** (`15_maps_system/MAP_INTERACTABLES.md`): no `open_condition` param, so
  "locked until objective" lives in YAML comments the runtime cannot read. **Hits M7** if any
  authored portal depends on it — check before starting M7.
- **Disconnect grace 60 s vs 90 s** (RAID vs `70_integrations/ACCOUNTS_AUTH.md` §4.3): server-era,
  not slice-era.
- **`save_version` migration framework** (`PERSISTENCE.md` §8): **hits M6.** Every save written
  before the framework exists is a save it will have to migrate. Write the version field from the
  first save even if the migration code is a stub — that stub is cheaper than a format archaeology
  pass later.
- **Operational telemetry unowned** (`70_integrations/TELEMETRY_ANALYTICS.md`): backend-pass item.

## 7. Testing floor

Per the standards' GUT requirement, the slice ships with tests for exactly the things whose
breakage is silent: `CombatMath` against the §13 stat-budget checksums, the leveling curve against
`exp_to_next(1) = 108` and the ratified anchors, drop-roll distribution against `DROPS.md` §3,
status stacking, and content-load integrity (every ID in every content file resolves). Not a test
per function — a test per load-bearing number.

## Open Questions

- **Godot version pin.** The standards say "4.3+"; the coding pass should pin an exact minor
  version at M0 and record it here, since `4.3` → `4.7` changed animation and IK APIs the later art
  and animation work will touch. Owner: `30_engineering/ENGINEERING_STANDARDS.md` amendment channel.
- **Resolved (owner ruling 2026-07-25): GDScript only, no C#** — see §0, which also records the
  already-settled server side (Elixir/OTP + Phoenix, `70_integrations/BACKEND_ARCHITECTURE.md` §2)
  and the `CombatMath` cross-language consequence (§0.1).
- **`ENGINEERING_STANDARDS.md`'s "move server-side untouched" wording is inaccurate** now that the
  server stack is Elixir — `CombatMath` is ported against shared test vectors, not moved (§0.1).
  The rule it is protecting (one pure stateless home for the formula) is right and unchanged; only
  the word "untouched" misleads. That file is change-controlled (Law 5), so this is **flagged for
  its amendment channel**, not edited here.
- **Does a `player.schema.md` exist?** `40_assets/CHARACTER_COMPOSITING.md` flags this as open. M1
  needs *some* player data shape; if the answer is "no formal schema," the brief's §3 table stays at
  eight and player data lives in `GameState`. Flagged there, not decided here.
- **Where `.tres` artifacts live** (`data/` per the standards' structure) and whether they are
  gitignored is asserted in §2 as a first-pass; confirm at M0.
