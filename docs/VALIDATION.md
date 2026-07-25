# VALIDATION.md — Pass/Fail Rules (Run on Every Batch)

Defines what makes a file valid. A generation batch lands only after passing every check; the
coding pass later implements this same contract as a CI validator (see
30_engineering/ENGINEERING_STANDARDS.md). Seeded at the vision pass; the checks below are
implemented in `tools/validate.py` and gated in CI.

## 1. No forbidden tokens
The legacy-genre terms below may appear **in this file only** (it is the canonical banned
list; the validator exempts this file and `tools/validate.py`, which must spell the tokens to
define them, and nothing else). Anywhere else — docs, schemas, content, comments, **and
`tools/`**, **and `memory/`** — their presence makes the file invalid. `tools/` was outside the
scan set until the generators were found emitting a banned token into player-facing wiki output;
`memory/` is the tree's live-state memory and is read by every future session. Matching is
case-sensitive on whole words:

`STR` · `DEX` · `INT` · `LUK` · `HP` · `MP` · `meso` · `mesos`

Use the GLOSSARY.md replacements (`might`/`finesse`/`focus`/`fortune`, `life`, `essence`,
`shards`).

## 2. Referential integrity
Every named reference must resolve to its owner registry: `element` →
10_systems/ELEMENTS.md · `status` → 10_systems/STATUS_EFFECTS.md · `ai_profile` →
10_systems/AI_BEHAVIOR.md · effect `op` → 10_systems/SKILL_EFFECTS.md · animation state →
40_assets/ANIMATION_STATES.md · `drop_table`/pool → an existing file/entry under
50_content/drop_tables/ · `schema` → an existing file under 20_schemas/ · item/mob/map/npc/
quest/skill IDs → existing content entries. Broken reference = fail.

## 3. Schema conformance
Content files carry front-matter (`id`, `schema`, `references`) and every field required by
their schema doc; no unknown fields; enum values only from the owning registry.

**Map art-tag consistency.** One `tileset` per `biome` across the whole map corpus
(15_maps_system/MAP_LAYERS.md fixes one tileset per biome — a second one is an art bug visible
on a whole map). And no two `bgm`/`ambience` tags may be near-synonyms of each other — a
one-character edit, or a prefix plus ≤2 characters (`amb_wind` vs `amb_windy`). That is the
duplicate-tag drift 15_maps_system/MAPS_SYSTEM.md worried about, caught without a catalog file
anyone has to maintain by hand.

## 4. ID uniqueness and range
Every ID is globally unique, matches its prefix format, and falls inside its reserved block in
ID_REGISTRY.md (including tier layout for mobs — e.g., a boss ID slot may not hold a normal).

## 5. World-graph soundness
Every portal targets an existing map **and** an existing spawn point on that map; every map is
reachable from `map_001`. **`dead_end` reconciliation:** a portal whose destination carries no
return portal must set `dead_end: true`, and a paired portal must not — checked across the whole
graph, so a `--scope` run skips it (it would see only one half of a border pair). `door`/`edge`
fail; `coach`/`longship`/`ferry` only **warn**, because their pairing is a property of the
transport network rather than of a portal object (the return leg is another station's menu entry,
and one deck serves several routes — MAP_CONNECTIONS.md's own open question).
**`open_condition` coverage:** a portal crossing into raid-instance content must carry the right
state gate (`15_maps_system/MAP_INTERACTABLES.md` §2.1, `20_schemas/map.schema.md` rule 3) —
`party_raid_entry` entering a stage chain from outside, `stage_objective_complete` on a stage exit
or finale-arena arrival, `raid_finale_cleared` on a bonus-room door. The **wrong** value fails as
loudly as a missing one. A side-room whose every inbound edge originates inside the chain is
instance-internal and needs no gate. Cross-region edges must match the **authorized edge set**
exactly: WORLD_PLAN.md's edge tables (arc 1 + arc 2) — *not yet implemented; nothing in
`tools/validate.py` reads WORLD_PLAN.md.*
**Warn-only:** spawn-zone monster levels rise monotonically along ascending field-map ID order
on a region's main path (WORLD_PLAN.md §"Map order & monster gradient law") — a violation
warns, never fails. *Not yet implemented.*

## 6. Asset contract
Animated entities declare `animation_states` using only ANIMATION_STATES.md tokens and include
every state required for their entity class — the full six-row matrix in ANIMATION_STATES.md §5,
not just the elite/boss `telegraph` line. Two rows are conditional and applied in code: the
offensive clip is `attack` **or** `cast` (caster profiles author `cast` alone), and `walk` does
not apply to an immobile `ai_profile`. `kamikaze_burster` requires `telegraph` at normal tier;
`phase_shift` is required on every `tier: boss` **unconditionally** — 20_schemas/monster.schema.md
rule 8 and 40_assets/ANIMATION_STATES.md §5.4 now agree, and the clip is an asset requirement
rather than a consequence of the `enter_telegraph` behavior flag.
No element may appear in more than one of `weak_to`/`resists`/`immune_to` (monster.schema rule 3).
Skill `animation` IDs follow 40_assets/SKILL_ANIMATION.md naming (`<skill_id>_cast`, **actives
only** — a passive carrying one fails); icon **assets** are named by 1:1 derivation from the entity `id` — skill
`ui_icon_skill_<line>_<NNN>`, item `ui_icon_item_<id stem>` — and content files store **no**
`icon` field (owner ruling; 20_schemas/skill.schema.md rule 10 /
20_schemas/item.schema.md rule 16; asset naming 40_assets/SKILL_ANIMATION.md §5 /
40_assets/UI_ART_SPEC.md).
Appearance-style references resolve to the ID_REGISTRY.md `style_<category>_NN` blocks
(40_assets/CHARACTER_COMPOSITING.md). When a monster file carries
`animation_notes`, every key must be a state token present in that same file's
`animation_states`, and every value a non-empty string (20_schemas/monster.schema.md rule 11).

## 7. Open Questions are closed, and stay closed
Every doc ends with `## Open Questions`. **The backlog is empty** — every question the tree carried
was ruled in its owner doc (owner directive), and each closed entry is kept there as a
`- **Resolved — ...**` bullet so the reasoning survives the decision. The triaged index that once
collected them is retired; a pile that no longer exists needs no sorting.

`tools/oq_check.py` enforces the state: a bullet in any doc's `## Open Questions` section fails the
build unless it opens with `Resolved`, `None`, or strikethrough. Law 4 is unchanged — an unknown
still goes to its owner doc's section rather than being guessed — but it now surfaces as a red build
instead of accruing quietly. An entry may only be closed by ruling it in the owning doc.

**Prose length lints warn-only.** `flavor`, `npc.dialog.greeting`/`idle`/`farewell`, and
`quest.offer_text`/`complete_text` carry a ≤2-sentence house cap
(10_systems/WRITING_STYLE.md §5). `tools/validate.py` counts sentences (abbreviation-aware) and
**warns**, never fails: a splitter is not accurate enough on in-world prose to block a build on,
but a cap nothing reads is not a cap at all.

## Batch protocol
Each content-pass batch runs checks 1–6 before landing (orchestrator's validator script); check 5
runs region-locally per batch and globally after the world-graph reconciliation pass; check 7
runs at wave gates. Fix-or-flag: a failing file is corrected in-batch or reverted — never
landed "to fix later."

## Open Questions

- **None.** Every entry below is a landed ruling, kept for provenance; new unknowns are
  appended here per CLAUDE.md Law 4.
- **Resolved — flavor-length linting is warn-only, and it is implemented.** §7's ≤2-sentence
  caps lint mechanically at warn level, never as a merge block: a two-sentence cap is a house
  norm about voice, and a sentence-splitter is not accurate enough on in-world prose
  ("Mind the cinders, aye — Mr. Bram's orders.") to justify failing a build on it.
- **Resolved.** ~~tools/validate.py's `item_use` ID ceiling (0060) predates the scroll
  block.~~ `ID_RANGES` already read `item_use: (1, 100, 4)`; this entry was stale debt-ledger
  noise pointing at a fixed item, and it made the genuinely-stale `quest` ceiling (since raised
  120 -> 134 to admit the registry-reserved `quest_133`-`134`) easier to overlook.
- **Resolved (owner ruling): the icon field is derived-implicit — option (b).**
  Content stores no `icon` field; the asset id derives 1:1 from the entity `id` (schemas'
  rules 10/16, §6 above). Minted content was already compliant (zero stored fields), and
  tools/validate.py's unknown-field gate enforces the ruling by rejecting any stored `icon:`.
  **Correction:** that gate iterated *top-level* keys only, so until the row-level allowlist
  landed, item **rows** — where nearly every icon lives — accepted `icon:` and arbitrary typos
  silently. It is enforced at row level now, with a fixture in `tools/test_validate.py`.
  No backfill needed; minted content was already compliant.
