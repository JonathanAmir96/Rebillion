# JOBS.md — Job Lines, Advancement, Specializations & Skill Rosters

References: 00_vision/GLOSSARY.md, 00_vision/PILLARS.md, 00_vision/SCOPE.md,
10_systems/STATS.md, 10_systems/ELEMENTS.md, 10_systems/STATUS_EFFECTS.md,
10_systems/SKILL_SYSTEM.md, 10_systems/SKILL_EFFECTS.md, 10_systems/COMBO_SYSTEM.md,
10_systems/LEVELING.md,
10_systems/COMBAT_FORMULA.md, 10_systems/QUESTS.md, 20_schemas/monster.schema.md,
docs/ID_REGISTRY.md, docs/WORLD_PLAN.md

Owner doc for the five job lines, the `novice` starting class, the **branched** advancement
(1st job → one of a line's **specializations** → that spec's own 3rd-tier capstone), and the
per-line **skill roster** (which `skill_<line>_NNN` IDs exist, their tier, and their shape). This
doc **names** the lines/jobs/specs and lists the rosters; it does not define how skills are learned
or how their effect ops work — acquisition/targeting/level_data are `10_systems/SKILL_SYSTEM.md`,
effect-op parameters are `10_systems/SKILL_EFFECTS.md`, stat growth is `10_systems/STATS.md`,
elements are `10_systems/ELEMENTS.md`, statuses are `10_systems/STATUS_EFFECTS.md`.

**Owner revision:** the 2nd advancement (Lv 40) now **branches** into per-line
specializations — a character picks **one** and keeps it for life. This repeals the earlier
"linear, no branching" model (repealed in `00_vision/SCOPE.md` at that revision). Level cap is
**300** (`00_vision/SCOPE.md`); this run authors two arcs to Lv 80 (Voidshore elites overshoot
to 82).

**Owner directive — the Ironfist expansion.** Three changes land together, all owner-directed:

1. A **fifth line**, `ironfist` (§6) — the unarmed brawler. It is the only line with **no ranged
   option anywhere in its kit**: every offensive skill it owns is `melee_arc` or `aoe_circle` at
   contact range. It shares `might` with `bulwark`, which **repeals the one-line-per-primary
   invariant** in `00_vision/SCOPE.md` (five lines, four primaries).
2. **Two new specializations** on existing lines — `siegeshot` (§3.4, the keeneye armbow) and
   `gravecall` (§4.5, the weaver's `shadow` caster). `siegeshot` gives `keeneye` a **second weapon
   type**, `armbow`, which repeals ITEMS §3's "one weapon type per job line" (see §1.2 — the
   second type is **line-wide**, not spec-locked, so gear still carries across a re-choice).
3. The 3rd tier is now **per-spec, not per-line**: every specialization has its **own** capstone
   job (**14** of them, §0). This resolves the standing 3rd-tier-mapping Open Question in favor of
   per-spec capstones. The four already-promoted names (Aegis / Skypiercer / Highweaver /
   Nightdancer) are **kept** and each now binds to one spec instead of a whole line. 3rd-tier
   **rosters stay unauthored** — names, ID blocks and quest reservations only, exactly as before.

## 0. Token proposals (GLOSSARY Provisional → promote at the gate)

The five line tokens, `novice`, and the advancement names are proposed here for promotion into
`00_vision/GLOSSARY.md`. Line tokens are `snake_case`, one word, used verbatim in skill IDs.
Specialization tokens are `snake_case`, one or two words joined, one per spec.

| Line token | Primary (`10_systems/STATS.md`) | Weapon (GLOSSARY) | Playstyle | `novice` | 1st job (Lv 8) | 2nd-job specializations (Lv 40, choose one) |
|---|---|---|---|---|---|---|
| `bulwark` | `might` | `blade` · `spear` | frontline shield | Novice | Bulwark | Ironbrand · Stoneguard · Warcaller |
| `keeneye` | `finesse` | `bow` · `crossbow` · `armbow` | ranged precision | Novice | Keeneye | Pathstalker · Sureshot · Siegeshot |
| `weaver` | `focus` | `staff` · `wand` | elemental caster | Novice | Weaver | Runeweaver · Cindercall · Frostbind · Gravecall |
| `flicker` | `fortune` | `dirk` · `claw` | crit / mobility skirmisher | Novice | Flicker | Duskstep · Wildcard |
| `ironfist` | `might` | `knuckle` | unarmed contact brawler | Novice | Ironfist | Stormpalm · Anvilhold |

Specialization tokens (**14** total) and their per-spec 3rd-tier capstones (**14**, named and
reserved, rosters unauthored). Spec #1/#2/#3 tokens for the original four lines are already
GLOSSARY-promoted; `siegeshot`, `gravecall`, `stormpalm`, `anvilhold` and **ten** of the fourteen
capstone names are **new** and proposed for promotion (Aegis / Skypiercer / Highweaver /
Nightdancer were promoted earlier as per-*line* names and are re-bound here to one spec each):

| Line | Specialization (token) | Slot | 3rd-tier capstone (token) |
|---|---|---|---|
| `bulwark` | Ironbrand (`ironbrand`) | #1 | Vanguard (`vanguard`) |
| `bulwark` | Stoneguard (`stoneguard`) | #2 | Aegis (`aegis`) |
| `bulwark` | Warcaller (`warcaller`) | #3 | Warmarshal (`warmarshal`) |
| `keeneye` | Pathstalker (`pathstalker`) | #1 | Wildwarden (`wildwarden`) |
| `keeneye` | Sureshot (`sureshot`) | #2 | Skypiercer (`skypiercer`) |
| `keeneye` | Siegeshot (`siegeshot`) | #3 | Shieldbreaker (`shieldbreaker`) |
| `weaver` | Runeweaver (`runeweaver`) | #1 | Highweaver (`highweaver`) |
| `weaver` | Cindercall (`cindercall`) | #2 | Pyrelord (`pyrelord`) |
| `weaver` | Frostbind (`frostbind`) | #3 | Rimebinder (`rimebinder`) |
| `weaver` | Gravecall (`gravecall`) | #4 | Voidcaller (`voidcaller`) |
| `flicker` | Duskstep (`duskstep`) | #1 | Nightdancer (`nightdancer`) |
| `flicker` | Wildcard (`wildcard`) | #2 | Fatespinner (`fatespinner`) |
| `ironfist` | Stormpalm (`stormpalm`) | #1 | Worldbreaker (`worldbreaker`) |
| `ironfist` | Anvilhold (`anvilhold`) | #2 | Mountainhold (`mountainhold`) |

Aegis binds to **Stoneguard** rather than Ironbrand because an aegis is a shield and Stoneguard is
the fortress spec; the mapping was never fixed (it was the open question this directive closes), so
no promoted token changed spelling — only which spec earns it.

`novice` (Lv 1–7) is the shared pre-advancement class for **all** players; its display name is
"Novice" (§7). A line owns **one to three** weapon types (ten across the five lines); equip-restriction
enforcement is `10_systems/ITEMS.md`'s (this doc only asserts the line→weapon pairing). Weapon types
are **line-wide, never spec-locked** (§1.2), **hard-locked to their line** (ITEMS §3.1 — no
advancement ever grants another line's type), and none is equippable below **Lv 8** (ITEMS §4).
Every line but `ironfist` owns both a one-handed and a two-handed type, so the shield-or-reach
decision (ITEMS §2.4) exists inside each line.

## 1. Shared advancement rules

- **Bands.** `novice` Lv 1–7 (shared kit, §7) → **1st** advancement at **Lv 8** (choose a line,
  permanent) → **2nd** advancement at **Lv 40** (choose a **specialization** of that line) →
  **3rd** advancement reserved for a **future arc** (default gate Lv 80), which confers the
  **capstone of the spec already held** — there is no third choice to make. Level cap **300**
  (`00_vision/SCOPE.md`); this run authors two arcs to Lv 80 (Voidshore elites overshoot to 82).
- **Two choices, not three.** The line (Lv 8) and the spec (Lv 40) are the only branch points in
  the game. The 3rd advancement is a **rename-and-deepen**, not a fork: Stoneguard becomes Aegis,
  Gravecall becomes Voidcaller, and so on down §0's table. A character who wants a different
  capstone changes its **spec** under §1.2 and the capstone follows.
- **One permanent choice, one weighty-but-reversible choice** (owner ruling, resolving
  the gameplay-loop review). The **line** is chosen at the 1st
  advancement (Lv 8) and is **permanent**. The **specialization** is chosen at the 2nd advancement
  (Lv 40) and is **default-permanent but re-choosable** at the line's own instructor under §1.2's
  fee and cooldown — the choice stays heavy without becoming the trap build P2 promises not to
  sell. Stat identity is undifferentiated during `novice`
  (`10_systems/STATS.md` §4.1–4.2: 5/5/5/5, +1 to all on each novice level), so no build is locked
  before Lv 8, and every spec of a line shares the same main primary and the **same line-wide
  weapon list**, so the Lv 40 branch is a **skill-kit** choice, not a stat re-class.
- **Branching choice rule.** At Lv 40 a character picks exactly **one** of its line's specs (2 for
  `flicker`/`ironfist`, 3 for `bulwark`/`keeneye`, 4 for `weaver`). That spec's 7-skill roster
  (§1 budget) becomes
  learnable; the sibling specs' rosters are **locked** for that character while that spec is held.
  The specs of a line are **mutually exclusive per character** — exactly one spec roster is
  accessible at a time (`10_systems/SKILL_SYSTEM.md` §2 line/spec gate) — and which one is held is
  changeable only through §1.2. Because the 3rd tier is per-spec (§0), the spec held at Lv 40 also
  fixes which capstone the Lv 80 rite can confer.
- **Advancement requirement = level gate + a trainer quest.** Each advancement needs (a) the level
  above **and** (b) completing that line's **job-trainer quest** from the line's home-town
  instructor. Trainer geography is owned by `docs/WORLD_PLAN.md` (§Job instructors): each
  line has a home ring-town instructor who issues **both** advancements, and the Lv 40 trial routes
  through the Clockwork Ruins. The quest-line anatomy per advancement is §1.1; the minted quest
  IDs live in `docs/ID_REGISTRY.md` / `docs/50_content/quests/`:

  | Advancement | Level | Instructor (`docs/WORLD_PLAN.md` §Job instructors) | Quest line (§1.1) |
  |---|---|---|---|
  | 1st (line) | 8 | the line's home-town instructor (the "advancement pilgrimage") | one Lv 8 line-town trainer quest ("First Rite") |
  | 2nd (specialization) | 40 | the **same** home-town instructor; trial routes through the Clockwork Ruins | the two-quest **Second Rite chain**: First Rite (prereq) → Lv 40 rite with the line's Clockwork trial ground |
  | 3rd (spec capstone) | future arc (default 80) | reserved — future arc | reserved three-quest line **per line**, `quest_121`–`132` + `quest_137`–`139` (§1.1; unauthored) |

  The 3rd-advancement quest line is **per line, not per spec** — three quests each for five lines,
  15 reservations, not 42. The Naming rite (§1.1c) reads the character's held spec and confers that
  spec's capstone from §0's table, so one authored chain serves all of a line's specs.

  Trainer-quest `exp` counts toward the region quest budget (`10_systems/LEVELING.md` §4 /
  `10_systems/QUESTS.md`).
- **What an advancement unlocks.** The **1st** unlocks the first-job skill tier (`001`–`006`,
  shared by every spec of the line) and the auto-growth switch to +3 main primary
  (`10_systems/STATS.md` §4.2, already at Lv 9); it grants no stat swap — the line's main primary
  was implicit from Lv 8. The **2nd** unlocks the **chosen** spec's roster (`10_systems/SKILL_SYSTEM.md`
  gates skill tiers/specs on advancement); it grants no extra skill points and no stat swap.
- **Skill budget per line: `skill_<line>_001`–`080`** (range **extended** from `060`; the reserved
  tail was **re-blocked** to seat a 4th spec slot and per-spec 3rd tiers — legal because
  `028`–`060` had **zero** minted content YAML, while `001`–`027` is authored and therefore
  untouched, Law 3):
  - `001`–`006` — **first-job**, shared by all of the line's specs (**6**).
  - `007`–`013` — **spec #1** roster (**7**; the verbatim earlier second-job tables).
  - `014`–`020` — **spec #2** roster (**7**).
  - `021`–`027` — **spec #3** roster (**7**; `bulwark`/`keeneye`/`weaver` — reserved for the others).
  - `028`–`034` — **spec #4** roster (**7**; `weaver` only — reserved for the others).
  - `035`–`062` — reserved **3rd tier**, **7 per spec slot × 4 slots** (future arc, unauthored).
  - `063`–`080` — reserved growth.

  Authored per line: `bulwark` 27, `keeneye` **27**, `weaver` **34**, `flicker` 20,
  `ironfist` **20** (+ **5** novice = **133**). Counts checked in §8. A single **character** ranks at
  most the 6 first-job + its one spec's 7 = 13 line skills; the other specs are line content it can
  never reach — so the **per-character** ceiling did not move when the tree grew from 98 to 133.

## 1.1 Advancement quest lines (anatomy; quests themselves are ordinary `10_systems/QUESTS.md` content)

Advancement quests are **ordinary `main` quests** chained by `prereqs`
(`10_systems/QUESTS.md` §2 — no job-gate field exists); this section owns only their designed
shape. Trainer geography stays `docs/WORLD_PLAN.md` §Job instructors'.

- **1st advancement — "First Rite" (Lv 8, one quest per line).** A short prove-yourself task
  issued by the line's home-town instructor at the end of the advancement pilgrimage. The four
  First Rites are mutually exclusive per character (`10_systems/QUESTS.md` §2); turn-in sets the
  line. Minted: `quest_059` (bulwark) · `quest_037` (keeneye) · `quest_025` (weaver) ·
  `quest_011` (flicker) · `quest_135` (ironfist — a **range extension** past the former
  `quest_134` cap, `docs/ID_REGISTRY.md`; nothing renumbered).
- **2nd advancement — the "Second Rite" chain (Lv 40, two-quest line per line).** The First Rite
  is the `prereqs` link; the Second Rite quest itself carries the trial: an optional line-flavored
  proving leg in the line's home region, then a `reach` step into the line's **trial ground** in
  the Clockwork Ruins (zone token `<line>_trial_ground`; chambers assigned in
  `docs/WORLD_PLAN.md` §Job instructors), then the return `talk`/turn-in at the instructor, where
  the specialization is declared (permanent, §1). Minted: `quest_060` (bulwark) · `quest_038`
  (keeneye) · `quest_036` (weaver) · `quest_012` (flicker) · `quest_136` (ironfist — same range
  extension as its First Rite).
  - **The trial ground is a scripted solo gauntlet**, run map-side at the zone (scripting
    mechanism is `15_maps_system/MAP_INTERACTABLES.md`/`10_systems/AI_BEHAVIOR.md` territory, not
    a quest step type): three wave-spawns of at-level Clockwork constructs (normal-tier,
    Lv 38–40, from the region's `mob_129`–`144` block), during which the character must land a
    **6-link chain** (`combo_momentum` tier II, `10_systems/COMBO_SYSTEM.md` §3 — reachable by
    every 1st-job kit) at least once. The trial literally examines the chaining fluency the spec
    kits deepen. Death fails only the attempt: the gauntlet is re-enterable immediately, no cost,
    no penalty (`00_vision/PILLARS.md` P2). The quest tracks only `reach` + `talk`; the gauntlet
    gates the zone's completion trigger.
- **3rd advancement — reserved three-quest line per line (future arc, default gate Lv 80).**
  `quest_121`–`132` + `quest_137`–`139` are **reserved, unauthored** (`docs/ID_REGISTRY.md`; 3 per
  line in line order: bulwark `121`–`123` · keeneye `124`–`126` · weaver `127`–`129` · flicker
  `130`–`132` · ironfist `137`–`139`, the last a range extension past `quest_136`).
  Designed shape, to be authored with the 3rd-tier arc alongside `skill_<line>_035`–`062`:
  **(a) the Calling** — the home-town instructor's summons once the character proves itself in
  the far isles; **(b) the Pilgrimage trial** — a multi-step journey across the arc-2 isles
  recovering the line's lost regalia; **(c) the Naming rite** — a capstone trial that confers
  **the capstone of the spec the character holds** (§0's 14-row table: e.g. a Stoneguard is named
  Aegis, a Warcaller Warmarshal). Geography is reserved in `docs/WORLD_PLAN.md`; nothing in this
  run's content references these IDs.

## 1.2 Specialization re-choice (owner ruling)

The Lv-40 branch is the only kit decision in the game with no cheap remedy, and the tree is
otherwise built on reversibility: skill points respec free and unlimited
(`10_systems/SKILL_SYSTEM.md` §3, "no build is a trap"), stat free points reallocate for a fee
(`10_systems/ECONOMY.md` §3.1). A permanent spec at ≈ 30 h `/played` (`10_systems/LEVELING.md` §1)
whose only remedy is rerolling the character contradicts P2. It is therefore **re-choosable**, but
priced and cooled so it stays a real commitment rather than a per-fight toggle.

- **Where.** The line's own home-town instructor (`docs/WORLD_PLAN.md` §Job instructors) — the same
  NPC who granted the advancement. No new NPC, no new map, no new quest.
- **Fee.** `respec_spec_fee(L) = round(1000 · L)` `shards` — **40,000** at Lv 40, **80,000** at
  Lv 80. Same level-scaled shape as the §3.1 stat-reallocation fee (`50 · L`), 20× the coefficient.
  At `10_systems/ECONOMY.md` §5 at-band income this lands near **2–3 hours** of hunting: heavier
  than any enhancement attempt chain (≈ 16 min) and in the same weight class as the top charter
  band (2½ h), which is the intended "you will think about it" tier. Fee **owner is
  `10_systems/ECONOMY.md`** — restated here as shape only, tunable there.
- **Cooldown.** **7 real-time days** per character between re-choices, stored server-side with the
  character record (`10_systems/PERSISTENCE.md`). The cooldown is not flavor: because every spec of
  a line shares the same primary and weapon list, gear carries over intact, so without it a player
  could swap spec per boss or per raid mechanic. The fee alone would not stop a wealthy Lv-80
  character from doing exactly that.
- **Weapon types are line-wide, never spec-locked.** This is what keeps the paragraph above true now
  that four of the five lines own more than one type (`10_systems/ITEMS.md` §3 — ten types total).
  Every Keeneye — Pathstalker, Sureshot **and** Siegeshot — may equip `bow`, `crossbow` **and**
  `armbow` from the 1st advancement; Siegeshot is the spec whose *kit* is built around the heavy
  half, not the only spec permitted to hold one. A Sureshot who re-chooses into Siegeshot therefore
  strands **no** gear, exactly like every other line. Any future spec that
  introduces a weapon type inherits this rule: the type joins its **line's** list, and if a
  specialization ever needed a weapon its siblings could not equip, §1.2's fee-and-cooldown
  reasoning would have to be re-derived — so it does not happen without an owner directive.
- **One thing the re-choice *can* change: your shield.** Handedness gates the `shield` slot
  (`10_systems/ITEMS.md` §2.4), so a character that re-specs into a kit written for a two-handed type
  may want to swap weapons and lose its off hand. Nothing is stranded — the shield stays in inventory
  and the old one-handed weapon still works — but it is the one loadout consequence a spec re-choice
  can carry, and it is a *choice*, not a confiscation.
- **What transfers.** All skill points spent in the outgoing spec's roster are **refunded to the
  free pool** (§3's free respec already makes points fluid, so no `shards` are burned twice); the
  incoming spec's roster becomes learnable and the outgoing one locks. `level`, stats, gear, and
  quest history are untouched. First-advancement (Lv 8 line) skills are unaffected — the **line is
  still permanent**.
- **Not a monetization surface.** The fee is `shards` only. Nothing about this may be sold, shortened,
  or discounted for money (`10_systems/MONETIZATION.md` MON-001; no real-money→`shards` bridge exists).

## 2. Bulwark line (`bulwark` · `might` · `blade` · `spear`)

**Identity.** The town's shield made flesh: a **frontline brawler** who plants their feet between
danger and everyone behind them. Bulwarks open with a taunt, drag stragglers into reach, and turn
incoming punishment into staying power — a warm-hearted wall that only hits harder the longer it
stands. Playstyle is melee, sticky, and control-heavy: `taunt`, `pull`, `knockback`, and
short-radius `aoe_circle` slams anchor a fight while party shields keep allies alive.

**Stat growth.** Main primary `might` (auto +3/level from Lv 9, `10_systems/STATS.md` §4.2),
which drives `power` and lends the minor `life`/`armor` bruiser lean (`10_systems/STATS.md` §1).
Recommended free-pool (`10_systems/STATS.md` §4.3) deepens `might`; a `fortune` splash adds crit
without abandoning toughness. Bulwark relies on high `life`/`armor` rather than `evasion`.

**Element leaning.** Predominantly `neutral` (physical impact), mitigated by the target's `armor`
(`10_systems/ELEMENTS.md` §3); its stagger/armor-break kit pairs `neutral` with `stun`/`sunder`
(`10_systems/ELEMENTS.md` §5 guideline). No dedicated attuned element — leanings kept loose.

### 2.1 First-job kit (`001`–`006`, shared by all bulwark specs)

| ID | Skill | Tier | T | Elem | Primary ops (`10_systems/SKILL_EFFECTS.md`) | Target |
|---|---|---|---|---|---|---|
| skill_bulwark_001 | Shield Bash | 1 | A | `neutral` | `deal_damage` · `apply_status`(`stun`) | `melee_arc` |
| skill_bulwark_002 | Taunting Roar | 1 | A | — | `taunt` | `aoe_circle` |
| skill_bulwark_003 | Bulwark Stance | 1 | A | — | `apply_status`(`fortify`) | `self` |
| skill_bulwark_004 | Iron Grip | 1 | A | `neutral` | `pull` · `deal_damage` | `line` |
| skill_bulwark_005 | Toughened | 1 | P | — | `passive_stat_bonus`(`life`) | `self` |
| skill_bulwark_006 | Sure Footing | 1 | P | — | `passive_stat_bonus`(`armor`) | `self` |

### 2.2 Spec #1 — Ironbrand (`ironbrand`, `007`–`013`)

**Identity.** The aggressive vanguard: an Ironbrand wins by *pressing*, converting momentum into a
wall that bleeds the enemy dry. Charges, staggering slams, and a rallying strike keep the pressure
on while lifesteal and a party shield turn offense into survival — the balanced brawler of the
three, offense-forward but never fragile. Leans `might`→`power` with the line's `neutral`+`stun`
stagger flavor (`10_systems/STATS.md`, `10_systems/ELEMENTS.md`).

| ID | Skill | Tier | T | Elem | Primary ops | Target |
|---|---|---|---|---|---|---|
| skill_bulwark_007 | Charge | 2 | A | `neutral` | `dash` · `deal_damage` · `knockback` | `line` |
| skill_bulwark_008 | Ground Slam | 2 | A | `neutral` | `deal_damage` · `apply_status`(`stun`) · `knockback` | `aoe_circle` |
| skill_bulwark_009 | Aegis Wall | 2 | A | — | `grant_shield` | `party` |
| skill_bulwark_010 | Last Stand | 2 | A | — | `apply_status`(`fortify`) · `heal` | `self` |
| skill_bulwark_011 | Rallying Strike | 2 | A | `neutral` | `deal_damage` · `on_hit_proc`(→`empower`) | `melee_arc` |
| skill_bulwark_012 | Bloodied Resolve | 2 | P | — | `on_hit_proc`(`on_deal`→`heal`) | `self` |
| skill_bulwark_013 | Immovable | 2 | P | — | `passive_stat_bonus`(`armor`,`warding`) | `self` |

### 2.3 Spec #2 — Stoneguard (`stoneguard`, `014`–`020`)

**Identity.** The fortress-protector: a Bulwark who stops caring about the kill and starts caring
about the wall. Stoneguards taunt the biggest threat onto themselves, plant an unmoving stance of
`fortify` and self-cleanse, and punish attackers with `on_take` retribution while a sentinel aura
hardens the whole party's `armor`/`warding`. Leans hardest of the three on `life`/`armor`/`warding`
— pure defense, minimal offense — with the line's `neutral` flavor (`10_systems/STATS.md`,
`10_systems/ELEMENTS.md`).

| ID | Skill | Tier | T | Elem | Primary ops | Target |
|---|---|---|---|---|---|---|
| skill_bulwark_014 | Provoke | 2 | A | `neutral` | `deal_damage` · `taunt` | `melee_arc` |
| skill_bulwark_015 | Stonewall | 2 | A | — | `apply_status`(`fortify`) · `cleanse_status`(`control_type`) | `self` |
| skill_bulwark_016 | Intercept | 2 | A | `neutral` | `pull` · `taunt` | `line` |
| skill_bulwark_017 | Retaliation | 2 | A | — | `apply_status`(`fortify`) · `on_hit_proc`(`on_take`→`deal_damage`) | `self` |
| skill_bulwark_018 | Anchored | 2 | A | — | `grant_shield` · `apply_status`(`regen`) | `self` |
| skill_bulwark_019 | Unyielding | 2 | P | — | `passive_stat_bonus`(`life`) · `on_hit_proc`(`on_take`, `below_life_pct`→`fortify`) | `self` |
| skill_bulwark_020 | Sentinel's Aura | 2 | P | — | `passive_stat_bonus`(`armor`,`warding`, `party_aura`) | `party` |

### 2.4 Spec #3 — Warcaller (`warcaller`, `021`–`027`)

**Identity.** The warband commander: a Bulwark who wins by making everyone else hit harder.
Warcallers open with a `party` war cry (`empower`), plant a battle standard, keep allies moving
with `swiftness` and topped-up `essence`, and leap into the enemy line to break it with `weaken`.
Still a `might`/`blade` frontliner, but the free-pool and passives push `party_aura` uptime and
buff support over personal bruiser stats (`10_systems/STATS.md`).

| ID | Skill | Tier | T | Elem | Primary ops | Target |
|---|---|---|---|---|---|---|
| skill_bulwark_021 | War Cry | 2 | A | — | `apply_status`(`empower`) | `party` |
| skill_bulwark_022 | Battle Standard | 2 | A | — | `summon_entity` (cap 1) | `self` |
| skill_bulwark_023 | Rallying Horn | 2 | A | — | `apply_status`(`swiftness`) · `restore_essence` | `party` |
| skill_bulwark_024 | Second Breath | 2 | A | — | `apply_status`(`regen`) · `cleanse_status`(`control_type`) | `party` |
| skill_bulwark_025 | Break Their Line | 2 | A | `neutral` | `leap` · `deal_damage` · `apply_status`(`weaken`) | `aoe_circle` |
| skill_bulwark_026 | Commanding Presence | 2 | P | — | `passive_stat_bonus`(`might`, `party_aura`) | `party` |
| skill_bulwark_027 | Inspiring Victory | 2 | P | — | `on_hit_proc`(`on_kill`→`empower`) | `party` |

## 3. Keeneye line (`keeneye` · `finesse` · `bow` · `crossbow` · `armbow`)

**Identity.** A trail-wise hunter who feeds the town and never wastes a shot: **ranged precision**
built on positioning. Keeneyes open from distance, plant traps, kite with backsteps and slows, and
answer any gap-closer by making it costly to reach them. A falcon companion and a rain of arrows
turn a single archer into zone control. Playstyle rewards spacing and target priority over raw
burst — though the specialist finishers hit like a falling star.

**Stat growth.** Main primary `finesse` (auto +3/level, `10_systems/STATS.md` §4.2), driving
`power` and the `precision` accurate-striker lean (`10_systems/STATS.md` §1). Recommended free-pool
secondary is `fortune` — its `crit_rate`/`crit_power` (`10_systems/STATS.md` §2) turn high
`precision` uptime into reliable crits without a weapon-scaling change.

**Element leaning.** Mostly `neutral` (arrows are physical, mitigated by `armor`); a light `nature`
lean carries poison/thorn shots (`poison`, `root`) per the `10_systems/ELEMENTS.md` §5 guideline.
Slows are modeled with `chill` under a `neutral` flavor (a hamstring, not literal frost — element
is loose, `10_systems/ELEMENTS.md` §5). Fire and frost proper are the Weaver's domain (§4).

### 3.1 First-job kit (`001`–`006`, shared by all keeneye specs)

| ID | Skill | Tier | T | Elem | Primary ops | Target |
|---|---|---|---|---|---|---|
| skill_keeneye_001 | Piercing Shot | 1 | A | `neutral` | `deal_damage` | `line` |
| skill_keeneye_002 | Venom Arrow | 1 | A | `nature` | `deal_damage` · `apply_status`(`poison`) | `projectile` |
| skill_keeneye_003 | Backstep | 1 | A | — | `dash` (backward, i-frames) | `self` |
| skill_keeneye_004 | Snare Trap | 1 | A | `nature` | `apply_status`(`root`) | `aoe_circle` |
| skill_keeneye_005 | Steady Aim | 1 | P | — | `passive_stat_bonus`(`precision`,`crit_rate`) | `self` |
| skill_keeneye_006 | Fleet Feet | 1 | P | — | `passive_stat_bonus`(`haste`,`evasion`) | `self` |

### 3.2 Spec #1 — Pathstalker (`pathstalker`, `007`–`013`)

**Identity.** The trapper-beastmaster: a Pathstalker owns the ground around them, kiting with a
falcon at their side, an arrow rain overhead, and slows/knockbacks that keep everything at arm's
length. Sustained precision and a crit-fed `essence` engine reward spacing and uptime over burst.
Leans `finesse`/`precision` with a `fortune` crit splash and the line's `neutral`+`nature`
control flavor (`10_systems/STATS.md`, `10_systems/ELEMENTS.md`).

| ID | Skill | Tier | T | Elem | Primary ops | Target |
|---|---|---|---|---|---|---|
| skill_keeneye_007 | Barrage | 2 | A | `neutral` | `deal_damage` (multi-`hits`) | `projectile` |
| skill_keeneye_008 | Arrow Rain | 2 | A | `neutral` | `deal_damage` | `aoe_circle` |
| skill_keeneye_009 | Hamstring Shot | 2 | A | `neutral` | `deal_damage` · `apply_status`(`chill`) | `projectile` |
| skill_keeneye_010 | Falcon | 2 | A | — | `summon_entity` (cap 1) | `self` |
| skill_keeneye_011 | Concussive Shot | 2 | A | `neutral` | `deal_damage` · `knockback` | `projectile` |
| skill_keeneye_012 | Keen Precision | 2 | P | — | `passive_stat_bonus`(`crit_power`,`precision`) | `self` |
| skill_keeneye_013 | Deadly Momentum | 2 | P | — | `on_hit_proc`(`on_crit`→`restore_essence`) | `self` |

### 3.3 Spec #2 — Sureshot (`sureshot`, `014`–`020`)

**Identity.** The marksman: where Pathstalker zones and kites, the Sureshot deletes one target from
across the map. A deliberate kit of charged `line` shots, armor-`sunder`, caster-`silence`, and a
guaranteed-crit kill shot that executes the wounded — single-target burst over area control. Leans
`finesse`/`precision`/`crit_power`, firing `neutral` arrows with the line's light `nature` splash
(`10_systems/STATS.md`, `10_systems/ELEMENTS.md`).

| ID | Skill | Tier | T | Elem | Primary ops | Target |
|---|---|---|---|---|---|---|
| skill_keeneye_014 | Aimed Shot | 2 | A | `neutral` | `deal_damage` (charged) | `line` |
| skill_keeneye_015 | Sunder Shot | 2 | A | `neutral` | `deal_damage` · `apply_status`(`sunder`) | `projectile` |
| skill_keeneye_016 | Disabling Shot | 2 | A | `neutral` | `deal_damage` · `apply_status`(`silence`) | `projectile` |
| skill_keeneye_017 | Kill Shot | 2 | A | `neutral` | `deal_damage` (guaranteed crit, execute) | `line` |
| skill_keeneye_018 | Take Aim | 2 | A | — | `apply_status`(`empower`) · `apply_status`(`clarity`) | `self` |
| skill_keeneye_019 | Deadeye Focus | 2 | P | — | `passive_stat_bonus`(`crit_power`) · `on_hit_proc`(`on_crit`→`empower`) | `self` |
| skill_keeneye_020 | Executioner's Eye | 2 | P | — | `on_hit_proc`(`on_deal`, `below_life_pct`→`deal_damage`) | `self` |

### 3.4 Spec #3 — Siegeshot (`siegeshot`, `021`–`027`)

**Identity.** The siege engine: the Keeneye who stops kiting and **plants its feet**. Where
Pathstalker zones and Sureshot snipes, a Siegeshot cranks a heavy `armbow`, braces behind it, and
breaks whatever it is aimed at — stacked `sunder` that strips `armor` off a target the whole party
then hits, piercing bolt volleys down a corridor, and the line's **only** `grant_shield`. It is a
deliberate inversion of the line's spacing identity: it wants to be shot at, because bracing is how
it wins. Leans `finesse`/`precision` with `crit_power` and a little `armor`, firing `neutral` bolts
(`10_systems/STATS.md`, `10_systems/ELEMENTS.md`).

**Weapon.** The line's two heavy types — **`crossbow`** (two-handed, braced against the body to
crank) and **`armbow`** (one-handed, forearm-mounted) — both `finesse` → `power` on the same `W`
ladder as the `bow` (`10_systems/ITEMS.md` §7). Both are **line-wide**, not a Siegeshot lock (§1.2):
a Siegeshot may still shoot a `bow`, and a Pathstalker may carry an `armbow`. The kit is simply
written for the braced, slow, armor-defeating rhythm the heavy types have.

**The shield archer.** The `armbow` is the line's **only one-handed** type, so a Siegeshot wielding
one keeps its off hand and may equip a `buckler` (`10_systems/ITEMS.md` §2.3–§2.4) — the only archer
loadout in the game that can. That is why this spec, alone among the three, carries the line's only
`grant_shield` (`023` Planted Stance) and a `crit_power`/**`armor`** passive (`027` Heavy Draw): the
braced-behind-a-shield fantasy is mechanical, not decorative. Picking the `crossbow` instead trades
that shield back for the two-handed type's reach and the same `W` — the shield-or-reach choice ITEMS
§2.4 puts inside every line, here sitting inside one spec.

| ID | Skill | Tier | T | Elem | Primary ops | Target |
|---|---|---|---|---|---|---|
| skill_keeneye_021 | Bolt Volley | 2 | A | `neutral` | `deal_damage` (multi-`hits`) | `line` |
| skill_keeneye_022 | Siege Bolt | 2 | A | `neutral` | `deal_damage` (`pierce`) · `apply_status`(`sunder`, `stacks`) | `line` |
| skill_keeneye_023 | Planted Stance | 2 | A | — | `grant_shield` · `apply_status`(`fortify`) | `self` |
| skill_keeneye_024 | Scattershot | 2 | A | `neutral` | `deal_damage` · `knockback` | `aoe_circle` |
| skill_keeneye_025 | Windlass | 2 | A | — | `apply_status`(`empower`) · `restore_essence` | `self` |
| skill_keeneye_026 | Armor Splitter | 2 | P | — | `passive_stat_bonus`(`precision`) · `on_hit_proc`(`on_deal`, vs `sunder`→`deal_damage`) | `self` |
| skill_keeneye_027 | Heavy Draw | 2 | P | — | `passive_stat_bonus`(`crit_power`,`armor`) | `self` |

Siegeshot is the only Keeneye spec that **buffs the party's damage without dealing it** — three
`sunder` stacks are −60% target `armor` (`10_systems/STATUS_EFFECTS.md`), which every `neutral`
attacker in the party then rides. Sunder Shot (`015`, Sureshot) applies one stack as a rider;
Siege Bolt is built to keep three up.

## 4. Weaver line (`weaver` · `focus` · `staff` · `wand`)

**Identity.** The town's wise spellhand, weaving raw essence into the elements: an **elemental
caster** who bends fire, frost, and arcane to a fight's shape. Weavers burst with fireballs and
meteors, lock ground with frost and gravity, pierce stealth and casters with arcane, and — alone
among the lines — mend and cleanse allies. Playstyle is a resource-managed rotation: read the
encounter, pick the element, and keep `essence` flowing.

**Stat growth.** Main primary `focus` (auto +3/level, `10_systems/STATS.md` §4.2), which drives
`spellpower` and the `essence`/`warding` caster lean (`10_systems/STATS.md` §1); Weaver skills
scale on `spellpower`, not `power` (`10_systems/SKILL_EFFECTS.md` scaling rule). Recommended
free-pool secondary is more `focus` (deeper pool + burst) with an optional `fortune` splash for
spell crits.

**Element leaning.** The one line that spans attuned elements — leads with **`fire`** (burst,
`burn`), **`frost`** (`chill`/`freeze` control), **`arcane`** (raw force; the anti-stealth
element that pierces `veil`, `10_systems/ELEMENTS.md` §5) and, since Gravecall (§4.5), **`shadow`**
(curse, decay, drain). All attuned damage is mitigated by the target's `warding`
(`10_systems/ELEMENTS.md` §3). Leanings stay loose — a Weaver skill may carry any element it has
reason to. Note the shared border with `flicker`: `shadow` is that line's signature flavor too, but
it reaches it through `veil` and blades, where a Gravecall reaches it through `spellpower` — the
element is shared, the delivery is not.

### 4.1 First-job kit (`001`–`006`, shared by all weaver specs)

| ID | Skill | Tier | T | Elem | Primary ops | Target |
|---|---|---|---|---|---|---|
| skill_weaver_001 | Firebolt | 1 | A | `fire` | `deal_damage` | `projectile` |
| skill_weaver_002 | Frost Shard | 1 | A | `frost` | `deal_damage` · `apply_status`(`chill`) | `projectile` |
| skill_weaver_003 | Arcane Missiles | 1 | A | `arcane` | `deal_damage` (multi-`hits`) | `projectile` |
| skill_weaver_004 | Mend | 1 | A | — | `heal` | `party` |
| skill_weaver_005 | Attunement | 1 | P | — | `passive_stat_bonus`(`spellpower`,`essence`) | `self` |
| skill_weaver_006 | Essence Flow | 1 | P | — | `on_hit_proc`(`on_deal`→`restore_essence`) | `self` |

### 4.2 Spec #1 — Runeweaver (`runeweaver`, `007`–`013`)

**Identity.** The versatile battlemage: a Runeweaver keeps every element and — uniquely — the
mending arts, reading the encounter to burst with fire, freeze with frost, pierce with arcane, and
still heal and cleanse the party. The generalist spec, defined by element-swap flexibility and
support (`heal`/`cleanse`/`regen`) the other two Weaver specs give up. Leans `focus`/`spellpower`
across all three attuned elements (`10_systems/STATS.md`, `10_systems/ELEMENTS.md`).

| ID | Skill | Tier | T | Elem | Primary ops | Target |
|---|---|---|---|---|---|---|
| skill_weaver_007 | Fireball | 2 | A | `fire` | `deal_damage` · `apply_status`(`burn`) | `aoe_circle` |
| skill_weaver_008 | Frost Nova | 2 | A | `frost` | `deal_damage` · `apply_status`(`freeze`) | `aoe_circle` |
| skill_weaver_009 | Arcane Beam | 2 | A | `arcane` | `deal_damage` (pierces `veil`) | `line` |
| skill_weaver_010 | Renew | 2 | A | — | `apply_status`(`regen`) | `party` |
| skill_weaver_011 | Cleansing Light | 2 | A | — | `cleanse_status` · `heal` | `party` |
| skill_weaver_012 | Elemental Harmony | 2 | P | — | `on_hit_proc` (element swap→`empower`) | `self` |
| skill_weaver_013 | Warding Weave | 2 | P | — | `passive_stat_bonus`(`warding`,`essence`) | `self` |

### 4.3 Spec #2 — Cindercall (`cindercall`, `014`–`020`)

**Identity.** The destroyer: a Weaver who drops the mending and picks up the match. Cindercall
stacks `burn`, lances with a fire `line` beam, drops a telegraphed meteor, and overloads itself
with self-`empower`/`clarity` for uninterrupted burst — no heals, no cleanse (that stays
Runeweaver's). Leans `fire`/`arcane` and `focus`/`crit_rate`; all attuned damage still checks the
target's `warding` (`10_systems/ELEMENTS.md` §3).

| ID | Skill | Tier | T | Elem | Primary ops | Target |
|---|---|---|---|---|---|---|
| skill_weaver_014 | Incinerate | 2 | A | `fire` | `deal_damage` · `apply_status`(`burn`, `stacks`) | `projectile` |
| skill_weaver_015 | Cinder Beam | 2 | A | `fire` | `deal_damage` (`pierce`) | `line` |
| skill_weaver_016 | Meteor Strike | 2 | A | `fire` | `deal_damage` · `apply_status`(`burn`) | `aoe_circle` |
| skill_weaver_017 | Overload | 2 | A | `arcane` | `apply_status`(`empower`) · `apply_status`(`clarity`) | `self` |
| skill_weaver_018 | Arcane Detonation | 2 | A | `arcane` | `deal_damage` · `apply_status`(`silence`) | `aoe_circle` |
| skill_weaver_019 | Pyromania | 2 | P | — | `passive_stat_bonus`(`spellpower`) · `on_hit_proc`(`on_deal`, vs `burn`→`deal_damage`) | `self` |
| skill_weaver_020 | Combustion | 2 | P | — | `passive_stat_bonus`(`crit_rate`) · `on_hit_proc`(`on_crit`→`apply_status`(`burn`)) | `self` |

### 4.4 Spec #3 — Frostbind (`frostbind`, `021`–`027`)

**Identity.** The controller: a Weaver who wins the ground before the fight starts. Frostbind chains
`chill`, locks single targets in `freeze`, paints slow-zones and gravity wells (`pull`) to herd
packs, and shelters behind an ice barrier — control and survivability over raw burst. Leans
`frost`/`arcane` and `warding`/`focus` (`10_systems/STATS.md`, `10_systems/ELEMENTS.md`).

| ID | Skill | Tier | T | Elem | Primary ops | Target |
|---|---|---|---|---|---|---|
| skill_weaver_021 | Frost Lance | 2 | A | `frost` | `deal_damage` (`pierce`) · `apply_status`(`chill`) | `line` |
| skill_weaver_022 | Entomb | 2 | A | `frost` | `deal_damage` · `apply_status`(`freeze`) | `projectile` |
| skill_weaver_023 | Frozen Ground | 2 | A | `frost` | `apply_status`(`chill`) · `deal_damage` | `aoe_circle` |
| skill_weaver_024 | Gravity Well | 2 | A | `arcane` | `pull` · `deal_damage` | `aoe_circle` |
| skill_weaver_025 | Ice Barrier | 2 | A | `frost` | `grant_shield` · `apply_status`(`fortify`) | `self` |
| skill_weaver_026 | Permafrost | 2 | P | — | `passive_stat_bonus`(`warding`) · `on_hit_proc`(`on_deal`, vs `chill`→`deal_damage`) | `self` |
| skill_weaver_027 | Deep Freeze | 2 | P | — | `passive_stat_bonus`(`focus`) · `on_hit_proc`(`on_deal`, chance→`apply_status`(`freeze`)) | `self` |

Frozen Ground applies its `chill` zone before its `deal_damage` (`10_systems/SKILL_EFFECTS.md` §2
ordered execution); the persistent-field flavor is a `telegraph`ed `aoe_circle`
(`10_systems/SKILL_SYSTEM.md` §6), not a new op.

### 4.5 Spec #4 — Gravecall (`gravecall`, `028`–`034`)

**Identity.** The grief-keeper: a Weaver who stopped asking the elements for fire or frost and
started asking the **unlit** for what it already holds. Where Runeweaver mends, Cindercall burns and
Frostbind freezes, a Gravecall **takes** — stacking `weaken` until a boss hits like a trash mob,
`silence`ing a whole caster pack, siphoning `essence` out of a corridor, and sending a shade to fight
in its place. Warm-hearted despite the fiction: these are the mourners who learned that the dead do
not mind lending a hand. Leans `shadow` and `focus`/`spellpower` with `warding`
(`10_systems/STATS.md`, `10_systems/ELEMENTS.md` §5).

**What it does not get.** No `heal`, no `cleanse_status` — those stay **Runeweaver's** alone (§4.2),
which is what keeps the generalist spec worth picking. Gravecall's sustain is `restore_essence` and
`on_kill` payoff, never `life` restoration. It also carries no `fire`/`frost`/`arcane` damage at all:
it is the **mono-element** Weaver spec, and a `warding`-heavy target is its stated bad matchup.

| ID | Skill | Tier | T | Elem | Primary ops | Target |
|---|---|---|---|---|---|---|
| skill_weaver_028 | Withering Touch | 2 | A | `shadow` | `deal_damage` · `apply_status`(`weaken`) | `projectile` |
| skill_weaver_029 | Grave Chill | 2 | A | `shadow` | `deal_damage` · `apply_status`(`silence`) | `aoe_circle` |
| skill_weaver_030 | Shade Servant | 2 | A | `shadow` | `summon_entity` (cap 1) | `self` |
| skill_weaver_031 | Soul Siphon | 2 | A | `shadow` | `deal_damage` · `restore_essence` | `line` |
| skill_weaver_032 | Veil of Ash | 2 | A | `shadow` | `apply_status`(`veil`) · `apply_status`(`fortify`) | `self` |
| skill_weaver_033 | Decay | 2 | P | — | `passive_stat_bonus`(`spellpower`) · `on_hit_proc`(`on_deal`, vs `weaken`→`deal_damage`) | `self` |
| skill_weaver_034 | Grave Bond | 2 | P | — | `on_hit_proc`(`on_kill`→`restore_essence` + `empower`) | `self` |

Three firsts for the line, which is what earns Gravecall a slot rather than a re-skin (§8's
no-duplicate-signature rule): the **only** Weaver `summon_entity`, the **only** caster `veil` in the
game (with `arcane`'s stated counter — `10_systems/ELEMENTS.md` §5 — intact, so it is not a safe
button), and the **only** active that pairs `deal_damage` with `restore_essence`.

## 5. Flicker line (`flicker` · `fortune` · `dirk` · `claw`)

**Identity.** A charming scoundrel with a good heart and quicker feet: a **crit-and-mobility
skirmisher** who flickers through shadow, opens a throat, and is gone before the body drops.
Flickers stack `crit_rate`/`evasion`, dart with dashes/leaps/blinks, vanish into `veil`, and burst
a single target with `shadow` and precision. Playstyle is hit-and-run: never stand still, punish
the unaware, and let luck (`fortune`) refund the risk.

**Stat growth.** Main primary `fortune` (auto +3/level, `10_systems/STATS.md` §4.2). Uniquely, the
`dirk` routes `power` off `fortune` (`10_systems/STATS.md` §2.1 double-dip), so a single primary
feeds `power`, `crit_rate`, `crit_power`, `evasion`, **and** drop-luck — the intended assassin
fantasy (balance caveat is `10_systems/STATS.md`/`10_systems/COMBAT_FORMULA.md`'s, not ours).
Recommended free-pool secondary is more `fortune`, with a `might`/`finesse` splash if extra `power`
is wanted.

**Element leaning.** `neutral` dirk strikes for reliable physical damage, leaning **`shadow`** for
its signature kit — curse-flavored suppression (`weaken`, `silence`) and the `veil` stealth flavor
(`10_systems/ELEMENTS.md` §5). A `nature` `poison` coats blades. Note the counter: `arcane` sources
pierce `veil` (`10_systems/ELEMENTS.md` §5), so stealth is not a safe button versus arcane enemies.

### 5.1 First-job kit (`001`–`006`, shared by all flicker specs)

| ID | Skill | Tier | T | Elem | Primary ops | Target |
|---|---|---|---|---|---|---|
| skill_flicker_001 | Twin Fangs | 1 | A | `neutral` | `deal_damage` (2 `hits`) | `melee_arc` |
| skill_flicker_002 | Shadowstep | 1 | A | — | `dash` (i-frames, behind target) | `self` |
| skill_flicker_003 | Throwing Dirk | 1 | A | `neutral` | `deal_damage` | `projectile` |
| skill_flicker_004 | Vanish | 1 | A | `shadow` | `apply_status`(`veil`) | `self` |
| skill_flicker_005 | Sleight | 1 | P | — | `passive_stat_bonus`(`crit_rate`,`evasion`) | `self` |
| skill_flicker_006 | Fortune's Favor | 1 | P | — | `passive_stat_bonus`(`fortune`) | `self` |

### 5.2 Spec #1 — Duskstep (`duskstep`, `007`–`013`)

**Identity.** The shadow assassin: a Duskstep vanishes into `veil`, appears behind the target, and
opens with a poisoned backstab before slipping away — positional single-target burst built on
stealth, `shadow`, and `poison`. The classic hit-and-run killer, all mobility and misdirection.
Leans `fortune` (→`power`/`crit`) with the line's `shadow`+`nature` flavor (`10_systems/STATS.md`,
`10_systems/ELEMENTS.md` §5).

| ID | Skill | Tier | T | Elem | Primary ops | Target |
|---|---|---|---|---|---|---|
| skill_flicker_007 | Backstab | 2 | A | `neutral` | `deal_damage` (bonus vs `veil`ed/unaware) | `melee_arc` |
| skill_flicker_008 | Smoke Bomb | 2 | A | `shadow` | `apply_status`(`blind`) · `apply_status`(`veil`) | `aoe_circle` |
| skill_flicker_009 | Envenom | 2 | A | `nature` | `apply_status` (self) · `on_hit_proc`(→`poison`) | `self` |
| skill_flicker_010 | Shadow Flurry | 2 | A | `shadow` | `deal_damage` (multi-`hits`) | `melee_arc` |
| skill_flicker_011 | Shadowhook | 2 | A | `shadow` | `pull` (self→point) · `deal_damage` | `line` |
| skill_flicker_012 | Deadly Precision | 2 | P | — | `passive_stat_bonus`(`crit_power`) | `self` |
| skill_flicker_013 | Evasive Instinct | 2 | P | — | `on_hit_proc`(`on_dodge`→`swiftness`+`restore_essence`) | `self` |

### 5.3 Spec #2 — Wildcard (`wildcard`, `014`–`020`)

**Identity.** The luck-duelist: a Flicker who trades the shadows for the spotlight. Where Duskstep
vanishes and backstabs, the Wildcard stays in the open — whirling `melee_arc` blades into whole
packs, countering with `on_dodge` ripostes, and letting `fortune` refund the risk on every crit.
Leans `fortune`/`evasion`/`haste` and reliable `neutral` steel; no `veil` reliance, so `arcane`
enemies can't punish a stealth it never uses (`10_systems/STATS.md`, `10_systems/ELEMENTS.md` §5).

| ID | Skill | Tier | T | Elem | Primary ops | Target |
|---|---|---|---|---|---|---|
| skill_flicker_014 | Whirlblade | 2 | A | `neutral` | `deal_damage` (multi-`hits`) | `melee_arc` |
| skill_flicker_015 | Riposte | 2 | A | — | `apply_status`(`fortify`) · `on_hit_proc`(`on_dodge`→`deal_damage`) | `self` |
| skill_flicker_016 | Tumbling Strike | 2 | A | `neutral` | `dash` (i-frames) · `deal_damage` | `melee_arc` |
| skill_flicker_017 | Coin Toss | 2 | A | `neutral` | `deal_damage` · `apply_status`(`blind`) | `projectile` |
| skill_flicker_018 | Gambit | 2 | A | — | `apply_status`(`empower`) · `apply_status`(`swiftness`) | `self` |
| skill_flicker_019 | Lucky Streak | 2 | P | — | `passive_stat_bonus`(`fortune`,`evasion`) · `on_hit_proc`(`on_crit`→`restore_essence`) | `self` |
| skill_flicker_020 | Untouchable | 2 | P | — | `passive_stat_bonus`(`evasion`,`haste`) | `self` |

## 6. Ironfist line (`ironfist` · `might` · `knuckle`)

**Identity.** The dock-hand who never bought a weapon: an **unarmed contact brawler** who settles
everything at arm's length, face to face, and has never once solved a problem from across a room.
Ironfists close the gap, take the hit that closing costs, and then simply do not stop — the fastest
chain of hits in the game, paid for by having no answer whatsoever to something they cannot reach.
Warm, blunt, unbothered; the friend who steps in front of you in a bar and the reason the fight ends.

**The line's rule — no reach, anywhere.** This is the design constraint that makes `ironfist`
different rather than a second `bulwark`: **every offensive skill in the line, in both specs, targets
`melee_arc` or `aoe_circle` at contact range.** No `projectile`, no `line`, no ranged option at any
tier — the only line of which that is true. Its two engage tools (`002` `dash`, `008` `leap`) and its
`pull`s are the whole answer to distance, and a kited Ironfist is genuinely losing. That is the
intended cost of the damage.

**Corollary — it pulls, it does not push.** `knockback` shoves a target *out of contact range*,
which is strictly bad for a line that only damages inside it. So the line **authors no `knockback`
at all** and spends its control budget on `pull`, `stun` and `root` instead. Where `bulwark`'s
Ground Slam and Charge knock enemies away, an Ironfist drags them in and pins them there.

**Stat growth.** Main primary `might` (auto +3/level from Lv 9, `10_systems/STATS.md` §4.2), which
routes `power` through the `knuckle` (`10_systems/STATS.md` §2.1) and lends the minor `life`/`armor`
bruiser lean. Sharing `might` with `bulwark` is deliberate and is the reason the recommended
free-pool (`10_systems/STATS.md` §4.3) differs: `bulwark` deepens `might` and splashes `fortune` for
crit, while an Ironfist wants **`finesse`** — it has no `precision` from its own primary, it fights
inside the enemy's `evasion` band by definition, and a **missed link breaks the chain**
(`10_systems/COMBO_SYSTEM.md` §3), so accuracy converts to damage here more directly than crit does.

**Element leaning.** `neutral` throughout — bare impact, mitigated by the target's `armor`
(`10_systems/ELEMENTS.md` §3), paired with `stun`/`sunder` per the §5 guideline. It is the only line
with **zero** attuned damage in any spec (`bulwark` at least leans loose), so a high-`armor` target
is its bad matchup and `sunder` is not a luxury. Precedent for a `neutral` skill carrying an
off-element status is the line's own `root` and `silence` riders, matching Hamstring Shot's
`neutral`-flavored `chill` (§3.2) and Disabling Shot's `neutral` `silence` (§3.3).

**Combo affinity.** The line is written against `10_systems/COMBO_SYSTEM.md`: multi-`hits` actives at
short cooldown build `combo_momentum` faster than any other kit, and Stormpalm's `011` spends it.
This is affinity, not a rule change — the combo layer is COMBO_SYSTEM's, tier-gated there, and
nothing in this section alters its caps or its COMBAT_FORMULA §2 step-8 hook.

### 6.1 First-job kit (`001`–`006`, shared by all ironfist specs)

| ID | Skill | Tier | T | Elem | Primary ops (`10_systems/SKILL_EFFECTS.md`) | Target |
|---|---|---|---|---|---|---|
| skill_ironfist_001 | Jab Chain | 1 | A | `neutral` | `deal_damage` (3 `hits`) | `melee_arc` |
| skill_ironfist_002 | Closing Step | 1 | A | — | `dash` (forward, i-frames) | `self` |
| skill_ironfist_003 | Rib Cracker | 1 | A | `neutral` | `deal_damage` · `apply_status`(`sunder`) | `melee_arc` |
| skill_ironfist_004 | Collar Grab | 1 | A | `neutral` | `pull` · `apply_status`(`stun`) | `melee_arc` |
| skill_ironfist_005 | Calloused | 1 | P | — | `passive_stat_bonus`(`might`,`haste`) | `self` |
| skill_ironfist_006 | Roll With It | 1 | P | — | `on_hit_proc`(`on_take`→`fortify`) | `self` |

Jab Chain is the line's tutorial for its own identity: **3 `hits`**, the most of any first-job skill,
because per-instance combo multipliers (`10_systems/COMBO_SYSTEM.md` §3–§4) are the line's engine.
Collar Grab is the anti-`knockback` — a `melee_arc` `pull` with no damage rider, distinct from
`bulwark`'s Iron Grip (`line`, `pull` **+** `deal_damage`).

### 6.2 Spec #1 — Stormpalm (`stormpalm`, `007`–`013`)

**Identity.** The chain that never breaks: a Stormpalm wins by uptime, not by any single blow.
Low-cooldown multi-hit actives, a leap that re-opens the chain if the target moves, a breathing beat
that refunds `essence`, and one finisher that cashes the whole accumulated chain into a single hit.
It is the offense-forward Ironfist — the highest sustained close-range damage in the game and the
thinnest defensive layer to go with it. Leans `might`→`power` with `haste`/`crit_rate`
(`10_systems/STATS.md`).

| ID | Skill | Tier | T | Elem | Primary ops | Target |
|---|---|---|---|---|---|---|
| skill_ironfist_007 | Hundred Hands | 2 | A | `neutral` | `deal_damage` (multi-`hits`) | `melee_arc` |
| skill_ironfist_008 | Rising Palm | 2 | A | `neutral` | `leap` · `deal_damage` · `apply_status`(`stun`) | `melee_arc` |
| skill_ironfist_009 | Thunderclap | 2 | A | `neutral` | `deal_damage` · `apply_status`(`stun`) | `aoe_circle` |
| skill_ironfist_010 | Breath Cycle | 2 | A | — | `restore_essence` · `apply_status`(`clarity`) | `self` |
| skill_ironfist_011 | Finishing Blow | 2 | A | `neutral` | `deal_damage` (chain finisher) | `melee_arc` |
| skill_ironfist_012 | Unbroken Chain | 2 | P | — | `on_hit_proc`(`on_deal`, chain-length→`empower`) | `self` |
| skill_ironfist_013 | Momentum | 2 | P | — | `passive_stat_bonus`(`haste`,`crit_rate`) | `self` |

### 6.3 Spec #2 — Anvilhold (`anvilhold`, `014`–`020`)

**Identity.** The grappler: an Anvilhold does not chase — it makes you come, and then it does not let
you leave. Throws that land the target at its feet `root`ed, a pin that also `taunt`s, a hug that
`silence`s the caster inside it, and a finisher that pays double against anything it has already
locked down. Where Stormpalm buys damage with fragility, Anvilhold buys it with **control**: nothing
it has locked can walk out of contact range, which is the only range it has.
Leans `might` with `life`/`armor` (`10_systems/STATS.md`).

| ID | Skill | Tier | T | Elem | Primary ops | Target |
|---|---|---|---|---|---|---|
| skill_ironfist_014 | Overhead Throw | 2 | A | `neutral` | `deal_damage` · `pull` · `apply_status`(`root`) | `melee_arc` |
| skill_ironfist_015 | Pin Down | 2 | A | `neutral` | `apply_status`(`root`) · `taunt` | `melee_arc` |
| skill_ironfist_016 | Bear Hug | 2 | A | `neutral` | `deal_damage` (multi-`hits`) · `apply_status`(`silence`) | `melee_arc` |
| skill_ironfist_017 | Immovable Anvil | 2 | A | — | `grant_shield` · `cleanse_status`(`control_type`) | `self` |
| skill_ironfist_018 | Backbreaker | 2 | A | `neutral` | `deal_damage` (bonus vs `root`ed/`stun`ned) | `melee_arc` |
| skill_ironfist_019 | Ironhide | 2 | P | — | `passive_stat_bonus`(`life`,`armor`) | `self` |
| skill_ironfist_020 | Grip of Stone | 2 | P | — | `on_hit_proc`(`on_deal`, vs `root`ed→`deal_damage`) | `self` |

Anvilhold is the **only kit in the game that `root`s in melee** (Snare Trap, §3.1, is a thrown
`aoe_circle` trap), and the only one that converts its own control into damage twice — once on
Backbreaker's conditional and once on Grip of Stone's passive. That is its distinct signature versus
`bulwark`'s Stoneguard, which taunts and returns damage but hardens the **party**; Anvilhold hardens
nothing and immobilizes everything.

## 7. Novice — the shared starting kit (Lv 1–7)

Every character begins as `novice` (GLOSSARY Provisional). Novices are undifferentiated
(`10_systems/STATS.md` §4.1) and wield a plain starter weapon; the kit is weapon-agnostic and
teaches the **five** core verbs — strike, dodge, defend, sustain, **and strike unarmed** — that every
line builds on. Up to ten skills, `skill_novice_001`–`010` reserved (`docs/ID_REGISTRY.md`); **five**
are authored:

| ID | Skill | T | Elem | Primary ops | Target |
|---|---|---|---|---|---|
| skill_novice_001 | Lunge | A | `neutral` | `deal_damage` | `melee_arc` |
| skill_novice_002 | Tumble | A | — | `dash` (i-frames) | `self` |
| skill_novice_003 | Brace | A | — | `apply_status`(`fortify`) | `self` |
| skill_novice_004 | Second Wind | A | — | `apply_status`(`regen`) | `self` |
| skill_novice_005 | Bare Fist | A | `neutral` | `deal_damage` (2 `hits`) | `melee_arc` |

**Bare Fist (owner directive)** is the fifth verb: every character can fight with nothing in its
hands from Lv 1. Mechanically it is an ordinary `neutral` `melee_arc` active scaling on `power` like
Lunge — it does **not** override the weapon-scaling rule (`10_systems/SKILL_EFFECTS.md` §1) and reads
the equipped weapon's `W` exactly as everything else does. What separates it from Lunge is shape:
**two `hits` at a shorter cooldown** against Lunge's single heavier one, which is also the novice
kit's preview of `ironfist` (§6) — the line whose whole engine is hit count. It is not an
`ironfist`-only skill: `skill_novice_*` is shared by all five lines and stays usable after any
advancement.

Novice skills stay known and usable after advancing, but a character pivots to its line kit at
Lv 8; because skill points are freely respec'd at any town trainer (`10_systems/SKILL_SYSTEM.md`),
points sunk into the novice kit are never stranded. Novice skills use the same `level_data` /
op rules as line skills (`10_systems/SKILL_SYSTEM.md`, `10_systems/SKILL_EFFECTS.md`).

## 8. Roster budget check (per `docs/ID_REGISTRY.md`)

| Line | 1st-job (`001`–`006`) | Spec #1 (`007`–`013`) | Spec #2 (`014`–`020`) | Spec #3 (`021`–`027`) | Spec #4 (`028`–`034`) | Passives | Actives | Authored |
|---|---|---|---|---|---|---|---|---|
| `bulwark` | 4A / 2P | 5A / 2P (Ironbrand) | 5A / 2P (Stoneguard) | 5A / 2P (Warcaller) | — | 8 | 19 | 27 |
| `keeneye` | 4A / 2P | 5A / 2P (Pathstalker) | 5A / 2P (Sureshot) | 5A / 2P (Siegeshot) | — | 8 | 19 | 27 |
| `weaver` | 4A / 2P | 5A / 2P (Runeweaver) | 5A / 2P (Cindercall) | 5A / 2P (Frostbind) | 5A / 2P (Gravecall) | 10 | 24 | 34 |
| `flicker` | 4A / 2P | 5A / 2P (Duskstep) | 5A / 2P (Wildcard) | — | — | 6 | 14 | 20 |
| `ironfist` | 4A / 2P | 5A / 2P (Stormpalm) | 5A / 2P (Anvilhold) | — | — | 6 | 14 | 20 |

Every first-job kit is **6** (4A/2P); every spec roster is **7** (5A/2P). Authored per line:
`bulwark` 27, `keeneye` 27, `weaver` 34, `flicker` 20, `ironfist` 20 = **128** line + **5** novice =
**133**. A single character ranks the 6 first-job + its one spec's 7 = **13** line skills; the sibling
specs are line content it can never reach (§1), so the **per-character** budget is unchanged from the
98-skill tree. Across all 133 authored skills, all 14 effect ops
(`10_systems/SKILL_EFFECTS.md`) and all 6 targeting shapes (`10_systems/SKILL_SYSTEM.md`) appear at
least once, and each spec roster carries a mechanic its line-siblings do not:

| Line | Distinct signature per spec |
|---|---|
| `bulwark` | Ironbrand offense · Stoneguard `taunt`/thorns · Warcaller party-auras |
| `keeneye` | Pathstalker falcon/zone · Sureshot single-target execute · **Siegeshot `sunder`-stacking + the line's only `grant_shield`** |
| `weaver` | Runeweaver swap/support (sole `heal`) · Cindercall `burn`-burst · Frostbind hard-control · **Gravecall mono-`shadow`: the line's only summon, the game's only caster `veil`** |
| `flicker` | Duskstep `veil`/stealth · Wildcard `on_dodge` riposte |
| `ironfist` | **Stormpalm chain-uptime finisher · Anvilhold the only melee `root` + control-to-damage conversion** |

so no two rosters in a line duplicate a signature (`00_vision/PILLARS.md` P4).

## 8.1 Roster coverage law — passives & multi-target (holds for every authored and future tier)

Three invariants the §8 table already satisfies, stated as law so future rosters (3rd tier
included) inherit them:

1. **Every kit teaches passives.** Each first-job kit and each spec roster carries exactly **2
   passives** (`passive_stat_bonus` and/or `on_hit_proc` builds, `10_systems/SKILL_EFFECTS.md`);
   passives are always-on and never slotted (`10_systems/SKILL_SYSTEM.md` §7).
2. **Every line can hit a crowd — but not every spec.** Each **line** carries at least one
   multi-target offensive active (`aoe_circle`, multi-target `melee_arc`, or piercing
   `line`/`projectile`) in every tier it authors; multi-target **depth is deliberately uneven
   across specs** — it is a spec identity axis, not a checklist. Current coverage: `bulwark` is
   arc/slam-rich in every spec (Ground Slam, Break Their Line); `keeneye` splits three ways —
   Pathstalker zones crowds (Arrow Rain, Barrage), Siegeshot volleys down a corridor and
   scatters (Bolt Volley, Scattershot), while **Sureshot is the deliberate
   single-target outlier** (its only multi-hit reach is piercing `line` shots); `weaver` is the
   AoE-richest line (Fireball, Frost Nova, Meteor Strike, Frozen Ground, Gravity Well, Arcane
   Detonation, Grave Chill, Soul Siphon); `flicker` splits likewise — Wildcard sweeps packs
   (Whirlblade) while Duskstep stays a single-target assassin (arcs and Smoke Bomb aside);
   `ironfist` covers both tiers **without leaving contact range** — Jab Chain's 3 `hits` on a
   `melee_arc` at first job, then Stormpalm's Thunderclap (`aoe_circle`), with Anvilhold as the
   line's single-target outlier. A player who wants wide clears
   picks a spec that supports them; the asymmetry is the choice (`00_vision/PILLARS.md` P4).
3. **Range is a line axis, not a coverage requirement.** Invariant 2 asks for multi-*target*
   reach, never multi-*range* reach, and `ironfist` (§6) is the deliberate proof: a line may
   author **no** `projectile` or `line` targeting at all, in any tier, so long as it can still
   strike more than one enemy. Any future line or spec that wants range as its identity axis adds
   it as a *strength*, and any that wants the lack of it adds that as a *cost* — neither is
   patched in to satisfy a checklist.

Both axes feed the combo layer: `combo_momentum`/`combo_burst` multiply **per damage instance**
(`10_systems/COMBO_SYSTEM.md` §3–§4), so the AoE-supporting specs convert combos into pack-wide
payoffs while single-target specs convert the same chains into boss damage — same system,
spec-shaped outcomes. 3rd-tier rosters (`035`–`062`, future arc) must satisfy all three invariants
per line when authored.

## Open Questions

- **Resolved — the 3rd tier is one capstone PER SPEC, not per line** (owner directive, repealing
  this doc's earlier per-line ruling).
  This doc previously *resolved* the mapping the other way ("all of a line's specs converge on the
  single reserved name"), on the grounds that per-spec capstones need more reserved names and make
  the 3rd advancement a second branch on top of the first. The owner directive overrides that, and
  the second objection does not survive it: the 3rd advancement is a **rename-and-deepen of the spec
  already held** (§1), so it adds **no** new decision — there are still exactly two branch points,
  Lv 8 and Lv 40. The naming cost was real and is simply paid: ten new capstone tokens are proposed
  in §0, and the four already-promoted names are **kept**, each re-binding to one spec
  (Aegis→Stoneguard, Skypiercer→Sureshot, Highweaver→Runeweaver, Nightdancer→Duskstep) rather than
  to a whole line. Rosters stay **unauthored**. The reserve moved `028`–`045` (18/line, sized for
  either model) → `035`–`062` (28/line = 7 per spec slot × 4), which is exactly what the per-spec
  model needs. Default 3rd gate Lv 80, unchanged.
- **Resolved — `00_vision/SCOPE.md` matches this doc:** branching at Lv 40 into **14** specs over
  **5** lines, **133** authored skills, and a per-spec 3rd tier. (It read 10 specs / 98 skills before
  the Ironfist expansion.)
- **Resolved — specialization is reversible for a fee, with a 7-day cooldown.** Spec is
  default-permanent (§1); the paid re-choice exists so a player who mis-picked at Lv 40 is not stuck
  for 40 levels. `10_systems/ECONOMY.md` owns the price
  (`respec_spec_fee(L) = round(1000 · L)`) and the cooldown is this doc's anti-per-boss-swap
  guard, not a price lever. Skill-point respec within the chosen spec stays free
  (`10_systems/SKILL_SYSTEM.md` §3).
- **Resolved — the skill-point economy holds at flat +1/level.** A character accesses 13 line
  skills (6 first-job + one spec's 7) + **5** novice; `10_systems/SKILL_SYSTEM.md` §1 owns the
  total and is patched for branching. The Ironfist expansion grew the *tree* 98 → 133 but moved the
  per-character reachable set only by Bare Fist (§7), so the ratio is essentially unchanged. If
  playtest shows starvation or surplus against the branched 13-skill kit, that doc and
  `10_systems/LEVELING.md` retune jointly.
- **Resolved — the Lv 40 trial gauntlet is authored with `10_systems/SPAWN.md`'s scripted-spawn
  vocabulary plus a `reach` zone gated by `open_condition`**
  (`15_maps_system/MAP_INTERACTABLES.md` §2.1 — the same param that gates raid stage exits).
  No new mechanism: wave spawns are SPAWN's, the tier-II chain check is a quest step
  (`20_schemas/quest.schema.md`), and the gate is the portal param that already exists. This now
  covers **five** trial grounds — `ironfist`'s is `map_194`, Cogwork Muster
  (`docs/WORLD_PLAN.md`). The 3rd-advancement line (`quest_121`–`132` + `137`–`139`) stays
  reserved for its arc.
- **Resolved — trainer quests are quest-only, with no `shards` or item gate.** The advancement
  is a skill check and a story beat; a fee would make the moment a purchase.
- **Resolved — prereq edges are authored in content-pass skill YAML, same-spec or first-job
  only** (`10_systems/SKILL_SYSTEM.md` §2's line/spec gate). Never a sibling spec. This roster
  fixes tier order only.
- **Resolved — summon caps are 1** (Pathstalker's Falcon, Warcaller's Battle Standard, and now
  Gravecall's Shade Servant, §4.5), inside `10_systems/SKILL_EFFECTS.md`'s 1–2 range. One is the
  readable number: two standards on screen is a clarity cost with no design gain.
- **Resolved — the `flicker` `fortune` double-dip needs no roster change.**
  `10_systems/COMBAT_FORMULA.md` kept the uniform coefficient, so no name or roster edit
  follows — and `claw` (the line's second type, `10_systems/ITEMS.md` §3) inherits the same
  routing, so it needs none either.
- **Resolved — `armbow` vs `bow` is a real distinction, not a reskin.** Both are `keeneye`,
  `finesse`→`power`, and share the `W_phys` ladder — but the `armbow` is **one-handed** and the
  `bow`/`crossbow` are not (`10_systems/ITEMS.md` §2.4), so only an `armbow` archer keeps an off
  hand and may equip a `buckler`. That loadout trade is the difference, and §3.4's Siegeshot is
  written for it.

- **Resolved — a spec re-choice re-confers the capstone immediately, with no second rite and no
  extra fee.** §1 makes the capstone a rename-and-deepen of the spec held, so when the spec changes
  the name must change with it; the alternatives both fail a pillar. Re-running the Naming rite
  (§1.1c) would charge §1.2's fee *and* a quest for one decision, and barring re-choice above the
  3rd gate would reintroduce exactly the permanent trap build `00_vision/PILLARS.md` P2 forbids —
  at the level where a character has the most invested. The 3rd-tier roster's points refund to the
  free pool on the same §1.2 terms as the 2nd-tier ones. Nothing extra to author: the rite is a
  one-time unlock of the tier, not of a particular name.
- **Resolved — `knuckle` shares the uniform `W_phys` ladder; `ironfist` sharing `might` with
  `bulwark` needs no formula change.** Two lines now route `power` off one primary
  (`10_systems/STATS.md` §2.1: `blade`/`spear` and `knuckle`, all `might`). They are separated by
  kit, range profile and recommended free-pool (§6), not by stat, so no formula changes — but
  whether `knuckle` wants a `W` ladder distinct from `blade`'s (faster and lower-`W`, to match the
  higher hit count) is an `10_systems/ITEMS.md` §7 / `10_systems/COMBAT_FORMULA.md` balance call.
  Default this run: `knuckle` shares the uniform physical `W_phys` table with all nine other
  physical types. Note it compounds with the double-dip above — a `knuckle` Ironfist stacking hits
  and a `claw` Flicker double-dipping `fortune` both raise per-instance damage counts, which is
  where the combo layer's per-instance multipliers (`10_systems/COMBO_SYSTEM.md` §3–§4) would show
  drift first — so that is the metric to watch, and `10_systems/ITEMS.md` §7 owns the retune if it
  ever moves. No roster or name edit follows either way.
- **Resolved — `spear`, `wand` and `claw` are equipment options, not owed a spec.** The ten-type roster gives `bulwark`,
  `weaver` and `flicker` a second type each, but this run authors no spec whose kit assumes it —
  they are equipment options inside existing kits, not new playstyles. Deliberate: the 14 spec
  rosters were designed against the old one-type-per-line roster and re-deriving them was not
  directed, and a weapon type does not entitle a line to another roster. A future spear-reach Bulwark
  or shield-caster Weaver spec would be a new owner directive needing a spec slot #5, i.e. a new
  re-block (`035`–`062` is 3rd-tier reserve) — not a gap this run left behind.
- **Resolved — no skill reads the equipped weapon type or its handedness.** A line's types are line-wide (§1.2) and
  its first-job kit must work on all of them; spec kits are merely *written with* one in mind. No
  skill in this doc requires a type, no such gate exists in `10_systems/SKILL_SYSTEM.md`, and none is
  proposed — and none will be: a type-conditional skill would make a line's weapon list a hidden
  build gate, re-breaking the "swapping inside your line costs nothing" property §1.2's pricing
  leans on. All 133 rosters are written so nothing depends on it. Adding such a gate later would be a
  `10_systems/SKILL_SYSTEM.md` change, not a content one.
- **Resolved — `knuckle` renders as an ordinary `weapon`-slot layer, and the art pass owns any
  further tell.** The line reads by its **bound fists** rather than a held silhouette, which at the
  locked 32px frame is a thinner read than a blade or a staff. That is an art problem, not a rules
  one: `knuckle` occupies the same `weapon` layer in the same z-order as every other type
  (`docs/40_assets/CHARACTER_COMPOSITING.md` §2), so nothing here asks that spec to change and no
  Law-5 amendment is requested. If the silhouette proves too thin in the art pass, the fix is a
  pose-level `idle`/`attack` tell inside `docs/40_assets/ANIMATION_STATES.md`'s existing budget —
  the same lever the `earring`/`face_accessory`/`eye_accessory` slots already use when they render
  no layer at all (`10_systems/ITEMS.md` §2.2). No roster or token depends on the outcome.
