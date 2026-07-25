# item.schema.md — Batch-table content shape for equip/use/etc items

References: 00_vision/GLOSSARY.md, 00_vision/PILLARS.md, 00_vision/SCOPE.md,
10_systems/ITEMS.md, 10_systems/ENHANCEMENT.md, 10_systems/DROPS.md, 10_systems/ECONOMY.md,
10_systems/INVENTORY.md, 10_systems/STATS.md, 10_systems/SKILL_EFFECTS.md,
10_systems/STATUS_EFFECTS.md, 10_systems/PERSISTENCE.md, 10_systems/social/RAID.md,
20_schemas/monster.schema.md, 20_schemas/drop_table.schema.md, 40_assets/UI_ART_SPEC.md,
docs/ID_REGISTRY.md, docs/WORLD_PLAN.md, docs/VALIDATION.md

## Purpose

Defines the content shape of the **item batch tables** — the `equip` (~162), `use` (~34), and
`etc` (~181) items in `00_vision/SCOPE.md` / `10_systems/ITEMS.md` §1. Unlike monsters/skills,
items are authored many-rows-per-file (`10_systems/ITEMS.md` §12's batch-table convention): a
table file carries front-matter plus an `items:` list, each row one `item_equip_NNNN` /
`item_use_NNNN` / `item_etc_NNNN`. A row is the base/affix stat-line budget copied from
`10_systems/ITEMS.md` §7–§10, the `10_systems/ENHANCEMENT.md` enhancement ceiling, the
`10_systems/ECONOMY.md` price, and (for `use` rows) an effect list from the
`10_systems/SKILL_EFFECTS.md` registry. It is read by the inventory/equip runtime
(`10_systems/ITEMS.md`, `10_systems/INVENTORY.md`), the enhancement NPC UI
(`10_systems/ENHANCEMENT.md`), vendor pricing (`10_systems/ECONOMY.md`), the drop roller
(`10_systems/DROPS.md`, `20_schemas/drop_table.schema.md`), and quest item rewards
(`10_systems/QUESTS.md`). This schema owns the **row field shape and enum owners**; it never
restates the stat-budget formulas, prices, or effect-op parameter schemas — it cites them.

**This schema also fixes the content-pass table filenames** (File conventions below), since
`10_systems/ITEMS.md` §12 only illustrates naming and explicitly defers "this doc owns only the
table wrapper" — binding the names here is this schema's job, not a restatement of ITEMS.md.

## File conventions

- **Batch tables, not one-entity-per-file** (`10_systems/ITEMS.md` §12). Each file is one YAML
  document: front-matter trio + a top-level `items:` list of rows. A table's own `id` is
  `item_table_<name>`, where `<name>` is the file's stem (below).
- **Fixed content-pass file list** (binds ITEMS.md §12's illustrative names to concrete paths; all
  under `50_content/items/`):

| Path | `id` | Row IDs (`docs/ID_REGISTRY.md`) | Authored |
|---|---|---|---|
| `equip/weapons.yaml` | `item_table_weapons` | `item_equip_0001`–`0040` (arc 1, T1–T6) + `0231`–`0254` (arc 2, T7–T12) + the **six new types'** block (T1–T12 each) — ranges per `docs/ID_REGISTRY.md`, **reserved and unauthored** | arc batches share the file; the six new types are a pending content batch (`weapons.yaml` header) |
| `equip/armor.yaml` | `item_table_armor` | `item_equip_0041`–`0140` (arc 1) + `0255`–`0284` (arc 2) + `shield` `buckler` `0177`–`0188` / `overall` `0189`–`0200` (both arcs, T1–T12 each) + the `shield` `tower` ladder (`docs/ID_REGISTRY.md`, **reserved and unauthored**) | arc batches share the file; `shield`/`overall` live here because they use the same ITEMS §8 base formula |
| `equip/accessories.yaml` | `item_table_accessories` | `item_equip_0141`–`0176` (arc 1, `0157`–`0176` reserved growth) + `0285`–`0300` (arc 2) + `earring` `0341`–`0352` / `face_accessory` `0353`–`0364` / `eye_accessory` `0365`–`0376` (both arcs, T1–T12 each) | arc batches share the file |
| `equip/uniques.yaml` | `item_table_uniques` | `item_equip_0201`–`0222` (bosses #1–#11) + raid-exclusive gear `0223`–`0230` + `0301`–`0302` (ITEMS.md §13) | two batches share the file — `flourish` lines are legal only here, and raid gear carries one |
| `use/consumables.yaml` | `item_table_consumables` | `item_use_0001`–`0060` | one batch (`0001`–`0016` well-known, `docs/ID_REGISTRY.md`) |
| `etc/materials_r01.yaml` … `materials_r11.yaml` | `item_table_materials_r<NN>` | that region's 16-item `item_etc` block (`docs/ID_REGISTRY.md`) | **one file per region batch** — lands with that region's `drop_mob_*` files (`20_schemas/drop_table.schema.md` batch-order rule, since region drop tables `ref` these materials) |
| `etc/enhancement.yaml` | `item_table_enhancement` | `item_etc_0193`–`0197` (Emberstone I–V; `0198`–`0200` reserved, unauthored) | one batch |
| `cosmetics.yaml` | `item_table_cosmetics` | `item_cosmetic_0001`–`0064` (`docs/ID_REGISTRY.md` cosmetic sub-blocks) | **reserved — no batch this run**; row shape owned by `10_systems/COSMETICS.md` §3 (no `price`/`stats`/`effects`/`stack`), to be formalized here when the first cosmetic batch is authored (Open Questions) |

- The former reserved-growth span `0177`–`0200` is now **fixed**: `shield` `0177`–`0188` and
  `overall` `0189`–`0200`, twelve tiers each (`docs/ID_REGISTRY.md` owns the block and records the
  re-blocking rationale), as is `0341`–`0376` for `earring`/`face_accessory`/`eye_accessory`.
  Free growth in the `equip` space is `0025`–`0040`, `0071`–`0140`, `0157`–`0176`, `0303`–`0340`,
  and `0377`–`0400`. (`0231`–`0300` was re-blocked at the arc-2 gate as the arc-2
  weapons/armor/accessories ranges above and is no longer free growth.)
- Field values use only GLOSSARY tokens (`docs/VALIDATION.md` §1); no unknown fields
  (`docs/VALIDATION.md` §3).

## Fields

Static content-definition files, loaded identically by client and server; the `authority` tag
marks who owns the *runtime effect* the field drives (`10_systems/PERSISTENCE.md` §1). Item
identity/stats/enhancement/price are **server-authoritative**; `name`/`flavor` are `client`.
Front-matter obeys `docs/VALIDATION.md` check 3.

### Table (file) level

| Field | Type | Required | References | Notes |
|---|---|---|---|---|
| `id` | string `item_table_<name>` | yes | File conventions table above | Must equal `item_table_<this file's stem>`. `server` (identity). |
| `schema` | string | yes | this file | Literal `20_schemas/item.schema.md` (`docs/VALIDATION.md` §3). |
| `references` | list[doc name] | yes | `docs/VALIDATION.md` §3 | Baseline `[ITEMS, ECONOMY]`; equip tables add `ENHANCEMENT`; `uniques.yaml` additionally adds `DROPS, WORLD_PLAN` (unique sourcing + boss region-order, §11); `use/consumables.yaml` adds `SKILL_EFFECTS, INVENTORY`; `etc/*` add `INVENTORY, DROPS, WORLD_PLAN` (region theming/materials); `etc/enhancement.yaml` adds `ENHANCEMENT` (no `WORLD_PLAN` — emberstones aren't region-themed). |
| `items` | list[row] | yes | — | One or more rows (below). `server`. |

### Row — common (all categories)

| Field | Type | Required | References | Notes |
|---|---|---|---|---|
| `items[].id` | string `item_equip_NNNN`\|`item_use_NNNN`\|`item_etc_NNNN` | yes | `docs/ID_REGISTRY.md` Items blocks | Zero-padded 4 digits; immutable; must fall in the correct sub-block for this table (Validation). `server`. |
| `items[].name` | string | yes | `docs/ID_REGISTRY.md` (well-known `item_use_0001`–`0016` only) | US spelling. Well-known use IDs must match the ID_REGISTRY name exactly (Validation). `client`. |
| `items[].category` | enum | yes | this schema (`10_systems/ITEMS.md` §1) | `equip`\|`use`\|`etc`; must match the table's own file (Validation). `server`. |
| `items[].rarity` | enum | yes | `10_systems/ITEMS.md` §5 (GLOSSARY Rarity) | Drives affix-line count/budget **only for `equip`** (§10); on `use`/`etc` rows it is display-tier only (icon border, `40_assets/ART_BIBLE.yaml` `rarity_code`) with no mechanical effect — see Open Questions. **This row is the definition's baseline, not every instance's truth:** a pool-dropped equip rolls its own rarity at grant time (`10_systems/DROPS.md` §5.5) and carries it per-instance (`70_integrations/DATABASE_PERSISTENCE.md` §3.1 `item_instance`), which is what the runtime reads. `client` (display) / `server` (equip: gates affix rolling). |
| `items[].req_level` | int 1–300 (cap; authored ≤78) | yes | `10_systems/ITEMS.md` §4 (equip); the content pass (use/etc) | Minimum character `level` to equip/benefit as intended. For `equip`, must equal the tier's `req_level` (§4 table). For `use`/`etc`, an authoring guideline (band placement, `10_systems/ECONOMY.md` §4.1/§6), not a hard equip gate. `server`. |
| `items[].price` | map `{buy, sell}` | yes | `10_systems/ECONOMY.md` §4 | Sub-fields below. |
| `items[].price.buy` | int | equip/use: yes; etc: **omit** | `ECONOMY` §4.1 (use)/§4.2 (equip) | Etc items are not vendor-purchasable (`10_systems/ITEMS.md` §1 "mostly vendor/trade value"; emberstones specifically never purchasable, `10_systems/ENHANCEMENT.md` §6) — omit `buy` entirely for `etc` rows. |
| `items[].price.sell` | int | yes | `ECONOMY` §4 | Equip/use: `= round(0.25 · buy)` (hard, `ECONOMY` §4). Etc: authored directly (no `buy` to derive from — see Open Questions, `ECONOMY.md` prices only `use`/`equip`). |
| `items[].flavor` | string | no | `00_vision/PILLARS.md` P1 | ≤2 sentences, US spelling, optional (task brief marks it optional here, unlike monster/skill `flavor`). `client`. |
| *(no `icon` field — derived)* | — | — | `40_assets/UI_ART_SPEC.md` icon naming (`ui_icon_{category}_{name}`, category `item`) | **Owner ruling:** the icon asset id is derived 1:1 from the row's `id` (`ui_icon_item_<id stem>` — e.g. `item_equip_0002` → `ui_icon_item_equip_0002`) and is **never stored** in content; a stored `icon:` is redundant and fails §3's unknown-field gate (rule 16). Rarity ring/border comes from `rarity` + `40_assets/ART_BIBLE.yaml` `rarity_code` at the slot frame, never baked into the icon. `client`. |

### Row — `equip` only

| Field | Type | Required | References | Notes |
|---|---|---|---|---|
| `items[].slot` | enum | yes | `10_systems/ITEMS.md` §2 (GLOSSARY Equipment slots) | One of the 14 tokens. `overall` fills the `body`+`legs` worn positions at once (ITEMS §2.1) — a data fact for the equip/inventory code, not a second row. `server`. |
| `items[].weapon_type` | enum | `slot: weapon` only | `10_systems/ITEMS.md` §3 (GLOSSARY Weapon types) | `blade`\|`spear`\|`bow`\|`crossbow`\|`armbow`\|`staff`\|`wand`\|`dirk`\|`claw`\|`knuckle` — ten types. Forbidden on non-weapon slots (Validation). `server`. |
| `items[].shield_class` | enum | `slot: shield` only | `10_systems/ITEMS.md` §2.3 (GLOSSARY Shield classes) | `buckler` (all lines) \| `tower` (`bulwark` only). Forbidden on non-shield slots (Validation). Together with `weapon_type` this is what the tooltip's **usable-by row** is derived from (ITEMS §3.2) — the row is never authored. `server`. |
| `items[].line_hint` | enum | `slot: weapon` only | `10_systems/JOBS.md` / GLOSSARY Job lines | The job line this weapon equips (fixed 1:1 by `weapon_type`, `10_systems/ITEMS.md` §3). Redundant with `weapon_type` by design — authored explicitly so tooling/UI never re-derives the mapping (see Open Questions). Must equal the fixed mapping (Validation, hard). `server`/`client`. |
| `items[].tier` | int 1–12 | yes | `10_systems/ITEMS.md` §4 | The `T1`–`T12` gear tier (T1–T6 arc 1, T7–T12 arc 2); keys the §7–§9 base-line lookup. Must correspond to `req_level` per the §4 table (Validation). `server`. |
| `items[].stats` | map `{base, affixes}` | yes | `10_systems/ITEMS.md` §6–§10 | The base+affix stat-line budget (§6: "base lines + affix lines"). Sub-fields below. `server`. |
| `items[].stats.base` | map `{<stat token>: value}` | yes | `ITEMS` §7 (weapon `W`) / §8 (armor+warding by slot×tier) / §9 (accessory by tier) | Rarity-independent; one entry per this slot's fixed base-line set (§2 table, e.g. `body` → `armor`+`warding`). Values copied exactly from the formula for this row's `slot`×`tier` (Validation, hard). |
| `items[].stats.affixes` | list[line] | yes (`[]` for `common`) | `ITEMS` §10 | Rarity-driven rolled lines, **as authored on the definition** — a dropped instance re-rolls them with its own rarity and stores them per-instance (see `rarity` above). Line count = the §5 rarity→count table. Each entry is an **ordinary line** (`stat`/`value`) or, **`uniques.yaml` only**, a **flourish line** (`op`/`flourish`, §11). |
| `items[].stats.affixes[].stat` | enum | ordinary lines: yes | `10_systems/STATS.md` (GLOSSARY stat tokens); eligibility `ITEMS` §10 "Affix eligibility by slot" | Value magnitude must match the §10 affix-menu anchor (or its `u(L)`-interpolated value) for `req_level`. |
| `items[].stats.affixes[].value` | number | ordinary lines: yes | `ITEMS` §10 affix menu | Per-line pe (`ITEMS` §6 weights) ≤ the §10 per-line cap; unique exception below. |
| `items[].stats.affixes[].op` | enum | flourish lines only | `ITEMS` §11; `10_systems/SKILL_EFFECTS.md` §13 (`passive_stat_bonus`)/§16 (`on_hit_proc`) | A flourish may be a small effect instead of a stat line ("expressed only through existing ops," §11) — params per that op's own schema (`SKILL_EFFECTS`). |
| `items[].stats.affixes[].flourish` | bool | flourish lines only | `ITEMS` §11 | `true` marks this line eligible for the §11 **×1.5 per-line pe-cap exception**; absent/false = ordinary §10 rules apply. Uniques only (Validation). |
| `items[].enhance_max` | int | yes | `10_systems/ENHANCEMENT.md` §2 | The top of this item's `+` track. Every equip today uses the same uniform `0`–`9` track — `10_systems/ENHANCEMENT.md` §2 sets it for every equip slot, and this schema does not restate the ceiling's rationale. This field must equal `9` (Validation, hard). Authored explicitly for forward-compatibility/tooling rather than assumed; see Open Questions. `server`. |
| `items[].unique_of` | string `mob_NNN` | `uniques.yaml` only | `docs/ID_REGISTRY.md` Monsters + Items (boss-unique mapping); `10_systems/ITEMS.md` §11 | The boss this unique belongs to. Must resolve to a `tier: boss` mob (`20_schemas/monster.schema.md`) whose region-order boss number `n` (region order = `docs/WORLD_PLAN.md` Region overview, `n` = 1–11 only — the five raids end at existing region bosses and add no unique slots, `10_systems/social/RAID.md` §2/§6) makes this row's own `id` one of `item_equip_{0199+2n}` / `{0200+2n}` (uniques `0201`–`0222`, `docs/ID_REGISTRY.md`). Forbidden outside `uniques.yaml` (Validation). `server`. |

### Row — `use` only

| Field | Type | Required | References | Notes |
|---|---|---|---|---|
| `items[].effects` | list[op] | yes | `10_systems/SKILL_EFFECTS.md` §4/§5/§14/§15 | Ordered effect list, **restricted to `heal`, `restore_essence`, `cleanse_status`, `apply_status`** (this schema's restriction — the task scope names only these four of the 14 ops for consumables). Params validate against each op's own schema; this schema never restates them. May be `[]` only for a utility item with no representable mechanic (e.g., a return scroll — see Open Questions). `server`. |
| `items[].use_cooldown` | float s | yes | this schema (first-pass; no owning system doc fixes item-use pacing today) | Seconds before this item can be used again. `0` = no cooldown. See Open Questions — `10_systems/SKILL_SYSTEM.md` §5 fixes "no GCD" for **skills** only; whether consumables share an analogous rule is unresolved. `server`. |
| `items[].stack` | int | yes | `10_systems/INVENTORY.md` §2 | Must equal **100** (the `use` tab's fixed stack size, `INVENTORY` §1–§2). Redundant with the category constant; authored explicitly (Validation, hard — see Open Questions). `server`. |

### Row — `etc` only

| Field | Type | Required | References | Notes |
|---|---|---|---|---|
| `items[].source_hint` | string `mob_NNN` \| region slug | yes | `docs/ID_REGISTRY.md` Monsters; `docs/WORLD_PLAN.md` / GLOSSARY Region slugs | Informational: the mob (or region, if multi-mob-sourced) this material typically drops from. Cross-checked (warn) against `drop_mob_*` tables in the same region batch (`20_schemas/drop_table.schema.md`). `client` (tooltip) / advisory only. |
| `items[].stack` | int | yes | `10_systems/INVENTORY.md` §2 | Must equal **999** (the `etc` tab's fixed stack size). Same redundancy note as the `use` row's `stack`. `server`. |

## Enums

Every enum value comes from its owning registry; this schema points, never redefines.

| Field | Owning registry |
|---|---|
| `items[].category` | **This schema** (`10_systems/ITEMS.md` §1 token set): `equip`·`use`·`etc`. |
| `items[].rarity` | `10_systems/ITEMS.md` §5 (GLOSSARY Rarity): `common`·`uncommon`·`rare`·`epic`·`legendary`. |
| `items[].slot` | `10_systems/ITEMS.md` §2 (GLOSSARY Equipment slots), 14 tokens across 13 worn positions. |
| `items[].weapon_type` | `10_systems/ITEMS.md` §3 (GLOSSARY Weapon types): `blade`·`spear`·`bow`·`crossbow`·`armbow`·`staff`·`wand`·`dirk`·`claw`·`knuckle`. |
| `items[].shield_class` | `10_systems/ITEMS.md` §2.3 (GLOSSARY Shield classes): `buckler`·`tower`. |
| `items[].line_hint` | `10_systems/JOBS.md` / GLOSSARY Job lines: `bulwark`·`keeneye`·`weaver`·`flicker`·`ironfist` (fixed to `weapon_type`, no `novice`). |
| `items[].stats.base`/`affixes[].stat` keys | `10_systems/STATS.md` (GLOSSARY primary/derived stat tokens); slot eligibility `10_systems/ITEMS.md` §10. |
| `items[].stats.affixes[].op` (flourish) | `10_systems/SKILL_EFFECTS.md` §13/§16 only: `passive_stat_bonus`·`on_hit_proc` (not the full 14-op set — flourishes are stat-adjacent, `ITEMS` §11). |
| `items[].unique_of` | `docs/ID_REGISTRY.md` Monsters (must resolve to a `tier: boss` entry, `20_schemas/monster.schema.md`). |
| item icon assets | `40_assets/UI_ART_SPEC.md` icon naming (derived 1:1 from `items[].id`, no registry and no stored field — rule 16). |
| `items[].effects[].op` (use rows) | `10_systems/SKILL_EFFECTS.md`, restricted subset: `heal`·`restore_essence`·`cleanse_status`·`apply_status`. |
| `items[].effects[].status` (on `apply_status`) | `10_systems/STATUS_EFFECTS.md` (GLOSSARY Status effects). |
| `items[].effects[].tag` (on `cleanse_status`) | `10_systems/STATUS_EFFECTS.md` §2 cleanse tags. |
| `items[].source_hint` | `docs/ID_REGISTRY.md` Monsters (`mob_NNN`) or `docs/WORLD_PLAN.md` / GLOSSARY Region slugs. |

## Example

```yaml
# illustrative — real tables land in the content pass. This file holds all 40 rows item_equip_0001-0040;
# one shown. Numbers are exact per ITEMS.md §7/§10 and ECONOMY.md §4.2 (a checkable worked case).
id: item_table_weapons
schema: 20_schemas/item.schema.md
references: [ITEMS, ENHANCEMENT, ECONOMY]
items:
  - id: item_equip_0002
    name: Harborwind Cutlass
    category: equip
    slot: weapon
    weapon_type: blade
    line_hint: bulwark
    tier: 2
    req_level: 8
    rarity: uncommon
    stats:
      base: { power: 26 }              # ITEMS §7 T2 blade W = round(0.055*8^2 + 2.05*8 + 6) = 26
      affixes:
        - { stat: might, value: 3 }    # ITEMS §10 Lv8 +primary(u)=3 -> 3.00 pe (§6); uncommon
                                        # budget @Lv8 = 1 line x cap(8)=round(1.4x3)=4 pe: 3<=4 OK
    enhance_max: 9
    price: { buy: 300, sell: 75 }       # ECONOMY §4.2: T2 base_buy 120 x uncommon (x2.5) = 300
    flavor: "Ferry-deck steel, quenched in harbor brine the night before the crossing."
  # ... item_equip_0001, 0003-0040 (this schema's ID range for equip/weapons.yaml)
```

**Use-row pattern** (illustrative fragment, `use/consumables.yaml`, well-known `item_use_0001`
"Lesser Life Tonic" — name/price fixed by `docs/ID_REGISTRY.md`/`10_systems/ECONOMY.md` §4.1,
restore `amount` is the content pass's):

```yaml
  - id: item_use_0001
    name: Lesser Life Tonic
    category: use
    rarity: common
    req_level: 1
    price: { buy: 15, sell: 4 }         # ECONOMY §4.1 exact (well-known ID, hard-checked)
    effects:
      - { op: heal, scaling: flat, amount: 60 }    # matches the minted item_use_0001 (the content pass landed)
    use_cooldown: 1.0                    # first-pass; see Open Questions
    stack: 100
    flavor: "A watered cordial that dulls the day's scrapes."
```

**Etc-row pattern** (illustrative fragment, `etc/materials_r01.yaml`, Emberfoot region):

```yaml
  - id: item_etc_0011
    name: Embermane Tuft
    category: etc
    rarity: uncommon
    req_level: 8
    price: { sell: 12 }                  # no buy — etc items are not vendor-purchasable
    source_hint: mob_011                 # Embermane Alpha (elite, cross-checked vs drop_mob_011)
    stack: 999
    flavor: "A singed lock from a pack-leader's smoldering mane. It smells of hot fur and holds a
      faint warmth for days."
```

## Validation rules

Schema-specific checks, run in addition to `docs/VALIDATION.md` globals (§1 banned tokens, §2
referential integrity, §3 schema conformance/front-matter/unknown-fields, §4 ID uniqueness+range).

1. **ID ↔ table membership (hard).** Every `items[].id` falls inside the correct
   `docs/ID_REGISTRY.md` sub-block for the table it's authored in (File conventions table); the
   file's own `id` equals `item_table_<its stem>`.
2. **Category ↔ field gating (hard).** `items[].category` matches the table's category (`equip`
   rows only in `equip/*.yaml`, etc.). `equip`-only fields (`slot`, `weapon_type`, `shield_class`, `line_hint`,
   `tier`, `stats`, `enhance_max`, `unique_of`) are forbidden on `use`/`etc` rows; `use`-only
   (`effects`, `use_cooldown`) and `etc`-only (`source_hint`) fields are forbidden outside their
   category; `unique_of` is additionally forbidden outside `equip/uniques.yaml`.
3. **Stat budget — base (hard).** `items[].stats.base` values equal the `10_systems/ITEMS.md`
   §7 (weapon)/§8 (armor)/§9 (accessory) formula/table for this row's `slot`×`tier` exactly (§8's
   `armor`/`warding` may be reallocated between the two only if `10_systems/ITEMS.md` itself
   permits it — it does not; use the table value).
4. **Stat budget — affixes (hard).** Line count equals the `10_systems/ITEMS.md` §5 rarity→count
   table; each ordinary line's per-line pe (`ITEMS` §6 weights applied to `value`) ≤ the §10
   per-line cap for `req_level`; total affix pe ≤ the §10 rarity budget for `req_level`; each
   `stat` is eligible for this row's `slot` per §10's "Affix eligibility by slot." **Flourish
   lines** (`uniques.yaml` only, `flourish: true`) may exceed the per-line cap by up to ×1.5
   (`ITEMS` §11); total item pe (base pe-equivalent + affixes) ≤ the `legendary` budget × 1.5 for
   uniques.
5. **`enhance_max` (hard).** Always `9` (`10_systems/ENHANCEMENT.md` §2 — no per-item variance
   exists today).
6. **`shield_class` (hard).** Present if and only if `slot: shield`, and one of `buckler`/`tower`
   (`10_systems/ITEMS.md` §2.3). `tower` is the tree's only class-locked armor piece.
6b. **`weapon_type`/`line_hint` pairing (hard).** Present if and only if `slot: weapon`;
   `line_hint` equals the fixed `weapon_type`→line mapping (`10_systems/ITEMS.md` §3 / GLOSSARY Job
   lines): `blade`→`bulwark`, `bow`→`keeneye`, `staff`→`weaver`, `dirk`→`flicker`.
7. **`tier` ↔ `req_level` (hard).** `tier` corresponds to `req_level` per the `10_systems/ITEMS.md`
   §4 tier table — `req_level(tier) = 1 + 7·(tier − 1)`, i.e. `T1`=1, `T2`=8, `T3`=15, `T4`=22,
   `T5`=29, `T6`=36, `T7`=43, `T8`=50, `T9`=57, `T10`=64, `T11`=71, `T12`=78.
8. **`unique_of` resolution (hard, `uniques.yaml` only).** Resolves to an existing `mob_NNN` whose
   `tier: boss` (`20_schemas/monster.schema.md`); this row's `id` is one of the two IDs
   `docs/ID_REGISTRY.md` maps to that boss's region-order number (derivation above).
9. **Price — sell formula (hard, equip/use).** `price.sell == round(0.25 · price.buy)`
   (`10_systems/ECONOMY.md` §4). **Price — band fit (warn).** `price.buy` should sit near the
   `10_systems/ECONOMY.md` §4.1 (use) / §4.2 (equip: `base_buy(tier) · rarity_mult`, `legendary`
   suppressed to the `epic` multiplier) reference value; first-pass, tunable.
10. **Well-known use IDs (hard).** `item_use_0001`–`0016` carry the exact `name` **and** the exact
    `price.buy`/`price.sell` from `docs/ID_REGISTRY.md` / `10_systems/ECONOMY.md` §4.1 (these are
    given as literal numbers, not a band, unlike rule 9's general case).
11. **`etc` price (hard).** `price.buy` is never present on an `etc` row (not vendor-purchasable,
    `10_systems/ITEMS.md` §1, `10_systems/ENHANCEMENT.md` §6 for emberstones specifically).
12. **`stack` (hard).** Equals the `10_systems/INVENTORY.md` §2 category constant: `100` (`use`),
    `999` (`etc`).
13. **`effects[].op` restriction (hard, `use` rows).** Every op ∈ {`heal`, `restore_essence`,
    `cleanse_status`, `apply_status`}; every param validates against that op's own schema
    (`10_systems/SKILL_EFFECTS.md` §4/§5/§14/§15).
14. **`source_hint` consistency (warn, `etc` rows).** When naming a `mob_NNN`, that mob's
    `drop_mob_NNN` table (`20_schemas/drop_table.schema.md`) should actually `ref` this item;
    checkable only once that region's drop-table batch lands alongside this materials file (batch-
    order rule, File conventions).
15. **Rarity mechanical scope (warn).** `rarity` on `use`/`etc` rows has no budget consequence
    (rule 4 applies to `equip` only) — see Open Questions.
16. **Icon derivation (owner ruling — derived, never stored).** The icon **asset** id
    equals exactly `ui_icon_item_<id stem>` for this row's `id`, derived by UI/tooling at load;
    content rows carry **no** `icon` field (a stored value would be pure redundancy and fails §3's
    unknown-field gate). The asset-naming law itself
    (`40_assets/UI_ART_SPEC.md` naming; `docs/VALIDATION.md` §6).

## Template

```yaml
id: item_table_{name}                    # e.g. weapons, armor, accessories, uniques, consumables,
                                          # materials_r{NN}, enhancement — see File conventions
schema: 20_schemas/item.schema.md
references: [ITEMS, ECONOMY]             # add ENHANCEMENT (equip tables + etc/enhancement.yaml);
                                          # DROPS + WORLD_PLAN (uniques.yaml); INVENTORY + DROPS +
                                          # WORLD_PLAN (etc/*); SKILL_EFFECTS + INVENTORY (use/consumables.yaml)
items:
  - id: item_{equip|use|etc}_{NNNN}
    name: "{Display Name}"
    category: {equip|use|etc}
    rarity: {common|uncommon|rare|epic|legendary}
    req_level: {1..300}                  # legal to the Lv-300 cap; authored items top out at 78 (ITEMS §4)
    price:
      buy: {int}                         # omit entirely for etc rows
      sell: {int}                        # equip/use: round(0.25*buy); etc: authored directly
    # flavor: "{<=2 sentences}"          # optional

    # --- equip only (forbidden on use/etc): ---
    # slot: {weapon|shield|head|body|legs|overall|boots|gloves|cape|ring|amulet|earring|face_accessory|eye_accessory}
    # weapon_type: {blade|spear|bow|crossbow|armbow|staff|wand|dirk|claw|knuckle}  # weapon slot only
    # line_hint: {bulwark|keeneye|weaver|flicker|ironfist}   # weapon slot only; = fixed weapon_type mapping
    # shield_class: {buckler|tower}            # shield slot only (ITEMS §2.3)
    # tier: {1..12}
    # stats:
    #   base: { {stat_token}: {value} }        # ITEMS §7-§9, exact per slot x tier
    #   affixes:                                # count per ITEMS §5 rarity; [] for common
    #     - { stat: {stat_token}, value: {n} }  # ordinary line, ITEMS §10 menu + budget
    #     # uniques.yaml only, in place of/alongside ordinary lines:
    #     # - { op: {passive_stat_bonus|on_hit_proc}, {params per SKILL_EFFECTS}, flourish: true }
    # enhance_max: 9
    # unique_of: mob_{NNN}                     # uniques.yaml only

    # --- use only (forbidden on equip/etc): ---
    # effects:
    #   - { op: {heal|restore_essence|cleanse_status|apply_status}, {params per that op} }
    # use_cooldown: {float_s}
    # stack: 100

    # --- etc only (forbidden on equip/use): ---
    # source_hint: {mob_NNN | region_slug}
    # stack: 999
```

## Open Questions

- **None.** Every entry below is a landed ruling, kept for provenance; new unknowns are
  appended here per CLAUDE.md Law 4.
- **Resolved — `stats.base` / `stats.affixes` is the authored shape.** The nested form satisfies
  the field name while preserving the base/affix split that `10_systems/ITEMS.md`'s budget math
  and `10_systems/ENHANCEMENT.md` §4's "+ scales base, never affixes" both depend on. Flattening
  it would make that rule unexpressible.
- **Resolved — `req_level`, not `level_req`.** `10_systems/ITEMS.md`,
  `10_systems/ENHANCEMENT.md` and `docs/ID_REGISTRY.md` all spell it `req_level`; one vocabulary
  across the docs a content author reads together beats matching a brief's shorthand.
- **Resolved — the redundant-but-explicit fields stay authored.** `tier`, `line_hint`, `stack`
  and `enhance_max` are each derivable, and each stays a real validated field: deriving them at
  load moves four rules out of `tools/validate.py`'s reach and into engine code, where a content
  error becomes a runtime surprise instead of a build failure (P5).
- **Resolved — `etc` prices are `10_systems/ECONOMY.md`'s, as a new §4.3.** Materials and
  emberstones need a `sell` band like every other vendorable; that doc owns pricing and gains
  the section. This schema validates the field's presence and type, never its value.
- **Resolved — `use_cooldown` is a per-item cooldown owned by `10_systems/ITEMS.md` §1.1.**
  Not a shared consumable GCD: a shared cooldown would make the `life`/`essence` tonic pair
  mutually exclusive in a burst window, which is exactly when both are wanted
  (`10_systems/COMBAT_FORMULA.md` §16). Per-item, authored per row, default absent = no
  cooldown.
- **Resolved — `rarity` is cosmetic-only on `use`/`etc`, and stays required.** Its mechanical
  meaning (affix-line count) is `equip`-only per `10_systems/ITEMS.md` §5; on the other two
  categories it drives tooltip color and nothing else. Keeping it required keeps one common row
  shape across all categories.
- **Resolved — the `cosmetic` row section lands with the first cosmetic content batch.**
  `10_systems/COSMETICS.md` §3 owns the shape (`id`/`name`/`category`/`applies_to`/`source`/
  `flavor`, deliberately no `price`/`stats`/`effects`/`stack`); this schema adds the field table
  and the zero-stat check when content exists to validate. `cosmetics.yaml` stays reserved.
- **Resolved — `covers`/`hides` are optional boolean-ish visual fields on `equip`, and
  `tradeable` is a per-instance flag.** `40_assets/CHARACTER_COMPOSITING.md` §2/§8 fixes what
  `covers` (a `body` item spanning torso-to-ankle, skipping `legs`/`boots`) and `hides` (a full
  helm hiding `hair`) mean; both default absent = false. `tradeable`
  (`10_systems/social/TRADING.md` §4) is **per item instance, not per definition** — PA-001
  binds a dispensed capsule prize while the same SKU obtained by ordinary play stays tradable,
  so a definition-level flag cannot express it.
- **Resolved — the boss-unique region-order table is tabulated in `docs/ID_REGISTRY.md`.**
  `unique_of` validation reads the 11 boss-order→unique pairs directly instead of recomputing
  them from `docs/WORLD_PLAN.md`'s region order. Raid finale bosses are region bosses and add
  none.
