# ID_REGISTRY.md — Reserved ID Ranges (Immutable)

IDs are semantic + zero-padded, immutable once assigned, and must fall inside their reserved
block. Collisions or out-of-range IDs fail VALIDATION.md §4. Region composition detail lives
in WORLD_PLAN.md; this file owns **who may mint which IDs**. The blocks below cover the
five-island / two-arc world (Lv 1–80, 11 bosses, regions R1–R11): all ID ranges were laid out
**before any content IDs were minted** (the content pass authored them afterward), which is the only
permitted kind of re-blocking — never renumber minted IDs.

## Maps — `map_001`–`map_333` (11 region blocks + two extension ranges: raid-bonus + junction fields)

| Region (slug) | Block |
|---|---|
| 1 Emberfoot Isle (`emberfoot`) | `map_001`–`map_016` |
| 2 Millbrook & Rosen Harbor (`millbrook`) | `map_017`–`map_042` |
| 3 Verdant Hollow (`verdant`) | `map_043`–`map_070` |
| 4 Tidewatch Coast (`tidewatch`) | `map_071`–`map_097` |
| 5 Gloomwood (`gloomwood`) | `map_098`–`map_124` |
| 6 Ashfall Barrens (`ashfall`) | `map_125`–`map_151` |
| 7 Sunken Depths (`sunken`) | `map_152`–`map_176` |
| 8 Clockwork Ruins (`clockwork`) | `map_177`–`map_200` |
| 9 Frostpeak Isle (`frostpeak`) | `map_201`–`map_244` |
| 10 Arcane Reach (`arcane_reach`) | `map_245`–`map_284` |
| 11 Voidshore (`voidshore`) | `map_285`–`map_324` |

**Convention:** the last ID of each block is the region's boss arena. Raid stage maps are
`map_038`–`map_040` (`raid_undervault`), `map_195`–`map_197` (`raid_mainspring`),
`map_240`–`map_242` (`raid_deepfrost`), `map_277`–`map_279` (`raid_orrery`, **shared** with
R10's open Shattered Orrery chain — 10_systems/social/RAID.md §4), and `map_320`–`map_322`
(`raid_voidtide`). The Deepway passage dungeons are `map_201`–`map_203` (Frostpeak block).

### Raid-bonus extension range — `map_325`–`map_329`

The five raid **bonus rooms** (`10_systems/social/RAID.md` §6.E), one per raid. Each belongs to
its raid's own region — biome, tileset, and level band all follow that region exactly — but its ID
sits in an **appended extension range** rather than inside the region's contiguous block, because
every block above is full and Law 3 forbids renumbering minted IDs. A region may therefore own two
disjoint map ranges; `tools/validate.py`'s `MAP_EXT_BLOCKS` carries the same fact.

| Map | Region | Raid | Opened from |
|---|---|---|---|
| `map_325` The Undervault Cache | `millbrook` | `raid_undervault` | `map_042` on a raid-entry kill |
| `map_326` The Mainspring Treasury | `clockwork` | `raid_mainspring` | `map_200` on a raid-entry kill |
| `map_327` The Deepfrost Hoard | `frostpeak` | `raid_deepfrost` | `map_244` on a raid-entry kill |
| `map_328` The Voidtide Trove | `voidshore` | `raid_voidtide` | `map_324` on a raid-entry kill |
| `map_329` The Orrery Reliquary | `arcane_reach` | `raid_orrery` | `map_284` on a raid-entry kill |

All five are `map_type: secret`. This is one of **two** extension ranges in the map category (the
other is the junction-field range below); new regions still take new contiguous blocks. `map_329` was appended with `raid_orrery` —
the fifth raid's one new map ID (`10_systems/social/RAID.md` §2); `map_325`–`map_328` are
untouched (Law 3).

### Junction-field extension range — `map_330`–`map_333`

Four **wide crossroads fields** (owner directive) — additive convergence maps that hang
off three existing ring roads apiece without rerouting any existing edge. Each belongs to its host
ring region (biome, tileset, and level band all follow that region) but its ID sits in this second
appended extension range, because every region block above is full and Law 3 forbids renumbering.
`tools/validate.py`'s `MAP_EXT_BLOCKS` carries the same fact.

| Map | Region | Name | Hangs off |
|---|---|---|---|
| `map_330` | `millbrook` | Millbrook Cart-Road Junction | `map_027` · `map_028` · `map_035` |
| `map_331` | `verdant` | Verdant Hollow Crossways | `map_048` · `map_053` · `map_058` |
| `map_332` | `tidewatch` | Tidewatch Coast-Road Crossing | `map_078` · `map_083` · `map_088` |
| `map_333` | `ashfall` | Ashfall Dune Crossroads | `map_130` · `map_136` · `map_140` |

All four are `map_type: field`; their 7–8-screen width is the recognized wide-junction sub-case
(`15_maps_system/MAPS_SYSTEM.md` §2, owner ruling). The four host regions each now own
two disjoint map ranges (their contiguous block plus one ID here).

### Raid bonus drop tables — `drop_raid_bonus_<raid>`

Five non-numeric drop-table IDs (`drop_raid_bonus_undervault` / `_mainspring` / `_deepfrost` /
`_orrery` / `_voidtide`), the third drop-table shape alongside `drop_mob_NNN` and `pools.yaml`
(`20_schemas/drop_table.schema.md`). Their `owner` is a `raid_<name>` token, not a `mob_NNN`; each
is rolled independently by every `reactor` in its bonus room (`10_systems/social/RAID.md` §6.E).

## Monsters — `mob_001`–`mob_234` (normals first, then elites, boss last)

| Region | Block | Normal | Elite | Boss |
|---|---|---|---|---|
| 1 Emberfoot | `mob_001`–`mob_012` | 001–010 | 011 | 012 |
| 2 Millbrook | `mob_013`–`mob_027` | 013–024 | 025–026 | 027 |
| 3 Verdant | `mob_028`–`mob_047` | 028–043 | 044–046 | 047 |
| 4 Tidewatch | `mob_048`–`mob_067` | 048–063 | 064–066 | 067 |
| 5 Gloomwood | `mob_068`–`mob_087` | 068–083 | 084–086 | 087 |
| 6 Ashfall | `mob_088`–`mob_107` | 088–103 | 104–106 | 107 |
| 7 Sunken | `mob_108`–`mob_128` | 108–123 | 124–127 | 128 |
| 8 Clockwork | `mob_129`–`mob_150` | 129–144 | 145–149 | 150 |
| 9 Frostpeak | `mob_151`–`mob_178` | 151–170 | 171–177 | 178 |
| 10 Arcane Reach | `mob_179`–`mob_206` | 179–198 | 199–205 | 206 |
| 11 Voidshore | `mob_207`–`mob_234` | 207–226 | 227–233 | 234 |

Totals: 178 normal, 45 elite, 11 boss = 234.

## Drop tables — `drop_mob_001`–`drop_mob_234`
Exactly one per monster, number matching its `mob_NNN`. Region equip pools:
`pool_equip_r01`–`pool_equip_r11` (semantics in 10_systems/DROPS.md; contents authored in
`50_content/drop_tables/pools.yaml`).

## Items — `item_equip_0001`–`0500`

**The `Authored` column is a count of rows that exist on disk, not of rows that are designed.**
A range marked *reserved, unauthored* is fully specified — block, level ladder, `W` column, affix
rules — and simply has no content file yet; it must never be re-used for something else (Law 3).
Total minted today is **232**; `00_vision/SCOPE.md` carries the same split.

| Sub-block | Range | Authored |
|---|---|---|
| Weapons, arc 1 — the 4 original types × T1–T6 (weapon ladder Lv 8/15/22/29/36/42, ITEMS §7) | `0001`–`0040` | 24 |
| Armor, arc 1 (head/body/legs/boots/gloves × T1–T6) | `0041`–`0140` | 30 |
| Accessories, arc 1 (cape/ring/amulet) | `0141`–`0176` | 16 |
| Shield — `buckler` class, all lines (`shield` slot, **both arcs**: T1–T12 = Lv 1/8/15/22/29/36/43/50/57/64/71/78) | `0177`–`0188` | 12 |
| Shield — `tower` class, `bulwark` only (same T1–T12 ladder; 10_systems/ITEMS.md §2.3) | `0473`–`0484` | **0 — reserved, unauthored** |
| Overall (`overall` slot, **both arcs**: T1–T12, same level ladder) | `0189`–`0200` | 12 |
| Boss uniques (2 per boss, boss order #1–#11) | `0201`–`0222` | 22 |
| Raid-exclusive equipment, first four raids (2 per raid, token-bought; undervault 0223–24 · mainspring 0225–26 · deepfrost 0227–28 · voidtide 0229–30) | `0223`–`0230` | 8 |
| Weapons, arc 2 — the 4 original types × T7–T12 (Lv 43/50/57/64/71/78) | `0231`–`0254` | 24 |
| Armor, arc 2 (5 slots × T7–T12) | `0255`–`0284` | 30 |
| Accessories, arc 2 | `0285`–`0300` | 16 |
| Raid-exclusive equipment, fifth raid (`raid_orrery`, 2 token-bought) | `0301`–`0302` | 2 |
| Weapons, the **6 new types** (`spear`/`crossbow`/`armbow`/`wand`/`claw`/`knuckle`) × **T1–T12**, contiguous per type | `0401`–`0472` | **0 — reserved, unauthored** |
| Earring (`earring` slot, **both arcs**: T1–T12) | `0341`–`0352` | 12 |
| Face accessory (`face_accessory` slot, **both arcs**: T1–T12) | `0353`–`0364` | 12 |
| Eye accessory (`eye_accessory` slot, **both arcs**: T1–T12) | `0365`–`0376` | 12 |

**Fifth-raid equip append:** the raid-exclusive sub-block `0223`–`0230` was
exactly full at 2 per raid × 4 raids, and `0231`–`0300` are **minted** arc-2 content, so
`raid_orrery`'s pair was appended into the never-minted `0301`–`0340` growth reserve rather
than renumbering anything (Law 3: extend, never renumber). The raid-exclusive family is
therefore deliberately discontiguous — `0223`–`0230` + `0301`–`0302`. `0315`–`0340` stay
reserved growth (`0303`–`0314` were taken by the two new weapon ladders, below).

**Six new weapon types + the `tower` shield ladder — category extended `0400` → `0500`
(owner directive, the Ironfist expansion).** The weapon roster went from 4 types to **10**
(10_systems/ITEMS.md §3) and the `shield` slot split into two classes (ITEMS §2.3). The four
original types keep their **minted, unmoved** IDs (arc-1 `0001`–`0024`, arc-2 `0231`–`0254`). The six
new types are each authored across the whole T1–T12 ladder — 72 IDs — plus 12 for `tower`: **84 new
IDs against 54 free across the scattered reserves**, so the category range was **extended**
`0400` → `0500` (Law 3: extend, never renumber — the same move that took `0340` → `0400` for the
accessory slots) and the whole batch blocked **contiguously**:

| Family | Range | Count | Status |
|---|---|---|---|
| `spear` (`bulwark`), T1–T12 | `0401`–`0412` | 12 | reserved |
| `crossbow` (`keeneye`), T1–T12 | `0413`–`0424` | 12 | reserved |
| `armbow` (`keeneye`), T1–T12 | `0425`–`0436` | 12 | reserved — **placement under owner ruling**, see below |
| `wand` (`weaver`), T1–T12 | `0437`–`0448` | 12 | reserved |
| `claw` (`flicker`), T1–T12 | `0449`–`0460` | 12 | reserved |
| `knuckle` (`ironfist`), T1–T12 | `0461`–`0472` | 12 | reserved — **placement under owner ruling**, see below |
| `shield`, `tower` class (`bulwark` only), T1–T12 | `0473`–`0484` | 12 | reserved |

`0485`–`0500` is the new growth tail. **One contiguous run was chosen over filling the four small
reserves** (`0037`–`0040`, `0303`–`0340`, `0377`–`0400`): scattering six ladders across them would
have split most types across two or three non-adjacent ranges, and the arc-1/arc-2 split that the
four original weapon types already carry is exactly the discontiguity that keeps needing explanatory
prose. The pre-existing reserves are therefore left **untouched and still reserved** —
`0037`–`0040`, `0303`–`0340` and `0377`–`0400` are unchanged by this directive.

**None of these 84 IDs is authored.** They are the tree's largest reserved block and the only
range where a summary doc claimed content that does not exist; the honest state is recorded here so
`00_vision/SCOPE.md`'s equip count and any count check can agree with disk. Authoring them is a
content batch with a fixed recipe (`50_content/items/equip/weapons.yaml`'s STILL-TO-AUTHOR header),
not a design question — with one exception, below.

**`knuckle` and `armbow` placement — ruled, and this file is the placement.** `10_systems/ITEMS.md`
§4 used to describe the same two ladders at two other blocks (`0025`–`0036` as arc-1 halves,
`0303`–`0314` as arc-2 halves) against this file's `0425`–`0436` / `0461`–`0472`. Nothing was minted
in any of the three, so the conflict was still free to resolve — and under Law 3 whichever was
authored first would have foreclosed the others permanently. **Owner ruling: this file wins**, on
three grounds — it is the Law-3 authority, `50_content/items/equip/weapons.yaml`'s to-author header
already targets `0401`+, and it is the only option that creates **zero permanent holes**. The
alternatives would have stranded 24 (`0425`–`0436` + `0461`–`0472`) or 12 (`0425`–`0430` +
`0461`–`0466`) IDs inside a block whose whole argument is contiguity. `10_systems/ITEMS.md` §4's
restatement is deleted rather than corrected: a second copy of this table is what produced the
conflict, so removing it is the fix, not editing it to agree.

All six new types therefore keep one convention — a single contiguous T1→T12 run each, never
arc-split — and the three pre-existing reserves (`0037`–`0040`, `0303`–`0340`, `0377`–`0400`) stay
untouched and still reserved. All 84 remain **unauthored**; the ruling settles *where* they will go,
not that they exist.

Each new type is one contiguous T1→T12 run, so unlike the original four it is **not** arc-split.
`req_level` follows ITEMS §7's **weapon** column (`8/15/22/29/36/42` then `43`…`78` — weapons start
at the Lv 8 1st advancement, not Lv 1) and `W` is the same uniform `W_phys`/`W_staff` table: the nine
physical types share one column, `staff` and `wand` share the `spellpower` column. Weapon content is
in `50_content/items/equip/weapons.yaml`; the `tower` ladder is in
`50_content/items/equip/armor.yaml`, where `shield`/`overall` already live.

**`tower` adds no power, only access.** It is a second family inside the **existing** `shield` slot —
no slot token was added — sharing `w[shield]` and the same affix budget as `buckler`, differing only
in who may equip it and in how its base splits `armor`/`warding` (CLAUDE.md's equipment law: folded
into an existing budget, never added on top). `buckler`'s `0177`–`0188` ladder is unmoved and its
all-lines access unchanged.

`tools/validate.py`'s `ID_RANGES` carries the `item_equip` cap of `0500`.

**Accessory-slot extension (owner directive).** `earring` / `face_accessory` /
`eye_accessory` joined the roster (`10_systems/ITEMS.md` §2.2) and, like `shield`/`overall`, are
authored across the **whole T1–T12 ladder** rather than one arc — 36 IDs. Rather than squeeze them
into the scattered growth tails, the **category range was extended** `0340` → `0400` in this commit
and the three slots blocked contiguously at `0341`–`0376` (Law 3: extend ranges, never renumber —
this is the extension case, and nothing existing moved). `0377`–`0400` stays reserved growth;
`0303`–`0340` is untouched. `tools/validate.py`'s `ID_RANGES` carries the same cap.

Boss unique mapping: boss #n (region order) owns `item_equip_{0199+2n}` and `{0200+2n}`
(Cindermaw 0201–0202, Cellar King 0203–0204, Thornback 0205–0206, Morva 0207–0208, Gloam
0209–0210, Karnothal 0211–0212, Drowned Warden 0213–0214, Custodian 0215–0216, Skoldir
0217–0218, Aetheron 0219–0220, Nyxaris 0221–0222).

**Shield/overall re-homing note.** These two slots were first carved from
`0231`–`0250`, but the arc-2 batch had already **minted** `0231`–`0300` as arc-2
weapons/armor/accessories content. Minted IDs never move (Law 3), so they re-homed into the
never-minted growth space below the boss uniques. Authoring them across the **whole T1–T12
ladder** — 12 pieces each, so a Lv-1 character can hold a buckler and a Lv-78 one a Tidesunder
Bulwark — needs 24 IDs where the earlier 6-per-slot plan needed 12. They were therefore blocked
as `0177`–`0200`, shortening the accessories growth reserve from `0157`–`0180` to `0157`–`0176`.
**Nothing was renumbered**: `0157`–`0200` had no minted content at any point, the same condition
under which `0231`–`0300` was legally re-blocked for arc 2. Content is minted in
`50_content/items/equip/armor.yaml` (`shield`/`overall` share the armor file — same ITEMS §8
formula, same `armor_family` for `10_systems/SCROLLS.md` §3).

## Items — `item_use_0001`–`0100`

Well-known IDs `0001`–`0016` are reserved with final names so drop tables and shops can
reference them before item files exist (stats authored in the content pass):

| ID | Name | ID | Name |
|---|---|---|---|
| 0001 | Lesser Life Tonic | 0009 | Superior Essence Tonic |
| 0002 | Life Tonic | 0010 | Prime Essence Tonic |
| 0003 | Greater Life Tonic | 0011 | Antidote |
| 0004 | Superior Life Tonic | 0012 | Thaw Salve |
| 0005 | Prime Life Tonic | 0013 | Millbrook Return Scroll |
| 0006 | Lesser Essence Tonic | 0014 | Hearth Bread |
| 0007 | Essence Tonic | 0015 | Sharpening Oil |
| 0008 | Greater Essence Tonic | 0016 | Ironhide Draught |
| 0017 | Sovereign Life Tonic | 0019 | Mythic Life Tonic |
| 0018 | Sovereign Essence Tonic | 0020 | Mythic Essence Tonic |
| 0021 | Capsule Ticket (10_systems/GACHAPON.md §3; vendor value 0; minted) | | |

Tonic tiers bind to level bands per 10_systems/ITEMS.md (seven tiers across the
authored Lv 1–80+ arcs).
`0022`–`0060` reserved for the content pass (region specialties, raid consumables, quest consumables).

**Gear-modification scrolls (semantics 10_systems/SCROLLS.md):**
`0061`–`0078` = 18 SKUs, 3 slot families × 2 kinds × 3 tiers, laid out `0061`–`0066`
weapon_family, `0067`–`0072` armor_family, `0073`–`0078` accessory_family (each family in
order aspect steady/bold/perilous, then temper steady/bold/perilous). `0079`–`0090`
reserved scroll growth; `0091`–`0100` reserved. The range extension `0061`–`0100` was
appended past the former `0060` cap in a new commit; `0001`–`0060` are unmoved.

## Items — `item_etc_0001`–`0200` (16 per region, monster materials)

| Region | Block | Region | Block |
|---|---|---|---|
| 1 Emberfoot | `0001`–`0016` | 5 Gloomwood | `0065`–`0080` |
| 2 Millbrook | `0017`–`0032` | 6 Ashfall | `0081`–`0096` |
| 3 Verdant | `0033`–`0048` | 7 Sunken | `0097`–`0112` |
| 4 Tidewatch | `0049`–`0064` | 8 Clockwork | `0113`–`0128` |
| 9 Frostpeak | `0129`–`0144` | 10 Arcane Reach | `0145`–`0160` |
| 11 Voidshore | `0161`–`0176` | | |

**Raid tokens** (`10_systems/DROPS.md` §5.4, `10_systems/social/RAID.md`): `0177` Undervault
Seal · `0178` Mainspring Cog · `0179` Deepfrost Shard · `0180` Voidtide Pearl · `0181` Orrery
Bearing (`raid_orrery`, minted from the reserved growth below) — one per raid,
guaranteed to each eligible member on a finale clear, spent at the Raid Quartermaster.
`0182`–`0192` reserved (future raid tokens / growth).
Enhancement materials: `item_etc_0193`–`0197` = Emberstone I–V (band mapping per
10_systems/ENHANCEMENT.md); `0198`–`0200` reserved (`0198` proposed as Emberstone VI for the
arc-2 bands — pending the ENHANCEMENT.md mapping decision, see Open Questions).

## Cosmetics — `item_cosmetic_0001`–`0080`
Cosmetic-only rewards (titles, dyes, crest flourishes, weapon/armor skins) per the
cosmetic-only charter (`10_systems/MONETIZATION.md`); they carry no stats (`00_vision/PILLARS.md`
anti-pay-to-win). **Owner of the cosmetic system + earn/equip rules: `10_systems/COSMETICS.md`**
(assigned). Sub-blocks (carved before any cosmetic ID was minted — the permitted kind
of re-blocking):

| Sub-block | Range | Channel (`10_systems/COSMETICS.md` §4) |
|---|---|---|
| Raid-exclusive | `0001`–`0008` | One title + one cosmetic effect per raid, Quartermaster-bought with `raid_token`s (the first four raids; `raid_orrery`'s pair is the appended row below) |
| Guild | `0009`–`0032` | Guild-level unlocks + crest options (`10_systems/social/GUILD.md` §9) |
| Event / charter | `0033`–`0048` | Live-ops/seasonal — assigned to the Wayfarer's Charter season cosmetics (up to 6 per season; rule owner `10_systems/BATTLE_PASS.md` §5) |
| Capsule | `0049`–`0064` | Cogwork Capsule gacha exclusives (rule owner `10_systems/GACHAPON.md` §5; PA-001) — reassigned from unassigned growth, no IDs minted |
| Raid-exclusive, fifth raid | `0065`–`0066` | One title + one cosmetic effect for `raid_orrery`; **range extension** appended past the former `0064` cap in this commit, `0001`–`0064` unmoved (Law 3) |

`0067`–`0080` are reserved growth inside the extended block.
No cosmetic content is authored this run beyond these reservations; the 23 collection titles
(`10_systems/COLLECTIONS.md` §7) are server grant flags, not IDs, and deliberately sit outside
this block.

## Skills — `skill_<line>_001`–`080` per job line (blocks for branched 2nd jobs + per-spec 3rd tier)
Line tokens (owner 10_systems/JOBS.md): `bulwark` (might), `keeneye` (finesse), `weaver`
(focus), `flicker` (fortune), `ironfist` (might — shares the primary, see JOBS §6).
Per-line layout: `001`–`006` first-job (shared by the line's
specs) · `007`–`013` specialization #1 · `014`–`020` specialization #2 · `021`–`027`
specialization #3 (`bulwark`/`keeneye`/`weaver`; reserved for `flicker`/`ironfist`) ·
`028`–`034` specialization #4 (`weaver` only; reserved for the rest) · `035`–`062`
reserved 3rd tier (**7 per spec slot × 4 slots**, per-spec capstones — JOBS §0) ·
`063`–`080` reserved growth. **Authored budget:** `weaver` 34, `bulwark`/`keeneye` 27 each,
`flicker`/`ironfist` 20 each = 128 line (spec rosters in 10_systems/JOBS.md).
`skill_novice_001`–`010` reserved for the novice kit (**5** authored: `005` Bare Fist joined
the kit by owner directive, JOBS §7). Tree total **133**.

**Ironfist-expansion re-block + extension.** The per-line category was **extended** `060` → `080`
and its reserved tail **re-blocked** to seat a 4th spec slot and per-spec 3rd tiers. This is legal
on both counts (Law 3): `001`–`027` is **minted** content YAML
(`50_content/skills/<line>/`) and was **not touched or renumbered**, while `028`–`060` had **zero**
minted content at any point — the same never-minted condition under which `item_equip_0231`–`0300`
was legally re-blocked for arc 2. `061`–`080` is a pure append past the former cap. The three new
2nd-job rosters land inside the re-blocked space with no collision: `keeneye_021`–`027`
(Siegeshot) took the slot already reserved for a keeneye spec #3, `weaver_028`–`034` (Gravecall)
took the new spec-#4 slot, and `ironfist_001`–`020` is a fresh line block.
`tools/validate.py`'s `ID_RANGES` and its `skill_<line>` regex carry the same cap and the new token.

## NPCs — `npc_001`–`npc_120`

| Region | Block | Count | Region | Block | Count |
|---|---|---|---|---|---|
| 1 Emberfoot | 001–010 | 10 | 5 Gloomwood | 055–061 | 7 |
| 2 Millbrook | 011–032 | 22 | 6 Ashfall | 062–068 | 7 |
| 3 Verdant | 033–040 | 8 | 7 Sunken | 069–075 | 7 |
| 4 Tidewatch | 041–054 | 14 | 8 Clockwork | 076–084 | 9 |
| 9 Frostpeak | 085–096 | 12 | 10 Arcane Reach | 097–108 | 12 |
| 11 Voidshore | 109–120 | 12 | | | |

Total authored: 120.

**Ironfist instructor — `npc_121` (range extension, unauthored).** The fifth job line needs a
home-town instructor (WORLD_PLAN §Job instructors) and all eleven region blocks are **minted**, so
the ID is **appended** past the former `npc_120` cap rather than squeezed into a region block
(Law 3: extend, never renumber). It seats in **Rosen Harbor** (`map_017`), the one ring town with no
instructor. Region 2's `011`–`032` block is unmoved. Authored in the content pass alongside
`quest_135`/`136`; nothing in this run's content references it yet.

## Quests — `quest_001`–`quest_120`

| Region | Block | Count | Region | Block | Count |
|---|---|---|---|---|---|
| 1 Emberfoot | 001–010 | 10 | 5 Gloomwood | 049–058 | 10 |
| 2 Millbrook | 011–024 | 14 | 6 Ashfall | 059–068 | 10 |
| 3 Verdant | 025–036 | 12 | 7 Sunken | 069–078 | 10 |
| 4 Tidewatch | 037–048 | 12 | 8 Clockwork | 079–086 | 8 |
| 9 Frostpeak | 091–100 | 10 | 10 Arcane Reach | 101–110 | 10 |
| 11 Voidshore | 111–120 | 10 | | | |

Raid intro/handler quests: `quest_087`–`090` (arc 1, 2 per raid; owner region R2/R8 casts),
`quest_099`–`100` (`raid_deepfrost`), `quest_119`–`120` (`raid_voidtide`).
Total authored: 120.

**`raid_orrery` intro/handler — `quest_133`–`quest_134` (reserved, unauthored).** R10's
`101`–`110` block reserved no raid slots and all ten are minted content, so the fifth raid's
pair is a **range extension** appended past the former `quest_132` cap in this commit;
`001`–`132` are unmoved and no authored quest is repurposed (Law 3). `133` = intro (unlocks
the herald dialog), `134` = one-time first-clear handler, matching the `099`/`100` and
`119`/`120` pattern. Authoring is a Phase-D follow-up (see 10_systems/social/RAID.md Open
Questions); nothing in this run's content references them yet.

**Job-advancement, 3rd tier — `quest_121`–`quest_132` + `quest_137`–`quest_139` (reserved,
unauthored; future arc).** Range extension appended past the former `quest_120` cap in a new commit;
`001`–`120` are unmoved. Three quests **per line** (not per spec — the Naming rite reads the held
spec and confers its capstone, JOBS §1.1), line order: `bulwark` `121`–`123` ·
`keeneye` `124`–`126` · `weaver` `127`–`129` · `flicker` `130`–`132` · `ironfist` `137`–`139`
(quest-line anatomy: 10_systems/JOBS.md §1.1). Mint only with the future 3rd-tier arc, alongside
`skill_<line>_035`–`062`; nothing in this run's content may reference these IDs.

**Job-advancement, `ironfist` 1st + 2nd — `quest_135`–`quest_136` (reserved, unauthored).** The
fifth line's First Rite (`135`) and Second Rite (`136`), matching the four minted pairs
(`quest_059`/`060` bulwark · `037`/`038` keeneye · `025`/`036` weaver · `011`/`012` flicker). All
eleven region quest blocks are minted, so these are **appended** past the former `quest_134` cap
rather than carved out of a region (Law 3). The ironfist 3rd-tier trio follows at `137`–`139`, which
keeps the whole fifth-line advancement family contiguous at `135`–`139`. Category cap is therefore
`quest_139`; `140`+ is unallocated.

## Raids — `raid_undervault` · `raid_mainspring` · `raid_deepfrost` · `raid_orrery` · `raid_voidtide`
Owner: 10_systems/social/RAID.md. Future raids mint `raid_<name>` tokens here first (the
legacy `pq_<name>` family is retired and must not appear in content). `raid_orrery` (R10
Arcane Reach, band 56–69) was minted and reuses existing maps and the existing
region boss — it mints **no** `map_NNN` and **no** `mob_NNN`; its per-raid IDs are
`item_etc_0181`, `item_equip_0301`–`0302`, `item_cosmetic_0065`–`0066`, and
`quest_133`–`134` (reserved).

## Packet opcodes — `op_0001`–`op_9999` (13 domain blocks)

Engineering-side wire IDs for the client↔gateway protocol (the backend wave, not player content).
This block reserves the **domain ranges**; the individual opcodes are minted **only** in
`70_integrations/NETWORK_PROTOCOL.md`'s packet catalog, one per wire message, and are immutable once
minted (same law as every other ID here).

**Convention — unified `op_NNNN`, direction carried in the catalog + the wire envelope, not the ID.**
Chosen over a directional `op_c2s_NNN` / `op_s2c_NNN` split so the envelope's opcode field stays one
small unsigned integer over a single flat namespace and a request and its paired authoritative delta
sit adjacent inside the same domain block, rather than across two parallel namespaces. Each opcode is
**unidirectional** (one opcode = one message type = one direction); the direction (`c2s`/`s2c`) and
payload shape are declared per opcode in the catalog, not encoded in the number.

| # | Domain block | Range | Owner / semantics |
|---|---|---|---|
| 1 | System, keep-alive & transport control | `op_0001`–`op_0099` | NETWORK_PROTOCOL.md §9.1 (heartbeat, ack, error, disconnect, resume) |
| 2 | Auth, handshake & session | `op_0100`–`op_0199` | NETWORK_PROTOCOL.md §9.2 (protocol negotiation, session bind — ACCOUNTS_AUTH.md §3/§4) |
| 3 | Channel & instance management | `op_0200`–`op_0299` | NETWORK_PROTOCOL.md §9.3 (WORLD_CHANNELS.md §3/§6) |
| 4 | Movement & reconciliation | `op_0300`–`op_0399` | NETWORK_PROTOCOL.md §9.4 (GAMEPLAY_SIMULATION.md §2) |
| 5 | World snapshot & entity lifecycle | `op_0400`–`op_0499` | NETWORK_PROTOCOL.md §9.5 (GAMEPLAY_SIMULATION.md §1.1/§13) |
| 6 | Combat | `op_0500`–`op_0599` | NETWORK_PROTOCOL.md §9.6 (GAMEPLAY_SIMULATION.md §5) |
| 7 | Skill | `op_0600`–`op_0699` | NETWORK_PROTOCOL.md §9.7 (GAMEPLAY_SIMULATION.md §6/§9) |
| 8 | Loot & drop pickup | `op_0700`–`op_0799` | NETWORK_PROTOCOL.md §9.8 (GAMEPLAY_SIMULATION.md §11) |
| 9 | Inventory & equipment | `op_0800`–`op_0899` | NETWORK_PROTOCOL.md §9.9 (GAMEPLAY_SIMULATION.md §7) |
| 10 | Shards, acquisition & enhancement | `op_0900`–`op_0999` | NETWORK_PROTOCOL.md §9.10 (GAMEPLAY_SIMULATION.md §7/§10) |
| 11 | Quest | `op_1000`–`op_1099` | NETWORK_PROTOCOL.md §9.11 (GAMEPLAY_SIMULATION.md §8/§14) |
| 12 | Chat | `op_1100`–`op_1199` | NETWORK_PROTOCOL.md §9.12 (CHAT_SOCIAL_BACKEND.md) |
| 13 | Party & social | `op_1200`–`op_1299` | NETWORK_PROTOCOL.md §9.13 (CHAT_SOCIAL_BACKEND.md; GAMEPLAY_SIMULATION.md §8/§11) |

`op_1300`–`op_9999` are **reserved (future domains)** — a new domain claims the next free 100-wide
block in a new commit; existing blocks never move. **Within** a block the catalog conventionally lays
request (`c2s`) opcodes low and response/delta/event (`s2c`) opcodes high, leaving generous in-domain
growth (each domain expects roughly 5–20 opcodes against its 99-slot block); the registry owns the
block, the catalog owns the mint. Opcode IDs are minted only in NETWORK_PROTOCOL.md and are immutable
once minted — a retired packet's opcode is never re-used for a different message.

## Log event codes — `010`–`599` (6 channel blocks)

Engineering-side IDs for the server audit-log line format (the backend wave, not player content) —
same posture as the `op_NNNN` family above. This block reserves the **channel ranges**; the
individual codes (and their `log_*` event-type names) are minted **only** in
`70_integrations/SERVER_LOGGING_SPEC.md` §4, one per record shape, and are immutable once minted:
a retired code is never reused, and a new event takes the next free slot in its block in a new
commit — never a renumber. The code also fixes the record's verbosity level (level is
code-intrinsic, not stored per line — SERVER_LOGGING_SPEC.md §1/§3).

| # | Channel block | Range | Owner / semantics |
|---|---|---|---|
| 1 | Session & context | `010`–`099` | SERVER_LOGGING_SPEC.md §4.0 (session open/close, map-enter context) |
| 2 | `CHAT` | `100`–`199` | SERVER_LOGGING_SPEC.md §4.1 |
| 3 | `PLAYER_PROGRESSION` | `200`–`299` | SERVER_LOGGING_SPEC.md §4.2 |
| 4 | `ECONOMY` | `300`–`399` | SERVER_LOGGING_SPEC.md §4.3 |
| 5 | `COMBAT` | `400`–`499` | SERVER_LOGGING_SPEC.md §4.4 |
| 6 | `SECURITY_ALERTS` | `500`–`599` | SERVER_LOGGING_SPEC.md §4.5 (validation records, detector flags, GM audit) |

`600`–`999` are **reserved (future channels)** — a new channel claims the next free 100-wide block
in a new commit; existing blocks never move.

## Appearance styles — `style_<category>_NN`

Owner: 40_assets/CHARACTER_COMPOSITING.md (owner directive). Character-creation
appearance parts and palette swatches only — a worn equip's sprite part reuses its own
`item_equip_NNNN`, cosmetic skins/dyes stay in the `item_cosmetic_NNNN` block above
(10_systems/COSMETICS.md), and player characters themselves are server-minted opaque ids,
never registry ids (70_integrations/ACCOUNTS_AUTH.md §2.1) — nothing here overlaps either.

| Category | Block | Authored (arc-1 plan) |
|---|---|---|
| Base body | `style_base_00`–`style_base_04` | 2 (`style_base_00` male, `style_base_01` female — two skeletons, `40_assets/CHARACTER_COMPOSITING.md` §1/§7); rest reserved |
| Hair | `style_hair_01`–`style_hair_40` | 12; rest reserved |
| Face | `style_face_01`–`style_face_20` | 8; rest reserved |
| Skin swatches | `style_skin_00`–`style_skin_09` | 5 (palette-remap data only, no art); rest reserved |
| Hair-color swatches | `style_haircolor_00`–`style_haircolor_09` | 6 (palette-remap data only, no art); rest reserved |

Swatch color values are canon per ART_BIBLE.yaml amendment AB-002 (`skin_NN` / `hair_*`
ramp keys; binding in CHARACTER_COMPOSITING.md §5).

## Seasons — `season_001`–`season_050`
Owner: 10_systems/BATTLE_PASS.md (the Wayfarer's Charter). One ID per 30-day season, minted in
chronological order; season content files land under `50_content/seasons/`, against a
`20_schemas/season.schema.md` that is **owed at the schema pass and not yet written**
(`10_systems/BATTLE_PASS.md` Open Questions). `season_001` is the launch season (authored at the content pass);
`002`–`050` reserved. Charter tasks carry no global IDs — they are per-season keys inside the
season file. (Block added, before any season IDs were minted.)

## Open Questions

- **None.** Every entry below is a landed ruling, kept for provenance; new unknowns are
  appended here per CLAUDE.md Law 4.
- **Resolved — a category that outgrows its range gets an extension range in a new commit,
  never a renumber** (CLAUDE.md Law 3). The map blocks already demonstrate the pattern twice:
  the raid bonus rooms (`325`–`329`) and the junction fields (`330`–`333`) are appended
  extension ranges rather than reflowed region blocks.
- **Resolved — `op_NNNN` stays out of `00_vision/GLOSSARY.md`'s `## ID prefixes` list.** That
  list tracks player-content prefixes; opcodes are a wire identifier. This file remains their
  owner.
- **Resolved — the Event/charter cosmetic sub-block widens into `0067`–`0080`** in a new commit
  before `season_003` content is authored. `item_cosmetic_0033`–`0048` covers ≈2.5 seasons at
  the charter's up-to-6-per-season budget, and the block cap moved `0064` → `0080` with the
  `raid_orrery` append, so the growth is already reserved. Owner:
  `10_systems/BATTLE_PASS.md` with this file.
- **Resolved — `raid_orrery`'s reserved-but-unauthored IDs are content-pass work.**
  `quest_133`–`134` and `item_cosmetic_0065`–`0066` are held; `item_equip_0301`–`0302` is
  authored with the rest of the raid-exclusive gear. Tracked in
  `10_systems/social/RAID.md`.
- **Resolved — `item_etc_0198` is minted as Emberstone VI.** `10_systems/ENHANCEMENT.md` landed
  the band mapping (one stone per two tiers, VI → T11–T12, Lv 71–80), which was the stated
  condition for minting.
