# ITEMS.md — Item Categories, Equipment, Rarity & the Stat-Line Budget

References: 00_vision/GLOSSARY.md, 00_vision/PILLARS.md, 00_vision/SCOPE.md,
10_systems/STATS.md, 10_systems/COMBAT_FORMULA.md, 10_systems/ELEMENTS.md,
10_systems/JOBS.md, 10_systems/ENHANCEMENT.md, 10_systems/DROPS.md, 10_systems/ECONOMY.md,
10_systems/INVENTORY.md, 10_systems/STATUS_EFFECTS.md, 10_systems/SKILL_EFFECTS.md,
10_systems/social/RAID.md, 20_schemas/item.schema.md, 40_assets/ART_BIBLE.yaml,
docs/ID_REGISTRY.md, docs/WORLD_PLAN.md

Owner doc for **items**: the three categories, the fourteen equipment slot tokens and ten weapon types
(semantics for the GLOSSARY tokens whose owner is this doc), the `rarity` ladder, and — the
load-bearing part — the **equip stat-line budget** every equip is built from and that content-pass
copies verbatim. Stat *definitions* and the formulas that sum gear into derived values are
`10_systems/STATS.md` (this doc supplies the `W` and `Σ*_gear` numbers STATS §2 consumes, never
the combination rule); damage *math* is `10_systems/COMBAT_FORMULA.md`; enhancement is
`10_systems/ENHANCEMENT.md`; drop rates `10_systems/DROPS.md`; prices `10_systems/ECONOMY.md`;
carry/stack rules `10_systems/INVENTORY.md`. This doc never restates those.

## 1. Categories (three)

| Category | ID prefix (`docs/ID_REGISTRY.md`) | Contents | Owner of behavior |
|---|---|---|---|
| `equip` | `item_equip_NNNN` | Worn gear (§2). Unstacked. | This doc + `10_systems/ENHANCEMENT.md` |
| `use` | `item_use_NNNN` | Consumables: tonics (restore `life`/`essence`), cleanses (remove a `10_systems/STATUS_EFFECTS.md` cleanse tag), scrolls (utility/return), foods (temporary buffs). The 16 well-known IDs `0001`–`0016` are reserved in `docs/ID_REGISTRY.md`. | Effect ops `10_systems/SKILL_EFFECTS.md`; restore/buff magnitudes authored in the content pass; prices `10_systems/ECONOMY.md` |
| `etc` | `item_etc_NNNN` | Non-worn: monster materials (16/region), quest items, and enhancement materials Emberstone I–V (`item_etc_0193`–`0197`, `10_systems/ENHANCEMENT.md`). Mostly vendor/trade value. | This doc (category); materials themed by `docs/WORLD_PLAN.md` region |

`equip` is fully specified here. `use`/`etc` items carry no stat-line budget; their functional
values (restore amounts, buff magnitudes, material vendor price) are authored in the content pass against
`20_schemas/item.schema.md` and priced by `10_systems/ECONOMY.md`.

### 1.1 Consumable restore tiers (the tonic ladder)

`use` tonics restore `life`/`essence` in flat amounts that step up in **restore tiers**; each tier
serves a level band and is meant to be out-leveled as its flat restore stops keeping pace
(`10_systems/ECONOMY.md` §4.1). This doc owns the **tier → level-band binding** (delegated here by
`docs/ID_REGISTRY.md` §use); the per-tier `shards` price is `10_systems/ECONOMY.md` §4.1 and the
flat restore magnitudes are content-pass use-item data. The ladder is **seven tiers**, each a
`life`/`essence` pair — five arc-1 tiers (`item_use_0001`–`0010`, Lesser→Prime) plus two arc-2
tiers minted from the reserved `item_use_0017`–`0060` range (raid consumables, owner
`10_systems/social/RAID.md`, draw from the same reserved range above these — reference only):

| Tier | Name (Life / Essence pair) | IDs (life / essence) | Serves band | Arc |
|---|---|---|---|---|
| 1 | Lesser | `0001` / `0006` | Lv 1–9 | 1 |
| 2 | (base) Tonic | `0002` / `0007` | Lv 10–18 | 1 |
| 3 | Greater | `0003` / `0008` | Lv 19–27 | 1 |
| 4 | Superior | `0004` / `0009` | Lv 28–36 | 1 |
| 5 | Prime | `0005` / `0010` | Lv 37–42 (arc-1 top) | 1 |
| 6 | **Sovereign** | `0017` / `0018` | Lv 40–61 | 2 |
| 7 | **Mythic** | `0019` / `0020` | Lv 62–80+ | 2 |

The Lv 40–42 overlap between Prime and Sovereign is the intended arc-1→arc-2 handoff (both are
viable there). Arc-1 bands are compressed to the authored Lv 1–42 arc (the arc re-scope;
`docs/ID_REGISTRY.md` §use); `10_systems/ECONOMY.md` §4.1 still carries superseded Lv-100 bands and
prices only through Prime, and must follow this binding and add price rows for Sovereign/Mythic
(Open Questions). Cleanses, scrolls, and foods (`item_use_0011`–`0016`, plus content-pass specialties in
`0021`–`0060`) are un-tiered and not on this ladder.

## 2. Equipment slots (fourteen tokens, thirteen worn positions)

**Fourteen slot tokens across thirteen worn positions** — an `overall` occupies **two** positions
(`body`+`legs`), so at most thirteen items are worn but fourteen distinct slot tokens exist. One item
per worn position. Each slot carries a fixed **base line** set (§6). Ordering used for the armor
budget is `body > legs > head > shield > boots = gloves` (torso protects most; §8).

| Slot | Worn | Base line(s) | Equip restriction |
|---|---|---|---|
| `weapon` | main hand | `power` or `spellpower` = `W` (§7) | weapon **type** gates by job line (§3) + `req_level` |
| `shield` | off hand | `armor` + `warding` | `req_level` + **shield class** (§2.3) + a **free off hand** (§2.4) |
| `head` | head | `armor` + `warding` | `req_level` only (class-agnostic, `00_vision/SCOPE.md`) |
| `body` | torso | `armor` + `warding` | `req_level` |
| `legs` | legs | `armor` + `warding` | `req_level` |
| `overall` | torso + legs (fills the `body` **and** `legs` positions) | `armor` + `warding` (two-position base, §8) | `req_level`; auto-swaps `body`/`legs` (§2.1) |
| `boots` | feet | `armor` + `warding` | `req_level` |
| `gloves` | hands | `armor` + `warding` | `req_level` |
| `cape` | back | `warding` + `evasion` | `req_level` |
| `ring` | finger (×1) | one primary + `crit_rate` | `req_level` |
| `amulet` | neck | one primary + `crit_power` | `req_level` |
| `earring` | ears (the pair is one item) | one primary (§9) | `req_level` |
| `face_accessory` | face | one primary (§9) | `req_level` |
| `eye_accessory` | eyes | one primary (§9) | `req_level` |

Armor, `overall`, and accessory slots are **class-agnostic** (`00_vision/SCOPE.md`): any line may
wear any piece that meets `req_level`, since no such piece carries an equip lock. Build identity on
shared gear comes from **which primary** its affixes roll (the "stat lean," §10), not from a class
lock.

The `shield` slot is the **one exception** (owner directive, §2.3): it splits into two classes, one
of them `bulwark`-only, and it additionally requires a **free off hand** (§2.4) — so a `weaver`
holding a `wand` still pairs it with a shield, but one holding a two-handed `staff` cannot, and
neither can a `bow`, `crossbow`, `spear`, `dirk`, `claw` or `knuckle` wielder.

### 2.1 The `overall` dual-position rule

An `overall` is a single equip that fills **both** the `body` and `legs` worn positions — it is a
slot **token** that adds **no** worn position of its own. Swaps are automatic and reciprocal:

- Equipping an `overall` auto-unequips any worn `body` **and** `legs` to inventory, space
  permitting per `10_systems/INVENTORY.md`'s full-tab rules (if the tab cannot hold the returned
  pieces the swap is refused by that doc's rule — carry mechanics are not restated here).
- Equipping a `body` **or** a `legs` piece auto-unequips the worn `overall` back to inventory
  under the same full-tab rule.

An `overall` therefore competes with a **two-item** `body`+`legs` loadout. Its **balance
identity**: one strong two-position base (`w = 0.44`, §8) paired with **one** item's worth of
affix lines — it does **not** get double affix budget. That is the deliberate trade (one large
base vs two separate items' affix rolls), restated in §8 and §10.

### 2.2 Roster expansion — what the worn set borrows from the genre, and what it does not

The roster is deliberately MapleStory-shaped (`00_vision/PILLARS.md`), and this section records
which of that genre's worn slots Rebillion adopts, so the question is settled in one place rather
than re-argued per wave. **Name-only** mappings reuse an existing token; the rest are additions or
refusals.

| Genre slot | Disposition | Why |
|---|---|---|
| cap / topwear / bottomwear / shoes / gloves / cape | map to `head` / `body` / `legs` / `boots` / `gloves` / `cape` | existing tokens, semantics unchanged |
| pendant | maps to `amulet` | name mapping only |
| overall | **`overall`** | one piece over `body`+`legs` (§2.1) |
| shield | **`shield`**, in two classes | silhouette-bearing off-hand, folded into the §8 armor budget; `buckler` (all lines) + `tower` (`bulwark` only), §2.3 |
| earrings | **`earring`** (owner directive) | the pair is one item, one worn position |
| face accessory | **`face_accessory`** (owner directive) | — |
| eye accessory | **`eye_accessory`** (owner directive) | — |
| 2nd / 3rd / 4th ring slots | **not adopted** | `ring` stays ×1. Extra copies of an existing slot multiply the same lines rather than adding a decision; if wanted later they are a pure §9 re-split, not new design |
| belt / shoulder / medal / badge / pocket / android / totem | **not adopted** | each needs a rule of its own to be interesting, and none has one here. Future-arc candidates, not refusals on principle |

**The three new accessory slots carry stats, and cost the older ones to do it.** They are not
free stat rows bolted onto the character: §9's accessory primary is now a **fixed pool** split
across the five primary-bearing accessory slots, so `ring` and `amulet` gave up share to make
room. Thirteen worn positions and eleven, at level, carry the same accessory primary total.
Their affix eligibility is also deliberately narrow (§10) — no `crit_rate`, `crit_power`,
`power`, or `spellpower` — so three more worn items cannot multiply the high-leverage stats.

**At 32px they are UI slots, not sprite layers.** A face or eye accessory is 1–3 px at
`40_assets/ART_BIBLE.yaml`'s locked `sizing.player_frame` (`small`, `[32,32]`); an earring is
smaller still. All three therefore render **no layer** — the same treatment `ring`/`amulet`
already get (`40_assets/CHARACTER_COMPOSITING.md` §2) — and live entirely in the equip window
and the stat sheet. Making them visible means enlarging the player frame, which is an ART_BIBLE
amendment and the owner's call (Law 5), not a decision this doc may take.

### 2.3 Shield classes — `buckler` (all lines) and `tower` (`bulwark` only)

**Owner directive.** The `shield` slot carries **two classes**, declared per item as
`shield_class`. This is the tree's only class-locked armor piece, and it exists so the frontline
line has one worn position that is *its*:

| `shield_class` | Who may equip | Base lean | IDs (T1–T12) |
|---|---|---|---|
| `buckler` | **all lines** (`req_level` + a free off hand) | `warding`-leaning of the two | `item_equip_0177`–`0188` |
| `tower` | **`bulwark` only** | `armor`-leaning of the two | `item_equip_0473`–`0484` |

- **`buckler` is the existing ladder, unchanged.** `0177`–`0188` was authored class-agnostic and
  stays exactly that: no ID moved, no permission was taken away from any line (Law 3). All this
  directive does is *name* that family and add a second one beside it.
- **`tower` is a sidegrade, not an upgrade.** Both classes share the same per-tier base total and
  the **same affix budget** — they differ only in how the base splits between `armor` and `warding`,
  and in who may hold one. A `bulwark` gains access to the `armor`-leaning half of a slot it
  already had; it gains **no** extra budget, which is what keeps this inside §8's `Σ w[slot] = 1.0`
  and off the "new gear, new power" path CLAUDE.md's equipment law forbids. `w[shield]` is untouched.
- **Why `bulwark` and not the other `might` line.** `ironfist` shares the primary but not the hands:
  it fights with both fists (§2.4), so it can hold no shield of either class. The lock is on the
  line, the hands rule is on the weapon, and an Ironfist fails the second test regardless.
- A `tower` needs a **`blade`**, not just a Bulwark: with a `spear` equipped (two-handed, §2.4) the
  `shield` slot is closed to that character too. Both gates apply, always.

### 2.4 Hands — which weapons leave the off hand free

A shield needs somewhere to go. Independent of `shield_class`, the `shield` slot is equippable only
while the worn `weapon` is **one-handed**:

| Weapon type | Line | Hands | `shield` slot |
|---|---|---|---|
| `blade` | `bulwark` | one-handed | free — `buckler` **or** `tower` (the only line with both) |
| `armbow` | `keeneye` | one-handed — forearm-braced, the hand stays open | free — `buckler` |
| `wand` | `weaver` | one-handed — held and pointed | free — `buckler` |
| `spear` | `bulwark` | **two-handed** — the shaft needs both | blocked |
| `bow` | `keeneye` | **two-handed** — the draw needs both | blocked |
| `crossbow` | `keeneye` | **two-handed** — braced against the body to crank | blocked |
| `staff` | `weaver` | **two-handed** — planted and channeled | blocked |
| `dirk` | `flicker` | **paired** — a dirk in each hand | blocked |
| `claw` | `flicker` | **paired** — a claw on each hand | blocked |
| `knuckle` | `ironfist` | **paired** — wraps on both fists | blocked |

**Every line except `ironfist` owns both a one-handed and a two-handed type**, so "shield or reach"
is a decision the *player* makes, not one the line makes for them: a Bulwark picks `blade`+shield or
`spear`; a Keeneye picks `armbow`+shield or `bow`/`crossbow`; a Weaver picks `wand`+shield or `staff`.
`ironfist` has neither option — its fists are paired and it has no second type — which is the same
"no reach, no off hand" cost its whole design is built on (`10_systems/JOBS.md` §6).

This is also what makes `bow`, `crossbow` and `armbow` three real types rather than reskins: all
three route identically off `finesse` and share the `W_phys` ladder, but only the `armbow` leaves an
off hand. `10_systems/JOBS.md` §3.4's Siegeshot and its Shieldbreaker capstone are written for the
`crossbow`/`armbow` half of the line specifically.

Consequences per line, stated once so no other doc re-derives them: `bulwark` may wear either shield
class (with a `blade`); `keeneye` and `weaver` may wear a `buckler` (with an `armbow` / a `wand`);
`flicker` and `ironfist` may wear none at all.

Swapping a one-handed weapon for a two-handed one auto-unequips the worn `shield` to inventory under
the **same** full-tab rule as the `overall` swap (§2.1) — the mechanism already exists and is
`10_systems/INVENTORY.md`'s; it is not restated here.

## 3. Weapon types (ten over five lines)

**One to three weapon types per job line** (`10_systems/JOBS.md` §0) — **ten** types over five lines.
A weapon of a given type is equippable only by its line (§3.1); before the 1st advancement (Lv 8) a
`novice` wields a **granted starter weapon** (`power` `W`≈4, `neutral`; not one of the 120 line
weapons — see `10_systems/JOBS.md` §7).

| Type | Line (`10_systems/JOBS.md`) | Hands (§2.4) | Governing primary | Feeds | Identity within its line |
|---|---|---|---|---|---|
| `blade` | `bulwark` | one-handed | `might` | `power` | the shield pairing — the line's default |
| `spear` | `bulwark` | two-handed | `might` | `power` | reach: trades the off hand for range on a melee line |
| `bow` | `keeneye` | two-handed | `finesse` | `power` | the longbow — the line's default |
| `crossbow` | `keeneye` | two-handed | `finesse` | `power` | heavy and braced; Siegeshot's siege half |
| `armbow` | `keeneye` | one-handed | `finesse` | `power` | forearm-braced — the archer that can hold a shield |
| `staff` | `weaver` | two-handed | `focus` | `spellpower` | the channeling stave — the line's default |
| `wand` | `weaver` | one-handed | `focus` | `spellpower` | the caster that can hold a shield |
| `dirk` | `flicker` | paired (two-handed) | `fortune` | `power` (the double-dip) | the line's default |
| `claw` | `flicker` | paired (two-handed) | `fortune` | `power` (the double-dip) | bladed knuckle-claws |
| `knuckle` | `ironfist` | paired (two-handed) | `might` | `power` | hand-wraps; the unarmed line's only type |

**Weapon types are line-wide, never spec-locked** (owner directive; `10_systems/JOBS.md` §1.2). The
earlier "one type per line" rule is **repealed**: four of the five lines own more than one type, and
every character may equip **any** type its line owns from the 1st advancement, regardless of which
spec it holds. This is load-bearing rather than cosmetic — JOBS §1.2 prices the Lv-40 spec re-choice
on the premise that gear carries over intact, which only holds while a line's weapon list is shared
by all of its specs. Enforcement below is therefore keyed on **line**, never on specialization.

**The pattern behind the roster.** Every line except `ironfist` owns a **one-handed** type and a
**two-handed** type, so the shield-versus-reach decision (§2.4) exists inside every line rather than
being decided for you by your line. `ironfist` is the deliberate exception at both ends: its fists
are paired, so it can never hold a shield, and it has no second type to swap to. `staff` became
two-handed under this directive (`wand` is now the weaver's one-handed option) — the earlier
"a `weaver` staff pairing with a `shield`" example is therefore **repealed and replaced** by the
`wand`, which is what that example was really describing.

### 3.1 Line exclusivity — the whole rule, stated once

Weapon types are **hard-locked to their line**, and this is the tree's strictest equip rule (armor is
the opposite; §2). Two clauses, both enforced server-side (`10_systems/PERSISTENCE.md`):

1. **A character may equip a weapon only of a type its own line owns.** Not "may prefer" — *may*.
   A Keeneye may hold a `bow` or an `armbow` and nothing else; it can never hold a `blade`, `staff`,
   `dirk` or `knuckle` no matter its `level`, its spec, or the weapon's `req_level`. The same holds
   in every direction: a Bulwark cannot draw a `bow`, an Ironfist cannot pick up a `staff`.
2. **Nothing unlocks a second line's type — ever.** No advancement, no quest, no capsule, no
   `shards`. Cross-line weapon access is not a reward the game has. Should a future line ever want
   a type another line already owns, it is a **new type token** with its own ladder, not a shared
   one — which is exactly why `armbow` exists as its own token rather than as "a `bow` a Siegeshot
   holds differently."

The floor is the **1st advancement (Lv 8)**: below it there is no line, so no line weapon is
equippable at all (§7) and the granted `novice` starter weapon is the only option. A character that
somehow holds an off-line weapon (a migration, a granted item, a bug) has it treated as unequipped
— the item stays in inventory, tradable and vendorable, but contributes no `W`.

Two rules that are **not** this rule, kept separate because they are often confused with it:

- **`shield_class`** (§2.3) locks one *armor* family to `bulwark`. That is a class lock on a
  non-weapon slot, the tree's only one, and it is why "shields are warrior-only" is half-true: the
  `tower` class is, the `buckler` class is not.
- **Hands** (§2.4) gates the `shield` slot on the *weapon's* handedness, not on the line. A Keeneye
  loses its shield by swapping `armbow`→`bow`, which is a hands consequence, not an exclusivity one.

### 3.2 The usable-by row — every restricted piece says who can hold it

**Owner directive.** Ten types locked to five lines means a looted weapon is *usually* unusable by
the character who looted it. So every **class-restricted** piece states its owner line in its
tooltip, and the state is carried by weight, not by wording:

| Piece | Usable-by row | Rendering |
|---|---|---|
| any weapon (10 types) | the one line that owns the type — "Usable by: **Keeneye**" | **bold `emphasis`** if the viewer's line matches; flat `ash` if not |
| `shield`, `tower` class | "Usable by: **Bulwark**" | same rule |
| `shield`, `buckler` class | omitted | — |
| armor, `overall`, accessories | omitted | — |

- **Only restricted pieces carry the row.** Class-agnostic gear prints nothing rather than "all
  lines" on every drop — a row that is always true teaches nothing and costs a line of tooltip on
  the majority of items.
- **Bold means "you".** The bold/flat split is the whole point of the directive: a wrong-line
  weapon must read as unusable *before* the player parses the type name, because with ten types
  nobody memorizes the roster. Copy stays identical in both states; only weight and color change
  (`40_assets/UI_ART_SPEC.md`, amendment UA-006, owns the construction).
- **Hands ride the type line**, not the usable-by row: "`armbow` · one-handed · Lv 22". Handedness
  decides whether the `shield` slot stays available (§2.4), so it belongs next to the type — and it
  is the only way to see, on the item, why swapping weapons would drop your shield.
- **`req_level` unusability is separate** and already shown by the existing req line. A piece can be
  flat-`ash` for the wrong line, for too low a `level`, or both; the two reasons render
  independently so the player can tell "not yet" from "not ever."

This section owns the **rule and the copy**; `40_assets/UI_ART_SPEC.md` owns the frame and type
styles, `10_systems/UI_WINDOWS.md` §2–§3 own which windows raise tooltips, and
`20_schemas/item.schema.md` carries the `weapon_type` / `shield_class` fields the row is derived
from. The row is **derived, never authored** — no content file spells out a line name.

How a weapon's `W` and its governing primary combine into `power`/`spellpower` — including the
`dirk`/`fortune` double-dip — is owned by `10_systems/STATS.md` §2.1 (not restated here). The
type→line pairing is fixed by GLOSSARY/`10_systems/JOBS.md`; this doc owns its **enforcement**
(equip restriction). `W` is the weapon's authored attack value (§7).

## 4. Tier bands and level requirements

Twelve gear tiers **T1–T12**, each keyed to a required level aligned to region entry
(`docs/WORLD_PLAN.md`). Armor and accessories follow `req_level(tier) = 1 + 7·(tier − 1)`; **weapons
run one rung higher in arc 1** and are identical from T7 up (§7's two-column table is the checksum).
The ladder spans the two authored arcs: **T1–T6** (arc 1) and **T7–T12** (arc 2, Lv 40–80).
Accessories use the armor grid (the content pass may author accessories at fewer bands, §12).
**No line weapon exists below Lv 8** — the **1st advancement** (`10_systems/JOBS.md`) is a hard floor,
not an approximate one, because a character has no line to gate on before it (§3.1); weapon T1 is
therefore `req_level` **8**, not 1, and a `novice` carries only the granted starter weapon.
At the top of each arc
the power source is **the arc's top tier + enhancement (`10_systems/ENHANCEMENT.md`) + boss uniques
(§11)**; there is no tier above T12 in the authored design — **Lv 80 is the between-arcs plateau**,
and the game's Lv 300 cap is future-arc design (`00_vision/SCOPE.md`) that will extend this ladder
rather than replace it.

| Tier | Armor/accessory `req_level` | Weapon `req_level` | Arc | Region context (`docs/WORLD_PLAN.md`) |
|---|---|---|---|---|
| T1 | 1 | **8** | 1 | armor: Emberfoot Isle (starter) · weapon: Harthmoor ring entry (1st advancement) |
| T2 | 8 | **15** | 1 | Harthmoor ring entry (ferry, 1st advancement) |
| T3 | 15 | **22** | 1 | Harthmoor ring (mid) |
| T4 | 22 | **29** | 1 | Harthmoor ring |
| T5 | 29 | **36** | 1 | Harthmoor ring (upper) |
| T6 | 36 | **42** | 1 | Harthmoor ring / Clockwork approach (arc-1 top; weapon T6 is the arc-1 capstone at the Lv-42 ceiling) |
| T7 | 43 | 43 | 2 | Frostpeak Isle (Lv 40–55) |
| T8 | 50 | 50 | 2 | Frostpeak Isle |
| T9 | 57 | 57 | 2 | Arcane Reach (Lv 53–68) |
| T10 | 64 | 64 | 2 | Arcane Reach |
| T11 | 71 | 71 | 2 | Voidshore (Lv 66–80) |
| T12 | 78 | 78 | 2 | Voidshore (arc-2 top) |

Exact per-region level bands are owned by `docs/WORLD_PLAN.md`; the arc-2 island bands cited above
are the owner revision of.

**ID-block layout** within `item_equip` (`docs/ID_REGISTRY.md` owns the ranges; this is the
intra-block convention). **Arc 1 (`0001`–`0180`):** weapons `0001`–`0040` = **6 types** × 6 tiers,
contiguous by type as minted in `50_content/items/equip/weapons.yaml` (`blade 0001`–`0006`,
`bow 0007`–`0012`, `staff 0013`–`0018`, `dirk 0019`–`0024`, **`knuckle 0025`–`0030`,
`armbow 0031`–`0036`**, each T1→T6; the block's reserve is now the tail `0037`–`0040` — the
Ironfist expansion consumed `0025`–`0036` of the former `0025`–`0040` intra-line growth reserve,
which had nothing minted in it per `docs/ID_REGISTRY.md`); armor `0041`–`0140` = 5 slots
× 6 tiers (`head`, `body`, `legs`, `boots`, `gloves`, then reserved growth for intermediate/
region-variant pieces); accessories `0141`–`0176` = `cape`/`ring`/`amulet` × tiers plus growth.
**Both arcs, one block:** `shield` `0177`–`0188` and `overall` `0189`–`0200`, then `earring`
`0341`–`0352`, `face_accessory` `0353`–`0364`, `eye_accessory` `0365`–`0376` — each **T1–T12**
in one contiguous run rather than split by arc, because these five slots joined the roster after
both arcs were authored, so their ladders were minted whole (`docs/ID_REGISTRY.md`). **Arc 2
(`0231`–`0300`, re-blocked from the old `0231`–`0300` growth reserve — no content was ever minted
there, so re-blocking is legal; proposed to `docs/ID_REGISTRY.md`, see Open Questions):** weapons
`0231`–`0254` (the original 4 types × T7–T12), armor `0255`–`0284` (5 slots × T7–T12), accessories
`0285`–`0300` (16). Boss uniques `0201`–`0222` (§11). The two **new** types' arc-2 halves sit apart
at **`knuckle 0303`–`0308`, `armbow 0309`–`0314`**, appended into the never-minted `0303`–`0340`
growth reserve because `0231`–`0254` was exactly full and `0255`–`0300` is minted — so the weapon
family is deliberately discontiguous in arc 2, the same shape the raid-exclusive family already has
(`docs/ID_REGISTRY.md`, Law 3: extend, never renumber).

## 5. Rarity ladder

Five rarities (GLOSSARY; owner this doc). Rarity does **not** change a weapon's base `W` or a
piece's base defense — it adds **affix lines** (§10). Colors are locked in
`40_assets/ART_BIBLE.yaml` `rarity_code` (referenced, not restated).

| `rarity` | Affix lines (§10) | Typical source (`10_systems/DROPS.md`) |
|---|---|---|
| `common` | 0 | vendor stock, `normal` drops |
| `uncommon` | 1 | `normal`/`elite` drops, region pools |
| `rare` | 2 | `elite`/`boss` pools |
| `epic` | 3 | `boss` pools, boss uniques (§11) |
| `legendary` | 4 (+1 flourish on uniques) | `boss`/raid pools, boss uniques (§11) |

## 6. Stat model: base lines + affix lines

Every equip = **base lines** (rarity-independent, fixed by slot × tier; §7–§9) **plus** **affix
lines** (rarity-driven count and magnitude; §10). A `common` item is base-only. All lines are flat
values summed by `10_systems/STATS.md` §2 as `W` / `Σ*_gear` — this doc owns the numbers, STATS
owns the combination and any soft caps (`10_systems/STATS.md` §6).

**Primary-equivalent (pe) weights** normalize heterogeneous lines to one budget unit (1 pe ≈ the
value of +1 primary), used only as the balance/validation checksum (§10, `docs/VALIDATION.md`):

| Line | pe per unit | Line | pe per unit |
|---|---|---|---|
| +1 primary | 1.00 | +1 `precision` | 0.20 |
| +1 `power`/`spellpower` | 0.50 | +1% `crit_rate` | 3.00 |
| +1 `armor` | 0.10 | +0.01 `crit_power` | 0.30 |
| +1 `warding` | 0.10 | +1% `evasion` | 2.50 |
| +1 `life` | 0.03 | +1 `haste` | 1.50 |
| +1 `essence` | 0.06 | | |

## 7. Weapon `power` / staff `spellpower` by tier (base `W`)

`W` is tier-driven and rarity-independent (P1 legibility: a `legendary` and a `common` T6 `blade`
share `W`; the `legendary` differs by affixes). Physical types
(`blade`/`bow`/`armbow`/`dirk`/`knuckle`) feed
`power`; `staff` feeds `spellpower`, set ~10% higher as a first-pass ranged-caster/`essence`-cost
lever. All five physical types read the **same** `W_phys` column — a T4 `knuckle` and a T4 `blade`
have identical `W`. `knuckle` (higher hit count, `10_systems/JOBS.md` §6) and the two-handed types
(no off hand) are **not** given compensating `W` or attack-speed columns: one ladder for all nine
physical types is the ruling, and the differences stay where they are legible — hit count, handedness
and kit. If the combo layer's per-instance multipliers show drift (JOBS' resolved note on the
`might` share), this section owns the retune; a second column is the last resort, not the default. These values, plus gear affix `power` and the primary contribution, are tuned so an
at-level geared character reaches the `power_ref` offense of `10_systems/COMBAT_FORMULA.md` §15
(that doc's OQ owns retuning `mult m` if they drift; `W` is never retuned to break the band).

`W` follows the closed-form curve `W_phys(L) = round(0.055·L² + 2.05·L + 6)` (with
`L = req_level`) and `W_staff(L) = round(1.10·W_phys(L))` — the table is the per-tier checksum. The
curve is calibrated to `level`, not to tier ordinal, so the arc re-scope preserves the at-level
`power` a character carries at any given level (the `power_ref` relationship, §7 prose and Open
Questions).

**Weapons start at Lv 8 (owner directive).** No line weapon is equippable below the **1st
advancement**, because below it a character has no line to be gated on: a `novice` carries the
granted starter weapon (§3, `W`≈4) and nothing else. Weapons therefore ride their **own**
`req_level` ladder, one rung above the armor/accessory ladder in arc 1 — armor keeps
`1/8/15/22/29/36`, weapons run `8/15/22/29/36/42`. Arc 2 is **identical** for both (`43`…`78`), so
only arc-1 weapons moved:

| Tier | Weapon `req_level` | Armor/accessory `req_level` | `W` (physical → `power`) | `W` (`staff` → `spellpower`) |
|---|---|---|---|---|
| T1 | **8** | 1 | 26 | 29 |
| T2 | **15** | 8 | 49 | 54 |
| T3 | **22** | 15 | 78 | 86 |
| T4 | **29** | 22 | 112 | 123 |
| T5 | **36** | 29 | 151 | 166 |
| T6 | **42** | 36 | 189 | 208 |
| T7 | 43 | 43 | 196 | 216 |
| T8 | 50 | 50 | 246 | 271 |
| T9 | 57 | 57 | 302 | 332 |
| T10 | 64 | 64 | 362 | 398 |
| T11 | 71 | 71 | 429 | 472 |
| T12 | 78 | 78 | 501 | 551 |

The `W` column is the curve evaluated at the **weapon** `req_level`, so the shift is arithmetically
tiny: T1–T5 now carry the `W` values the old T2–T6 carried (26/49/78/112/151 — the Lv-1 rung's
`W`=8 is simply gone, since nothing may equip it), and one new rung appears at **T6 = Lv 42**,
`W_phys(42) = 189`, `W_staff(42) = 208`. **No ID moved** and no tier was added or removed — each
type still mints 6 arc-1 + 6 arc-2 IDs (Law 3).

T6 sits at **Lv 42**, the arc-1 ceiling (`00_vision/SCOPE.md`; Clockwork elites reach 40–42), and
T7 at **Lv 43**, the arc-2 entry. That 1-level seam is the deliberate arc handoff, the same shape as
the Prime→Sovereign tonic overlap at Lv 40–42 in §1.1: a T6 weapon is the arc-1 capstone reward, a
T7 the first far-isle upgrade. Armor's own T6→T7 gap is unchanged at 36→43.

## 8. Armor / warding base by slot × tier

Formula is authoritative; the checksum table samples it. `K(L)` is the mitigation denominator
owned by `10_systems/COMBAT_FORMULA.md` §5 (defined there, not restated) — a full at-level
**6-piece** set targets `Σarmor ≈ K(L)/3` (≈ 25% physical reduction in that doc's band). Pieces
lean physical (`warding` = 70% of `armor`); a caster tops up `warding` via `focus` and `cape` (§9).

```
armor_base(slot, L)   = round( w[slot] · K(L) / 3 )        # K(L) per COMBAT_FORMULA §5
warding_base(slot, L) = round( 0.70 · armor_base(slot, L) )
w[slot]: body 0.24 · legs 0.20 · head 0.16 · shield 0.14 · boots 0.13 · gloves 0.13   (Σ = 1.0)
w[overall] = 0.44 = w[body] + w[legs]      # it fills both positions (§2.1)
```

**The set target is a fixed budget, not a per-slot one.** `shield` was folded into the same
`Σ = 1.0` split rather than added on top, so a fully geared character sits at the same
`K(L)/3` the five-slot roster targeted — an extra worn position buys *distribution*, never a
free mitigation increase. `w[overall]` equals the two positions it replaces exactly, so an
`overall` loadout and a `body`+`legs` loadout have identical `armor`; they differ only in
affix count (§2.1, §10).

Sample columns span both arcs (Lv 1 = T1, 22 = T4, 36 = T6 arc-1 top, 50 = T8, 64 = T10, 78 = T12
arc-2 top); intermediate tiers interpolate on the same formula.

| Slot | Lv 1 | Lv 22 | Lv 36 | Lv 50 | Lv 64 | Lv 78 |
|---|---|---|---|---|---|---|
| body `armor`/`warding` | 6 / 4 | 39 / 27 | 62 / 43 | 84 / 59 | 106 / 74 | 129 / 90 |
| legs | 5 / 4 | 33 / 23 | 51 / 36 | 70 / 49 | 89 / 62 | 107 / 75 |
| head | 4 / 3 | 26 / 18 | 41 / 29 | 56 / 39 | 71 / 50 | 86 / 60 |
| shield | 3 / 2 | 23 / 16 | 36 / 25 | 49 / 34 | 62 / 43 | 75 / 53 |
| boots | 3 / 2 | 21 / 15 | 33 / 23 | 46 / 32 | 58 / 41 | 70 / 49 |
| gloves | 3 / 2 | 21 / 15 | 33 / 23 | 46 / 32 | 58 / 41 | 70 / 49 |
| **6-set `armor`** | **24** | **163** | **256** | **351** | **444** | **537** |
| `overall` (in place of `body`+`legs`) | 10 / 7 | 72 / 50 | 113 / 79 | 154 / 108 | 195 / 137 | 236 / 165 |

## 9. Accessory base by tier

Accessories give primaries and crit (`cape` is the defensive outlier: `warding` + `evasion`).
Each primary-bearing accessory rolls **one** primary of the wearer's choosing at author time (any
of the four — the accessory stat lean).

**The primary is a fixed pool, split by slot** — the same principle §8 applies to `shield`. The
pool is exactly what `ring` + `amulet` paid on their own before `earring`/`face_accessory`/
`eye_accessory` joined the roster (§2.2), so adding three worn positions redistributed the
accessory primary rather than inflating it:

```
acc_primary_pool(L)   = round( 4 + 0.70·L )                        # = the old ring+amulet sum
primary_base(slot, L) = max( 1, round( a[slot] · (4 + 0.70·L) ) )  # floor 1: no dead T1 piece
a[slot]: ring 0.30 · amulet 0.30 · earring 0.20 · face_accessory 0.10 · eye_accessory 0.10
         (Σ = 1.0; the per-slot rows may sum ±3 off the pool at a given level, pure rounding —
          the pool line is the authority, the table below is the checksum)
cape_warding(L) = round( 0.15 · K(L) / 3 )     # K(L) per COMBAT_FORMULA §5, unchanged
```

`earring`/`face_accessory`/`eye_accessory` carry **only** the primary — no second base line. The
crit and evasion lines stay with `ring`/`amulet`/`cape`, which is what those three older slots buy
with their larger share of the pool. The `max(1, …)` floor exists so the two 0.10-weight slots are
never blank at T1; it is the only place the split is not pure arithmetic.

`crit_rate`/`evasion` step +0.5% every two tiers (1.0% → 3.5%); `crit_power` steps
+0.03/+0.05/+0.07/+0.09/+0.12/+0.15 by tier pair.

| Tier band | `ring` primary / `crit_rate` | `amulet` primary / `crit_power` | `earring` / `face_accessory` / `eye_accessory` primary | `cape` `warding` / `evasion` |
|---|---|---|---|---|
| T1 (Lv 1) | 1 / 1.0% | 1 / +0.03 | 1 / 1 / 1 | 4 / 1.0% |
| T2 (Lv 8) | 3 / 1.0% | 3 / +0.03 | 2 / 1 / 1 | 11 / 1.0% |
| T3 (Lv 15) | 4 / 1.5% | 4 / +0.05 | 3 / 1 / 1 | 18 / 1.5% |
| T4 (Lv 22) | 6 / 1.5% | 6 / +0.05 | 4 / 2 / 2 | 25 / 1.5% |
| T5 (Lv 29) | 7 / 2.0% | 7 / +0.07 | 5 / 2 / 2 | 32 / 2.0% |
| T6 (Lv 36) | 9 / 2.0% | 9 / +0.07 | 6 / 3 / 3 | 39 / 2.0% |
| T7 (Lv 43) | 10 / 2.5% | 10 / +0.09 | 7 / 3 / 3 | 46 / 2.5% |
| T8 (Lv 50) | 12 / 2.5% | 12 / +0.09 | 8 / 4 / 4 | 52 / 2.5% |
| T9 (Lv 57) | 13 / 3.0% | 13 / +0.12 | 9 / 4 / 4 | 59 / 3.0% |
| T10 (Lv 64) | 15 / 3.0% | 15 / +0.12 | 10 / 5 / 5 | 66 / 3.0% |
| T11 (Lv 71) | 16 / 3.5% | 16 / +0.15 | 11 / 5 / 5 | 73 / 3.5% |
| T12 (Lv 78) | 18 / 3.5% | 18 / +0.15 | 12 / 6 / 6 | 80 / 3.5% |

`crit_rate`/`crit_power`/`evasion` from accessories feed `10_systems/STATS.md` §2 and are
soft-capped there (§6) — stacking beyond the band is self-limiting, no special rule here.

## 10. Affix lines — the stat-line budget (the content pass copies this)

Rarity adds **N affix lines** (§5). Each line is one entry from the **affix menu** below (concrete
per-tier magnitudes), subject to two constraints the content pass and `docs/VALIDATION.md` enforce: (a) no
line exceeds the **per-line pe cap**; (b) the item's total affix pe ≤ the **rarity affix budget**.
This is the "total stat budget and how it splits" — base (§7–§9) + up to N menu lines.

**Affix menu** — magnitude of a single rolled line (`u(L) = round(1.5 + 0.22·L)` is the primary
unit):

| Affix line | Lv 1 | Lv 22 | Lv 36 | Lv 50 | Lv 64 | Lv 78 |
|---|---|---|---|---|---|---|
| +primary (`= u`) | 2 | 6 | 9 | 12 | 16 | 19 |
| +`power`/`spellpower` (`2.2u`) | 4 | 13 | 20 | 26 | 35 | 42 |
| +`life` (`11u`) | 22 | 66 | 99 | 132 | 176 | 209 |
| +`essence` (`5u`) | 10 | 30 | 45 | 60 | 80 | 95 |
| +`armor` or +`warding` (`4u`) | 8 | 24 | 36 | 48 | 64 | 76 |
| +`precision` (`3u`) | 6 | 18 | 27 | 36 | 48 | 57 |
| +`crit_rate` | 1.0% | 1.5% | 1.5% | 2.0% | 2.5% | 3.0% |
| +`crit_power` | +0.03 | +0.03 | +0.03 | +0.05 | +0.07 | +0.07 |
| +`evasion` | 1.0% | 1.0% | 1.0% | 1.5% | 1.5% | 2.0% |
| +`haste` (`round(1+0.05L)`) | 1 | 2 | 3 | 4 | 4 | 5 |

**Rarity affix budget** — line count and total pe ceiling (`cap(L) = round(1.4·u(L))` = per-line
pe cap; total = count × cap):

| `rarity` | Lines | pe budget @ Lv 1 | @ Lv 22 | @ Lv 36 | @ Lv 50 | @ Lv 64 | @ Lv 78 |
|---|---|---|---|---|---|---|---|
| `common` | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `uncommon` | 1 | 3 | 8 | 13 | 17 | 22 | 27 |
| `rare` | 2 | 6 | 16 | 26 | 34 | 44 | 54 |
| `epic` | 3 | 9 | 24 | 39 | 51 | 66 | 81 |
| `legendary` | 4 | 12 | 32 | 52 | 68 | 88 | 108 |

**Affix eligibility by slot** (keeps base identity intact): `weapon` rolls
`power`/`spellpower`/primary/`crit_rate`/`crit_power`/`haste`; armor — `head`/`body`/`legs`/
`boots`/`gloves` plus `shield` and `overall` — rolls primary/`life`/`armor`/`warding`/`haste`;
`gloves` may also roll `crit_rate`/`precision`;
`cape` rolls `evasion`/`warding`/`haste`; `ring`/`amulet` roll primary/`crit_rate`/`crit_power`/
`power`/`spellpower`; `earring`/`face_accessory`/`eye_accessory` roll **only**
primary/`precision`/`essence`/`life` — the low-leverage lines, deliberately (§2.2), so three extra
worn items cannot stack crit or flat `power`. Armor rolling a primary is the "stat lean" (§2). An `overall` rolls the
**armor line count for its rarity like any single item** — never the two-item sum it replaces
(§2.1); that, not its base, is what the dual-position piece pays.

**Worked example** — `rare` T8 (Lv 50) `body` armor: base 98 `armor` / 69 `warding`
(16.7 pe); affixes = 2 lines, budget 34 pe: e.g. +12 `might` (12 pe) + +132 `life` (3.96 pe) =
16 pe ≤ 34, per-line cap 17 not exceeded. Total item pe ≈ 32.7.

## 11. Boss unique gear

Each of the 11 bosses (`docs/WORLD_PLAN.md`: 8 arc-1 region bosses + 3 arc-2 island bosses, one
per new island) owns **two** uniques at `item_equip_0201`–`0222` (mapping owned by
`docs/ID_REGISTRY.md`: boss #n → `0199+2n`, `0200+2n`, n = 1..11; `0217`–`0222` are the arc-2
bosses #9–#11. `0223`–`0230` are the raid-exclusive gear (§13), not boss uniques). Rules:

- **Rarity `epic` or `legendary`.** `req_level` = the boss's level band; slot/type is the unique's
  own (a boss may own e.g. one `weapon` + one `amulet`).
- Standard base line(s) for that slot × tier (§7–§9) **plus 1–2 flourish lines** in place of / in
  addition to ordinary affixes. A flourish is a signature affix that may exceed the §10 per-line
  pe cap by up to **×1.5** (the aspirational-drop allowance) and may be a small `on_hit_proc` /
  `passive_stat_bonus` effect expressed only through existing ops (`10_systems/SKILL_EFFECTS.md`
  — no new rules, P4).
- Total item pe ≤ the `legendary` budget (§10) × 1.5 for uniques. No unique introduces a
  per-element resistance or any token outside GLOSSARY (`10_systems/ELEMENTS.md` OQ).
- Dropped from their boss's table (`10_systems/DROPS.md` boss/raid shape); first regional-boss
  clear grants one of its uniques (bad-luck protection, `10_systems/DROPS.md`).

## 12. Batch-table file convention (formalized by `20_schemas/item.schema.md`)

Items are authored in **category tables**, not one file per item. Each table file:

```
---
id: item_table_<name>              # e.g. item_table_weapons, item_table_armor, item_table_uniques
schema: 20_schemas/item.schema.md
references: [ 10_systems/ITEMS.md, ... ]
---
items:
  - id: item_equip_0001            # each entry's own reserved ID (docs/ID_REGISTRY.md)
    name: ...
    category: equip                # equip | use | etc
    slot: weapon                   # equip: one of §2; omit for use/etc
    weapon_type: blade             # equip weapons only (§3)
    tier: 1
    req_level: 1
    rarity: common
    base: { power: 8 }             # §7–§9 base lines
    affixes: []                    # §10 rolled lines (≤ rarity count / pe budget)
    flavor: "..."                  # ≤2 sentences (docs/VALIDATION.md)
  - id: item_equip_0002
    ...
```

Grouping (aligned to existing `50_content/items/` tree): `equip/item_table_weapons`,
`equip/item_table_armor` (the six armor slots **plus** `shield` and `overall` — same §8 formula,
same `armor_family` grouping `10_systems/SCROLLS.md` §3 already uses),
`equip/item_table_accessories`, `equip/item_table_uniques` (boss uniques §11 **and** the
raid-exclusive gear of §13 — both are flourish-bearing one-offs, and `flourish` lines are legal
only in that file per `20_schemas/item.schema.md`);
`use/item_table_use`; `etc/item_table_etc_<region_slug>` (16/region) + `etc/item_table_emberstones`
(`item_etc_0193`–`0197`). `20_schemas/item.schema.md` owns the exact field list, types,
and required/optional flags; this doc owns only the table wrapper and the meaning of `base`/
`affixes`/`tier`/`rarity`. Field values reference only GLOSSARY tokens (`docs/VALIDATION.md` §1–§3).

## 13. Raid-exclusive gear & the Raid Quartermaster

The **Raid Quartermaster** is a vendor NPC (placement in the raid staging towns / Millbrook,
`docs/WORLD_PLAN.md`) that sells raid-exclusive rewards for `raid_token`s (earned per
`10_systems/social/RAID.md` §6 / `10_systems/DROPS.md` §5.4). This is the raids-as-centerpiece
loot loop (`00_vision/PILLARS.md` P3) — desirable, but **not** required to progress (P2, solo
stays viable).

- **Raid-exclusive equipment — two per raid** (undervault `item_equip_0223`–`0224`
  · mainspring `0225`–`0226` · deepfrost `0227`–`0228` · voidtide `0229`–`0230` · orrery
  `0301`–`0302`, the appended fifth-raid pair — the family is deliberately discontiguous,
  `docs/ID_REGISTRY.md`). `req_level` = the
  raid's level band; `rarity` `epic`. Built to the §7–§10 base+affix budget for that band with
  **one signature flourish line** (like a boss unique, §11), but the total item pe is capped at the
  ordinary `epic` budget — deliberately a **side-grade** with a distinctive identity, **not** a
  strict upgrade over same-band boss uniques or top-tier crafted gear. A solo player who never
  raids is never behind the power curve; the raid gear is a *flavor and prestige* choice.
- **Raid cosmetics — `item_cosmetic_0001`–`0008` (first four raids) + `0065`–`0066` (`raid_orrery`),
  one title + one cosmetic effect per raid.** No
  stats (`10_systems/MONETIZATION.md` cosmetic-only charter; `00_vision/PILLARS.md` anti-pay-to-win).
  Purely the "I cleared the Voidtide" flex that drives social prestige.
- **Pricing (locked, `raid_token`s).** Prices are set so a piece takes **several
  clears**, not one — aspirational but attainable against the faucet of 1 token/clear (2 on the
  first-of-day, `10_systems/social/RAID.md` §6.D):

  | Quartermaster SKU | Price (`raid_token`) | Clears to earn (daily first-clear / casual) |
  |---|---|---|
  | Raid-exclusive equip (each of the 2) | **10** | 5 days of first-clears / 10 clears |
  | Raid title (`item_cosmetic`, per raid) | **15** | 8 days / 15 clears |
  | Raid cosmetic effect (`item_cosmetic`, per raid) | **20** | 10 days / 20 clears |

  A raid's full catalog (2 equips + title + effect) is 55 tokens ≈ four weeks of daily
  first-clears — a season-scale chase, never a single lucky night. Prices sit mid/high in the old
  first-pass target bands (equip 8–12, cosmetic 15–20) because the token faucet is guaranteed
  (no drop luck to compensate). Equips remain **side-grades** (capped at the ordinary `epic`
  budget above — never best-in-slot over same-band boss uniques). Tokens are per-raid variants, so
  each catalog is chased by running *its* raid.

**Authored, `50_content/items/equip/uniques.yaml`.** All ten equips exist. Two
authoring conventions, neither an ITEMS rule: (a) `req_level` = the **floor** of the raid's band
(15 · 32 · 45 · 56 · 70) so anyone who can legally enter can wear what the run pays out — note
`raid_undervault` and `raid_mainspring` sit **below Lv 40**, so raid gear is not arc-2-only; and
(b) the ten pieces take the ten **non-weapon** slots exactly once each (`boots`·`gloves` ·
`shield`·`head` · `body`·`cape` · `ring`·`amulet` · `overall`·`legs`), mirroring the arc-1
boss-unique convention. No weapon SKUs: weapons are the one line-locked slot (§3), and a
class-agnostic catalog is what makes every piece useful to every member of the party that earned
it. Each carries one signature flourish keyed to its raid's `raid_signature`.

## Open Questions

- **None.** Every entry below is a landed ruling, kept for provenance; new unknowns are
  appended here per CLAUDE.md Law 4.
- **Resolved — the three accessory slots are capped at `uncommon`, which conserves the line
  budget.** §9's primary pool is conserved and §10's restricted eligibility keeps
  `earring`/`face_accessory`/`eye_accessory` off crit and flat `power`; what was not conserved
  was the affix **line count** — thirteen worn positions roll three more lines than eleven did.
  Measured at Lv 78 that is ≈23.4 pe against a full-set total in the hundreds. The lever is the
  rarity ceiling on these three slots, not the §9 pool, so the ceiling is fixed at `uncommon`
  here rather than re-splitting §10's per-rarity budget across worn positions.
- **Resolved — half-integer ties round half-up, everywhere.** §8/§9 already do; §10's `u(L)`
  and §9's arc-2 `cape` column are the exceptions and are regenerated to match at the balance
  pass. Every affected value is off by at most 1 and none is load-bearing, which is why the
  convention is stated now and the regeneration rides the next pass.
- **Resolved — Emberstone VI at `item_etc_0198` covers T11–T12**
  (`10_systems/ENHANCEMENT.md` adopted the one-stone-per-two-tiers mapping).
- **Resolved — `10_systems/ECONOMY.md` §4.1 adopts this doc's tier→band binding and prices the
  two arc-2 tonics.** This doc owns the binding (§1.1's seven tiers, arc-1 compressed to
  Lv 1–42); ECONOMY references it and adds `shards` rows for `item_use_0017`/`0018` Sovereign
  and `0019`/`0020` Mythic above Prime. Restated in one place only.
- **Resolved — the arc-2 region slugs are valid content.** `frostpeak` / `arcane_reach` /
  `voidshore` are canonical in `00_vision/GLOSSARY.md`; §4's island bands, the `item_etc`
  material blocks (`0129`–`0176`) and the `pool_equip_r09`–`r11` pools are live, owned by
  `docs/WORLD_PLAN.md` / `10_systems/DROPS.md` and referenced here.
- **Resolved — `W` and the §10 budgets retune via `mult m`, never `normal_life`.** If the
  balance pass finds an at-level geared character far from `power_ref`,
  `10_systems/COMBAT_FORMULA.md` §15's `mult m` moves and the staff +10% `W` lever is revisited
  here. The direction is the rule.
- **Resolved — the `dirk` weapon table stays uniform** and no `power` affix cap is added
  (`10_systems/COMBAT_FORMULA.md`); §6's pe weights already price the `fortune` double-dip.
- **Resolved — §6's pe weights stand as authored.** If `crit_rate`/`haste` prove mis-valued
  once the §15 rotation is authored, retune the weight — never the base tables. That ordering
  is the rule this entry existed to fix.
- **Resolved — no per-element defense affix, at any rarity**
  (`10_systems/ELEMENTS.md` — `warding` plus status is the whole defensive vocabulary).
- **Resolved — no set bonuses.** Not this pass and not designed: they would need a `set_id`
  field and a whole second budget surface layered over §10's, to reward wearing a themed group
  the boss-unique groups (§11) already make desirable through their own affixes.
- **Resolved — the cosmetic appearance layer is `10_systems/COSMETICS.md`'s, and the paper-doll
  layer ordering is `40_assets/CHARACTER_COMPOSITING.md` §2's** — one global z-order, no
  per-frame z-map. Both halves of this entry are now owned.
