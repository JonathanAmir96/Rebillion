# CHARACTER_COMPOSITING.md — Layered Player Sprite Contract (Paper-Doll Model)

References: 00_vision/GLOSSARY.md, 00_vision/SCOPE.md, 40_assets/ART_BIBLE.yaml,
40_assets/ANIMATION_STATES.md, 40_assets/ANIMATION_TIMING.md, 40_assets/SPRITESHEET_SPEC.md,
10_systems/ITEMS.md, 10_systems/JOBS.md, 10_systems/PERSISTENCE.md,
30_engineering/ENGINEERING_STANDARDS.md, docs/ID_REGISTRY.md, docs/VALIDATION.md

Owner doc for the **composited player sprite**: the player character is never one baked
spritesheet — it is a fixed-order stack of independently authored **part layers** (base body,
face, hair, and the visible equipment slots) composited at runtime, in the tradition of
classic side-scrolling MMOs. Authorized by owner directive (recorded as a scope
amendment in `00_vision/SCOPE.md`): players customize appearance at character creation
(hair style, face, hair color, skin tone) and every worn equip changes the visible sprite —
while **art generation cost stays linear in the number of parts, not the product of their
combinations** (§9). This doc owns the layer registry and z-order, the part classes and their
alignment/anchor law, the palette-swap channels, the per-part export contract, and the style
catalog shape. It does **not** own: equipment slots/stat rules (`10_systems/ITEMS.md`), the 12
animation-state tokens and per-state behavior (`40_assets/ANIMATION_STATES.md`), fps/hit-frame
timing (`40_assets/ANIMATION_TIMING.md`), the atlas grid math (`40_assets/SPRITESHEET_SPEC.md`,
applied here per part), or pixel/palette/shading law (`40_assets/ART_BIBLE.yaml`, locked —
everything here inherits it unchanged).

## 1. Compositing law

- **Two bodies, and every part is authored against BOTH** (owner directive: male/female base
  bodies). `style_base_00` (male) and `style_base_01` (female) are two skeletons, so each carries
  its own frame set and its own §4 anchor map. **This is the single most expensive line in §9's
  token economy and it is stated here so nobody rediscovers it mid-batch:** the five *animated*
  layers (`base`, `body`, `legs`, `boots`, `gloves`) deform with the body, so an animated equip
  part authored for one skeleton does not fit the other — §9's ~816-frame animated wardrobe
  roughly **doubles**. The *anchored* layers (`cape`, `face`, `hair`, `head`, `shield`, `weapon`)
  do **not** double if the two bodies are authored with their `head_px`/`grip_px`/`offhand_px`/
  `torso_px` at matching offsets, because an anchored part is a rigid image placed by the anchor
  rather than fitted to the body. **Author the two bodies to share anchor positions** — it is free
  at generation time and it is what keeps hair, hats, weapons and shields single-authored.
- **One skeleton per body, many skins.** Every part is authored against the **canonical pose
  set** of its base body (§2): same content box, whose dimensions are
  `40_assets/ART_BIBLE.yaml` `sizing.size_classes[ sizing.player_frame ]` and are **not restated
  here** (Law 2 — amendment **AB-005** rescaled them and made that class non-square, so no reader
  may assume a square player frame), same feet-center pivot
  (`SPRITESHEET_SPEC.md` §5), same 9 player states and per-state frame counts
  (`ANIMATION_STATES.md` §5 player row), same frame indices. Layer N frame `walk_03` is
  drawn directly over layer M frame `walk_03` with **zero per-part offset math** — alignment
  is an authoring invariant, not a runtime correction. A part that cannot hold the base
  body's silhouette/pose at a given frame is an invalid part, full stop.
- **The composite is cosmetic only.** Layers never change hitboxes, movement, or timing —
  the state machine, physics, and hit-frames run on the base body's clip data alone
  (`ANIMATION_TIMING.md`); layers are a pure render stack on top.
- **Every ART_BIBLE rule applies per layer and to the final composite**: selective outline,
  1-dominant-ramp-plus-accent usage, silhouette readability. Because parts combine freely,
  each part must also read cleanly against any other legal part — the readability check runs
  on the composite, worst case (darkest skin + darkest outfit), not on isolated parts.
- **Facing** is a horizontal flip of the whole stack, never per-layer. Anchor X mirrors as
  **`cw - 1 - x`**, content-local, where `cw` is the player content box's width from
  `ART_BIBLE.yaml` (above) — a variable, never a literal, since **AB-005** moved it; no part
  authors separate left/right art. An anchor
  is a **sampled pixel index** in `[0, cw-1]`, so the mirror lands inside that range —
  `SPRITESHEET_SPEC.md` §5's pivot `cw/2` is a *boundary* coordinate, a different quantity that
  only looks like the same formula. This was measured, not derived: flipping a real 16x16 RGBA
  sprite sends its leftmost opaque column 3 to column 12, which is `cw - 1 - x`; `cw - x` gives 13,
  and at `x = 0` it indexes off the end of the row entirely. Getting it wrong shifts every anchored
  layer 1 px whenever the character turns — a jitter that is invisible in a static QA screenshot,
  which is why `tools/art_check.py` check 8 now holds it.

## 2. Layer registry and z-order

Eleven layers, fixed back-to-front order. Layer tokens are GLOSSARY law ("Player sprite
layers"); the eight visible equipment layers **reuse the `10_systems/ITEMS.md` slot tokens
verbatim** — no parallel naming. `ring`/`amulet`/`earring`/`face_accessory`/`eye_accessory` render no layer (invisible slots), and
`overall` renders through the `body` layer's `covers` mechanism rather than a layer of its own.

| z | Layer token | Part source | Part class (§3) |
|---|---|---|---|
| 0 | `cape` | `cape`-slot equip (`item_equip_NNNN`) | anchored (`torso_px`) |
| 1 | `base` | `style_base_00` + `style_skin_NN` swatch (§5) | animated (the reference skeleton) |
| 2 | `boots` | `boots`-slot equip | animated |
| 3 | `legs` | `legs`-slot equip | animated |
| 4 | `body` | `body`-slot equip | animated |
| 5 | `gloves` | `gloves`-slot equip | animated |
| 6 | `face` | `style_face_NN` (character creation) | anchored (`head_px`) |
| 7 | `hair` | `style_hair_NN` + `style_haircolor_NN` swatch (§5) | anchored (`head_px`) |
| 8 | `head` | `head`-slot equip (hats/helms) | anchored (`head_px`) |
| 9 | `shield` | `shield`-slot equip | anchored (`offhand_px`) |
| 10 | `weapon` | `weapon`-slot equip | anchored (`grip_px` + `grip_pose`, §4.2) |

- The base body includes simple neutral undergarb drawn within palette — an empty `body`/
  `legs`/`boots`/`gloves` slot exposes the base layer, never a gap. **Undergarb means undergarb**:
  a plain sleeveless undershirt and short loose shorts, nothing that reads as an outfit. Anything
  more (a tunic, a sash, wrist wraps) is `body`-slot art wearing the base layer's clothes, and it
  shows through under every equip that does not fully cover it.

- **The base body is BALD** (owner directive). The scalp is bare skin in the base's own skin ramp;
  the `hair` layer (z=7) owns the entire head above it. This is not cosmetic tidiness — AB-002
  restricts the hair swatches to the `hair` layer, so any hair-coloured pixel baked into the base
  is a fixed-colour fringe that survives every `style_haircolor_NN` the player picks. It also makes
  each `style_hair_NN` an additive part rather than one that must cover a shape it did not author.
  The art pass measured this the hard way: two generated base bodies came back with hair despite
  the brief, and the defect is invisible until a second hair colour is applied.
- A `head` equip may declare `hides: [hair]` (full helms) and a `body` equip may declare
  `covers: [legs]` (a robe/overall look — the classic single-piece outfit): every layer named
  in `hides`/`covers` is skipped from the stack while that item is worn. `covers` on a `body`
  item means the content pass authors **one** animated part spanning torso-to-ankle instead of a
  matched pair; the item still occupies only its own slot (`10_systems/ITEMS.md` slot rules
  unchanged — this is a visual field, not an equip rule).
- **`shield` / `overall` (landed with `10_systems/ITEMS.md` §2).** `overall` is
  exactly this table's `covers` mechanism promoted to a real slot: an `overall` equip authors
  **one** animated torso-to-ankle part drawn on the `body` layer with `legs` skipped — no
  eleventh *layer*, matching the way it is no eleventh *worn position* (ITEMS §2.1). `shield`
  does get a layer, **anchored** (not animated) like `weapon`: it is a rigid held shape, so it
  authors 1 image rather than a ~34-frame set, and adding a sixth animated layer for it would
  have been the single most expensive line in §9's token economy. Its z sits directly under
  `weapon` — the off-hand reads in front of the torso, the swung weapon still reads over
  everything — and it is hidden during `climb`, the same rule `weapon` already follows.
- **`earring` / `face_accessory` / `eye_accessory` render no layer — but the reason has
  changed, and the door this bullet named is now open.** The original ruling was a *legibility*
  one: at the old player frame an eye or face accessory was 1–3 px and an earring less, so a layer
  would spend generation budget on something that could not read. It closed by naming the exact
  thing that would reverse it — "giving them sprite presence means enlarging the player frame,
  which is an ART_BIBLE amendment and the owner's call". **Amendment AB-005 is that enlargement.**
  At the current frame these accessories are legible, so the legibility argument no longer holds
  and the slots stay layerless on a narrower ground: no arc-1 content authors art for them, and
  adding three anchored layers means three new part sets across the T1–T12 ladder. That is a
  content-budget call, not an art-physics one, and it is **the owner's to make** — as this bullet
  always said. Nothing structural blocks it: they attach to the existing `head_px`, need no new
  anchor, and cost 1–2 stills each as anchored parts (§3.1), not a ~34-frame animated set.
- This fixed global z-order is deliberately state-independent (no per-frame z-map) — one
  invariant, no downstream reorder tables. If a specific clip proves to need a weapon-behind-
  body frame, that is an Open Question, not a silent exception.

## 3. Part classes: animated vs. anchored

The token economy (§9) rests on this split:

- **Animated parts** (`base`, `body`, `legs`, `boots`, `gloves`): clothing deforms with limbs,
  so these author a **full frame set** — every state row and frame count exactly matching the
  base body. Expensive; kept to the five layers where per-frame art is unavoidable.
- **Anchored parts** (`cape`, `face`, `hair`, `head`, `shield`, `weapon`): rigid or near-rigid shapes
  that move with a body point but do not deform per frame. Each authors **1–3 single-frame
  images total** (§3.1); the base body's anchor map (§4) places the image per frame. This is
  what makes a new hair style ~2 generated images instead of ~34.

### 3.1 Anchored-part variant rows and the fallback law

An anchored part's atlas holds 1-frame state rows only, and only for the states below;
**any state without its own row falls back to the part's `idle_00` image**, positioned by
that frame's anchor. Variants stay inside the 12-token naming contract (§6) — a "variant"
IS a 1-frame state row, never a new token:

| Layer | Required rows | Optional rows | Notes |
|---|---|---|---|
| `face` | `idle` (neutral) | `hit` (flinch expression), `die` | hidden during `climb` (§4.1); the mouth/eyes are part of the face image — at 32px there is no separate mouth layer (a mouth is 1–3 px; see Open Questions) |
| `hair` | `idle` (front view), `climb` (back view) | — | `climb` shows the character's back (§4.1) |
| `head` | `idle` (front), `climb` (back) | — | same back-view rule as `hair` |
| `cape` | `idle` | `walk` (flowing variant) | drawn behind everything; back view during `climb` is the cape's `idle` image unchanged |
| `shield` | `idle` (guard) | `hit` (braced) | positioned by `offhand_px`; hidden during `climb`, same rule as `weapon` |
| `weapon` | `idle` (rest), `jump` (raised), `attack` (strike) | — | which of the three rows renders on a given frame is the anchor map's `grip_pose` call (§4.2); hidden during `climb` (`15_maps_system/MAP_TRAVERSAL.md` §4 already disables attacking there) |

## 4. The anchor map (base-body manifest extension)

The base body's atlas manifest (`style_base_00.atlas.yaml`, shape per `SPRITESHEET_SPEC.md`
§7) gains one block this doc owns — `anchors` — giving, **per state, per frame**, the
content-local pixel each anchored layer attaches to:

```yaml
# appended to the SPRITESHEET_SPEC §7.1 manifest shape; content-local px, [x, y] per frame
anchors:
  idle:
    head_px:  [[16, 9], [16, 10], [16, 9]]        # one entry per authored frame
    torso_px: [[16, 17], [16, 18], [16, 17]]
    grip_px:  [[21, 20], [21, 21], [21, 20]]
    grip_pose: [idle, idle, idle]                  # weapon row sampled per frame (§3.1)
  walk:
    head_px:  [[16, 10], [16, 9], ...]
    ...
  attack:
    grip_pose: [jump, jump, attack, attack, idle]  # raise → strike at the hit-frame → rest
    ...
```

- `head_px` positions `face`, `hair`, `head`; `torso_px` positions `cape`; `offhand_px`
  positions `shield`; `grip_px` + `grip_pose` position and select the `weapon` image.
- Each anchored part's own sidecar (§6) declares its `origin_px` — the pixel **in the part
  image** that lands on the anchor. Placement is `anchor - origin`, integer math only
  (`ART_BIBLE.yaml` `no_sub_pixel`).
- Anchors are authored once, on the one base body, by inspecting its frames — a few dozen
  coordinate pairs, zero generated art. Mirroring under facing-flip is §1's `cw - 1 - x` rule.
- `grip_pose` rows appear only on states where the weapon is visible; `hit_frame` alignment
  law: on `attack`/`cast`, the frame `ANIMATION_TIMING.md` fixes as the hit-frame must carry
  `grip_pose: attack` — the strike image and the damage signal land on the same frame.

### 4.1 Climb (back view)

`climb` is the one state showing the character's back: the base body authors its climb frames
back-on, `face` is skipped entirely, `hair`/`head` sample their `climb` (back-view) row, and
`weapon` is hidden. No other state changes viewpoint.

## 5. Palette-swap channels (free variety)

Two channels multiply looks at **zero** generation cost, applied as indexed-color ramp remaps
at import time (build step), never as HSV shifts at runtime (`ART_BIBLE.yaml` forbids
off-palette colors; a remap between authored ramps cannot leave palette):

- **`style_skin_NN`** — remaps the base body's skin ramp. The authored base uses one
  canonical skin ramp; each swatch entry names the replacement ramp.
- **`style_haircolor_NN`** — remaps the hair part's ramp the same way; every `style_hair_NN`
  is authored once in the canonical ramp and shipped in all swatches.

Swatch values are canon via `ART_BIBLE.yaml` amendment **AB-002** (owner-authorized
): five 4-step skin ramps (`skin_00`–`skin_04`, the only new colors) and six 3-step
hair swatches (`hair_black`/`brown`/`blonde`/`red`/`blue`/`violet`, composed entirely of
existing palette values). Catalog entries map 1:1: `style_skin_NN` → `skin_NN`,
`style_haircolor_00`–`05` → the six `hair_*` keys in AB-002's listed order. These ramps are
layer-restricted (skin → `base` only, hair swatches → `hair` only) and do not count as a
part's accent ramp — both rules are AB-002's, cited here, never restated with values.

## 6. Per-part export contract

Every part — animated or anchored — is exported and packed **exactly as one
`SPRITESHEET_SPEC.md` entity**: same PNG/atlas/padding/pivot/import-preset law, same
`{entity_id}_{state}_{NN}` frame naming (`ART_BIBLE.yaml` `export_contract.frame_naming`),
with the **part ID standing in the `{entity_id}` position**:

- Appearance parts: `style_base_00`, `style_hair_NN`, `style_face_NN`
  (`docs/ID_REGISTRY.md` "Appearance styles" block). Swatch entries (`style_skin_NN`,
  `style_haircolor_NN`) are **data-only** — they name ramp remaps and never own art files.
- Equipment visuals: the item's own `item_equip_NNNN` — a worn item's sprite part needs no
  second ID. Example frames: `item_equip_0043_walk_05` (an animated `body` piece),
  `style_hair_03_climb_00` (a hair back view).

Anchored parts add one sidecar field in their `.atlas.yaml` (legal under §7's shape as an
extension this doc owns, like `anchors`): `origin_px: [x, y]` (§4). Folder layout extends
`SPRITESHEET_SPEC.md` §9's `characters/player/` node:

```
assets/characters/player/
  base/style_base_00/            # style_base_00.png + style_base_00.atlas.yaml (+ anchors)
  hair/style_hair_NN/
  face/style_face_NN/
  equip/item_equip_NNNN/         # visible-slot items only; one folder per item
```

This resolves the export-naming half of the "player has no `entity_id`" open question
(`ANIMATION_STATES.md`, `SPRITESHEET_SPEC.md`): player frames are named by **part** IDs, and
no monolithic player sheet exists to need an ID. The player-schema half stays open (§ Open
Questions). Job lines share the one base body — job identity is worn equipment + weapon
(`10_systems/ITEMS.md` §3), not a per-line body.

## 7. Character creation choices

At creation the player picks exactly: **body** (`style_base_00` male / `style_base_01` female),
`style_hair_NN`, `style_face_NN`, `style_haircolor_NN`, `style_skin_NN`. The creation flow, the
roster it lands in, and the character-record fields these choices persist to are
`10_systems/ACCOUNT.md`'s (§3/§5 there; server-authoritative per
`10_systems/PERSISTENCE.md`). Appearance is re-stylable later only through systems a future
doc may add — nothing in this run sells or drops appearance (`00_vision/SCOPE.md`: no vanity
shop, no monetization).

## 8. Style catalog (content file shape)

One content file at `50_content/styles/style_catalog.yaml` — **reserved and unauthored**, the
path being its future home rather than a file that exists today — values-only per tree law:

```yaml
id: style_catalog
schema: 40_assets/CHARACTER_COMPOSITING.md
references: [ART_BIBLE, ITEMS, ID_REGISTRY]
entries:
  - id: style_hair_01
    layer: hair
    name: "Millbrook Crop"
  - id: style_haircolor_00
    layer: hair            # swatch entries carry the layer they remap
    ramp: hair_black       # ART_BIBLE AB-002 swatch key (§5) — key reference, never hex values
  - id: style_skin_00
    layer: base
    ramp: skin_00
  - id: style_face_01
    layer: face
    name: "Steady Gaze"
```

Equip visuals need no catalog entry — `20_schemas/item.schema.md` gains the optional visual
fields (`covers`, `hides`, §2) via that schema's own channel (Open Questions).

## 9. Generation strategy and the token economy (PixelLab)

The point of this whole contract. Naive per-look generation is the product of every choice;
composited generation is the **sum of parts**, and palette swaps multiply looks for free.
Frame math uses the player's 9 states at mid-budget ≈ 34 frames/full set
(`ANIMATION_STATES.md` §2). Illustrative first-arc wardrobe (authored counts per
`docs/ID_REGISTRY.md` reservations; the content pass may adjust):

| Generated asset | Count | Frames each | Frames total |
|---|---|---|---|
| Base body (full set, canonical skin) | 1 | ~34 | ~34 |
| Animated equip visuals (`body`/`legs`/`boots`/`gloves` pieces, 4 slots x 6 tiers) | 24 | ~34 | ~816 |
| Overalls (`overall` slot, 6 arc-1 tiers — one torso-to-ankle part each, `covers` §2) | 6 | ~34 | ~204 |
| Hats (`head` slot, 6 tiers, front + back) | 6 | 2 | 12 |
| Shields (`shield` slot, 6 tiers, guard + braced) | 6 | 2 | 12 |
| Weapons (4 lines x 6 tiers, 3 poses) | 24 | 3 | 72 |
| Hair styles (front + back) | 12 | 2 | 24 |
| Faces (neutral + hit) | 8 | 2 | 16 |
| Skin / hair-color swatches | 5 + 6 | 0 (remap) | 0 |
| **Total generated** | | | **~1,190** |

Distinct player looks covered: 12 hair x 6 hair colors x 8 faces x 5 skins x the full
mix-and-match wardrobe ≈ **10⁵–10⁶ composites from ~1,200 generated frames**; baking
each look as its own sheet would cost ~34 frames **per look** — three to four orders of
magnitude more. Every future addition stays linear: one new hair = 2 frames, one new outfit
= ~34–68, one new color = 0.

Generation order (the content pass → art pass): base body first (it defines the skeleton and anchor
map every other part is authored against); then per-part generation feeds the base body's
frames as the pose reference with `ART_BIBLE.yaml` `pixellab_defaults` plus a
transparent-background, "part only, no body" instruction — the part inject list stays inside
`per_asset_injects_only`. Anchored parts generate as single stills (cheapest); animated
equips reuse the base body's animation via pose-guided per-frame generation rather than
free generation per frame. **Which tool delivers each of those is
`40_assets/PIXELLAB_PROMPT_LIBRARY.md`'s, not this doc's** — and it is not free choice: §0.1(4)
there rules the object tools out for anchored parts, because their 32 px canvas floor cannot be
reconciled with `ART_BIBLE.yaml` `sizing.player_frame` without a downscale this tree bars twice.

## 10. Engine wiring note (design-level)

One parent player node drives the state machine and clip timing from the base body's manifest;
each layer is a child sprite sharing the parent's flip and frame index — animated parts sample
their own atlas at the same `(state, frame)`, anchored parts apply §4 placement. **Peers render
the same way from wire data**: another player's layer stack is rebuilt from the appearance
descriptor the server pushes on spawn and on visible-equip change
(`70_integrations/NETWORK_PROTOCOL.md` §9.5 `op_0401`/`op_0406`) — the descriptor carries
style/item **ids only**, each client resolves them to local part atlases; no pixel data ever
rides the wire. Ramp remaps
bake per-swatch textures at import (a handful of small PNGs) rather than a runtime palette
shader — simplest thing that satisfies `30_engineering/ENGINEERING_STANDARDS.md` pixel
rules; the coding pass may substitute a shader with identical output. Not new rendering law —
nearest/no-mipmap/pixel-snap all inherit unchanged.

## Open Questions

- **None.** Every entry below is a landed ruling, kept for provenance; new unknowns are
  appended here per CLAUDE.md Law 4.
- **Resolved — `covers`/`hides` are optional `equip` fields on `20_schemas/item.schema.md`.**
  Both default absent = false; `covers` marks a `body` item spanning torso-to-ankle (skipping
  the `legs`/`boots` layers), `hides` marks a full helm hiding `hair`. No separate
  "has a sprite part" marker is needed — a visible-slot equip's parts are keyed by its own
  `item_equip_NNNN` (§2/§8), so presence of the sheet is the marker.
- **Resolved — no `player.schema.md`.** Player data lives in `GameState`
  (`30_engineering/CODING_PASS_BRIEF.md`, `10_systems/PERSISTENCE.md` §5); no `50_content/`
  file authors a player, so a content schema would validate nothing. The appearance fields land
  on `10_systems/ACCOUNT.md` §3's character record, and §6 settles export naming per part. The
  cross-doc question is closed on both halves.
- **Resolved — the four validator extensions are specified here and land with the content they
  check.** `style_*` IDs in registry range is **live** (`tools/validate.py` carries the
  `style_base`/`style_hair`/`style_face`/`style_skin`/`style_haircolor` ranges). The other
  three — anchor-map presence/arity on the base-body manifest (one `[x,y]` per authored frame),
  anchored-part rows drawn only from §3.1's tables, and catalog `layer` values from the
  GLOSSARY layer list — have no authored artifact to run against yet and are deliberately
  **not** written into `docs/VALIDATION.md` as documented-but-absent rules. Their content is
  fixed above; each lands in the commit that first authors its artifact.
- **Resolved — one global z-order, no per-frame z-map and no per-state override.** §2's
  rejection stands. A weapon-behind-body pose (a sheathe, a cross-body shield swing) is not
  authored in this arc, and adding a per-state override for a hypothetical clip would put a
  second ordering authority in the stack for zero current content. If such a pose ever lands,
  the override is designed once, for `weapon` and `shield` together.
- **Resolved — no separate mouth layer at 32px.** Face styles serve the "choose a mouth" wish
  at sprite scale. Mouth/eye sub-layers belong to a portrait spec if a future arc ever adds
  large portrait art, not to this sprite stack.
- **Resolved — the creation screen is specified via `40_assets/UI_ART_SPEC.md`'s amendment
  channel.** That file is change-controlled (Law 5); this doc supplies the appearance data
  contract and nothing about layout.
- **Resolved — `cape` stays anchored with an optional `walk` variant.** The ~34-frame cost of
  promoting it to a fully animated part is not justified before playtest says capes read as
  stiff; the promotion is a per-part class change with no contract change, so it stays cheap to
  make later.
- **Resolved — cosmetic `skin`/`dye` extend this contract rather than forking it.** A cosmetic
  `skin` is an alternate sprite part swapped onto an equip's layer; a `dye` is a ramp remap
  like §5's swatches. `10_systems/COSMETICS.md` owns the earn/equip rules and points here for
  the render model.
