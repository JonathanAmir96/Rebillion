# ANIMATION_STATES.md — The 12-State Animation Registry

References: 00_vision/GLOSSARY.md, 00_vision/SCOPE.md, 40_assets/ART_BIBLE.yaml,
40_assets/ANIMATION_TIMING.md, 40_assets/SKILL_ANIMATION.md,
10_systems/AI_BEHAVIOR.md, 15_maps_system/MAP_TRAVERSAL.md, 10_systems/COMBAT_FORMULA.md,
10_systems/STATUS_EFFECTS.md, 10_systems/SPAWN.md, 10_systems/DEATH_PENALTY.md, 10_systems/STATS.md,
20_schemas/monster.schema.md, 20_schemas/npc.schema.md, 20_schemas/skill.schema.md,
30_engineering/ENGINEERING_STANDARDS.md, docs/VALIDATION.md, docs/ID_REGISTRY.md

Owner doc for the 12 animation states in `00_vision/GLOSSARY.md` — the complete, closed set; no
entity of any kind uses a 13th token, and no doc may invent one
(`15_maps_system/MAP_TRAVERSAL.md` §7 already leans on this closure when it declines to add a
`swim` state). This doc fixes, per state: its purpose, whether it loops or plays once, its
frame-count budget, what cancels it and what it cancels, and — via the required-set matrix (§5) —
which of the 12 tokens each entity class must declare in its `animation_states` field
(`20_schemas/monster.schema.md`) for `docs/VALIDATION.md` check 6 to pass.

**What this doc does not own:** pixel/silhouette/palette treatment and the 9 locked frame-count
numbers themselves (`40_assets/ART_BIBLE.yaml`, cited in §2, never re-derived); *why* an
`ai_profile` enters `windup`/`chase`/`flee`/etc., or which profile does what
(`10_systems/AI_BEHAVIOR.md`, cited throughout); jump/fall/climb kinematics and platforming physics
(`15_maps_system/MAP_TRAVERSAL.md`, cited in §1/§3); exact per-frame hit-frame indices and
clip-length timing (owned by `40_assets/ANIMATION_TIMING.md`); and per-skill
animation clip **IDs** (owned by `40_assets/SKILL_ANIMATION.md`, cited by
`20_schemas/skill.schema.md` — a different namespace than the state tokens
this doc owns).

## 1. The 12-state registry

| # | Token | Purpose | Loop / One-shot |
|---|---|---|---|
| 1 | `idle` | No target/no input; ambient minimal-motion pose. The default state — nothing else is claiming priority. | Loop |
| 2 | `walk` | Grounded horizontal locomotion: player run input, or a monster's `patrol`/`chase`/`flee`/`return` movement (`10_systems/AI_BEHAVIOR.md` §1 table). Doubles as the flight-loop for airborne AI profiles — no separate `fly` token (§5.3). | Loop |
| 3 | `jump` | Rising phase of a jump arc (player jump input, or a monster's `chase` crossing a gap, `10_systems/AI_BEHAVIOR.md` §1). Kinematics owned by `15_maps_system/MAP_TRAVERSAL.md` §1. | One-shot (§1.1) |
| 4 | `fall` | Descending phase — post-apex, an unjumped drop off an edge, or a `one_way` drop-through (`15_maps_system/MAP_TRAVERSAL.md` §3). Never itself a damage event (`15_maps_system/MAP_TRAVERSAL.md` §2 — no fall damage). | One-shot (§1.1) |
| 5 | `climb` | The single, first-class climbing state for both ropes and ladders (`15_maps_system/MAP_TRAVERSAL.md` §4) — no separate rope-swing state. Player-only (§5.2). | Loop |
| 6 | `attack` | Physical/weapon damage-dealing clip. Its damage-relevant hit-frame is `ANIMATION_TIMING`'s to fix, not this doc's (§4). | One-shot |
| 7 | `cast` | Magic/skill clip for damage, heal, or buff ops (`10_systems/SKILL_EFFECTS.md`, cast through `10_systems/SKILL_SYSTEM.md`). Same hit-frame note as `attack` (§4). | One-shot |
| 8 | `hit` | Damage-reaction/flinch clip; plays alongside the hitstun window every landed hit applies (`10_systems/COMBAT_FORMULA.md` §11). | One-shot |
| 9 | `die` | Defeat clip. Unconditional top-priority interrupt (§3) — clears every status the instant it is entered (`10_systems/STATUS_EFFECTS.md` §1) and, for the player, gates the `10_systems/DEATH_PENALTY.md` respawn flow. | One-shot |
| 10 | `telegraph` | The wind-up "tell" pose `10_systems/AI_BEHAVIOR.md` §2 requires before an elite/boss committed attack (`40_assets/ART_BIBLE.yaml` `animation.telegraphs`: "boss/elite attacks need a distinct wind-up pose frame") — the fairness read that makes a hard-hitting attack dodgeable. | One-shot |
| 11 | `phase_shift` | Boss-only transition clip entered the instant a `life_threshold_pct` crossing fires (`10_systems/AI_BEHAVIOR.md` §14–15); the boss is invulnerable/untargetable and all statuses/CC suspend for its duration (`10_systems/STATUS_EFFECTS.md` §1). | One-shot |
| 12 | `spawn` | Entrance flourish for an elite/boss zone-spawn or a mid-fight summon (`10_systems/SPAWN.md` §6) — invulnerable/untargetable throughout, so the entrance can't be punished before it's even seen. In addition to, never a replacement for, `telegraph`. | One-shot |

### 1.1 Loop vs. one-shot, precisely

- **Loop** (`idle`, `walk`, `climb`): the clip repeats for as long as the state is active; frame
  count is chosen for a clean repeat, not a fixed duration.
- **One-shot** (the other 9): the clip plays through its frames exactly once per entry and does not
  restart mid-playback; re-entering the state (a second swing, a second hit) restarts it from frame
  0. `jump`/`fall` are the one nuance: with only a 1–2 frame locked budget
  (`40_assets/ART_BIBLE.yaml`), "play through once" and "hold a pose" are functionally the same
  thing — the clip plays its 1–2 frames once, then holds the last frame for as long as the
  rise/descent lasts (a physics duration owned by `15_maps_system/MAP_TRAVERSAL.md` §1, not a
  clip-length one) rather than looping.

## 2. Frame budgets

### 2.1 Locked (9 states — `40_assets/ART_BIBLE.yaml` `animation.frame_budgets`; do not edit)

| Token | Budget | ART_BIBLE key |
|---|---|---|
| `idle` | 2–4 | `animation.frame_budgets.idle` |
| `walk` | 6–8 | `animation.frame_budgets.walk` |
| `jump` | 1–2 | `animation.frame_budgets.jump` |
| `fall` | 1–2 | `animation.frame_budgets.fall` |
| `climb` | 4–8 | `animation.frame_budgets.climb` (widened by AB-006) |
| `attack` | 4–8 | `animation.frame_budgets.attack` (widened by AB-006) |
| `cast` | 4–8 | `animation.frame_budgets.cast` (widened by AB-006) |
| `hit` | 2–3 | `animation.frame_budgets.hit` |
| `die` | 4–6 | `animation.frame_budgets.die` |

These 9 numbers are `meta.status: locked` (owner Agent-3) in `40_assets/ART_BIBLE.yaml` — this doc
cites them and does not restate the reasoning behind any figure.

### 2.2 Extension budgets (3 states — **blessed, amendment AB-003**)

`40_assets/ART_BIBLE.yaml` `animation.frame_budgets` predated 3 of this doc's 12 tokens. The
budgets below were this doc's proposal; the owner blessed them **unchanged** and they now sit
in that file's `animation.frame_budgets` under amendment **AB-003**. They are canon — the
content pass and the art pass may author against them, and
`70_integrations/ART_GENERATION_RUNBOOK.md` §5's hold on these three states is lifted:

| Token | Proposed budget | Rationale |
|---|---|---|
| `telegraph` | 2–3 | A wind-up "tell" is one held pose read at a glance — shorter than a full `attack` (4–6) or `cast` (4–8) but needs at least 2 frames to read as a distinct pose rather than a single flash frame, consistent with `animation.telegraphs`'s "distinct wind-up pose" language. |
| `phase_shift` | 4–6 | An authored transition beat, not a hit reaction — budgeted like `attack`/`die` rather than the terser `telegraph`/`hit`, long enough to read as a distinct event across an invulnerable window (`10_systems/STATUS_EFFECTS.md` §1). |
| `spawn` | 3–5 | Between `telegraph`'s terseness and `attack`/`cast`'s full budget — an entrance beat needs to read clearly (`10_systems/SPAWN.md` §6's "something dangerous just arrived") without the frame count of a full action clip. |

Blessed as proposed (AB-003); the rationale column is the reasoning the owner adopted.

## 3. Interrupt rules

Priority ladder, highest first — a lower-priority state can never preempt a higher one already
playing:

1. **`die`** — unconditional. Entering `die` "exits this machine entirely from any state and clears
   all statuses" regardless of what was playing (`10_systems/AI_BEHAVIOR.md` §1, for monsters;
   `10_systems/DEATH_PENALTY.md` §1 for the player). Nothing below can prevent or outlast a `die`
   entry.
2. **Boss `phase_shift` entry** — a `life_threshold_pct` crossing "interrupts immediately — even
   mid-`windup`/`attack` — rather than waiting for `recover`" (`10_systems/AI_BEHAVIOR.md` §15);
   this cuts off an in-progress `telegraph`/`attack`/`cast` on a boss the instant the threshold is
   crossed. Boss-tier only.
3. **`hit` (heavy class only)** — a **heavy** hit (crit, a `knockback`-carrying skill, or damage
   ≥8% of target max `life`; exact thresholds `10_systems/COMBAT_FORMULA.md` §11, not restated)
   interrupts a `normal`/`elite` monster mid-`cast` unless it is flagged super-armored, and
   interrupts a player mid-`cast` unless the player is in i-frames or under a stability effect
   (`10_systems/COMBAT_FORMULA.md` §11–12). `boss` entities carry super-armor outside
   scripted-vulnerable windows, so `hit` typically layers as a flinch on a boss without canceling
   its `attack`/`cast`/`telegraph`. A **light** hit's shorter hitstun (0.12 s,
   `10_systems/COMBAT_FORMULA.md` §11) is not stated by that doc to force a full clip interrupt —
   treat it as a non-canceling flinch. See Open Questions for this rule's `attack`/`telegraph`
   coverage gap.
4. **Everything else** — ordinary FSM transitions (§3.1); `idle`/`walk` never preempt anything, they
   are simply superseded whenever any other state's entry condition is met.

### 3.1 Per-state cancel notes

- **`climb`**: entered on `climbable`-shape overlap plus held climb input; ends only via its own
  three dismount rules (auto at either end, manual hop, or side-step onto solid ground —
  `15_maps_system/MAP_TRAVERSAL.md` §4) or a higher-priority interrupt above. While active it blocks
  *entry into* `attack`/`cast` outright — "basic attack and the skill bar are disabled in `climb`"
  (`15_maps_system/MAP_TRAVERSAL.md` §4) — the player must dismount first; that is a gate, not a
  cancel. Whether a landed hit itself forcibly dismounts a climbing player is not addressed by any
  doc (Open Questions).
- **`telegraph`/`attack`/`cast`** (a monster's committed `windup`/`attack`): a leash-radius breach
  never interrupts these — "the leash check is suspended for the duration of an already-committed
  `windup`/`attack`" (`10_systems/AI_BEHAVIOR.md` §2) — `return` waits for the clip to finish (or
  for a higher-priority interrupt above).
- **`spawn`/`phase_shift`**: both run under invulnerability/untargetability for their full duration
  (`10_systems/SPAWN.md` §6; `10_systems/STATUS_EFFECTS.md` §1) — nothing damage-based can cut
  either short; they resolve on their own timer (`phase_shift`'s default `phase_shift_duration_s`
  1.5 s, `10_systems/AI_BEHAVIOR.md` §15).
- **`jump`/`fall`**: transition into each other automatically at the arc's apex
  (`15_maps_system/MAP_TRAVERSAL.md` §1); either is preempted by mounting a `climbable` shape
  mid-air, or ends on landing (→ `idle`/`walk`).

## 4. The hit-frame boundary (`attack`/`cast`)

This doc fixes only that `attack`/`cast` are one-shot clips inside the §2 frame budget. **Exactly
which frame** inside that clip fires the damage signal — the "hit-frame" — is `ANIMATION_TIMING`'s
contract, not this doc's: `30_engineering/ENGINEERING_STANDARDS.md` already anchors the coding-pass
convention that "the animation's hit-frame (ANIMATION_TIMING) emits the signal combat listens for —
damage never on a duplicate timer." This doc does not assign a frame index, does not derive one
from `haste` (attack-speed conversion is `10_systems/STATS.md` §5's, and it scales the whole clip's
*playback rate*, not this doc's frame *count* — no reason found here to reopen
`00_vision/GLOSSARY.md`'s closed haste-split question on that basis), and does not restate
`10_systems/SKILL_EFFECTS.md`'s damage-scaling math. Exact per-frame timing lives in
`40_assets/ANIMATION_TIMING.md` (now authored — see Open Questions).

## 5. Required-set matrix (per entity class)

Six entity classes. This is the set `docs/VALIDATION.md` check 6 ("include every state required
for their entity class") enforces. Every row is a **floor, not a ceiling** — an entity may declare
additional states its movement/kit calls for (e.g., `20_schemas/monster.schema.md`'s own worked
example gives an `aggressive_charger` elite both `jump` and `fall` beyond its required set, since
that profile's dash "explicitly ignores edge-avoidance," `10_systems/AI_BEHAVIOR.md` §5); the
validator only fails a *missing* required state, never an extra one.

| Entity class | Required `animation_states` |
|---|---|
| **player** | `idle`, `walk`, `jump`, `fall`, `climb`, `attack`, `cast`, `hit`, `die` — every state except `telegraph`/`phase_shift`/`spawn` (exactly the 9 `40_assets/ART_BIBLE.yaml`-locked states; see Open Questions on where this is validated). |
| **normal mob** | `idle`, `walk`, `attack`, `hit`, `die`, plus `cast` when §5.1 applies. **Exception:** `kamikaze_burster` additionally requires `telegraph` even at `normal` tier (§5.2). |
| **elite** | normal mob's set (§5.1/§5.2 exceptions included) + `telegraph` + `spawn`. |
| **boss** | elite's set + `phase_shift`, unconditionally (`20_schemas/monster.schema.md` rule 8 now matches). |
| **summon** | normal mob's set + `spawn` (no `telegraph` — see Open Questions on tier overlap). |
| **npc** | `idle` required; `walk` optional (ambient wander, not yet authored by any doc — see Open Questions). No other token applies: NPCs carry no `stats`/`life` (`20_schemas/npc.schema.md`), so `hit`/`die` never apply, and no NPC has an `ai_profile` or climbs. |

Never required for any monster class: `jump`/`fall`/`climb`. `jump`/`fall` are optional extras for
a ground `ai_profile` whose movement can leave standing ground (a charging dash overshooting an
edge, `10_systems/AI_BEHAVIOR.md` §5; a drop-through while fleeing/converging, §4/§10). `climb`
never applies to any monster — no `ai_profile` in `10_systems/AI_BEHAVIOR.md` §3–14 mounts a
`climbable` shape; climbing is player-only (`15_maps_system/MAP_TRAVERSAL.md` §4).

### 5.1 Cast requirement (all non-player classes)

`cast` is required, in addition to a class's baseline row above, when **either**:

- the entity's `ai_profile` is `ranged_skirmisher` or `support_caller` (`10_systems/AI_BEHAVIOR.md`
  §8/§11 — a projectile windup and a buff/heal cast on an ally, respectively), **or**
- the entity carries `stats.spellpower` (`20_schemas/monster.schema.md`) — i.e., any monster whose
  kit scales on magic, regardless of which of the 12 profiles it uses.

For **boss** (`ai_profile: boss_scripted`, §5.4), evaluate both clauses against every
`phases[].base_profile` in its `phases[]` list (`10_systems/AI_BEHAVIOR.md` §15) as well as the base
entity's own `stats.spellpower` — a boss that ever borrows `ranged_skirmisher`/`support_caller` for
one phase needs `cast` in its set even if its default phase does not.

### 5.2 `kamikaze_burster` telegraph exception

`10_systems/AI_BEHAVIOR.md` §12 states the shared telegraph rule (§2, elite/boss only) has one
named exception: "`kamikaze_burster` always plays `telegraph` before detonating, even at `normal`
tier — an untelegraphed self-destruct would violate [fairness] regardless of monster tier." A
`normal`-tier `kamikaze_burster` therefore requires `telegraph` despite being `normal` — the one way
a `normal`-tier monster is required to carry it. `20_schemas/monster.schema.md` rule 8's
"known-required" list does not currently mention this exception; flagged in Open Questions.

### 5.3 Aerial profiles: `walk` doubles as fly (no new token)

`aerial_swooper` is the only one of the 12 `ai_profile`s that is airborne — it "ignores
ground/platform collision entirely at `patrol_altitude`" (`10_systems/AI_BEHAVIOR.md` §9). Rather
than add a `fly` token, an aerial-profile monster's `walk` clip **doubles as its patrol/chase
flight-loop**. This mirrors the precedent `15_maps_system/MAP_TRAVERSAL.md` §7 already sets for
`water_physics` maps — underwater movement "plays ordinary `jump`/`fall`/`walk` at the modified
curve" rather than adding a `swim` token, because "the 12-state `00_vision/GLOSSARY.md` set is
fixed and final." An aerial-profile monster's required set is otherwise identical to its class row
above; it needs no `jump`/`fall` (its only ground-relative moment is the dive `attack`, and its
climb-back `10_systems/AI_BEHAVIOR.md` §9 `recover` reads through `walk`, not a platforming rise).

### 5.4 Boss class notes

Every `tier: boss` monster uses `ai_profile: boss_scripted` and carries a `phases[]` list to
evaluate §5.1 against. `20_schemas/monster.schema.md` validates `tier` and `ai_profile`
independently rather than hard-linking them, which is deliberate: the *asset* requirement keys off
`tier`, so a boss authored with an unexpected profile still owes a complete art set.

`phase_shift` is required **unconditionally** for every `boss` — it is a baseline boss-class asset
(every boss has at least one phase transition), never gated on a phase setting
`enter_telegraph: true`. That flag adds a flourish to one transition; it does not decide whether
the clip exists. Gating an asset requirement on a behavior flag meant the art pass could not read
the roster and know what to generate. `20_schemas/monster.schema.md` rule 8 and `tools/validate.py`
both enforce the unconditional form; all 11 authored bosses already comply.

## 6. Export naming

Every one of the 12 states follows `40_assets/ART_BIBLE.yaml`'s `export_contract.frame_naming`
pattern verbatim: `{entity_id}_{state}_{NN}` (`NN` = 2-digit, zero-based). `{state}` is always one
of the exact 12 GLOSSARY tokens (§1) — never an abbreviation or synonym. `{entity_id}` is the
owning content file's immutable `id`:

- Monster (any tier, including summon templates): `mob_NNN` (`docs/ID_REGISTRY.md`).
- NPC: `npc_NNN` (`docs/ID_REGISTRY.md`).
- Player: no `entity_id` token is registered anywhere in the tree today — see Open Questions.

`NN` indexes `0` .. `count-1` for whichever frame count the asset actually authors inside its
state's locked (§2.1) or proposed (§2.2) `[min, max]` budget — the budget is a range the content pass/asset
authors choose within, not a fixed count; e.g., an `attack` clip authored at 5 frames (inside the
locked `[4,6]`) exports `..._attack_00` through `..._attack_04`, never `_05`.

Examples: `mob_010_telegraph_00`, `mob_010_telegraph_01` (a 2-frame clip, within the §2.2 proposed
`[2,3]`); `npc_002_idle_00`, `npc_002_idle_01` (a 2-frame clip, the low end of the locked `[2,4]`).

## Open Questions

- **None.** Every entry below is a landed ruling, kept for provenance; new unknowns are
  appended here per CLAUDE.md Law 4.
- **Resolved — the three `20_schemas/monster.schema.md` rule-8 divergences are reconciled.**
  (a) `phase_shift` is required for every `tier: boss` **unconditionally** in both files and in
  `tools/validate.py` — the clip is an asset requirement and `enter_telegraph` is a behavior
  flag, so gating one on the other left the art pass unable to read what to generate. (b) `tier`
  and `ai_profile` stay independently validated on purpose: the asset requirement keys off
  `tier`, so an unexpectedly-profiled boss still owes a complete set. (c) the
  `kamikaze_burster` normal-tier `telegraph` exception (§5.2) is enforced by
  `tools/validate.py`, which caught six authored bursters that shipped without a wind-up tell.
- **Resolved — a summon must satisfy the union of its tier row and the summon row.**
  `summon_owner` adds `spawn`; it never caps a template below its `tier`. An elite-caliber
  summon that skipped `telegraph` would be an elite with no wind-up tell, which is the one
  thing the elite row exists to guarantee (P1).
- **Resolved — the player needs no `entity_id` and no schema.**
  `40_assets/CHARACTER_COMPOSITING.md` §6 settles export naming: the player sprite is
  composited from parts, and each part carries its own id (`style_*` / `item_equip_NNNN`), so
  `{entity_id}_{state}_{NN}` resolves per part. There is no monolithic player sheet to name,
  and no `50_content/` file authors a player, so `docs/VALIDATION.md` check 6 correctly does
  not run against one (`30_engineering/CODING_PASS_BRIEF.md`). The §5 player row is a
  coding-pass spec, as written.
- **Resolved — NPCs are exempt from check 6 by design.** `20_schemas/npc.schema.md` defines no
  `animation_states`, `ai_profile`, `stats` or `life` field, and that is deliberate: an NPC is a
  dialog surface, not a combat entity. The §5 NPC row (`idle` required, `walk` optional) is an
  art-pass instruction, not a validated content field.
- **Resolved — the heavy-hit interrupt covers `cast` only.** `10_systems/COMBAT_FORMULA.md`
  §11 states it for `cast` and this doc does not widen it: `attack` clips are short enough that
  an interrupt window is not meaningfully reachable, and interrupting `telegraph` would delete
  the tell the player is reading. §3's ladder is written for the confirmed case.
- **Resolved — a landed hit does not dismount a climbing player.** Damage applies, `climb`
  continues, no `hit` clip plays. Forced dismount stacks a fall on top of a hit for one
  mistake, against P2's "death stings but never deletes an evening"; and the player has no
  counterplay while on a rope.
- **Resolved — `40_assets/ANIMATION_TIMING.md` and `40_assets/SKILL_ANIMATION.md` both
  exist.** Hit-frame-accurate combat has its contracts; §4's deferral resolves to real docs.
- **Resolved — the monster tier split is 178/45/11**, and the content pass budgets 11 `boss`
  asset sets.
- **Resolved — no `evade` clip; the 12-state set stays closed.** A successful `evasion` roll is
  presentation-only, fed back by `10_systems/HUD.md`'s floating text. A 13th state would cost
  a frame budget on all 234 monsters to visualize an outcome the player already reads from the
  damage number, and `40_assets/ART_BIBLE.yaml`'s locked budgets are the scarcer resource.
  `animation_notes` must not describe an evade clip.
