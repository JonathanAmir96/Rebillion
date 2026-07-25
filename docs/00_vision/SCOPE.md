# SCOPE.md — What This Design Tree Delivers

What this doc scopes is the **design-documentation tree**: prose system docs, schema docs, and
machine-loadable YAML content. That tree is complete. Code, art, and backend were out of scope
while it was generated, and are **in scope for this repo now** — per owner directive the Godot
project, the server, and the generated assets land here rather than in a separate game repo
(`CLAUDE.md`), and the coding pass implements against these docs in Godot 4.3+
(`docs/30_engineering/CODING_PASS_BRIEF.md`). The in/out lists below describe the generation run
that produced the tree, and are kept because they record what the design deliberately does and
does not cover.

## Content totals (summary — owner: `docs/WORLD_PLAN.md`)

| Category | Count | Notes |
|---|---|---|
| Islands | 5 | Emberfoot Isle (Lv 1–8) → ferry → Harthmoor Isle (Lv 8–40) → Deepway/longship → Frostpeak Isle (40–55), Arcane Reach (53–68), Voidshore (66–80) |
| Regions | 11 | Level-banded Lv 1 → 82 (authored arcs 1–2); see WORLD_PLAN.md |
| Maps | 333 | 12 towns, 30 interiors (incl. ferry + 3 longship decks), 157 fields, 95 dungeons (incl. 12 **dedicated** raid stage maps + 3 shared with `raid_orrery` + 3 Deepway), 28 secrets (incl. 5 raid bonus rooms, `10_systems/social/RAID.md` §6.E), 11 boss arenas |
| Monsters | 234 | 178 normal + 45 elite + 11 boss |
| Raids | 5 | `raid_undervault` (15–22), `raid_mainspring` (32–40), `raid_deepfrost` (45–55), `raid_orrery` (56–69), `raid_voidtide` (70–80); social/RAID.md. `raid_orrery` reuses existing R10 stage maps and its region boss — its bonus room `map_329` is its only minted ID, no mob IDs |
| Drop tables | 234 + 5 + 11 pools | One per monster, 5 raid bonus-room tables (`10_systems/social/RAID.md` §6.E), plus one equip pool per region |
| Job lines | 4 | One per primary stat; novice → 1st (Lv 8) → 2nd (Lv 40, **branching: choose 1 of 2–3 specializations**, 10 specs total); 3rd tier deferred to future arcs |
| Skills | 98 | Per line: 6 first-job + 7 per specialization (bulwark/weaver ×3, keeneye/flicker ×2) + 4 novice |
| Items — equip | 232 | 48 weapons · 60 armor · 12 `shield` + 12 `overall` · 32 accessories (`ring`/`amulet`/`cape`) + 12 `earring` + 12 `face_accessory` + 12 `eye_accessory` · 22 boss uniques · 10 raid exclusives. Every ladder slot is authored T1–T12 (Lv 1–78) — no slot is arc-2-only |
| Items — use | ~34 | Tonics (7 tiers), cleanses, scrolls, foods (batched table) |
| Items — etc | ~185 | 16 materials per region (×11) + 5 raid tokens + emberstone tiers (batched tables) |
| NPCs | 120 | Town-weighted; see ID_REGISTRY.md |
| Quests | 120 | Region-banded kill/collect/talk/reach chains, incl. 8 raid handler quests; `raid_orrery`'s pair (`quest_133`–`134`) is reserved and unauthored (ID_REGISTRY.md) |
| Seasons (charter) | 1 | `season_001` (Wayfarer's Charter launch season); owner 10_systems/BATTLE_PASS.md; IDs to `season_050` reserved |
| Capsule prize pool | 1 | Cogwork Capsule gacha pool; owner 10_systems/GACHAPON.md; cosmetics from the `item_cosmetic` capsule sub-block |
| Elements | 6 | Owner: 10_systems/ELEMENTS.md (`arcane` mobs appear in Clockwork Ruins and Arcane Reach only) |
| Status effects | 16 | Owner: 10_systems/STATUS_EFFECTS.md |
| AI profiles | 12 | Owner: 10_systems/AI_BEHAVIOR.md |
| Skill effect ops | 14 | Owner: 10_systems/SKILL_EFFECTS.md |
| Animation states | 12 | Owner: 40_assets/ANIMATION_STATES.md |

The game's level cap is **300 (initial design, owner revision)**. This run authors the
**first two arcs**: arc 1 spans Lv 1–42 on Emberfoot/Harthmoor; arc 2 spans
Lv 40–82 across the three far isles, reached via the Lv-40 Deepway passage and the paid
longship network. Leveling past arc 2 is a slow grind on Voidshore endgame maps and raids
until future arcs land. 10_systems/LEVELING.md designs the full curve to 300
(formula-first) with detail tables for the authored range.

## In scope (this run)
- All docs and content listed in GENERATE.md §2, including locked Appendices A–C verbatim.
- Social/economy systems (trading, party, guild, chat, mail, market): full design docs or
  honest stubs, all flagged server-dependent; **no implementation**.
- The Wayfarer's Charter seasonal system (30-day battle pass, free + `shards`-purchased gilt
  lanes; 10_systems/BATTLE_PASS.md): design doc now, `season.schema.md` at the schema pass,
  `season_001` content at the content pass. Owner addition.
- The Cogwork Capsule gachapon (bounded real-money tickets per pillar amendment PA-001;
  10_systems/GACHAPON.md): design doc now, `capsule_pool.schema.md` at the schema pass, prize-pool
  content at the content pass. Owner addition.
- `VALIDATION.md` pass/fail rules, run against every content batch during generation.
- Coding-pass phase briefs in `60_agents/`.

## Out of scope (this run)
- GDScript/scenes/engine work of any kind; art or audio asset generation (PixelLab briefs are
  templates only); networking/backend; balancing beyond first-pass budget tables; localization
  (US English only); monetization implementation (direction fixed by owner amendments MON-001
  + PA-001 in 10_systems/MONETIZATION.md — cosmetic-only, no pay-to-win, plus the single
  bounded Cogwork Capsule gacha SKU, 10_systems/GACHAPON.md; no store content authored this
  run; the Gilded Charter remains `shards`-purchased, 10_systems/BATTLE_PASS.md §1);
  character cosmetics beyond equipment, the character-creation appearance set
  (base/hair/face/skin — owner directive, design in
  40_assets/CHARACTER_COMPOSITING.md), and the zero-stat cosmetic layer
  (10_systems/COSMETICS.md — the appearance layer MONETIZATION.md §3.1 reserved, now anchored
  for the earned side; charter and capsule cosmetics mint `item_cosmetic` IDs there, never
  stat-bearing equipment). Those system designs are in scope, while store content stays
  unauthored and nothing appearance-related is sold this run.

## Deliberate scope limits
- One weapon type per job line (4 total). Armor is class-agnostic with stat leans.
- The 2nd advancement (Lv 40) **branches**: each line chooses one of 2–3 permanent
  specializations (rules and rosters in JOBS.md). **3rd-tier jobs are designed
  in name only** — their skills, quests, and regions ship with future arcs on the road to
  cap 300, and their skill IDs stay reserved in ID_REGISTRY.md.
- The ART_BIBLE `rift` biome is reserved for future islands/expansions and unused in this
  run's content (frostpeak / arcane_reach / voidshore entered use with arc 2).
- Palette-swap monster variants are permitted later but are **not** authored here and do not
  count toward the 234 designs.
- Map YAMLs describe structure (zones, spawns, portals, interactables) at design granularity,
  not geometry; exact foothold segments and terrain-chunk placement happen in the engine
  pass (terrain is Maple-style footholds + painted chunks per ART_BIBLE amendment
  AB-001 — a deliberate art-scope increase over reusable tilesets, owner-approved).

## Phase deliverables (gates per GENERATE.md §5)
- **A** Vision & vocabulary: 00_vision/*, ID_REGISTRY.md, WORLD_PLAN.md, VALIDATION.md seed.
- **B** Systems: all 10_systems/* and 15_maps_system/*.
- **C** Schemas & asset specs: 20_schemas/*, 40_assets/*, Appendices A–C placed verbatim.
- **D** Content: all 50_content/* (region-batched, validated per batch).
- **E** Coding-pass briefs: 60_agents/*, VALIDATION.md finalized with Open Questions rollup.

## Open Questions

- **None.** Every entry below is a landed ruling, kept for provenance; new unknowns are
  appended here per CLAUDE.md Law 4.
- **Resolved — secret maps do not count toward region completion.** Completion metrics used
  by quests count `field` / `dungeon` / `town` maps only, so a hidden map never becomes a
  hidden completion requirement (P1: a player should know why). Secret maps carry their own
  discovery rewards (`10_systems/COLLECTIONS.md`).
- **Resolved — the straggler sync is closed.** The systems-revision wave and its full-tree
  sync audit both landed; no straggler references remain.
