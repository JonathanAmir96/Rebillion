# MAP_CONNECTIONS.md — Portal Rules, Spawn Naming & the World Graph

References: 00_vision/GLOSSARY.md, 00_vision/PILLARS.md, docs/WORLD_PLAN.md, docs/VALIDATION.md,
docs/ID_REGISTRY.md, 10_systems/DEATH_PENALTY.md, 10_systems/COMBAT_FORMULA.md,
10_systems/LEVELING.md, 10_systems/PERSISTENCE.md, 10_systems/ECONOMY.md, 10_systems/social/RAID.md,
10_systems/HUD.md, 15_maps_system/MAPS_SYSTEM.md, 15_maps_system/MAP_INTERACTABLES.md

Owner doc for the **rules** portals, spawns, and the transport network follow between maps.
`docs/WORLD_PLAN.md`'s "Cross-region walk edges," "Harthmoor Coachworks," and arc-2 longship
tables are the sole authoritative source for *which* `map_NNN` pairs connect — they are cited,
never reproduced, here. This doc formalizes the spawn-naming convention `docs/WORLD_PLAN.md`
previews, the paid coach-network rule, death-return routing, `dead_end` marking, the
region-progression gate policy, the arc-2 longship and `level_gate` primitives (§§8–9), and
records the retirement of the old terminus drop chutes (§7). Portal object params are
`15_maps_system/MAP_INTERACTABLES.md` §2's; this doc owns only the rules governing them.

## Transport taxonomy

Every way a character moves between maps, and where each mode is owned. The kinds are fixed by two
axes — **paid vs free** and **instant vs scheduled**:

| Mode | Cost / timing | Scope | Rules / fare owner |
|---|---|---|---|
| **Walk edges** (`edge` portals) | free · instant | intra-region + the authorized cross-region walk edges (`docs/WORLD_PLAN.md` edge tables; §7) | this doc §§1–2, §5 |
| **Coach** (Harthmoor Coachworks) | paid · **instant** | Harthmoor town↔town network | `docs/WORLD_PLAN.md` (Coachworks); fares `10_systems/ECONOMY.md` §7.1 |
| **Harborwind Ferry** | paid · **instant** | Emberfoot ↔ Harthmoor island crossing (`map_015`) | `docs/WORLD_PLAN.md`; fare `10_systems/ECONOMY.md` §7.1 |
| **Longship** | paid · **scheduled** | arc-2 inter-island network (Harthmoor pier ↔ new islands; `docs/WORLD_PLAN.md` arc-2 edge table) | this doc **§8**; fares `10_systems/ECONOMY.md` §7.2 |
| **Millbrook Return Scroll** (`item_use_0013`) | consumable item | escape to bound home town | `10_systems/ITEMS.md`; price `10_systems/ECONOMY.md` §4.1 |

The contrast that fixes the kinds: coaches and the ferry are **paid but instant**; the longship is
**paid and scheduled** — a real-time deck ride (§8). The ferry stays instant at launch (its
scheduled-sailing idea remains `docs/WORLD_PLAN.md`'s existing Open Question, untouched here).

## 1. Portal kind semantics between regions

The four portal kinds are `edge` · `door` · `coach` · `longship`; any kind may additionally carry
the optional `level_gate` property (§9) — that is a per-portal property, not a kind of its own.

| Kind | Typical use | Region span |
|---|---|---|
| `edge` | Most field/dungeon chain links; the cross-region walk edges (`docs/WORLD_PLAN.md`) | Usually intra-region; cross-region only for the edges `docs/WORLD_PLAN.md`'s tables list (§7) |
| `door` | Town↔interior; every arena's entry gate (`15_maps_system/MAPS_SYSTEM.md` §8); the Harborwind Ferry crossing (`map_015`) and the Deepway (§9.1) | Same-region for town↔interior and arena gates; the ferry and the Deepway are the authored cross-region door cases |
| `coach` | The paid Harthmoor Coachworks town↔town network (`docs/WORLD_PLAN.md` "Harthmoor Coachworks") | Cross-region within the Harthmoor ring — that is its purpose |
| `longship` | Paid **scheduled** arc-2 inter-island transport: pier→deck boarding portal and deck→destination-pier arrival portal (§8) | Cross-island (arc-2 island network) |

## 2. Spawn-point naming law

Formalizes the convention `docs/WORLD_PLAN.md`'s "Spawn-point convention" paragraph previews.
Three tokens are **reserved**; a map may also author additional freely-named spawns (e.g. a
multi-entrance dungeon's `upper_west`) as long as they never collide with the reserved set.

| Spawn name | Required on | Meaning |
|---|---|---|
| `main` | Every map, exactly one | Default arrival point — direct teleport, quest-start, and the fallback target for any portal that doesn't name another spawn |
| `from_<origin_slug>` | Every map that is the destination of an `edge` portal crossing a region boundary | `<origin_slug>` is the origin **region**'s GLOSSARY slug (not a per-map slug — maps have none). An intra-region `edge` targets plain `main` unless the destination map has multiple distinct entrances needing disambiguation |
| `coach_stop` | Every map with a `coach_station` (`15_maps_system/MAP_INTERACTABLES.md` §9) | The fixed arrival point for all Harthmoor Coachworks transits; exactly one per coach-station map (`docs/00_vision/GLOSSARY.md` Transport token) |
| `from_ferry` | Every map that is a Harborwind Ferry `door` destination (`map_001`, `map_017`; boarding lands on the deck's `main`) | The ferry-arrival spawn `docs/WORLD_PLAN.md`'s spawn-point convention names; GLOSSARY Transport token |

Each of `docs/WORLD_PLAN.md`'s 8 bidirectional arc-1 cross-region walk edges produces exactly two
`from_<origin_slug>` spawns (one per endpoint, each named for the *other* side's region) — e.g.
the Millbrook↔Verdant edge gives Verdant's endpoint a `from_millbrook` spawn and Millbrook's
endpoint a `from_verdant` spawn. (Arc-2's Deepway and longship crossings use their own reserved
transport spawns — `from_deepway`, `longship_deck`/`longship_dock` — per `docs/WORLD_PLAN.md`'s
arc-2 spawn convention and §8.)

**Longship transport spawns:** §8 reserves two further transport-network spawns following
this same law — `longship_deck` (the boarding point on every longship deck map) and
`longship_dock` (the arrival point on every longship destination pier) — analogous to
`docs/WORLD_PLAN.md`'s existing `coach_stop` / `from_ferry` transport spawns. They are proposed as
`docs/00_vision/GLOSSARY.md` Transport tokens alongside `coach_stop`.

## 3. Coach network — the Harthmoor Coachworks

**The ring is walked; the coach is the paid shortcut, never a free warp** (P3: travel is a
low-friction loop, but low-friction is not free). The rules live here; the concrete stations and
their edges are `docs/WORLD_PLAN.md`'s ("Harthmoor Coachworks"), cited never restated; the `shards`
fares are `10_systems/ECONOMY.md` §7.1's.

- **Stations, always open.** A `coach_station` (`15_maps_system/MAP_INTERACTABLES.md` §9) sits in
  each Harthmoor ring town `docs/WORLD_PLAN.md` names. Every station is available to every character
  from creation — there is **no per-character unlock, no unlock set, and no cooldown** (the
  free-forever unlock model this section once carried is retired with the token it belonged to).
- **Fare, paid every ride.** Interacting with a `coach_station` opens a destination menu
  (`10_systems/HUD.md`) of the other stations; selecting one charges the `shards` fare
  (`10_systems/ECONOMY.md` §7.1, scaling with ring distance) and triggers the co-located
  `portal(kind: coach)` (`15_maps_system/MAP_INTERACTABLES.md` §2) to that station's `coach_stop`
  spawn. The fare is charged **at selection**; an aborted or unaffordable choice moves no one and
  costs nothing.
- **One free novice pilgrimage.** The Rosen Harbor coach gives each character exactly one free ride
  to their job-line instructor's town (`docs/WORLD_PLAN.md`'s advancement pilgrimage) — a one-time,
  per-character, server-authoritative flag (`10_systems/PERSISTENCE.md`). Every ride after that pays
  the §7.1 fare.
- **No free warps otherwise.** Emberfoot Isle has no coach — its island crossing is the paid
  Harborwind Ferry (§1) — and the Millbrook Return Scroll (`item_use_0013`) remains the only
  item-based escape home (`10_systems/ITEMS.md`). Nothing on the map graph teleports for free.

## 4. Death-return routing

`10_systems/DEATH_PENALTY.md` owns death **policy**: §4 the bind mechanic and the respawn
destination (a bound town's `main` spawn), and §5.3 the in-raid death/Release rule, consumed
unchanged by `10_systems/social/RAID.md` §5. Neither is restated here. This doc owns only the *world-graph* consequence — where a respawned or
released character lands, and how it travels back — and fixes one rule: **the route back to the
frontier is ordinary travel, never a death-only path.**

- **Standard respawn.** A defeated character lands at its bound town's `main`
  (`10_systems/DEATH_PENALTY.md` §4) and reaches the frontier exactly as anyone does: walking the
  ring, paying a coach (§3) where the bound town carries a Coachworks station, taking the ferry (§1)
  or an arc-2 longship (§8), or spending a Millbrook Return Scroll. **Death grants no free,
  discounted, or special-cased transit** — the paid modes cost precisely what they cost in life (the
  old free-warp-home routing is gone with the retired free-warp model it belonged to). There is no world-graph
  guarantee a bound town even has a coach station: a character bound outside the Harthmoor ring
  (e.g. Emberfoot Village) simply walks, ferries, or scrolls back, uncharged for having died.
- **Raid release.** Death, Release, and walk-back re-entry inside a `raid_*` instance are
  `10_systems/social/RAID.md` §5's, which consumes `10_systems/DEATH_PENALTY.md` §5.3 unchanged; a
  full wipe dissolves the instance and a fresh entry starts from the raid herald (`RAID.md` §3/§5).
  Nothing about a raid death is a world-graph special case, so nothing more is stated here (see
  Open Questions on §5.3's own stale map refs).

## 5. `dead_end` marking

Per `docs/VALIDATION.md` §5: any portal with **no matching reverse portal** on its destination map
must carry `dead_end: true`, authored on the portal that *leads into* the one-way transition (not
on the destination side). This is a validator-exemption flag only — it tells the world-graph
checker "do not require a reverse portal here" — not a required visible UI marker, though a map UI
may optionally surface it (`10_systems/HUD.md`'s call, not specified here). Ordinary `edge`/`door`/
`coach` portals, which always pair with a reverse, are never marked `dead_end`.

## 6. Region-progression gate policy: none

**Decision: no authored region-to-region progression gate exists anywhere in the arc-1 portal
system** — no level lock, quest-flag lock, or item-key lock on any region boundary (contrast with
an optional *per-arena* quest-flag gate, `15_maps_system/MAPS_SYSTEM.md` §8, a narrower, different
concern). A Lv 1 character can walk into a Lv 90 region; nothing here stops them. The only gate is
the emergent difficulty curve: `10_systems/COMBAT_FORMULA.md` §9's level-difference dampener makes
a badly under-level fight genuinely hard well before it's mechanically blocked, reinforced by
`10_systems/LEVELING.md`'s exp curve (which consumes that same §9 table) cratering reward for
over-level kills, and `docs/WORLD_PLAN.md`'s world-graph spine naturally lands a region-by-region
player roughly in-band anyway. This is deliberate (P2 — no trap walls, only a hard-but-not-
impossible curve) and matches §3's coach network, which also never gates on `level`.

**Scope note:** the "none" policy above describes the **arc-1 Harthmoor ring**, where no boundary
is gated and every portal is ungated. Arc-2 introduces exactly one deliberate exception *primitive* —
the `level_gate` portal property (§9), debuting on the Deepway (Lv 40+). It is a **visible,
signposted** requirement (the player sees the door and the level it wants), not a hidden trap wall,
so it honors the same P2 intent this section serves; it gates a single authored arc-1→arc-2
threshold, not the emergent region curve, which §6 still governs everywhere else.

## 7. The authorized cross-region edge set — drop chutes retired

**The complete authorized cross-region connection set is exactly `docs/WORLD_PLAN.md`'s edge
tables**: the arc-1 "Cross-region walk edges" table plus the arc-2 edge table (the Deepway door
chain and the longship links, §§8–9). This doc adds no edges of its own; `docs/VALIDATION.md` §5's
"must match `docs/WORLD_PLAN.md`'s edge table exactly" reads literally.

An earlier revision of this section authored two extra one-way "terminus drop chutes"
(`map_108`→`map_073` and `map_144`→`map_109`, answering a since-superseded `docs/WORLD_PLAN.md`
open question about walk-chain termini). **Both are retired.** They are geographically impossible
in the current world: "Frostpeak" is now the Arc-2 *island* R9 (`map_201`–`map_244`, reached by
Deepway/longship, not a walk chain), Clockwork's arena is `map_200`, and the four chute-endpoint
IDs all sit inside mid-ring arc-1 blocks (Tidewatch/Gloomwood/Ashfall per `docs/ID_REGISTRY.md`)
where no terminus arena exists. The termini that remain (Sunken Depths; Clockwork as the ring's
deep heart) are deliberate, served by the Millbrook Return Scroll and ordinary travel; a future
cross-arc shortcut, if any, lands via `docs/WORLD_PLAN.md`'s reserved boss-connectivity hook using
§9's `level_gate` primitive — not by reviving chutes here.

## 8. `longship` — paid scheduled island transport

The arc-2 inter-island network, and the taxonomy's only **scheduled** mode. Unlike the ferry (paid,
instant) and coaches (paid, instant), a longship is a real-time deck ride on a fixed cadence
(MapleStory-ferry-style). Routes at launch connect the Harthmoor pier at **Tidewatch Port**
(`map_071`) to each new-island port, plus inter-island routes; the concrete `route_id` set and its
endpoint maps live in `docs/WORLD_PLAN.md`'s arc-2 edge table (cited, never restated). Fares are
`10_systems/ECONOMY.md` §7.2.

### 8.1 Ride flow
1. **Pay & board.** A **pier officer** NPC on the origin pier takes the route fare (`10_systems/ECONOMY.md`
   §7.2 — charged *at this step*, not before); the co-located `portal(kind: longship)` then admits
   the player to the route's **deck map**, landing on spawn `longship_deck`.
2. **Deck.** The deck is a combat-free `interior` map (`docs/00_vision/GLOSSARY.md` map type).
   Players may walk, chat, and emote and share the deck for the sailing; **no combat at launch**
   (mid-sail ambush/boarding event deferred — Open Questions).
3. **Depart & sail.** The ship departs on its fixed cadence and sails for `sail_duration_s` of
   real time.
4. **Arrive.** At sail end the arrival portal opens and delivers each passenger to the destination
   pier's `longship_dock` spawn.

### 8.2 `longship` portal fields (design granularity)
Extends the `portal` object — `15_maps_system/MAP_INTERACTABLES.md` §2 owns the concrete param
shape (its kind enum + field table must add these, flagged in Open Questions); this doc owns the
rules and names the fields the kind needs:

| Field | Meaning |
|---|---|
| `kind: longship` | Selects the scheduled-ride behavior of this section |
| `route_id` | The route this portal serves; identity + endpoint maps owned by `docs/WORLD_PLAN.md` arc-2 edge table |
| `fare_ref` | Hook to the route's `10_systems/ECONOMY.md` §7.2 fare row (charged at boarding, §8.1) |
| `cadence_s` | Real-time interval between departures (default §8.3) |
| `sail_duration_s` | Real-time deck-ride length (default §8.3) |
| `target_map` / `target_spawn` | Boarding portal → deck map / `longship_deck`; deck arrival portal → destination pier / `longship_dock` |

### 8.3 Cadence, sail time & edge cases (defaults — tuning flagged)
- **Cadence:** one departure every `cadence_s` = **120 s**, the boarding portal open for the final
  **30 s** before each departure and closed during the sail. The pier officer / boarding portal
  surfaces a "next departure in N s" status (`10_systems/HUD.md` hook).
- **Sail time:** `sail_duration_s` = **150 s** (2.5 min) default; a per-route override up to
  ~**180 s** is allowed for longer inter-island crossings (producer range 120–180 s).
- **Miss departure:** **no fare is lost** — the fare is charged only at boarding (§8.1). The player
  simply waits on the pier for the next boarding window (≤ `cadence_s`).
- **Log out / disconnect mid-sail:** the crossing is **committed at boarding** (fare already
  spent), so the default is player-favorable — on next login the character arrives at the
  destination pier's `longship_dock`, exactly as if the sail had completed. No `shards` are ever
  spent for a crossing that lands nowhere. (Tuning flag: a "return to origin + refund" model is the
  alternative; destination-arrival is chosen as the low-feel-bad default — Open Questions.)
- **Spawns:** `longship_deck` (deck boarding) and `longship_dock` (destination-pier arrival) are
  reserved per §2.

### 8.4 Steerage — nobody is stranded by a fare

A character with `shards` below the fare and **no ungated free route** to their bound region is
granted a free **steerage passage** on the next scheduled sailing to the nearest port that restores
one. It is not a discount and not a choice: it appears only when the alternative is a character
that cannot move.

Without it the far isles are a one-way trip, by the composition of four rules that are each
individually fine. `10_systems/ECONOMY.md` §7.2 waives the **first** crossing after the Lv 40
advancement, so a character arrives at Voidshore with 0 `shards`. `docs/WORLD_PLAN.md`'s arc-2 edge
table gives Voidshore **only** longship edges — the one free route, the Deepway, lands on Frostpeak.
The return leg is *ungated* but not free (§8.2's fare row). And resting at the arrival inn — the
obvious thing to do on arrival — silently rebinds them there
(`15_maps_system/MAP_INTERACTABLES.md` §7), so death now respawns them on the isle too. Local mobs
are Lv 66–80 against a Lv 40 character, whom `10_systems/COMBAT_FORMULA.md` §9's dampener puts at
×0.20 outgoing and ×1.00 incoming, so farming the fare is not a recovery path. The character is
finished, and no GM unstick tool exists anywhere in this tree.

This mirrors §7.2's own free-first-crossing precedent: the fare is a sink on *travel*, never a lock
on *play*. `10_systems/ITEMS.md`'s `item_use_0013` recall scroll (`10_systems/SKILL_EFFECTS.md`
§7.5) is the ordinary answer and this is the floor beneath it, for the character who has neither
scroll nor fare.

### 8.5 Server authority, no combat
The sail is server-authoritative (`10_systems/PERSISTENCE.md`, matching the solo-with-server-boundary
build): departure timing, in-transit state, and arrival placement resolve server-side. The deck
carries no monster spawns and no `10_systems/SPAWN.md` zones at launch — it is a social interlude,
not a combat map.

## 9. Level-gated portals (`level_gate`)

A portal may carry an optional integer property **`level_gate: N`** — the minimum character `level`
required to pass. It extends the `portal` field model (`15_maps_system/MAP_INTERACTABLES.md` §2)
uniformly across kinds (`edge` / `door` / `longship` / …); **absent = no gate**, which is the
default and the state of every arc-1 portal (§6).

**UX rule:** a `level_gate` portal is **visible and approachable** — never hidden. On an attempt to
pass with `level` < N, the transition is refused (no teleport occurs) and a message hook fires
(`10_systems/HUD.md`, e.g. *"The Deepway is sealed to you — return at Lv N."*). At `level` ≥ N it
behaves exactly as its underlying kind. This is a **soft, signposted** gate (P2 — the player sees
the door and the requirement, no invisible trap wall), and is the single deliberate exception to
§6's no-region-gate policy.

### 9.1 Debut: the Deepway (Lv 40+)
The property's first use is the **Deepway** in Cindershelf (`map_125`): a `door` into an underground
passage (`map_201`–`map_203`) surfacing at the Frostpeak port (`map_204`) — the walking route into
arc-2. The Deepway door carries `level_gate: 40`. The passage's concrete map IDs, its internal
edges, and the Frostpeak-side allocation are owned by `docs/WORLD_PLAN.md`'s arc-2 revision and
`docs/ID_REGISTRY.md`'s arc-2 block (cited, not minted here). Being a two-way walking `door` into
new content, it needs no `dead_end` marking (a reverse door returns from `map_201` to `map_125`).

### 9.2 Gates are per-portal-side — backtracking is never gated
A `level_gate` sits on **one portal**, i.e. one direction of a crossing; the reverse portal
carries no gate unless separately authored. Standing rule (owner directive, WORLD_PLAN
"Backtracking law"): progression gates guard **entry into higher content only** — returning
to earlier islands/regions is always ungated, at any level. Future cross-arc shortcuts
(WORLD_PLAN's reserved boss-connectivity hook: high-level boss access placed inside
low-level islands) reuse exactly this primitive — an additive gated portal on an existing
map, no new mechanism.

## Map-level edge table

Authored by the content-pass world-graph reconciler after every map in the set (`docs/WORLD_PLAN.md`) exists.

## Open Questions

- **None.** Every entry below is a landed ruling, kept for provenance; new unknowns are
  appended here per CLAUDE.md Law 4.
- **Resolved — drop chutes are retired, and the content residue is stripped.** §7's former
  terminus chutes (`map_108`→`map_073`, `map_144`→`map_109`) are gone and
  `docs/VALIDATION.md` §5 reads literally again with no rider. `50_content/maps/map_109.yaml`'s
  stale `from_clockwork` chute-arrival spawn is the last residue and is removed with the
  world-graph reconciliation.
- **Resolved — extra spawn names on multi-entrance maps stay freely authored.** The authored
  corpus has produced no collision or ambiguity across 333 maps; a naming convention imposed
  now would rename working content to prevent a problem that has not appeared. `tools/validate.py`
  already fails an unresolved spawn reference, which is the failure that actually matters.
- **Resolved — a `dead_end` portal is flagged in the UI before the player commits.**
  `10_systems/HUD.md` owns the treatment (a one-way marker on the portal prompt). P1's
  "a player who dies should know why" extends to "a player should know a door is one-way
  before walking through it".
- **Resolved — the coach reconciliation is complete.** §§1–4 describe the **paid** Harthmoor
  Coachworks throughout (fares `10_systems/ECONOMY.md` §7.1), with no unlock set and §4 death
  routing derived from ordinary travel. The retired free-warp mechanism is gone tree-wide.
- **Resolved — `longship_dock` / `longship_deck` are the spawn convention**, matching §2/§8
  and `docs/WORLD_PLAN.md`'s arc-2 table.
- **Resolved — the coach/longship tokens are promoted** (`00_vision/GLOSSARY.md`):
  `coach_station`, `coach_clerk`, `pier_officer`, the `coach`/`longship` services, and the
  `longship_deck`/`longship_dock` spawns.
- **Resolved — §7's arc-2 geography debt is closed** by the chute retirement; the authorized
  edge set is `docs/WORLD_PLAN.md`'s tables alone.
- **Resolved — a mid-sail logout arrives at the destination on relog.** The fare is honored and
  the sail completes; return-to-origin-plus-refund makes a disconnect cost the player time for
  nothing and needs a refund path in the ledger for a case that is pure feel-bad.
- **Resolved — `cadence_s` 120 s and `sail_duration_s` 150 s (per-route up to 180 s) stand.**
  They are this doc's values, sized to the 2–3 min crossing the design asks for; playtest tunes
  wait-time tolerance against them.
- **Resolved — no mid-sail ambush; the deck stays combat-free.** Permanently, not deferred:
  combat on the deck needs `10_systems/SPAWN.md` deck zones, a defeat/return rule and a
  reachability story for a map that moves — real system surface for a flavor beat. The deck is
  a 2–3 minute social space, which is its job (P3).
- **Resolved — the `level_gate` param is registered.** `15_maps_system/MAP_INTERACTABLES.md`
  §2's portal enum and param table carry `coach`/`longship`, `level_gate`, and the longship
  `route_id`/`fare_ref`/`cadence_s`/`sail_duration_s`; `20_schemas/map.schema.md` mirrors them.
- **Resolved — the Deepway's Lv 40 gate is the only `level_gate` in arc 2.** Arcane Reach and
  Voidshore ports carry none: the longship network is paid and the monster gradient already
  teaches level fit (WORLD_PLAN's gradient law), so a second hard gate would block the
  exploration P3 is built on. One gate, at the one seam where the arc changes.
- **Resolved — the arc-2 map/slug references are live.** `map_201`–`map_204` and the
  `frostpeak` / `arcane_reach` / `voidshore` region slugs are authored content in
  `docs/ID_REGISTRY.md` and valid in `00_vision/GLOSSARY.md`; they are no longer forward
  references.
