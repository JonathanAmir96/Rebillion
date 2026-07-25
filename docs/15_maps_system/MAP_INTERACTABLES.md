# MAP_INTERACTABLES.md — Interactable Object Registry

References: 00_vision/GLOSSARY.md, 00_vision/PILLARS.md, docs/ID_REGISTRY.md, docs/VALIDATION.md,
docs/WORLD_PLAN.md, 10_systems/DEATH_PENALTY.md, 10_systems/HUD.md, 10_systems/PERSISTENCE.md,
10_systems/ECONOMY.md, 10_systems/SPAWN.md, 10_systems/STATS.md, 10_systems/COMBAT_FORMULA.md,
10_systems/DROPS.md, 10_systems/QUESTS.md, 15_maps_system/MAPS_SYSTEM.md,
15_maps_system/MAP_TRAVERSAL.md, 15_maps_system/MAP_LAYERS.md, 15_maps_system/MAP_CONNECTIONS.md,
40_assets/ART_BIBLE.yaml, 20_schemas/map.schema.md

Owner doc for the 10 interactable object **types** a map YAML may place, and each type's param
shape. Portal *rules* (which kinds connect which maps, spawn-point targeting, the coach network and
longship ride flow) are `15_maps_system/MAP_CONNECTIONS.md`'s; the climbing mechanic ropes/ladders invoke is
`15_maps_system/MAP_TRAVERSAL.md` §4; drop-table math and loot ownership windows are the future
`10_systems/DROPS.md`. This doc owns only the object shapes themselves.

## 1. Shared fields

Every interactable carries:

| Field | Meaning |
|---|---|
| `id` | Unique within the map, `snake_case` |
| `type` | One of the 10 types below |
| `rect` \| `position` | Tile-local placement (map schema, `20_schemas/map.schema.md`, the schema pass, fixes the exact shape) |
| `interact_prompt` | UI text on approach (`10_systems/HUD.md`); omitted for auto-triggered types (`loot_drop`, an `edge` portal) |

Collision layer: all types below sit on layer **9 (`interactable`)** except `loot_drop`, which
sits on layer **7 (`pickups`)** — the canonical distinction is that layer 9 objects require a
deliberate "use" action (a prompt + input) while layer 7 objects auto-collect on touch
(`15_maps_system/MAP_LAYERS.md` §2.1 owns the enum itself).

## 2. `portal`

Kinds: `edge`, `door`, `coach`, `longship`. Full connection semantics, spawn-point law, the coach
network rule, and the longship ride flow are `15_maps_system/MAP_CONNECTIONS.md`'s (§§1–3, §8); this
doc owns only the object's params. Any kind may additionally carry the optional `level_gate`
property (`15_maps_system/MAP_CONNECTIONS.md` §9).

| Param | Type | Notes |
|---|---|---|
| `kind` | enum | `edge` \| `door` \| `coach` \| `longship` |
| `target_map` | `map_NNN` | Fixed for `edge`/`door`; for `coach`, resolved at use-time from the Coachworks destination menu (all Harthmoor stations, `15_maps_system/MAP_CONNECTIONS.md` §3) rather than a single fixed value; for `longship`, the boarding portal targets its route's deck map and the deck arrival portal targets the destination pier (`15_maps_system/MAP_CONNECTIONS.md` §8) |
| `target_spawn` | spawn name | Naming law in `15_maps_system/MAP_CONNECTIONS.md` §2 — `coach_stop` for coach arrivals; `longship_deck` (boarding) / `longship_dock` (arrival) for longship |
| `level_gate` | int | Optional; minimum character `level` to pass. Absent = no gate (the default, every arc-1 portal). Applies uniformly across kinds (`15_maps_system/MAP_CONNECTIONS.md` §9) |
| `open_condition` | enum | Optional; a **runtime state** the character or their party must satisfy for the portal to open. Absent = `always` (the default, every ordinary portal). See §2.1 |
| `route_id` | route ref | `longship` only — the route this portal serves; route identity + endpoint maps owned by `docs/WORLD_PLAN.md`'s arc-2 edge table (`15_maps_system/MAP_CONNECTIONS.md` §8.2) |
| `fare_ref` | fare-row ref | `longship` only — hook to the route's `10_systems/ECONOMY.md` §7.2 fare row, charged at boarding (`15_maps_system/MAP_CONNECTIONS.md` §8.1) |
| `cadence_s` | float | `longship` only — real-time interval between departures; default `15_maps_system/MAP_CONNECTIONS.md` §8.3 |
| `sail_duration_s` | float | `longship` only — real-time deck-ride length; default `15_maps_system/MAP_CONNECTIONS.md` §8.3 |
| `dead_end` | bool | `docs/VALIDATION.md` §5 — true if no reverse portal exists on the destination |

### 2.1 `open_condition` — state gates

`level_gate` compares one number against one number. Every *other* conditional door in the design
had no way to say what it meant, so the rule lived in a YAML comment that neither the validator nor
the runtime can read: the raid herald doors, all five bonus rooms, and every "stage exit locked
until the objective completes". `10_systems/social/RAID.md` §8 asserted the bonus rooms "ship
unreachable" while the authored portals were ordinary open doors off public arenas, and
`docs/VALIDATION.md` §5's world-graph pass certified them as correct.

One optional param closes all three. Values:

| Value | Opens when | Used by |
|---|---|---|
| `always` | Always (the default when the param is absent) | every ordinary portal |
| `party_raid_entry` | The character's party holds a live raid claim for this map's raid, taken through its herald | the three herald doors into a stage chain (`10_systems/social/RAID.md` §3) |
| `stage_objective_complete` | This map's stage objective has completed in the current instance | every stage-exit portal (`10_systems/social/RAID.md` §4) |
| `raid_finale_cleared` | The finale boss died in the current instance, on a raid entry (never an open-arena kill) | the five bonus-room doors (`10_systems/social/RAID.md` §6.E) |

Rules. The condition is evaluated **server-side** at use-time and is never client-asserted
(`70_integrations/NETWORK_PROTOCOL.md`'s intent-not-outcome law). A portal whose condition is unmet
is **visible but refuses**, with a reason string — no invisible walls (P1); the destination is not
disclosed. Conditions are **instance-scoped**: they read the state of the instance the character is
standing in, so the same authored portal is shut in the open-world copy of a map and open inside a
raid instance, which is exactly the `raid_orrery` case where stage maps are shared open dungeons.
A non-`always` value on a portal whose destination is not an instanced map is an authoring error.

The vocabulary is deliberately closed and small: these are the three conditions the authored world
actually needs. A fourth is a change here, never an ad-hoc string in content.

- `edge` — a screen-edge walk-off transition (most field/dungeon chain links and all the cross-
  region walk edges, `docs/WORLD_PLAN.md`); visually seamless, no prompt.
- `door` — an explicit approach-and-interact threshold (town↔interior, every arena's entry gate,
  `15_maps_system/MAPS_SYSTEM.md` §8; also the Harborwind Ferry crossing and the Deepway,
  `15_maps_system/MAP_CONNECTIONS.md` §9.1 — the latter carries `level_gate: 40`).
- `coach` — the paid Harthmoor Coachworks town↔town transit itself, always paired with a
  `coach_station` (§9) on the same map; the station opens the destination menu and charges the fare
  (`15_maps_system/MAP_CONNECTIONS.md` §3).
- `longship` — the paid **scheduled** arc-2 inter-island transit. Boarding is mediated by a
  `pier_officer` NPC (`20_schemas/npc.schema.md`) standing at the origin pier, co-located with the
  boarding portal: the officer takes the `fare_ref` fare and admits the player, who rides the deck
  map for `sail_duration_s` before the arrival portal delivers them to the destination pier's
  `longship_dock` (full flow `15_maps_system/MAP_CONNECTIONS.md` §8). No dedicated boarding
  *interactable object* exists — the NPC is the boarding gate — so this doc's type count stays at 10.
- Visual identity for all portal kinds is `40_assets/ART_BIBLE.yaml`'s.

## 3. `rope` / `ladder`

Mechanically identical placements of the single climbing state
(`15_maps_system/MAP_TRAVERSAL.md` §4) — the only difference is which visual asset renders on the
`climbable` (layer 8) shape.

| Param | Type | Notes |
|---|---|---|
| `rect` | tiles | Defines the climbable region's extent |
| `orientation` | enum | `vertical` (both types are vertical-only; no horizontal climbable shape) |
| `visual` | `rope` \| `ladder` | Selects the art asset only — no mechanical difference |

## 4. `reactor`

A breakable/harvest node (ore vein, crystal cluster, herb patch) distinct from a monster — it has
no `mob_NNN` ID and does not use `10_systems/SPAWN.md`'s zone spawner.

| Param | Type | Notes |
|---|---|---|
| `drop_table_ref` | id | References an entry under `50_content/drop_tables/` (`docs/VALIDATION.md` §2), same mechanism monster drops use |
| `respawn_timer_s` | float | Default **60 s**; independent per-instance timer, not `10_systems/SPAWN.md`'s mob timers |
| `harvest_prompt` | string | e.g. "Mine," "Gather" — flavor for the interact prompt |

On harvest, the reactor becomes depleted (non-interactable, visually changed) and spawns a
`loot_drop` (§5) at its position; it re-arms after `respawn_timer_s`.

## 5. `loot_drop`

The physical item entity spawned by a monster death or a `reactor` harvest. Layer **7
(`pickups`)** — auto-collected on `player_body` overlap, no interact prompt.

| Param | Type | Notes |
|---|---|---|
| `item_ref` | `item_equip_*` \| `item_use_*` \| `item_etc_*` | `docs/ID_REGISTRY.md` |
| `rarity` | GLOSSARY rarity token | Drives the tint ramp, `40_assets/ART_BIBLE.yaml` `rarity_code` |
| `owner_window` | — | Temporary kill/harvest-credit ownership before it becomes free-for-all; exact duration and party-sharing rule is the future `10_systems/DROPS.md`'s, not fixed here |

**Bounce-settle behavior** (this doc's own mechanic): on spawn, the drop pops with a small random
impulse — **0.5–1.5 tiles** horizontal (random direction) and a **0.5-tile** upward hop — falls
under `15_maps_system/MAP_TRAVERSAL.md` §1's standard gravity, lands on the nearest solid surface
below (layer 1/2 collision), and settles motionless, ready to collect.

## 6. `sign` / `lore_marker`

Pure flavor, no gameplay effect.

| Param | Type | Notes |
|---|---|---|
| `text` | string | ≤2 sentences (matches `docs/VALIDATION.md`'s proposed flavor-text lint, its Open Questions) |
| `interact_prompt` | string | e.g. "Read" |

## 7. `inn_bed`

Sets the character's bind point and rests.

| Param | Type | Notes |
|---|---|---|
| `id` | — | One per inn interior |

On interact: (a) sets the character's bind point to this map's town
(`10_systems/DEATH_PENALTY.md` §4 — rebind cost/cooldown is that doc's open question, not this
one's); (b) fully restores `life` and `essence` to max, instantly. (b) is this doc's own definition
of the bed's "rest" action — it does **not** resolve `10_systems/STATS.md`/
`10_systems/COMBAT_FORMULA.md`'s broader open question about ambient out-of-combat regeneration
elsewhere on the map, which remains separately unowned.

## 8. `storage_chest`

The account/character bank UI hook. Server-flagged: contents are persistent, account-critical
state, so all reads/writes are server-authoritative (`10_systems/PERSISTENCE.md`, P6) even though
the solo client may cache a local advisory copy — the client only opens the UI
(`10_systems/HUD.md`); it never resolves storage state itself.

| Param | Type | Notes |
|---|---|---|
| `scope` | enum | `character` \| `account` — which storage pool it opens; owner call is `10_systems/ECONOMY.md`/`10_systems/PERSISTENCE.md`, not fixed here |

## 9. `coach_station`

The physical Harthmoor Coachworks station a player interacts with to open the destination menu and
pay the ride. Full network semantics are `15_maps_system/MAP_CONNECTIONS.md` §3 and the `shards`
fares are `10_systems/ECONOMY.md` §7.1; this doc defines only the object. A `coach_station` is
always co-located with exactly one `portal(kind: coach)` (§2) on the same map — interacting with the
station opens the destination menu (`10_systems/HUD.md`) and, on selecting a destination and paying
the ring-distance fare, triggers that portal to the chosen station's `coach_stop` spawn. There is no
per-character unlock set — every station is always available (paid per ride). The one free novice
pilgrimage ride is granted by the `coach_clerk` NPC (`20_schemas/npc.schema.md`), not the object.

| Param | Type | Notes |
|---|---|---|
| `id` | — | One per coach-station map |

## 10. `quest_object`

A quest-flag-gated variant of `reactor` (§4) — same harvest/respawn shape, plus a visibility/
interactability gate.

| Param | Type | Notes |
|---|---|---|
| `drop_table_ref` | id | As §4 |
| `respawn_timer_s` | float | As §4 |
| `required_quest_flag` | quest stage ref | Object is invisible/non-interactable unless the owning character's quest state satisfies this; exact quest-state vocabulary is the future `10_systems/QUESTS.md`'s, not fixed here |

## Open Questions

- **None.** Every entry below is a landed ruling, kept for provenance; new unknowns are
  appended here per CLAUDE.md Law 4.
- **Resolved — `open_condition` is one optional portal param with a typed ref** (§2.1).
  Modeled on §10's `required_quest_flag`, absent = open, so every existing portal is unchanged
  and nothing is re-minted. It replaced three rules that lived in YAML comments — the five
  bonus-room doors, the herald door, and every stage exit — none of which
  `tools/validate.py` or the runtime could read. All 21 raid doors were ordinary walk-ins
  until it landed. One field, not a per-source split: three ref types with one grammar is one
  validator check, and a `locked_portal` kind would have duplicated every portal param for one
  flag.
- **Resolved — `reactor`/`quest_object` drops reuse the existing pool space.** No
  `reactor_drop_NNN` prefix: a harvest table and a kill table are the same shape rolled by the
  same code, and a second ID family would need its own range, its own validator branch and its
  own registry block to express nothing new.
- **Resolved — `owner_window` is 60 s, and harvest credit is per-harvester.**
  `10_systems/DROPS.md` §7 defines *kill* credit and never covered harvesting, which left the
  ownership question circular between the two docs. Ruling: the character who completes the
  harvest is the sole eligible recipient — a `reactor` is not a kill, has no damage tags, and
  pays one roll to one player. Party members do **not** each receive a copy; that reading would
  have multiplied the raid bonus-room faucet by party size
  (`10_systems/social/RAID.md` §6.E).
- **Resolved — `required_quest_flag` grammar is `quest_NNN.step_<n>`**
  (`20_schemas/map.schema.md`), a 1-based index into the referenced quest's own `steps` list,
  validated as a cross-file reference.
- **Resolved — `storage_chest` `scope` is per-character.** Matching
  `10_systems/PERSISTENCE.md`'s per-character posture and `10_systems/INVENTORY.md` §7's
  item-only bank. An account-wide vault is a later opt-in addition, not a launch item.
- **Resolved — 60 s default `respawn_timer_s` stands, per-node overridable.** The default is
  this doc's; a region that needs a different cadence authors it on the node rather than
  changing the default for everything.
- **Resolved — placement typing is `20_schemas/map.schema.md`'s.** This doc names which shape
  each type conceptually needs (`rect` for zones, `position` for point objects); the schema
  types it. Correctly not duplicated.
