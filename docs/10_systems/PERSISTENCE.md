# PERSISTENCE.md — Save Model & Authority Taxonomy

References: 00_vision/GLOSSARY.md, 00_vision/PILLARS.md, 00_vision/SCOPE.md, 10_systems/STATS.md,
10_systems/LEVELING.md, 10_systems/INVENTORY.md, 10_systems/ITEMS.md, 10_systems/ECONOMY.md,
10_systems/DROPS.md, 10_systems/ENHANCEMENT.md, 10_systems/SKILL_SYSTEM.md,
10_systems/STATUS_EFFECTS.md, 10_systems/COMBAT_FORMULA.md, 10_systems/QUESTS.md,
10_systems/DEATH_PENALTY.md, 10_systems/CONTROLS.md, 10_systems/CAMERA.md, 10_systems/HUD.md,
10_systems/social/PARTY.md, 10_systems/social/GUILD.md, 10_systems/social/MARKET.md,
10_systems/ACCOUNT.md, 15_maps_system/MAP_CONNECTIONS.md,
30_engineering/ENGINEERING_STANDARDS.md, 70_integrations/GAMEPLAY_SIMULATION.md,
70_integrations/ACCOUNTS_AUTH.md, 70_integrations/WORLD_CHANNELS.md,
70_integrations/NETWORK_PROTOCOL.md, docs/WORLD_PLAN.md, docs/ID_REGISTRY.md

Owner doc for **what is saved, who owns the truth, and how the interim solo build stores it**.
Every other system doc in this tree already assumes a three-way `authority` tag
(`server`/`client`/`shared`) and cites this doc for it (`00_vision/PILLARS.md` P6); this is that
tag's sole definition. It does not re-derive any system's *values* (those stay owned where they
already are) — it only says who is allowed to consider a value true, and how the solo build
stores it pending a real server.

## 1. The authority taxonomy (three tags, used by every schema)

Every field in every future `20_schemas/*.schema.md` entry carries exactly one of these three
tags. There is no fourth tag; a field that seems to need one is a modeling error, not a gap here.

| Tag | Meaning |
|---|---|
| `server` | The server is the sole source of truth once live. The client keeps an advisory/simulated copy that may be silently corrected on sync. The client may never mint, self-assign, or re-roll a `server` value. |
| `client` | The client is the sole authority, always. Never synced to or validated by a server, even once one exists — purely local presentation/preference state. |
| `shared` | Both sides track it continuously; the client predicts for responsiveness and the server reconciles (§4). |

## 2. `authority: server` — the truth ledger

| Data | Owning doc |
|---|---|
| Character identity (`nickname`, `job`, appearance, roster slot) | `70_integrations/ACCOUNTS_AUTH.md` §2/§5 (player-facing flow: `10_systems/ACCOUNT.md`) |
| `level` / `exp_total` (cumulative) / `exp_into_level` | `10_systems/LEVELING.md`; stored shape `70_integrations/DATABASE_PERSISTENCE.md` §3.1 |
| `rested_exp` credit balance + last-logout timestamp (accrual is computed server-side on login, never banked by the client) | `10_systems/LEVELING.md` §4.1 |
| Held specialization + `spec_rechoice_available_at` (the §1.2 7-day cooldown) | `10_systems/JOBS.md` §1.2 |
| `life` / `essence` current values + the in-combat flag driving their regen | `10_systems/COMBAT_FORMULA.md` §16 |
| Primary stats, free-point allocation, derived-stat recompute | `10_systems/STATS.md` §7–§8 |
| Inventory contents (all 3 tabs) + bank | `10_systems/INVENTORY.md` |
| Equipment worn, `enhance_level`, soft-pity counters | `10_systems/ITEMS.md`, `10_systems/ENHANCEMENT.md` §3/§6 |
| `shards` wallet | `10_systems/ECONOMY.md`, `10_systems/INVENTORY.md` §3 |
| Quest flags / step progress / completed set | `10_systems/QUESTS.md` |
| Skill ranks, respec state, cooldown timers | `10_systems/SKILL_SYSTEM.md` |
| Active status effects (buffs/debuffs, timers, stacks) | `10_systems/STATUS_EFFECTS.md` |
| Drop rolls, loot tag/ownership timers | `10_systems/DROPS.md` §7/§9 |
| Combat resolution (hit/crit/damage/mitigation) | `10_systems/COMBAT_FORMULA.md` §1 |
| Bind point | `10_systems/DEATH_PENALTY.md` §4 |
| **Location** — `current_map` (`map_NNN`) + `spawn_point` id, and `transit` (`{route_id, boarded_at}`, null unless mid-crossing) | this doc §2.2 |
| Charter state (season index/day, task progress, `charter_mark` balance, charter level, track, claimed-reward set) | `10_systems/BATTLE_PASS.md` §7 (excluded from the §9 import) |
| Capsule state (pull rolls, `capsule_pity` counter, weekly purchase-cap counter, SKU entitlements/receipts) | `10_systems/GACHAPON.md` §7 (excluded from the §9 import) |
| Guild / party / trade / mail / market state | `10_systems/social/GUILD.md`, `10_systems/social/PARTY.md`, `10_systems/social/TRADING.md`, `10_systems/social/MAIL.md`, `10_systems/social/MARKET.md` |
| Collection log progress (discovery state, revealed-drop flags, claimed-reward flags) | `10_systems/COLLECTIONS.md` §8 |
| Cosmetic ownership + appearance loadout | `10_systems/COSMETICS.md` §7 |
| Time-gated counters (daily/weekly resets) | this doc §2.1 |

Every entry above already reads (in its owning doc) "server-authoritative... solo client
simulates/holds an advisory copy... corrected on sync" — this doc is simply the one place that
phrasing is defined instead of repeated.

### 2.2 Location — where the character *is*

The table above defines everything a character **has**. It defined nothing about
where they **are**: there was no `current_map` row, even though §6 lists "Map/zone transition" as
an autosave *trigger*. §4 covers position/velocity as `shared`, which is frame-to-frame motion
inside a map — not which map. That omission made "log in after a crash" undefined behavior rather
than a bug, and it is the root cause of the raid-instance and mid-sail cases below.

**Login resolution — one rule, applied in order:**

1. If `transit` is non-null, the character arrives at the **destination**'s `longship_dock`
   regardless of elapsed time. The crossing is committed at boarding and the fare is already
   spent, so this honors `15_maps_system/MAP_CONNECTIONS.md` §8.3's player-favorable default and
   gives it the state it needs to actually work.
2. Else if `current_map` names a map that is **instanced** (a raid stage or finale arena) or is
   **absent from the world graph**, resolve to the character's **bind point**
   (`10_systems/DEATH_PENALTY.md` §4) — the value that already exists for exactly this purpose.
   A dissolved instance must never be a login destination: stage exits are objective-locked
   (`10_systems/social/RAID.md` §4), so loading into one with no instance behind it strands the
   character inside geometry with no route out.
3. Else load `current_map` at `spawn_point`, falling back to that map's `main` spawn.

This is the login twin of the invariant `70_integrations/WORLD_CHANNELS.md` §8 already states for
channel handoff — *never left "in transit" with no live process on either side*.

### 2.1 Time boundaries — daily and weekly resets

Several systems grant time-gated rewards — the raid **first-clear-of-the-day** bonus
(`10_systems/social/RAID.md` §6, `10_systems/LEVELING.md` §3.1) and the **weekly guild goal**
(`10_systems/social/GUILD.md`) — and need one shared, server-authoritative definition of "a day"
and "a week" so every feature resets together:

- **Day boundary:** a fixed **daily reset at 00:00 UTC**. All per-day flags (e.g. each raid's
  first-clear-of-the-day flag, per character) clear at that instant, server-side. UTC (not local
  time) is chosen so a fixed-time global reset is unambiguous and un-gameable by clock changes;
  revisit per-region local resets if the game ships timezoned shards (Open Questions).
- **Week boundary:** the daily reset on a fixed **weekly anchor day** (first-pass **Monday 00:00
  UTC**); weekly counters (guild-goal progress) clear then.
- **Not every counter is per character.** The boundaries above are shared, the *scope* is each
  owning doc's: guild-goal progress is guild-scoped, and the capsule weekly purchase-cap counter is
  **account**-scoped (`10_systems/GACHAPON.md` §1.3/§7, owner amendment PA-002) — it resets on the
  same week boundary but is not a per-character row. Its live-server home is the `account_time_gate`
  row in `70_integrations/DATABASE_PERSISTENCE.md` §3.1 (the account analogue of that doc's
  per-character `character_time_gate`); it needs no solo-build home, since the interim build ships
  no store (`10_systems/GACHAPON.md` §6).
- **Where the flags live:** per-character day/week flags and counters are `authority: server`
  fields on the `GameState` facade (§5) in the solo build — the client reads them, the server
  (future) owns the reset tick. The solo build applies the reset locally on load using the
  save's stored last-reset timestamp vs. the current clock.

Concrete reward numbers stay in each owning doc; this section owns only *when* the boundaries fall.

## 3. `authority: client`

| Data | Owning doc |
|---|---|
| Raw input state | `10_systems/CONTROLS.md` |
| Keybind map | `10_systems/CONTROLS.md` §5 |
| Camera position/mode/shake state | `10_systems/CAMERA.md` §9 |
| UI preferences (window layout, toggle states, tracked-quest selection, damage-number visibility) | `10_systems/HUD.md`, `10_systems/QUESTS.md` |

`client` data is never validated or overwritten by a server, even in the live build — it is
purely local and does not represent anything the game world needs to agree on.

## 4. `authority: shared` — position/velocity

Position and velocity are the one pairing tracked by both sides at once: the client moves the
character immediately on input for responsiveness (P1, snappy), and — once a server exists — the
server periodically reconciles, accepting the client's position if it is plausible against its
own simulation and correcting it otherwise. The interim solo build has no server to reconcile
against, so position/velocity are effectively client-simulated only for now; they are still
tagged `shared` because that is their permanent shape once networked. The concrete reconciliation
algorithm (tolerance envelope, correction/snap method, speed-cap displacement margin) is owned by
`70_integrations/GAMEPLAY_SIMULATION.md` §2 (backend wave); this doc keeps owning only
the `shared` tag's meaning.

## 5. The solo build: a `GameState` facade over a local save

`00_vision/PILLARS.md` P6 requires the client to be written against a server-authoritative
*boundary* even while running solo. Concretely: every system reads and writes persisted state
through one **`GameState` facade** rather than touching a save file or a future network call
directly, so swapping the backing store later (local file → networked client) never requires
changing calling code. This doc fixes the **data model** (§1–§4) and the **cadence** (§6) that
facade must serve; the GameState save-facade autoload is established in
`30_engineering/ENGINEERING_STANDARDS.md`; its detailed interface/class design is coding-pass
territory.

## 6. Save slots & autosave cadence (solo build)

- **4 character save slots** per install (quota owned by `70_integrations/ACCOUNTS_AUTH.md`
  §2.2, raised 3→4 by owner directive — this doc only mirrors the count; the
  player-facing roster flow is `10_systems/ACCOUNT.md`), each an independent character
  (own `server`-tagged state, §2). Keybinds and UI prefs (§3) live in one shared
  **account-level** client config file, independent of the slots, so rebinding a key is not
  per-character.
- **Autosave triggers** (write the active slot's `GameState` to disk):

| Trigger | Rationale |
|---|---|
| Level-up | A milestone worth never losing to a crash |
| Quest turn-in | Same — a completed reward should be durable immediately |
| Map/zone transition | A natural, low-risk save point between activities |
| Periodic timer, every 60 s | Backstop for long uninterrupted sessions in one zone |
| Clean application quit | Final flush |

- **Write durability and an unreadable slot .** A save is written to
  `slot_N.tmp` and **atomically renamed** over the live file, so a write interrupted by a crash or
  power loss — the 60 s autosave is the likely window — can never destroy the previous good save.
  If a slot is nonetheless unreadable, the roster shows it as **"Corrupted — cannot load"**: it is
  never offered as an empty slot and never auto-deleted. Partial recovery is **not** attempted,
  because §8 already forbids silently dropping an unrecognized field, so the only in-spec branch
  is to fail closed and keep the bytes for manual recovery. P2 applies to saves as much as to
  loot — the game never quietly discards a character.

File format and on-disk layout are `30_engineering/ENGINEERING_STANDARDS.md`'s; this doc fixes
only the slot count, the trigger table, and the durability rule above.

## 7. What is never trusted from the client

Even with no live server to defend against, the `GameState` facade enforces these locally so the
same code path holds unchanged once a real server exists — the solo build is a rehearsal for the
boundary, not an exception to it:

- No self-assigned drop `rarity`/`qty`/pool result (`10_systems/DROPS.md` §9).
- No minted items or `shards`, and no self-assigned drop the character wasn't tagged for
  (`10_systems/INVENTORY.md` §9).
- No client-recomputed derived stat treated as truth over the facade's stored value
  (`10_systems/STATS.md` §8).
- No "reroll until success" on enhancement attempts (`10_systems/ENHANCEMENT.md` §6).
- No skipped `essence_cost`/cooldown/prereq gate on skill or quest actions
  (`10_systems/SKILL_SYSTEM.md` §8, `10_systems/QUESTS.md` §9).

## 8. `save_version` — migration/versioning field

Every save file carries a `save_version` integer. On load, if it is lower than the build's
current version, a migration step runs (owned by `30_engineering/ENGINEERING_STANDARDS.md`, whose
minimum shape is now fixed by amendment **ES-005**: version starts at 1, migrations are ordered
pure `v(n) -> v(n+1)` functions shipped in the same commit as the shape change, and the facade
refuses to write before the current version's migration exists) before
any system reads through the facade; an unrecognized *future* `save_version`
(the file is newer than the running build) refuses to load rather than silently truncating data.
No system may drop an unrecognized field silently — an unknown field is a migration bug, not
ignorable input.

### 8.1 Save *content* drift — a save holding a retired content ID

§8 versions the save's **shape**. This rules on its **content**: what happens when a save
references an `item_equip_NNNN`, `skill_<line>_NNN`, `quest_NNN` or `map_NNN` the running build no
longer has. Law 3's immutability makes this rarer than in most games, but not impossible — the tree
has already appended `npc_121` and `quest_121`–`139` past their earlier caps, and a content revert
or a botched migration produces the same state.

It needs a ruling because the two obvious behaviors are both already forbidden. `Database`'s
getters **hard-error on an unknown ID** (`30_engineering/CODING_PASS_BRIEF.md` §4.2, fail loud in
dev), so a naive load makes the character permanently unloadable — and §6 forbids the escape hatch:
a character is *never auto-deleted, and the game never quietly discards a character*.

**Ruled: quarantine.** The character always loads.

1. **Resolution failures are caught at the facade, never deep in a system.** `GameState` resolves
   content IDs on load and handles the miss itself; no gameplay system ever calls `Database` with an
   id straight out of a save file. This is what keeps the hard-error contract intact — it stays
   loud for the bug it exists to catch (a broken *reference*, which the validator should have caught
   first) and never fires on the drift case.
2. **The unresolvable entry is kept verbatim.** It holds its inventory slot or quest row, is
   **inert** — not equipped, not contributing stats, not sellable, not tradeable, not counted toward
   a quest — and is never rewritten. Nothing is dropped, so §6's no-quiet-discard rule holds.
3. **It rehydrates automatically if the ID returns.** A content revert or a later migration restores
   the entry unchanged, precisely because step 2 never overwrote it. This is the property the other
   two options give up.
4. **It emits telemetry, not silence** — the id, the character, the `save_version`
   (`70_integrations/TELEMETRY_ANALYTICS.md`; operationally it is an
   `70_integrations/OPERATIONS_RUNBOOK.md` §1 signal, since a spike means a bad content deploy).
5. **The player is told once, plainly**, that an item is unavailable in this version. Quarantined
   state is visible, not hidden — a silently inert item reads as a lost item.
6. **Refusing the load stays reserved for exactly one case**: a `save_version` *newer* than the
   running build (§8). That is a shape problem with no safe partial read; this is not.

The rejected alternatives, so they are not re-litigated: *drop with telemetry* is the cheapest to
implement and violates §6 — the drop is permanent and the player's item is gone. *Refuse the load*
turns one retired ID into an unplayable character, which is a worse outcome than every value that
ID could possibly have carried.

## 9. Offline → online migration (one-way import)

Intent: a character built in the interim solo build should be importable **once** into a future
live server, never the reverse (a live character cannot be exported back down into a solo save).
This is a real risk, not a formality: a local save file is, unlike a real server, editable by
whoever holds it, so a naive "trust the file" import would let a hand-edited save inject an
illegally-progressed character into the live economy. The *validation* pass — re-derive `level`
from raw `exp`, bounds-check every id and ceiling, recompute all derived stats, fail closed — is
`70_integrations/ACCOUNTS_AUTH.md` §2.4's and is not restated here.

### 9.1 Provenance — legality is not the same as authenticity

§2.4's pass answers *"is every value legal?"* It never answers *"could this character have earned
this?"*, and those are different questions. A save hand-edited to Lv 82 with a two-billion-`shards`
wallet and a bank of `+9` legendaries passes every legality check individually — each value sits
under its own structural ceiling — while representing years of farming that never happened. Whatever
the import accepts is what the server trusts forever after, so the failure lands on the economy at
launch rather than gradually.

**Ruled: a player-held file can never establish provenance, so the import does not try.** Signing
the save with a client-side HMAC is adopted as a **speed bump only** — it stops the text-editor
attack, which is where the volume is, and stops nothing else, because the key ships in the binary
the attacker owns. It is never cited as a reason to trust a value. The load-bearing rules are these
four:

1. **Progression carries; wealth does not carry at face value.** `level`/`exp` (re-derived),
   skill ranks, quest history and worn equipment import as validated by §2.4. The `shards` wallet
   and stackable materials import **clamped**, never accepted as stated.

2. **The clamp is a formula over numbers this tree already owns, not a new constant.** The ceiling
   is the most a character could have *earned* over the save's recorded playtime at the maximum
   authored acquisition rate — `10_systems/ECONOMY.md`'s faucet rates and `10_systems/DROPS.md`'s
   anchors, evaluated against `10_systems/LEVELING.md`'s hours-per-level anchors. No number is
   minted here: a clamp with its own invented constant would be a balance decision smuggled into a
   security rule, and it would rot the moment ECONOMY retunes.

3. **Exp must be reachable in the time claimed.** Derived `level` is rejected if the recorded
   playtime cannot produce that much `exp` at `10_systems/LEVELING.md`'s maximum authored rate. This
   is the cheap gate that catches the naive edit, and it is the reason the clamp above has a
   denominator at all. It has a known ceiling: playtime is itself a field in the attacker's file, so
   a forger who also inflates playtime defeats it — which is precisely why rule 1 exists rather than
   this gate alone.

4. **The anti-replay lock lives outside the imported file.** It is keyed on the **account** and a
   server-minted import token, and is one import per account, ever — not on any identity carried in
   the save. A lock whose key is a field in the attacker's own unsigned file is not a lock.

**Once a live server exists, this section stops mattering.** Server-side play writes an append-only
`wallet_ledger` (`70_integrations/DATABASE_PERSISTENCE.md` §3.2) and the balance is reconstructable
from it, so nothing is ever accepted as stated again. The rules above exist for exactly one
transition — offline history, of which no server record exists and none can be manufactured. Nothing
here is a template for any later flow.

## 10. Session entry — login → character select → channel select → connect

Reaching the world is four ordered stages, each narrowing what the session may act as: an
account, then one of its characters, then one copy of the world, then a live connection. Every
stage's rules are owned by a sibling and are **linked, never restated** (Law 2) — this section is
the index that no single sibling provides, plus the two facts that are genuinely this doc's:
where §2.2's login resolution sits in the order, and what the flow leaves behind in the save.

| Stage | What it establishes | Owner doc (cited, not restated) | Interim solo build |
|---|---|---|---|
| 1. Credential login | Which account is acting | `70_integrations/ACCOUNTS_AUTH.md` §3.1/§3.3 — username + password, where §3.1 fixes the username as the login handle (never an email, never a character `nickname`) | Stubbed: one install is one implicit account, no credential prompt (`70_integrations/ACCOUNTS_AUTH.md` §7) |
| 2. Character select | Which character's `GameState` is bound — one per session | `70_integrations/ACCOUNTS_AUTH.md` §4.1; player-facing roster and creation `10_systems/ACCOUNT.md` §1/§2 | The one live stage: the roster screen reads the §6 local save slots through the facade |
| 3. Channel select | Which copy of the resolved login map the character enters | `70_integrations/WORLD_CHANNELS.md` §1/§3/§7 — that doc owns channel selection entirely, including which of its §3 rules an explicit pick overrides and what a capped or vanished target does | Stubbed: one implicit `channel_01`, never chosen and never crossed (`70_integrations/WORLD_CHANNELS.md` §9) |
| 4. Connect | The live connection bound to account + character; world simulation begins | `70_integrations/ACCOUNTS_AUTH.md` §4.2 gateway binding | Stubbed: no gateway — the facade loads the slot and play begins |

The wire sequence carrying all four stages is `70_integrations/NETWORK_PROTOCOL.md` §9.2/§9.3's
to mint and shape; this doc fixes the ordering facts below and nothing about packets.

**§2.2 resolves before stage 3, and stage 3 is scoped to the resolved map.** §2.2's login
resolution answers *which map*; stage 3 answers *which channel of it*. The order matters because
the two disagree exactly when it counts: a character logging in with `transit` non-null arrives at
the **destination's** `longship_dock`, not at `current_map`, and one whose `current_map` is a
dissolved raid instance resolves to their bind point — a map with channels, where the stored one
has none at all (`70_integrations/WORLD_CHANNELS.md` §1 Exemption 2). A picker keyed on the
stored `current_map` would offer channels of a map the character never loads into.

**No channel index is written to the save.** A channel is ops/routing metadata, not game content
(`70_integrations/WORLD_CHANNELS.md` §1), so it joins no §2 truth-ledger row: §2.2 saves
`current_map` and `spawn_point` and deliberately not a channel. A character who logs out on
channel 3 does not log back into channel 3 — stage 3 runs again. Persisting it would save a
pointer to a map process that §7's teardown grace is free to destroy while the character is away,
which is the dissolved-destination hazard §2.2 exists to prevent. **This scopes to the save file,
not to live session state:** a reconnect inside `70_integrations/ACCOUNTS_AUTH.md` §4.3's 90 s
grace re-runs stage 4 only and is re-bound to the channel its still-live map process holds
(`70_integrations/NETWORK_PROTOCOL.md` `op_0091`), never re-picked — a resumed blip is not a new
session entry.

**A relog does not launder combat state.** The in-combat flag is `authority: server` (§2), so it
is session truth the server holds, not a client-side timer a disconnect clears. It therefore
survives logout and is still set when stage 3 runs, and the entry path inherits
`70_integrations/WORLD_CHANNELS.md` §4's combat lock on the same terms as an in-session switch
with no separate rule needed. Without that, quitting and signing back in would be a strictly
better channel switch than the switch — free of the cooldown, the combat lock, and the fight.

### 10.1 In-session channel switching

Switching channels mid-session is stage 3 taken again without re-running stages 1, 2, or 4 — the
account, the bound character, and the live connection all survive it, which is what separates a
switch from a relog. `70_integrations/WORLD_CHANNELS.md` §4 owns every semantic (what moves, the
30 s cooldown, the 5 s combat lock, severed mob engagement, resuming at the destination's `main`
spawn) and is not restated here. This doc adds one scoping fact it owns:

**A switch is a free in-session UI action, not travel.** It costs no `shards` and crosses no
world-graph edge — the character stays on the same `map_NNN`, so no §2 row changes and the save
is untouched. The **no-free-warps** law (`docs/WORLD_PLAN.md`, `15_maps_system/MAP_CONNECTIONS.md`)
governs movement *between* maps and does not reach a same-map channel hop. What rations a switch
is `70_integrations/WORLD_CHANNELS.md` §4's cooldown and combat lock, never a fare.

All of §10 is **designed but server-deferred**. No live authentication and no multiplayer channels
ship in the interim build: stages 1, 3, and 4 are stubs behind the §5 facade, so the solo client
already calls the shape it will call once a server exists (`00_vision/PILLARS.md` P6) without any
of it being real yet.

## Open Questions

- **None.** Every entry below is a landed ruling, kept for provenance; new unknowns are
  appended here per CLAUDE.md Law 4.
- **Resolved — the channel index is routing state, not save state.** §10 rules that no channel
  joins a §2 row and that stage 3 re-runs on every fresh entry, with one carve-out: an
  `70_integrations/ACCOUNTS_AUTH.md` §4.3 in-grace reconnect re-binds the live process's channel
  rather than re-picking it. Channel *selection* policy itself — which of
  `70_integrations/WORLD_CHANNELS.md` §3's four rules an explicit pick overrides, and what a
  capped or torn-down target does — stays that doc's, which claims "selected *how*" in its own
  preamble; an earlier revision of this section ruled it from here and contradicted
  `70_integrations/NETWORK_PROTOCOL.md` `op_0200` in the process (Law 2).
- **Resolved (amendment ES-005) — `save_version`'s migration framework has its shape, and the
  three cheap things land now.** `30_engineering/ENGINEERING_STANDARDS.md` fixes the minimum
  shape (version starts at 1, ordered pure `v(n) -> v(n+1)` functions, migration ships in the
  same commit as the shape change, atomic `.tmp`-then-rename writes). The ordering hazard this
  entry named is closed by three rules: **(a) refuse, never guess** — a save whose
  `save_version` is newer than the running build fails closed with a clear message rather than
  load-and-truncating, which eliminates the silent-data-loss class in one comparison;
  **(b) a frozen fixture corpus** — fresh character, mid-arc-1, post-2nd-job, full inventory,
  maxed charter — committed before launch, because those saves cost nothing to author now and
  are impossible to reconstruct later; **(c) the v1→v1 identity migration written first**, so
  the runner's shape is proven while the stakes are zero. Migrations run **on load**, not as a
  separate upgrade step: a player who never opts in is exactly the player whose save silently
  rots. Concrete per-version transforms remain coding-pass work.
- **Resolved — the offline→online import re-derives and range-checks; it does not trust stored
  derived values.** `70_integrations/ACCOUNTS_AUTH.md` §2.4 carries the algorithm: `level` is
  re-derived from raw cumulative `exp` and stat growth re-simulated, and every item
  ID/`enhance_level`/`rarity` is range-checked against `docs/ID_REGISTRY.md` and
  `10_systems/ITEMS.md`/`10_systems/ENHANCEMENT.md` bounds. Option (c) — restricting import to
  a subset — is rejected: it discards the character the player actually played, which is the
  only thing import exists to preserve.
- **Resolved — the `shards` wallet and bank are per-character**, for the solo build and the
  interim server. An account-shared purse or vault is a later, explicitly opt-in addition.
- **Resolved — local-disk only; no cloud save or multi-device sync** until a server exists.
  Sync without a server means conflict resolution between two local files with no authority to
  arbitrate, which is how saves get lost.
- **Resolved — §2.2 carries a location row**, so a character's current map and spawn point are
  persisted truth rather than an assumption; login resolves an instanced or missing map to the
  character's bind point rather than into a dissolved instance
  (`10_systems/social/RAID.md`).
