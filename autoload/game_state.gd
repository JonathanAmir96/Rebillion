extends Node

## The save facade. Field list owned by `docs/30_engineering/CODING_PASS_BRIEF.md` §4.3; every
## shape (types, ranges, semantics) stays in the cited section — this file is a name-and-authority
## contract, not a second copy of the schema (CLAUDE.md Law 2).
##
## **This is the only writer of save data.** Nothing else in the codebase touches it directly.
##
## Every field carries its `client` / `server` / `shared` tag at declaration
## (`10_systems/PERSISTENCE.md` tag taxonomy). A field declared without a tag is the bug: the
## tags are what make the later server split a mechanical move rather than a call-site audit.
##
## Server-side column names are `70_integrations/DATABASE_PERSISTENCE.md` §3.1's, so a field named
## here already exists on both sides of the split.
##
## M0 declares the fields and writes nothing: save/load is M6, and ES-005 forbids writing a save
## before the identity migration for the current `save_version` exists.

## Unix seconds. `-1` = the SQL `NULL` of the corresponding `timestamptz` column.
const TS_UNSET: int = -1

# --- Identity (`server`) — ACCOUNTS_AUTH §2/§5; 10_systems/ACCOUNT.md ---
## `server` — `character.nickname`. Globally unique; a GLOSSARY token, never a local `name`.
var nickname: String = ""
## `server` — `character.hair` / `face` / `hair_color` / `skin`, `style_*_NN` ids
## (`10_systems/ACCOUNT.md` §3). Stored as ids, never art refs.
var appearance: Dictionary = {}
## `server` — the account roster slot this character occupies (`ACCOUNTS_AUTH` §2).
var roster_slot: int = -1

# --- Job (`server`) — 10_systems/JOBS.md §0/§1.2 ---
## `server` — `character.job_line`.
var job_line: StringName = &""
## `server` — `character.spec`; empty below Lv 40 (JOBS §0's 14 tokens).
var spec: StringName = &""
## `server` — `character.spec_rechoice_available_at`; JOBS §1.2's re-choice cooldown gate.
var spec_rechoice_available_at: int = TS_UNSET

# --- Progression (`server`) — 10_systems/LEVELING.md §1 / §4.1 ---
## `server` — `character_progress.level`.
var level: int = 1
## `server` — `character_progress.exp_total`.
var exp_total: int = 0
## `server` — `character_progress.exp_into_level`.
var exp_into_level: int = 0
## `server` — `character_progress.rested_exp`. Accrual is computed on login from
## `last_logout_ts`; the client never banks it (LEVELING §4.1).
var rested_exp: int = 0
## `server` — `character_progress.last_logout_ts`. The accrual input, and the §9 import's
## anti-replay anchor.
var last_logout_ts: int = TS_UNSET

# --- Session pools (`server`) — 10_systems/COMBAT_FORMULA.md §16 ---
## `server` — `session_snapshot.life_current`.
var life_current: int = 0
## `server` — `session_snapshot.essence_current`.
var essence_current: int = 0
## `server` — `session_snapshot.in_combat`. **Persists across logout** — it is what stops
## quit-to-escape, so a session-only flag is a live exploit.
var in_combat: bool = false
## `server` — `session_snapshot.combat_last_hit_ts`.
var combat_last_hit_ts: int = TS_UNSET

# --- Stats (`server`) — 10_systems/STATS.md §7–§8 ---
## `server` — `character_stats.{might,finesse,focus,fortune}_free`. The free-point allocation
## **only**: derived stats are never stored, they recompute from level + free points + worn gear.
var free_points: Dictionary = {}

# --- Inventory & equipment (`server`) — 10_systems/INVENTORY.md §1/§7, ITEMS.md §2 ---
## `server` — `inventory_slot` rows, 3 carry tabs + bank.
var inventory: Dictionary = {}
## `server` — `inventory_tab_expansion.slots_unlocked`.
var tab_expansion: Dictionary = {}
## `server` — `equipment_worn`, keyed by slot token, holding an **item instance**, never a bare
## item id: two copies of the same `item_equip_NNNN` differ per instance (DROPS §5.5).
var equipment_worn: Dictionary = {}
## `server` — `item_instance` rows: `enhance_level`, `soft_pity_fails`, rolled `rarity`, rolled
## affixes (`10_systems/ENHANCEMENT.md` §3/§6; `10_systems/ITEMS.md` §5/§10).
var item_instances: Dictionary = {}
## `server` — the `shards` wallet (`10_systems/ECONOMY.md`; `10_systems/INVENTORY.md` §3).
var shards: int = 0

# --- Quests & skills (`server`) ---
## `server` — `quest_state`: flags, per-step progress, and the completed set
## (`10_systems/QUESTS.md` §3).
var quest_state: Dictionary = {}
## `server` — `skill_rank`. The point pool is derived, never stored
## (`10_systems/SKILL_SYSTEM.md` §2/§3).
var skill_ranks: Dictionary = {}
## `server` — `session_snapshot.cooldowns`; snapshot on save, in-memory at runtime
## (`10_systems/SKILL_SYSTEM.md` §5).
var skill_cooldowns: Dictionary = {}
## `server` — `session_snapshot.status_effects` (`10_systems/STATUS_EFFECTS.md` §1).
var status_effects: Dictionary = {}

# --- Location (`server`) — 10_systems/PERSISTENCE.md §2.2 ---
## `server` — `character.bind_map` (`10_systems/DEATH_PENALTY.md` §4).
var bind_map: StringName = &""
## `server` — `character.bind_spawn`.
var bind_spawn: StringName = &""
## `server` — `character.current_map`. §2.2's login ladder reads all three location fields, so
## all three must be written.
var current_map: StringName = &""
## `server` — `character.spawn_point`.
var spawn_point: StringName = &""
## `server` — `character.transit`: `{route_id, boarded_at}` mid-crossing, else empty.
var transit: Dictionary = {}

# --- Monetization-adjacent state (`server`) — both excluded from PERSISTENCE §9's import ---
## `server` — `charter_state` (`10_systems/BATTLE_PASS.md` §7).
var charter_state: Dictionary = {}
## `server` — `capsule_state` (`10_systems/GACHAPON.md` §7).
var capsule_state: Dictionary = {}

# --- Collections & cosmetics (`server`) ---
## `server` — `collection_state` (`10_systems/COLLECTIONS.md` §8).
var collection_log: Dictionary = {}
## `server` — cosmetic ownership and the equipped loadout (`10_systems/COSMETICS.md` §7).
var cosmetics: Dictionary = {}

# --- Gates and versioning (`server`) ---
## `server` — `character_time_gate` / `account_time_gate` daily & weekly counters
## (`10_systems/PERSISTENCE.md` §2.1).
var gate_counters: Dictionary = {}
## `server` — `character.save_version`. Integer starting at **1**, written from the **first**
## save, never retrofitted (`10_systems/PERSISTENCE.md` §8; ES-005).
var save_version: int = 1

# --- Predicted movement (`shared`) — 10_systems/PERSISTENCE.md §4 ---
## `shared` — client predicts, server reconciles. **Not persisted mid-run**: a restart resumes at
## the location fields above, never at the last pixel.
var position: Vector2 = Vector2.ZERO
## `shared` — see `position`.
var velocity: Vector2 = Vector2.ZERO

# --- Local preferences (`client`) — account-level, not per-character ---
## `client` — keybind map (`10_systems/CONTROLS.md` §5). Rebinding a key is not a character edit.
var keybinds: Dictionary = {}
## `client` — camera mode and state (`10_systems/CAMERA.md` §9).
var camera: Dictionary = {}
## `client` — window layout, toggles, tracked quest, damage-number visibility
## (`10_systems/HUD.md`).
var ui_preferences: Dictionary = {}
