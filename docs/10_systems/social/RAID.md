# RAID.md — Raid System (Instanced Co-op Runs)

References: 00_vision/GLOSSARY.md, 00_vision/PILLARS.md, 00_vision/SCOPE.md,
10_systems/LEVELING.md, 10_systems/COMBAT_FORMULA.md, 10_systems/DROPS.md, 10_systems/ITEMS.md,
10_systems/QUESTS.md, 10_systems/SPAWN.md, 10_systems/DEATH_PENALTY.md,
10_systems/STATUS_EFFECTS.md, 10_systems/PERSISTENCE.md, 10_systems/social/PARTY.md,
15_maps_system/MAPS_SYSTEM.md, 15_maps_system/MAP_INTERACTABLES.md, docs/WORLD_PLAN.md,
docs/ID_REGISTRY.md, docs/VALIDATION.md

Owner doc for the **raid**: the instanced, party-scoped co-op run — its entry rules, stage-chain
structure, failure/re-entry model, lockout, and rewards policy. Map/boss **placement** is
`docs/WORLD_PLAN.md`'s; party membership, exp-share, and loot-share are
`10_systems/social/PARTY.md`'s; raid-boss `exp` and drop-table treatment are
`10_systems/LEVELING.md` §3 and `10_systems/DROPS.md`; death/release/re-entry mechanics are
`10_systems/DEATH_PENALTY.md` §5.3; instance spawn allocation is `10_systems/SPAWN.md` §7. This
doc consumes all of those and restates none — it owns only what a raid *is* and the rules that
bind its pieces together.

## 1. Terminology law

**"Raid" fully replaces the legacy "party quest" / "PQ" phrasing across the tree.** The token
family is `raid_<name>` (replacing the retired `pq_<name>` family); the legacy tokens and
phrasing are invalid in all docs and content, and
`docs/VALIDATION.md` §2's referential checks enforce the rename. This paragraph is the single
statement of that law — sibling docs adopt the new term by reference, never by re-declaring it.

Token minting: `raid_<name>` tokens are **minted in `docs/ID_REGISTRY.md`** (the range owner,
same pattern as every other ID family); this doc is the concept owner. A raid that is not in the
registry does not exist.

## 2. The raid roster (five raids, two arcs)

Placement (which maps, which region, which boss slot) is owned by `docs/WORLD_PLAN.md`; this
table lists the roster by reference and fixes the **rule-side** columns (band, party size):

| Token | Name | Level band | Party | Stage chain | Finale arena | Finale boss | Bonus room (§6.E) |
|---|---|---|---|---|---|---|---|
| `raid_undervault` | Undervault Heist | 15–22 | 3–6 | `map_038`–`map_040` | `map_042` | `mob_027` | `map_325` |
| `raid_mainspring` | Mainspring Trial | 32–40 | 3–6 | `map_195`–`map_197` | `map_200` | `mob_150` | `map_326` |
| `raid_deepfrost` | Deepfrost | 45–55 | 3–6 | `map_240`–`map_242` | `map_244` (Frostpeak Isle) | `mob_178` | `map_327` |
| `raid_orrery` | Shattered Orrery | 56–69 | 3–6 | `map_277`–`map_279` (shared, §4) | `map_284` (Arcane Reach) | `mob_206` | `map_329` |
| `raid_voidtide` | Voidtide | 70–80 | 3–6 | `map_320`–`map_322` | `map_324` (Voidshore) | `mob_234` | `map_328` |

Every raid runs the same shape: **three stages → finale arena → bonus room**, on one 30-minute run
clock (§4.1) with a separate 90-second bonus clock (§6.E). The per-raid *signature* that keeps the
three stages from feeling interchangeable is §4's.

The two arc-1 raids end at **existing region bosses** (no extra boss slots — their finale arenas
double as the regions' open boss arenas, `docs/WORLD_PLAN.md` R2/R8). The three arc-2 raids and
their bosses live on the new second-arc islands; their names, region sections, and boss
identities are `docs/WORLD_PLAN.md`'s (cite the mob IDs above, nothing more).

**Band coverage (owner decision — the arc-2 bands now tile).** `raid_orrery` was
added to close the Lv 56–69 hole between `raid_deepfrost`'s ceiling and `raid_voidtide`'s floor
— ≈ 53.7 `/played` hours (`10_systems/LEVELING.md` §1: cum 118.2 h @ Lv 70 − 64.5 h @ Lv 55)
with no raid enterable under §3's hard both-ends gate, the longest such window in the game and
the whole of Arcane Reach. Its floor is one level above `raid_deepfrost`'s ceiling and its
ceiling one below `raid_voidtide`'s floor, so **45–55 · 56–69 · 70–80 tile with no gap**. It is
the roster's widest band (14 levels vs 8–11) because the hole it covers is the widest; its
floor sits 12 levels under its Lv-68 finale boss, against 10 for `raid_deepfrost` and
`raid_voidtide`. It mints **no new map, mob, or boss IDs** — it reuses R10's existing Shattered
Orrery dungeon chain (§4) and the region's own boss arena, holding WORLD_PLAN's "each ends at
an existing boss arena" rule.

## 3. Entry

- **Raid herald.** Each raid is entered through a **raid herald** NPC standing at the raid's
  staging area — the map its stage chain branches from (placement per `docs/WORLD_PLAN.md`;
  concrete NPC IDs per each region's NPC block in `docs/ID_REGISTRY.md`). The herald is the
  only entrance to the **raid instance**; a raid's *dedicated* stage maps have no open portals.
  `raid_orrery` is the one raid whose stage maps are **shared** with open-world dungeons (§4):
  there the open copies keep their ordinary portals and the herald still gates the instance.
  Because that chain has no dedicated branch door to stand at, its staging area is the region's
  muster hold — **Highrune Sanctum `map_266`** (`docs/WORLD_PLAN.md` R10), where `npc_106` Vault
  Warden Iskrel posts — rather than the open dungeon the chain happens to hang off. The
  "branches from" wording above describes the four dedicated-stage raids; placement is
  `docs/WORLD_PLAN.md`'s in every case, and §6.E's return portal follows the herald, not the
  branch map.
- **Intro/handler quest pattern.** Each raid carries an intro quest (unlocks the herald dialog,
  explains the run) and a handler quest (a **one-time** first-clear turn-in that closes the intro
  arc), both authored as ordinary `10_systems/QUESTS.md` quests under that doc's §7
  one-time-per-character launch policy — **repeat clears are not a quest**: every reward for a
  repeat clear (stage/completion `exp` grants, the first-clear-of-the-day bonus, `raid_token`
  income, loot) flows through this doc's own clear mechanics (§5–§6) and
  `10_systems/LEVELING.md` §3.1, with no re-acceptable quest wrapper. (Resolved —
  this bullet previously called the handler "repeatable," contradicting QUESTS §7.) Arc-1 slots
  are `quest_087`–`090` (`docs/ID_REGISTRY.md`); arc-2 raids mint theirs in the registry the
  same way.
- **Level band gate — hard, both ends.** Every member's `level` must lie inside the raid's band
  (inclusive) at instance creation. A member who levels past the ceiling mid-run is not ejected;
  the gate applies only at entry.
- **Party size 3–6.** Entry requires a party (mechanics, roster, and leadership entirely
  `10_systems/social/PARTY.md`'s) of 3–6 members, all on the herald's map. The **leader**
  initiates entry through the herald; the whole party is moved into the fresh instance together.
- **Channel claim — one party per raid, per channel.** A raid is **claimed** on the channel its
  party entered from (`70_integrations/WORLD_CHANNELS.md` §2.1 owns the claim's server-side shape).
  While `raid_undervault` is claimed on channel 3, no second party on channel 3 may enter it —
  they must switch channels to find a free one, or wait. The claim is **per raid token, not per
  raid map**: a claim on `raid_undervault` never blocks `raid_mainspring` on the same channel.
  - **The instance is still private.** This is a *gate on entry*, not a shared map — the party
    that claims the raid still receives its own instance (§4), so the claim never exposes a run to
    another party's spawns, loot, or wipes. It is scarcity at the door, not a contested dungeon.
  - **Claim lifetime:** taken at instance creation, released on **instance-worker teardown**
    (`70_integrations/WORLD_CHANNELS.md` §2.1, which owns the definition). Teardown follows a wipe
    (§5) immediately, but a *clear* does not tear down at the boss kill — the bonus room (§6.E) is
    part of the same instance and the same claim, so the claim persists until the bonus room
    resolves. "The instance dissolves on clear" (§5) means *after* §6.E, never at the kill itself;
    the party must still be standing in the finale arena for the bonus portal to open. A disconnected party releases its
    claim on the same disconnect grace that governs the instance — the window is
    `70_integrations/ACCOUNTS_AUTH.md` §4.3's, not restated here (Law 2) — so a dropped
    group cannot strand a channel.
  - **The herald reports it.** Standing at a herald on a channel where the raid is claimed gives a
    refusal line naming the state ("the vault is already spoken for"), not a silent failure — the
    player is told to change channels, which is the intended loop.
  - **Why a claim and not a queue:** channel-hopping to find a free raid is the intended social
    texture (the MapleStory-inspired feel this system is named for), and it stays legible — a
    player can see and act on it. A queue would hide the same scarcity behind a wait with no
    player agency. Whether scarcity is wanted *at all* once the game is live is flagged in Open
    Questions; it is a lever, not a law.
- No entry fee at this revision (a `shards` fee is an economy lever, not assumed — see Open
  Questions).

## 4. Instancing & the stage chain

A raid run is a **party-instanced stage chain ending in a finale arena instance**: entering
allocates a private copy of the stage maps and finale arena to the entering party alone
(`10_systems/SPAWN.md` §7's allocation model; instance state is `authority: server` per §8
below). Party composition `N` is fixed at instance creation and never re-scales mid-run — same
no-hidden-re-scaling law `10_systems/social/PARTY.md` §6 fixes (`00_vision/PILLARS.md` P1).

**Stages are sequential and one-way forward.** Each stage map has a locked exit portal that
opens when the stage objective completes; the party advances together. Clearing the last stage
opens the finale arena, where the raid boss waits.

**Shared stage maps (`raid_orrery`).** Four raids own dedicated stage maps; `raid_orrery`
instead **reuses maps that also exist in the open world** — R10's Shattered Orrery dungeon
chain (`map_277`–`map_279`, `docs/WORLD_PLAN.md`). This is the same **entry-context**
distinction every finale arena already carries (§7: the arena is both an open boss room and a
raid finale instance), extended one map-type down: the open copy is ordinary world content —
ordinary portals, ordinary region spawns, ordinary rewards — while a **raid entry** allocates
a private copy in which the chain is one-way, stage-gated, and pays §6's raid rewards. Reusing
maps is what lets a fifth raid exist without minting map or mob IDs; nothing else about the
stage model changes.

**Stage-clear objective patterns.** Stage objectives are built only from
`10_systems/QUESTS.md` §3's fixed verb set (`kill` / `collect` / `talk` / `reach`) plus
`quest_object` interactables (`15_maps_system/MAP_INTERACTABLES.md`) — no raid-only verbs:

| Pattern | Built from | Shape |
|---|---|---|
| Kill gate | `kill` | Defeat a required count, or named elite(s), spawned for the instance |
| Collect-and-deposit | `collect` + `quest_object` | Gather stage items (mob drops or interactable nodes) and deposit them at a stage device |
| Puzzle | `reach` + `quest_object` | Members trigger zones or operate interactables in the right order or simultaneously — the co-op platforming stage |

There is no escort verb in `10_systems/QUESTS.md` and therefore **no escort stages** — the verb
set is fixed; a raid may not invent one.

**No-repeat law.** A raid's three stages must use **three different patterns** — one kill gate, one
collect-and-deposit, one puzzle, in whatever order that raid's signature calls for. A raid that
runs the same pattern twice is invalid content (`docs/VALIDATION.md` §2). This is what keeps a run
from reading as three rooms of the same fight.

**Signature mechanic (one per raid).** Beyond the pattern, each raid carries a **signature** — a
single environmental rule that colors all three of its stages and gives the raid its identity. A
signature is built from the same fixed verb set plus existing authored shapes
(`quest_object`/`reactor` interactables, and `moving_platforms` for the orbit); it invents no new
verb and no new interactable type. The five signatures and the stage line-ups they produce:

| Raid | Signature | Stage 1 | Stage 2 | Stage 3 |
|---|---|---|---|---|
| `raid_undervault` | **The haul** — carried stage items slow their carrier and draw the vault's wardens; the party must cover whoever is loaded | `map_038` the Sunken Larders — *kill gate* | `map_039` the Flooded Ledger Vaults — *collect-and-deposit* | `map_040` the Grain King's Approach — *puzzle* (simultaneous levers) |
| `raid_mainspring` | **The beat** — hazards fire on a fixed clockwork cycle, identical every run; the stage is learned, not out-statted | `map_195` the Sundered Cogworks — *puzzle* (plates in beat order) | `map_196` the Flywheel Vault — *collect-and-deposit* | `map_197` the Escapement Antechamber — *kill gate* |
| `raid_deepfrost` | **The thaw** — ice gates and frozen footing yield only to heat carried brazier to brazier | `map_240` the Sundered Gate — *collect-and-deposit* (embers to braziers) | `map_241` the Frozen Cistern — *puzzle* (melting/refreezing platforms) | `map_242` the Rimewyrm's Antechamber — *kill gate* |
| `raid_orrery` | **The orbit** — the shard platforms ride fixed, phase-staggered circuits; standing ground now is open void a beat later, so every route is a question of *when*, and the party is never all in the same phase at once | `map_277` the Outer Gears — *kill gate* (wardens fought where the orbit puts them) | `map_278` the Middle Gears — *puzzle* (actors on separately-phased shards) | `map_279` the Inner Gears — *collect-and-deposit* (orbits meet the deposit ring once a cycle) |
| `raid_voidtide` | **The tide** — the water level cycles on a timer; footing, reachable ledges, and what spawns all change with it | `map_320` the Sunken Approach — *puzzle* (cross at low tide) | `map_321` the Eclipse Gallery — *kill gate* (spawns per surge) | `map_322` the Last Approach — *collect-and-deposit* (gathered between surges) |

Map placement is `docs/WORLD_PLAN.md`'s and the map IDs above are cited from it, never minted here.
`raid_orrery`'s three stage names are the shared open maps' own authored names, not parallel raid-only
names — the instance is the same room under a different entry context (§4's shared-stage rule).
Concrete per-stage numbers (required counts, spawn sets, lever counts, cycle periods) are content authored against the pattern + signature this table fixes.

**Why the orbit is not the tide.** The two rhyme and are not the same lever. (a) *Mechanism:* the
orbit is authored geometry — `moving_platforms` (`20_schemas/map.schema.md`,
`15_maps_system/MAP_TRAVERSAL.md` §5), an existing map field with a fixed `path`/`speed`/`loop_mode`
— so it needs no new interactable type, no new param, and no map-wide runtime state; the tide needs
all three (Open Questions). (b) *Scope:* the tide is one global scalar every member shares, so the
whole party waits out the same window together; the orbit is per-shard and phase-staggered, so at
every instant some routes are open and others closed and members are split across phases — the
pressure is hand-off and routing, not waiting. (c) *Effect surface:* the tide changes footing **and**
what spawns; the orbit changes reachability only, and couples to no spawn rule.

### 4.1 The run clock

A raid run is **timed end to end** — one clock for the whole run, not one per stage:

```
raid_run_timer = 30 min          # all five raids, first pass
```

- **Starts** the moment the party is placed in stage 1, and runs continuously across every stage
  and the finale arena. It does **not** pause between stages, on death, or during the boss fight.
- **Expiry is a wipe**, on §5's terms exactly — the attempt ends, the instance dissolves, stage
  progress does not persist, and there is **no** penalty beyond `10_systems/DEATH_PENALTY.md`'s
  ordinary death costs. Retry immediately from the herald.
- **Stops** on the finale-boss kill. The bonus stage (§6.E) runs on its own separate clock and is
  never charged against this one.
- **The boss enrage timer nests inside it.** `10_systems/COMBAT_FORMULA.md` §13.3's 12-minute
  enrage is unchanged and starts when the finale arena is entered; whichever of the two clocks
  expires first ends the attempt. Because the run clock never pauses, a party that spends 25
  minutes on the stage chain meets the boss with 5 minutes of run clock, not 12 — the stage chain
  and the boss draw on one budget. That coupling is the point: it makes stage play matter *to* the
  boss fight instead of being a toll paid before it.
  **But 5 minutes is not "tight," it is lost.** `10_systems/COMBAT_FORMULA.md` §13.3 puts raid-boss
  time-to-kill at ≈7.9 min and — because `raid_life` and party DPS both scale linearly in `N` — that
  floor does **not** move with party size, gear, or skill. A party entering the finale arena with
  less than ≈8 minutes of run clock cannot win, at any composition. The run clock must therefore be
  read as "≈22 minutes for the stage chain, ≈8 for the boss," not as one fungible 30. Whether the
  arena door should *refuse* entry under the TTK floor rather than let a party walk into a
  guaranteed loss is an open question below — as written, nothing gates it.
- **One clock rather than per-stage clocks** is deliberate: a party may bank time on a stage it
  knows and spend it on one it does not, which is the pacing decision worth having. The budget
  stays legible and identical for every party — no hidden rescaling (`00_vision/PILLARS.md` P1).
- The clock is **server-authoritative** (§8) and drawn by `10_systems/HUD.md` §6.2, with warning
  states at 5:00 and 1:00 remaining.

The 30-minute value is a first pass sized against the ≈25-minute modeled clear (Open Questions) —
about 20% headroom for a party still learning the stages. Flagged for telemetry, not settled.

## 5. Failure, wipe, re-entry & lockout

- **Within an attempt:** individual death, Release, and walk-back re-entry follow
  `10_systems/DEATH_PENALTY.md` §5.3 exactly; the party-side bookkeeping (fallen roster state,
  eligibility while fallen) is `10_systems/social/PARTY.md` §6's. Both are consumed unchanged.
- **Full wipe** — any one of four causes: every member fallen; every member Released/left the
  instance; the **run clock** expiring (§4.1, 30 min); or the finale boss's **enrage timer**
  expiring (`10_systems/COMBAT_FORMULA.md` §13.3 owns that timer and its 12-minute value). In every
  case the attempt ends and the instance dissolves. Stage progress does not persist across
  attempts — a new entry starts at stage 1, on a fresh run clock.
- **Failure is free:** no lockout, no cooldown, no penalty beyond
  `10_systems/DEATH_PENALTY.md`'s ordinary death costs. Retry immediately from the herald.
- **Clear cooldown (default):** after a successful finale-boss kill, each participating
  character carries a **15-minute per-character, per-raid cooldown** before entering a new
  instance of that raid. No daily or weekly lockout — raids are meant to be re-runnable social
  loot runs, and the cooldown exists only to keep clear-chaining from beating field play as a
  `shards`/loot faucet. The pull that actually paces the social rhythm is the **first-clear-of-the-day
  bonus** (§6), not this cooldown — the cooldown is short (down from a prior 30-minute default) so a
  group that wants to keep running together can, while the daily beat is what rewards logging in to
  raid each day. The timer is server-tracked (§8). Tuning is flagged, not settled (Open Questions).
- Disbanding the party or the leader leaving mid-run does not dissolve the instance by itself;
  the instance dissolves when it is empty. Leadership succession inside a run is
  `10_systems/social/PARTY.md` §2's.

## 6. Rewards — raids are the social centerpiece

Design intent: **a raid clear is the social centerpiece — a strong `exp` event, the loot path, and
the only source of `raid_token`-gated exclusive rewards.** The reward package is built to pull
players into grouping **by desire, not by taxing solos** (`00_vision/PILLARS.md` P2/P3): every reward
here is a carrot for the grouped player, and the solo path to every finale boss stays open at reduced
reward (§7). Nothing in a raid is strictly required to progress solo — the exclusive equips are
aspirational side-grades, and the cosmetics carry no stats — so grouping is the **better**, not the
**only**, path. The four reward streams a clear pays:

**A. `exp` — per stage, then a headline clear bonus.** A raid pays `exp` at three moments, all
budgeted and sized by `10_systems/LEVELING.md` §3/§3.1 (magnitudes there, not restated here):
  1. **Stage mobs** pay ordinary per-kill `exp` as the party clears them
     (`10_systems/LEVELING.md` §2–§3), shared per `10_systems/social/PARTY.md` §4.
  2. **Each stage clear** grants a flat `raid_stage_exp` to **every eligible member** (not split)
     the moment that stage's objective (§4) completes — the sub-step reward.
  3. **The finale-boss kill** grants the headline `raid_clear_exp` completion bonus to every
     eligible member (not split) — deliberately the run's **best `exp`** — *on top of* the boss's
     own kill `exp` (`10_systems/LEVELING.md` §3's raid-boss row, split per
     `10_systems/social/PARTY.md` §4).
The stage and clear grants are **flat per-member** (the whole party is rewarded for finishing, not
a pool to divide) — the MapleStory-inspired feel. These grants are an **elective accelerator** that
sits outside `10_systems/LEVELING.md` §4's mandatory source-split, so a raid is an `exp` **event**
that never becomes the mandatory pacing path (P2).

**B. Raid tokens (`raid_token`).** On a **finale-boss clear**, every eligible raid member is
**guaranteed** their raid's `raid_token` (`00_vision/GLOSSARY.md`; per-raid variants
`item_etc_0177` Undervault Seal · `item_etc_0178` Mainspring Cog · `item_etc_0179` Deepfrost Shard ·
`item_etc_0181` Orrery Bearing · `item_etc_0180` Voidtide Pearl, `docs/ID_REGISTRY.md`). The
guaranteed grant is a **runtime grant
keyed by entry context** (`10_systems/DROPS.md` §5.4 — one per participating member, raid entry
only; never authored as extra static rows in the boss's drop table,
`20_schemas/drop_table.schema.md` rule 4) and is consumed here, not restated. Tokens are spent at the **Raid Quartermaster** — a vendor NPC
whose item catalog and prices are `10_systems/ITEMS.md`'s and whose placement (the raid staging
towns / Millbrook) is `docs/WORLD_PLAN.md`'s. This doc owns only that the token is guaranteed per
member on a finale clear and that the Quartermaster's exclusive stock is `raid_token`-gated.

**C. Raid-exclusive rewards (the desire pull).** Only the Raid Quartermaster sells these, only for
that raid's `raid_token`, and they exist nowhere else in the game. Per raid:
  - **Two raid-exclusive equips** (two per raid — undervault `item_equip_0223`–24 ·
    mainspring 0225–26 · deepfrost 0227–28 · voidtide 0229–30 · orrery `item_equip_0301`–`0302`,
    the appended fifth-raid pair, `docs/ID_REGISTRY.md`). These are
    **aspirational side-grades, not strictly-required best-in-slot** — the field and boss-unique gear
    (`10_systems/ITEMS.md`, `10_systems/DROPS.md` §5.3) keeps solo play fully viable, and the raid
    equips are a lateral flavor of power, not a gate (P2). Their stats and token prices are
    `10_systems/ITEMS.md`'s; this doc owns only that they are `raid_token`-gated and raid-exclusive.
  - **One raid-exclusive cosmetic + title** (`item_cosmetic_0001`–`0008` for the first four,
    `item_cosmetic_0065`–`0066` for `raid_orrery`, `docs/ID_REGISTRY.md`). **No stats**, per the
    cosmetic-only charter
    (`10_systems/MONETIZATION.md`, `00_vision/PILLARS.md` anti-pay-to-win) — pure prestige a grouped
    player wears to show the clear. Catalog and price are `10_systems/ITEMS.md`'s; equip/display
    rules are `10_systems/COSMETICS.md`'s.

**D. First-clear-of-the-day bonus (the daily social beat).** The **first successful clear of a given
raid, per character, per day** (the day boundary — a fixed daily reset at 00:00 UTC — is
`10_systems/PERSISTENCE.md` §2.1's, consumed here by reference) pays a bonus **on top of** the
ordinary A/B grants:
  - **2× that raid's `raid_clear_exp`** completion bonus (the doubled value is
    `10_systems/LEVELING.md` §3.1's — referenced, not restated), and
  - **one bonus `raid_token`** (the same per-raid token as B).
Subsequent same-day clears of that raid pay the normal grants (single `raid_clear_exp`, single
token). There is **no weekly lockout and no clear cap** — this daily beat is the "log in and raid
together" rhythm, a carrot that rewards showing up each day, not a tax that punishes running more.
The first-of-the-day state (per character, per raid) is server-tracked (§8).

**E. The bonus stage (the chance payoff).** On a **raid-entry** finale-boss kill, a portal opens in
the finale arena onto that raid's **bonus room** — a separate instanced map, one per raid
(`map_325` Undervault Cache · `map_326` Mainspring Treasury · `map_327` Deepfrost Hoard ·
`map_329` Orrery Reliquary · `map_328` Voidtide Trove, `docs/ID_REGISTRY.md`). This is the run's chance-based payoff, distinct
from every guaranteed grant above.

- **Raid entry only.** An open-arena solo kill of the same boss (§7) opens no portal and has no
  bonus room. Same entry-context distinction the rest of §6 runs on — no other reward math forks.
- **Its own clock:** `raid_bonus_timer = 90 s`, starting when the first member enters. It is **separate
  from the run clock** (§4.1), which has already stopped on the boss kill — a slow stage chain
  never shortens the payoff. On expiry every member is returned to the herald's staging map and
  the instance dissolves.
- **One-way, no re-entry.** The portal closes behind the party; a member who leaves early does not
  get back in.
- **Damage-free, so "pure upside" is literally true.** No monsters spawn, no hazards are authored,
  and any lingering `10_systems/STATUS_EFFECTS.md` damage-over-time carried out of the boss fight is
  **cleared on entry**. Without this a player could be killed in the bonus room by a carried DoT,
  and `10_systems/DEATH_PENALTY.md` — which keys defeat on `life` reaching 0, not on a monster being
  present — would charge them its ordinary Release cost and eject them from a room they cannot
  re-enter. A "no failure state" room has to actually have no failure state.
- **Fallen members are carried in.** A member who is fallen at the moment of the finale kill
  (`10_systems/DEATH_PENALTY.md` §5.3 — fallen characters have no action but Release, and Release
  leaves the instance) is **placed into the bonus room with the party and restored**, not stranded.
  Otherwise dying at 95% boss progress would forfeit the entire payoff for a player who fought the
  whole fight, which is not what "no failure state" can mean.
- **Contents:** the room is filled with `reactor` interactables
  (`15_maps_system/MAP_INTERACTABLES.md` §4 — the existing type, no new mechanic), each carrying
  the raid's bonus `drop_table_ref`. A bonus-room harvest grants its roll **directly to the
  harvester's inventory** rather than spawning a ground `loot_drop` — the ordinary
  `15_maps_system/MAP_INTERACTABLES.md` §4→§5 path pops a drop that bounce-settles over ~0.5 s, and
  in a room that dissolves on a hard 90 s boundary a node harvested at t=89.9 s would be rolled
  server-side and then destroyed before it could be picked up. This is the one place the bonus room
  departs from field-harvest behavior, and it exists so the clock cannot eat a granted reward.
  `respawn_timer_s` is set beyond the 90 s clock so every node is **one-shot**: the room holds a fixed pool of rolls, and racing it is a co-op scramble, not a
  DPS check. No monsters spawn in a bonus room.
- **The chance table.** Every reactor rolls the raid's bonus table, built only from
  `10_systems/DROPS.md` §2's existing named buckets — this doc fixes the row shape, `10_systems/DROPS.md`
  owns the bucket values and the content pass owns the concrete per-raid SKUs:

| Row | Bucket | Notes |
|---|---|---|
| `shards` | `guaranteed` (1.00) | small per node; the floor that makes every node worth hitting |
| Gear-modification scroll, `steady` tier | `uncommon` (0.15) | `10_systems/SCROLLS.md` (`item_use_0061`–`0078`), `slot_family` banded to the raid |
| Raid-exclusive consumable | `uncommon` (0.15) | the `item_use_0021`–`0060` block already reserved below |
| Gear-modification scroll, `bold` tier | `rare` (0.04) | a chase tier — never vendor-sold (`10_systems/SCROLLS.md` §4.2) |
| One extra `raid_token` | `rare` (0.04) | a small bump on top of §6.B's guaranteed grant |
| Gear-modification scroll, `perilous` tier | `epic` (0.008) | the top chase tier |

This makes the raid bonus room a **named acquisition source for gear-modification scrolls**
(`10_systems/SCROLLS.md` §4.1 carries the reciprocal line). It is a *chance* stream by design:
§6.A–D already guarantee a clear's worth in `exp` and tokens, so the bonus room adds variance and a
reason to run one more time without ever being the thing a player must farm. Nothing here is
power-exclusive — the scrolls are the same SKUs the field and vendors supply
(`10_systems/SCROLLS.md` §4.1–§4.2), so the bonus room is a better *rate*, not a locked door (P2).

**Who receives a bonus-room drop is not settled by the existing rules, and this doc does not
pretend otherwise.** `10_systems/social/PARTY.md` §5's loot-share modes arbitrate *the single
discrete equip drop* — and this table contains **no equip row**, so §5 is a no-op here. Its
fall-through rule ("materials, use items, and `shards` are not mode-gated: every eligible same-map
member receives their own copy") would mean each of `N` members receives their own roll of every
node, i.e. `nodes × N` rolls per clear rather than `nodes`. Separately,
`10_systems/DROPS.md` §7's tag-eligibility is defined by *dealing or taking damage*, which a
`reactor` never involves — so on a literal read no one is eligible at all. Both gaps are flagged
in Open Questions and belong to `10_systems/DROPS.md` and `10_systems/social/PARTY.md`; until they
resolve, the faucet arithmetic in §6.E's table cannot be closed.

Supporting reward rules (unchanged in shape):

- **Boss uniques.** The finale boss's uniques come from **the boss's normal drop table**
  (`10_systems/DROPS.md` §5.3–§5.4, `10_systems/ITEMS.md` §11) — no separate raid-only unique
  table. A raid-context kill receives `10_systems/DROPS.md`'s raid-boss treatment; an
  open-arena solo kill of the same boss (§7) receives the plain region-boss treatment. That
  entry-context distinction is the whole of "reduced reward" — no other reward math is forked.
- **Loot arbitration.** Who receives a discrete drop is `10_systems/social/PARTY.md` §5's
  (loot-share modes) over `10_systems/DROPS.md` §7's tag-eligibility — consumed unchanged. The
  guaranteed `raid_token` (B) is a per-member grant, not a contested corpse roll, so it is not
  subject to loot arbitration.
- **Raid-exclusive consumables.** Raid stage devices and clear rewards may grant raid-exclusive
  use items minted from the reserved `item_use` range (`docs/ID_REGISTRY.md`, `item_use_0021`–
  `0060` block); concrete items are content.
- **First-ever clear (one-time).** Separate from the daily beat (D): each raid also grants a
  one-time first-*ever*-clear reward per character, folded into `10_systems/LEVELING.md` §4's
  "other" (≈5%) one-time-grant budget alongside first-kill and discovery grants
  (`10_systems/DROPS.md` §8's family) — budgeted there, not here.

## 7. Solo fallback (arc-1 rule, kept for all five raids)

The finale boss remains **soloable via the arena's open (non-raid) entry at reduced reward** —
the arc-1 rule (`docs/WORLD_PLAN.md`) is retained game-wide, including on the three arc-2 raids.
The open entry is the region arena's ordinary door: no party, no herald, no stage chain, no
cooldown interaction with §5, and the kill is a plain region-boss kill (`boss` tier per
`10_systems/LEVELING.md` §3 / `10_systems/DROPS.md` §5.3). Only the raid entry produces
raid-tier rewards (§6). Raid-boss combat scaling for the party context is
`10_systems/COMBAT_FORMULA.md` §13.3's (see Open Questions on its assumed party-size range).

## 8. Server Dependency

Raid instancing is `authority: server` end to end (`10_systems/PERSISTENCE.md` §1–§2,
`00_vision/PILLARS.md` P6): instance allocation, stage-objective state, the fixed `N`, loot/`exp`
arbitration, the guaranteed `raid_token` grants (§6.B/§6.D), the per-character/per-raid
first-clear-of-the-day flags (§6.D), and the §5 clear-cooldown timers are all server truth a client
may not self-certify. The timers and rolls added by this revision are the same:
- **The run clock** (§4.1) and the **bonus clock** (§6.E) are server-held countdowns. The client
  renders them (`10_systems/HUD.md` §6.2) from server ticks and may not author expiry — a client
  claiming "still 3 minutes left" past the server's expiry is refused, like any other
  `authority: server` field.
- **Bonus-room reactor rolls** (§6.E) are rolled server-side against the raid's `drop_table_ref`,
  the same path every other drop takes (`10_systems/DROPS.md` §1); the client never rolls loot.
- **Bonus-room eligibility** — whether the portal opens at all — is the server's entry-context
  record of the kill (raid entry vs. open arena, §7), not a client assertion.
**In the interim solo build, raids ship present but dormant** — the party system is dormant
(`10_systems/social/PARTY.md` §Server Dependency), so no party ever forms and no herald entry
succeeds; heralds stand in the world with a "gather a party" refusal line. The solo player's path
to all five bosses is §7's open arena entry, which works fully offline (and `raid_orrery`'s
shared stage maps, §4, stay fully walkable as ordinary R10 dungeons). The `GameState` facade
(`10_systems/PERSISTENCE.md` §5) still carries the raid-side fields (first-ever-clear flags,
first-clear-of-the-day flags, cooldown timers) so the live server swap changes no calling code.
The stage chain, the run clock, and the bonus rooms (`map_325`–`map_329`) are dormant with the rest
of the raid — the five bonus-room maps ship authored and unreachable, since the only door into one
carries `open_condition: raid_finale_cleared` (`15_maps_system/MAP_INTERACTABLES.md` §2.1) and no
raid entry can succeed. That gate is now a real, server-evaluated portal param rather than a YAML
comment: before it existed, every bonus-room door was an ordinary walk-in off a **public** arena,
so a solo player could farm `perilous`-tier scrolls and `raid_token` with no party and no raid.
The herald doors and the locked stage exits carry `party_raid_entry` and
`stage_objective_complete` from the same vocabulary. They need no `GameState` field:
both clocks and the bonus roll are per-instance transient state that exists only inside a live run,
never across a save.

## Open Questions

- **Four of the five signature mechanics cannot be expressed by the interactable set that
  exists. Proposal below; owner decides. This blocks stage authoring for four raids.**
  §4 asserts the signatures "invent no new interactable type"; that assertion does not hold.
  Only **orbit** is buildable today — it is `moving_platforms`, an existing authored map field.
  The other four need mechanisms nothing owns: **beat** has no representation at all (a
  `reactor`'s `respawn_timer_s` starts *on harvest*, so an untouched node has no cycle — the
  exact opposite of a fixed rhythm identical every run — and no interactable deals damage);
  **tide** needs map-wide cycling state, runtime mutation of footholds/collision (static per
  `15_maps_system/MAP_LAYERS.md` and `MAP_TRAVERSAL.md`), and phase-gated spawning that
  `10_systems/SPAWN.md` §7 explicitly does not do; **haul** and **thaw** need carried-object
  and per-node progress state with no home.

  **Proposal — split the decision by raid rather than taking it all at once.** (1) Ship
  `raid_orrery` on orbit now; it is unblocked and proves the staged-run shape end to end.
  (2) Re-scope **haul** and **thaw** onto mechanisms that already exist — both are really
  "carry/complete N objects to a point", which `quest_object` (§10 of
  `15_maps_system/MAP_INTERACTABLES.md`) plus a stage objective already almost expresses;
  this is a rewording of §4, not new engine surface. (3) Take **beat** and **tide** through
  scoped additions to MAP_INTERACTABLES / SPAWN / MAP_LAYERS as a deliberate mechanism wave,
  or cut them and give those two raids re-scoped signatures. Cutting is not a downgrade: §4's
  real requirement is that no two raids repeat a stage pattern, and that survives re-scoping.

  Alternative rejected: authoring the stages anyway and leaving the mechanic to the coding
  pass. That hands an unspecified engine feature to an implementer with no rule to implement
  against, which is exactly what Law 4 exists to prevent. **Owner call:** re-scope vs build,
  per raid.
- **Rename migration completeness.** The raid rename (§1) touches every file that carried the
  legacy phrasing or `pq_<name>` tokens — at minimum `00_vision/GLOSSARY.md` (token family
  block), `00_vision/SCOPE.md`, `docs/WORLD_PLAN.md`, `docs/ID_REGISTRY.md` (map/quest
  conventions + token block), `10_systems/QUESTS.md` (Open Questions), `20_schemas/quest.schema.md`,
  `CLAUDE.md`, and the wave reports. Siblings are revising several of these in parallel; run
  `docs/VALIDATION.md` §1–§2 across the tree after all rename edits land to confirm no legacy
  phrasing survives. Owner: orchestrator, with this doc as the reference.
- **Resolved — the legacy "Rift raid" collision reconciled.** `10_systems/social/PARTY.md` §6 now
  describes exactly this doc's roster — party-instanced runs across the five finale arenas
  (`map_042`/`map_200`/`map_244`/`map_284`/`map_324`; `map_284` added with `raid_orrery`,
  ) at the binding **3–6** party size, fixing
  `10_systems/COMBAT_FORMULA.md` §13.3's assumed `N` range at 3–6 — and the stale Rift-era
  references (party 4–6, `map_197`–`map_200`, "R12") are gone from PARTY/SPAWN/COMBAT_FORMULA.
  The remaining DROPS-side question is tracked in its own entry below.
- **Lockout tuning — 15-minute cooldown confirmed at the balance pass.** With the
  retuned `10_systems/LEVELING.md` §3.1 grants, even back-to-back clear-chaining pays less `exp`/hour
  than at-level field hunting (arithmetic in that doc's Open Questions), and the token faucet is
  bounded at 1/clear regardless of pace — so the short cooldown holds its one target (chaining must
  not beat field play as a loot/`shards` faucet) without needing to be longer. The daily pacing pull
  stays with the **first-clear-of-the-day bonus** (§6.D), not the cooldown. Remaining open only for
  telemetry: if live runs clear much faster than the modeled ≈ 25 minutes, revisit the cooldown and
  the LEVELING §3.1 amounts together (alternatives — a longer cooldown, a daily clear count, no
  cooldown at all — stay available). Owner: this doc with `10_systems/ECONOMY.md`.
- **Resolved (contradiction fix): day-boundary definition for the
  first-clear-of-the-day bonus (§6.D).** `10_systems/PERSISTENCE.md` §2.1 now defines the shared
  time boundaries — a fixed **daily reset at 00:00 UTC** (fixed UTC rollover chosen over
  per-account local and rolling-24h variants), plus the weekly Monday 00:00 UTC anchor — and
  explicitly names this doc's per-character, per-raid first-clear-of-the-day flag among the per-day
  flags cleared at that instant, carried on the `GameState` facade (PERSISTENCE §5) next to the
  first-ever-clear flags and cooldown timers (§8). §6.D consumes that boundary by reference, and
  the same definition serves the weekly guild goal (`10_systems/social/GUILD.md` §11), so the whole
  social package shares one clock as this entry asked. Nothing remains open here.
- **Contribution-weighted vs even reward split.** `10_systems/social/PARTY.md` §4 owns the
  exp-split math (contribution-weighted + presence) and its own Open Questions already flag
  reconciling that split against `10_systems/LEVELING.md` §3's raid total. Whether raid rewards
  (first-clear grants, stage-device consumables) should follow that same weighted split or stay
  strictly per-member-even is unresolved; default at this revision: per-member-even for everything
  except the boss `exp` pool, which is PARTY.md §4's. The `raid_token` grants (§6.B, §6.D) resolve
  this specific case — they are authored as **flat guaranteed per-member** grants (every eligible
  member gets one; the daily bonus adds a second), never a pool to divide — so they sit outside the
  weighted-split question entirely. Owner: `10_systems/social/PARTY.md`, consulted by this doc.
- **Resolved — raid-boss drop treatment on shared bosses.** `10_systems/DROPS.md` §5.4 now applies
  its raid-boss table (including the guaranteed per-member `raid_token` from the `item_etc_0177`–
  `0181` block) to a **raid-entry** kill of all five finale bosses, the arc-1 **shared** bosses
  (`mob_027`/`mob_150`) included; an open-arena solo kill of the same boss (§7) drops **no** token
  and takes the plain region-boss table (§5.3). The entry-context distinction (§6) is the whole of
  the difference. DROPS §5.4's enumeration was extended with `mob_206` + `item_etc_0181`
  (consistency sweep); nothing remains open here.
- **Entry fee.** Whether raid entry charges a `shards` fee (a sink lever) is deliberately left
  open; default none (§3). Owner: `10_systems/ECONOMY.md` with this doc.
- **Per-stage / completion `exp` values (§6).** The `raid_stage_exp` / `raid_clear_exp` amounts are
  **fixed authored numbers** owned by `10_systems/LEVELING.md` §3.1 (first-pass, one flat value per
  raid — no formula). This doc fixes only the reward *structure* (per-stage grant + completion
  bonus, flat per-member); the numbers and their tuning are LEVELING's.
- **Resolved — arc-2 ID ranges minted.** `map_240`–`244`, `map_320`–`324`, `mob_178`,
  `mob_234`, the arc-2 herald NPCs, and the arc-2 intro/handler quest slots all sit inside
  `docs/ID_REGISTRY.md`'s extended blocks, and the `frostpeak`/`arcane_reach`/`voidshore`
  slugs are live in `00_vision/GLOSSARY.md` (only `rift` stays reserved-future). The content pass
  landed the content and `docs/VALIDATION.md`'s checks pass — nothing remains open here.
- **Resolved — "raid herald" is minted.** `00_vision/GLOSSARY.md` carries `raid_herald` as a
  Provisional NPC archetype with exactly the promotion condition this entry asked for ("promote if
  content-pass NPC content uses it as a field value"). No content file uses it as a field value yet, so
  the entry correctly stays Provisional — but the request itself is satisfied. Nothing open here.
  **Flagged, not acted on (`raid_orrery` herald pass):** the promotion condition cannot
  be met by NPC content as the schemas stand. `20_schemas/npc.schema.md`'s `role` enum has no
  `raid_herald` token — its `handler` row explicitly covers "raid handlers," and all five heralds
  (`npc_029`/`npc_084`/`npc_095`/`npc_106`/`npc_120`) are authored `role: handler`. So `raid_herald`
  is an archetype word this doc uses in prose, not a field value any file can carry, and it stays
  Provisional indefinitely unless `20_schemas/npc.schema.md` adds it to the enum (11 of its ≤12
  budget are used; that is that doc's call, not this one's) or `00_vision/GLOSSARY.md` restates the
  promotion condition. Not promoted here — flagged for those two owners.
- **Claim throughput — how many parties per node should be able to raid at once?** The claim keys
  on `(channel, raid_token)`, so the five raids are independent: one channel carries **five**
  concurrent parties, one per raid, up to ~30 players. Channel-hopping is a real release valve —
  `70_integrations/WORLD_CHANNELS.md` §4 gives players an explicit channel picker (30 s cooldown,
  combat-locked) — and channel supply is demand-driven: §3 spins up the next channel when a map
  hits its §7 occupancy cap (60 for a `dungeon`, which the staging maps are), so a crowd contending
  for a raid is itself what creates the next slot, at roughly one slot per 60 players gathered on
  the staging map. (An earlier draft of this entry claimed the picker was a no-op because
  fill-lowest-first would re-route a manual switch; that is wrong — §3's fill-lowest-first governs
  *arrival* routing only.)
  What remains genuinely open is whether that throughput is the intended one, because two numbers in
  `70_integrations/WORLD_CHANNELS.md` now pull in different directions: §7 sets a headroom target of
  **40 concurrently active instances per raid token** (200 across five), explicitly sized as ~5% of
  the 2,000-player node target engaging raid content at once — while the claim admits one per token
  per channel. Reaching 40 requires 40 channels of one staging map, i.e. ~2,400 players standing on
  it. The claim, not the headroom figure, is the binding constraint, and the two were written
  independently. Also note the five bands are **disjoint** (15–22 · 32–40 · 45–55 · 56–69 · 70–80), so a
  given player is ever eligible for exactly one raid — "five raids are open" is true of the server,
  not of the player deciding whether to queue. Owner ruling wanted on the target: keep the claim as
  scarcity-with-agency, or replace it with a per-node concurrency cap sized off the §7 headroom
  number. §3 already calls the claim "a lever, not a law."
- **Claim squatting is free and unbounded, and this one is not throughput tuning.** §5 makes
  failure free — no cooldown, and a party that kills nothing takes no damage and so pays no
  `10_systems/DEATH_PENALTY.md` cost either. A party can therefore enter, stand still, let the §4.1
  run clock expire at 30:00, and re-enter within seconds, holding their band's slot on that channel
  indefinitely at zero cost. The 15-minute cooldown cannot restrain it because it fires only on a
  *successful* kill, and every squatting path ends in a wipe. The disconnect grace
  (`70_integrations/ACCOUNTS_AUTH.md` §4.3) is also undefined as per-member or per-party, so
  reconnect-chaining may hold a claim the same way.
  Candidate fixes, none taken here: dissolve an instance on no-progress (no stage objective advanced
  in N minutes), or apply a short re-entry cooldown specifically to a zero-progress wipe while
  keeping genuine failure free. Owner: this doc with `70_integrations/WORLD_CHANNELS.md` §2.1.
- **Nothing gates finale-arena entry on remaining run clock (§4.1).** Time-to-kill is ≈7.9 min and
  `N`-independent (`10_systems/COMBAT_FORMULA.md` §13.3), so a party crossing into the arena under
  ≈8 minutes is in an unwinnable fight and is told nothing. A soft gate (the arena door refuses, or
  warns hard, under the TTK floor) is the obvious fix and is deliberately not taken here because it
  is an entry rule with `15_maps_system/` implications. Related: because the modeled clear reaches
  the boss with ≈5 minutes, the 12-minute enrage almost never binds — two clocks are documented and
  one is nearly always inert. `10_systems/COMBAT_FORMULA.md` §13.3's "the floor needs no retune"
  conclusion is argued against 12 minutes and has not been re-argued against the effective figure.
- **Resolved (owner directive).** ~~Bonus-room and stage-map portals have no state gate, so §8's
  "unreachable" is not enforceable.~~ `15_maps_system/MAP_INTERACTABLES.md` §2.1 adds the optional
  `open_condition` param this entry asked for, with exactly the three values the authored world
  needs — `party_raid_entry` (herald doors), `stage_objective_complete` (locked stage exits),
  `raid_finale_cleared` (bonus rooms). All 21 affected portals now carry it,
  `20_schemas/map.schema.md` rule 3 requires it, and `docs/VALIDATION.md` §5 fails a raid door
  without the right value. The gap was worse than this entry stated: the doors were not merely
  ungated in principle, they were authored as ordinary walk-ins in shipped content, and the
  world-graph BFS actively certified them as correct.
- **Reactor loot has no eligibility rule, and the per-member reading may multiply the faucet by `N`.**
  §6.E can no longer claim PARTY §5 / DROPS §7 are "consumed unchanged" — §5 arbitrates only a
  discrete *equip* drop and this table has none, while §7's tag-eligibility is defined by dealing or
  taking damage, which harvesting a `reactor` never does. `15_maps_system/MAP_INTERACTABLES.md` §4's
  `owner_window` punts harvest-credit to `10_systems/DROPS.md`, which only ever defines *kill*
  credit — the ownership question is circular between the two docs. Whether a bonus room pays
  `nodes` rolls or `nodes × N` is the single biggest lever on the scroll faucet above. Owner:
  `10_systems/DROPS.md` (harvest credit) with `10_systems/social/PARTY.md` (share rule).
- **Death, disconnect and re-entry inside an instance are unrouted.** Three gaps the stage chain and
  bonus room now make concrete: (a) no rule defines where a character logs in if their saved map is
  an instanced raid map, and stage maps have no open portals — so a crash mid-run can leave a
  character saved into a dissolved instance whose only exit is objective-locked; (b) the walk-back
  route after Release is circular — `10_systems/DEATH_PENALTY.md` §5.3 says re-entry routing is this
  doc's §3/§5, and §5 says death and re-entry follow DEATH_PENALTY §5.3 exactly, so neither states
  the route, and it now costs a never-pausing run clock; (c) there is no **abandon-run** action
  anywhere in this doc, PARTY.md or DEATH_PENALTY.md, so a party that cannot complete a stage — e.g.
  a 3-member party that loses one member before a 3-actor simultaneous puzzle — can only wait out
  the run clock or log out into (a). A content-pass authoring constraint (simultaneous-actor count ≤ the
  3-member entry floor) covers the puzzle case; (a) and (b) need owner rulings in
  `10_systems/PERSISTENCE.md` and `10_systems/DEATH_PENALTY.md`.
- ~~**Disconnect grace: 60 s here, 90 s in the tree's only authority.**~~ **Resolved — both
  citations now defer.** §3 and `70_integrations/WORLD_CHANNELS.md` §2.1 each asserted a "60 s
  disconnect grace" and attributed it to the other, while `70_integrations/ACCOUNTS_AUTH.md`
  §4.3 — which §1 of that doc declares the owner of reconnect-grace numbers, and to which
  `70_integrations/NETWORK_PROTOCOL.md` already defers — *sets* **90 s**. A dropped raider's
  session therefore outlived their instance claim by 30 s. Taken the Law 2 way: the restated
  number is gone from both docs and the window is now cited from ACCOUNTS_AUTH §4.3. No new
  number was invented, and this doc still does not own it. **Still open (separate concern):**
  whether the grace is per-member or per-party — see the squatting entry above.
- **Bonus-room `level_band` sits outside its own raid's entry band.** `map_325` is banded
  `{14, 14}` while `raid_undervault` admits Lv 15–22 — no player who can legally enter the raid is
  inside its bonus room's band. The other four rooms sit inside their raid's band and happen to line
  up (`map_329` is `{68, 68}`, inside `raid_orrery`'s 56–69, by following R10's ceiling). The band
  follows the *region* because `docs/ID_REGISTRY.md` requires it (millbrook is 8–14, so `{15, 22}`
  would put the map outside its own region's band) — the same mismatch the pre-existing stage maps
  `map_038`–`map_042` already carry. **Correction:** this entry previously said
  `tools/validate.py` *enforces* `level_band` ⊆ the region's band. It does not — the validator only
  checks that `level_band` is present, so nothing mechanical is holding the region reading; it is a
  convention the content follows. Fixing it means deciding whether raid-instanced maps follow the raid band or the region
  band, which is `docs/ID_REGISTRY.md`'s and `15_maps_system/MAPS_SYSTEM.md`'s call, not this doc's.
- **Stage `exp` is banked before anything that costs a cooldown.** §6.A grants `raid_stage_exp` "the
  moment that stage's objective completes," §5 makes failure free, and the 15-minute cooldown fires
  only on a successful kill. A party can therefore clear stage 1, wipe deliberately, re-enter at
  once, and farm the stage grant while skipping the boss, the enrage, and the cooldown entirely —
  at a rate comparable to the intended full-clear loop. This predates the run clock but the run
  clock makes the loop cheap and legible. Fix candidates: escrow the stage grants and pay them on
  the finale kill, or forfeit banked stage `exp` on a wipe. Owner: this doc with
  `10_systems/LEVELING.md` §3.1.
- **Run-clock value (§4.1).** `raid_run_timer = 30 min` is a first pass, derived from the
  ≈25-minute modeled clear plus ~20% learning headroom — it is **not** measured. The number is
  wrong in a specific direction if the model is wrong: the five raids span Lv 15–22 to Lv 70–80 and
  currently share one flat value, so a single clock may be generous for `raid_undervault` (three
  short low-level stages) and tight for `raid_voidtide` (tide cycles gate movement, so the stage
  chain has a hard floor no amount of DPS removes). Alternatives if telemetry says so: per-raid
  values, or a clock derived from stage count × a per-pattern budget. Deliberately **not** split
  per-raid at this revision — one number is easier to falsify than four. Owner: this doc with
  `10_systems/LEVELING.md` at the balance pass.
- **Signature mechanics need a per-stage authoring pass (§4).** The five signatures (haul / beat /
  thaw / orbit / tide) fix each raid's identity and the pattern each stage runs, but the numbers that make
  them playable are unauthored: the haul's carry penalty magnitude, the beat's cycle period, the
  thaw's brazier count and melt duration, the orbit's per-shard `path`/`speed`/`pause_s` values and
  its phase offsets (and, on `map_278`, the simultaneous-actor count, capped at the 3-member entry
  floor by the authoring constraint in the death/disconnect entry above), the tide's surge period and its interaction with
  `15_maps_system/MAP_TRAVERSAL.md` footholds. Each is content; none can be validated by
  `docs/VALIDATION.md` until authored. Flagged rather than guessed per CLAUDE.md Law 4. Owner:
  content pass against this doc's §4 table.
- **Do the tide/beat signatures need a new interactable param?** §4 asserts every signature is
  buildable from the existing `quest_object` / `reactor` types with no new param, and the haul and
  thaw clearly are. The **beat** (a hazard firing on a fixed cycle) and the **tide** (a map-wide
  water level on a cycle) both imply a *periodic, map-owned* state that
  `15_maps_system/MAP_INTERACTABLES.md` does not currently model — its `respawn_timer_s` is
  per-node, not a shared map clock. Either those two signatures are expressed as many
  independently-timed nodes (works, but drifts out of phase and loses the "learnable" property
  that is the whole point of the beat), or MAP_INTERACTABLES gains one shared-cycle param. Not
  resolved here because the owning doc is not this one. Owner:
  `15_maps_system/MAP_INTERACTABLES.md`, raised by this doc.
  **Revised after review — the gap is wider than this entry first claimed, and §4's "invents no new
  interactable type" assertion does not hold.** (a) The **beat**'s stated fallback (many
  independently-timed nodes) is not merely imprecise, it is *non-functional*: a `reactor`'s
  `respawn_timer_s` starts on harvest, so an untouched node has no cycle at all — the opposite of a
  fixed rhythm identical every run. There is also **no interactable type that deals damage**, so a
  "hazard firing on a cycle" has no representation. (b) The **tide** needs three things nothing
  owns: map-wide cycling state, runtime mutation of footholds/collision (static per
  `15_maps_system/MAP_LAYERS.md` / `MAP_TRAVERSAL.md`), and phase-gated spawning — and
  `10_systems/SPAWN.md` §7 explicitly says wave spawning is a boss's `phases[].added_abilities`, not
  a SPAWN concept, on stage maps that have no boss. (c) The **haul** was called "clearly buildable"
  and is not: slow-while-carrying needs a status keyed to inventory contents
  (`10_systems/STATUS_EFFECTS.md` has no such status) and "draws the wardens" needs runtime aggro
  modification (`10_systems/AI_BEHAVIOR.md` models aggro as static per-monster tunables). Only the
  **thaw** is close, and its one plausible gate — `quest_object`'s `required_quest_flag` — cannot be
  driven, because §3 fixes that repeat clears set no quest flags. Either §4's signature table is
  scoped down to what the current interactable set can express, or MAP_INTERACTABLES / SPAWN /
  STATUS_EFFECTS / AI_BEHAVIOR take scoped additions through their own Open-Questions channels.
  This is a real blocker on authoring the signatures, not a detail.
  **The fifth signature is the exception, and it is the shape the scope-down would take.** The
  **orbit** (`raid_orrery`, added) is expressible today with **no** doc addition: it is
  `moving_platforms` (`20_schemas/map.schema.md`; owner `15_maps_system/MAP_TRAVERSAL.md` §5), an
  existing *map* field — not an interactable — whose `path`/`speed`/`pause_s`/`loop_mode` already
  give a fixed, learnable, per-node cycle identical every run, and whose effect is purely
  reachability (no damage, no aggro, no spawn coupling, no map-wide state). Phase offsets are
  authored as differing start waypoints, so the drifting-out-of-phase that breaks the beat is the
  orbit's *feature*. That the one signature designed after this entry was written is also the only
  buildable one is evidence for the scope-down option over the four-doc-additions option.
- **Bonus-room table values (§6.E).** The row shape is fixed here; the bucket assignments
  (`uncommon` for `steady` scrolls, `rare` for `bold`, `epic` for `perilous`) are a first pass
  chosen to mirror `10_systems/SCROLLS.md` §4.1's field-drop ordering. **The node count is now
  authored: 6 reactors per bonus room** (`map_325`–`map_329`), so the blocker this entry previously
  named is cleared and the faucet **can** be computed — it just has not been. Per clear, per member,
  6 nodes pay ≈0.9 `steady` · 0.24 `bold` · 0.048 `perilous` scrolls and ≈0.24 extra `raid_token`.
  **If** the per-member-copy reading of `10_systems/social/PARTY.md` §5 holds (see the loot entry
  below), a 6-member party multiplies all of that by 6 — ≈5.4 `steady` · 1.4 `bold` · 0.3
  `perilous` per clear — which would put a **`perilous`-tier faucet on a repeatable run**, against
  `10_systems/SCROLLS.md` §4.2's "drop-/quest-only chase item" intent and §4.4's sink-dominant
  requirement. That check is now owed, not blocked. Owner: `10_systems/SCROLLS.md` and
  `10_systems/ECONOMY.md` jointly, and it should run before any bonus-room content is considered
  final. **It must include `10_systems/GACHAPON.md`.** That doc (PA-001, added to `main` while this
  branch was open) draws the same `item_use_0061`–`0078` SKUs on 10% of Cogwork Capsule pulls,
  `scroll_tier` weighted `steady` 60 / `bold` 30 / `perilous` 10 — so the tree gained two repeatable
  `perilous` sources in one period, against `10_systems/SCROLLS.md` §4.2's "drop-/quest-only chase
  item" stance. Checking either source alone will clear a bar the pair does not.
- **Does the bonus room want a floor?** As authored, a party that clears the boss with a bad set of
  rolls leaves with `shards` only. That is honest variance and §6.A–D already guarantee the clear's
  real value — but it is also the most likely source of "the bonus room felt bad" feedback. A
  pity/floor rule (e.g. one guaranteed `steady` scroll per clear) is the obvious lever and is
  deliberately **not** taken at this revision: adding a floor later is a one-line change, removing
  one after players have it is not. Owner: this doc, post-telemetry.
- **Resolved (owner decision): the Lv 56–69 raid drought is closed by a fifth raid.**
  The former §2 bands (15–22, 32–40, 45–55, 70–80) plus §3's hard both-ends gate left three
  windows with no raid enterable: Lv 23–31 (≈ 9.6 h), Lv 41–44 (≈ 9.7 h) and **Lv 56–69
  (≈ 53.7 `/played` h** — `10_systems/LEVELING.md` §1 cum 118.2 h @ Lv 70 − 64.5 h @ Lv 55),
  the third being 5.5× either other and ≈ 1.6× the whole of Arc 1, covering all of Arcane
  Reach — no `raid_token` faucet and no §6.D daily group beat for the game's longest stretch
  (design-critic pass, Proposal 2). The owner chose
  **option A**: `raid_orrery` at band 56–69 reusing `map_277`–`map_279` → `map_284`
  (Aetheron, `mob_206`), minting no map or mob IDs. Option B (widening the neighboring bands
  to meet) was rejected — it would seat over-leveled parties in under-leveled raids, which is
  exactly what §3's both-ends gate exists to prevent. The arc-2 bands now tile 45–80 with no
  hole. The two arc-1 windows stay open by design (both under 10 h, both inside dense Arc-1
  content); revisit only if telemetry says otherwise.
- **`raid_orrery` authoring debt (content-pass follow-up).** The rules, IDs and placement landed
  , then the herald, the §4 signature/stage assignments, the bonus room `map_329` and its
  `drop_raid_bonus_orrery` table followed the same day. Still owed, none of it blocking:
  (a) ~~**Herald NPC.**~~ **Resolved (owner).** The owner chose *extend the incumbent*
  over minting a new NPC, so the `npc_001`–`120` block is untouched: `npc_106` **Vault Warden
  Iskrel** (`role: handler`, Highrune Sanctum `map_266` — the only R10 `handler`) now carries the
  raid-entry dialog and `references: [WORLD_PLAN, MAP_INTERACTABLES, QUESTS, RAID, PERSISTENCE]`,
  the same shape the other four heralds use (`npc_029`/`npc_084`/`npc_095`/`npc_120`). His
  `map_266` posting is §3-legal: placement is `docs/WORLD_PLAN.md`'s, R10 already posts the herald
  there, and §3's shared-stage clause now says why the "branches from" wording does not bind this
  one raid. `raid_herald` did **not** become a field value — see the archetype entry above.
  (b) **Intro/handler quests** `quest_133`–`134` are reserved in `docs/ID_REGISTRY.md` but
  unauthored (R10's `101`–`110` block reserved none and all ten are minted; nothing was
  repurposed or renumbered). §3's intro/handler pattern is therefore unsatisfied for this raid
  until they are written. `20_schemas/quest.schema.md`'s raid-slot list needs the pair added.
  (c) **Instanced stage spawn sets.** §4's per-raid stage scripts are Phase-D content for every
  raid; `raid_orrery` needs them explicitly, because the *open* copies of `map_277`–`map_279`
  are banded Lv 68–70 (R10's deep end) while the raid band floor is 56. The instance's spawn
  set must be banded to the raid, not inherited from the open map.
  (d) **SKUs.** `item_equip_0301`–`0302` and `item_cosmetic_0065`–`0066` are reserved and still
  **unauthored**; `10_systems/ITEMS.md` §13 and `10_systems/COSMETICS.md` §4 now carry the ID
  ranges (consistency sweep), and §13's per-raid price rows already cover the fifth
  raid unchanged — only the concrete SKU rows are owed at the content pass.
  (e) ~~**Sibling docs that enumerate four raids** and need the fifth.~~ **Done
  (consistency sweep).** PARTY §6, SPAWN §7, COMBAT_FORMULA §13.3, DROPS §5.4, ITEMS §13,
  COSMETICS §4, AUDIO_DESIGN, ENHANCEMENT, ONBOARDING_FTUE, DEATH_PENALTY §5.3, BATTLE_PASS,
  MAPS_SYSTEM §8, the four schemas (`map`/`quest`/`item`/`drop_table`), WORLD_CHANNELS §1–§2/§7,
  NETWORK_PROTOCOL `op_0203`, and the `memory/` bank counts all read five. Where a doc merely
  named the roster in prose, the list was replaced with a pointer to §2 rather than recopied
  (CLAUDE.md Law 2). `CLAUDE.md` was squared away with the bonus-room wave. Still owed outside
  that sweep: items (b)/(c)/(d) above.
