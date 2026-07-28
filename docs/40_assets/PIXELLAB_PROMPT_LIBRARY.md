# PIXELLAB_PROMPT_LIBRARY.md — PixelLab MCP Call Recipes for the Art Pass

References: `docs/40_assets/ART_BIBLE.yaml`, `docs/40_assets/CHARACTER_COMPOSITING.md`,
`docs/40_assets/SPRITESHEET_SPEC.md`, `docs/40_assets/ANIMATION_STATES.md`,
`docs/40_assets/ANIMATION_TIMING.md`, `docs/40_assets/UI_ART_SPEC.md`,
`docs/15_maps_system/MAP_TRAVERSAL.md`, `docs/10_systems/COMBAT_FORMULA.md`,
`docs/WORLD_PLAN.md`, `docs/70_integrations/ART_GENERATION_RUNBOOK.md`,
`docs/60_agents/roles/ROLE_ART_DIRECTOR.md`, `docs/60_agents/roles/ROLE_ART_QUARTERMASTER.md`,
`docs/ID_REGISTRY.md`, `docs/VALIDATION.md`

Owner doc for the **concrete PixelLab MCP call** behind every asset class: which tool, which
parameter values, and the shape of the `description` string. It is the missing middle layer
between two docs that already exist and are not re-stated here — `ART_GENERATION_RUNBOOK.md`
owns *when* a batch runs, in what order, under what credentials, and through which QA gate;
`ROLE_ART_QUARTERMASTER.md` owns *whether* a call is worth its generations (cost table, budget
bands, Lane A/Lane B routing, the mandatory `get_balance` check). This doc owns neither. It also
mints **no visual law**: every pixel, palette, ramp, size, pivot, frame-count, fps and export
value stays in `ART_BIBLE.yaml` / `SPRITESHEET_SPEC.md` / `ANIMATION_STATES.md` /
`ANIMATION_TIMING.md` and is cited by key, never restated.

`ART_BIBLE.yaml`, `UI_ART_SPEC.md` and `ENGINEERING_STANDARDS.md` are change-controlled
(`CLAUDE.md` Law 5). Nothing here edits them. Where a recipe needs a value those files do not
supply, the ruling is stated in the section that owns the rule — never an invented default
(`CLAUDE.md` Law 4).

**Every character, object and tile call in this library is side-view.** Rebillion is a
side-scrolling platformer; a top-down asset is a rejected asset, not a stylistic variant.

---

## 0. The verified tool surface

**Verified against the live PixelLab MCP schemas.** Every enum, limit and default
below was read from the server, not assumed — `git log` on this file dates that reading
(`CLAUDE.md` Law 7). Re-read them at the start of any batch and correct
this doc before executing against it. Tool names are the MCP's own, minus the
`mcp__claude_ai_Pixellab_AI__` prefix.

| Tool | Used by this library for | Recipe |
|---|---|---|
| `create_character` | base body; monsters; NPCs | §2.1, §4.6 |
| `animate_character` | every animated state row | §3 |
| `create_character_state` | **anchored parts**; jump/fall held poses; dressed variants (a §2.3 lane) | §2.2, §2.3, §3.2.1 |
| `create_map_object` | terrain chunks; set-pieces; parallax | §4.2–§4.5 |
| `create_1_direction_object` | anchored-part **silhouette exploration** (the candidate-grid economy) | §2.2.1 |
| `create_sidescroller_tileset` | AB-001 **built** structures on the tile grid | §4.1 |
| `select_object_frames` / `dismiss_review` | resolving `review`-status candidate grids | §2.2.1 |
| `get_balance` | quartermaster protocol **and** the free authorization probe | §5.3 |
| `delete_animation` | mandatory before any re-roll | `ROLE_ART_QUARTERMASTER.md` retry rule |

**Present in the MCP but deliberately unused** — each for a stated reason, so a future operator
does not "discover" one and reach for the wrong tool:

| Tool | Why not |
|---|---|
| `create_topdown_tileset` | its `view` enum offers only the two top-down angles — no side view. Cannot produce playfield art for this game. |
| `create_building_kit` | its `tile_type` enum is isometric / square-topdown / oblique — no side projection. §4.1's sidescroller tileset covers built structures instead. |
| `create_tiles_pro` | **same defect, less obvious.** Its `tile_view` is a *depth ratio*, not a projection; projection is `tile_type`, whose enum has no side member and defaults to `isometric`. It cannot produce side-view geometry, so it is excluded on exactly the grounds above. |
| `create_isometric_tile`, `create_path_tiles` | isometric / top-down projections; no side-scroller use. |
| `create_8_direction_object` | a side-scroller renders one facing and mirrors it (`CHARACTER_COMPOSITING.md` §1), so 7 of 8 rotations are discarded. Its own tool contract also routes character sprites to `create_character` instead — that second reason is the load-bearing one. |
| `create_portrait_character` | its `portrait_to_character` direction does offer `view: "side"`, but it requires an input portrait, and no portrait art exists or is planned this arc (`CHARACTER_COMPOSITING.md` defers portraits entirely — it rules out even a mouth sub-layer at sprite scale). |
| `create_ui_asset`, `create_font` | UI is `UI_ART_SPEC.md`'s, locked. Both collide with it (§5.4) — proposals only, via the `UA-` channel. |

### 0.1 Four enforcement truths (read before writing any call)

The brief for this library assumed PixelLab pins style through parameters. Verified against the
live schemas, that is **largely false**, and the gaps below shape every recipe that follows.

1. **Style parameters are soft, and some are ignored outright.** `create_character`'s own
   contract calls `outline` / `shading` / `detail` "soft guidance — the model may not follow
   exactly"; `shading` is **ignored** in `v3` and `pro` modes, and `outline`/`detail` are hints
   only in `v3`. `create_1_direction_object` accepts **no** style parameters at all (§2.2.1). So
   `ART_BIBLE.yaml`'s `palette.outline.mode` and `shading` block cannot be *guaranteed* by a
   parameter — they are enforced at the `ROLE_ART_DIRECTOR` QA gate
   (`ART_GENERATION_RUNBOOK.md` §5) and by its rejection loop. Set the parameters anyway; never
   treat them as a contract.

   **Every tool's defaults are wrong for this game.** `view` defaults to a top-down angle on
   every tool in the surface, and `outline` defaults to a non-selective mode on every tool that
   has it. Omitting either parameter silently produces a rejected asset — so they are passed
   explicitly on every call, never left to default.

2. **No palette parameter exists.** No tool accepts a palette, a color list, or a named ramp.
   `ART_BIBLE.yaml`'s `palette.ramps` and `palette.neutrals` cannot be pinned at generation time.
   What does exist is a set of **image-reference** levers, which transfer style-and-color from an
   already-approved asset rather than from a specification:

   | Lever | Tool | Note |
   |---|---|---|
   | `reference_image_base64` | `create_character` (`mode: "v3"` only) | The strongest in the surface — its contract states the image "defines identity and style". Rotates one authored sprite into 8 directions. |
   | `use_color_palette_from_reference` | `create_character_state` | Snaps a variant to its source character's palette. The mechanism §2.2, §2.3 and §3.2.1 lean on. |
   | `style_images` | `create_1_direction_object` | This tool's *only* style control (see truth 1). Mutually exclusive with `size` — §2.2.1. |
   | `background_image` | `create_map_object` | Style-matches a prop into an approved scene (§4.5). Capped at 192×192 in this mode. |
   | `base_tile_id` | `create_sidescroller_tileset` | Chains a tileset to an approved sibling (§4.1). |
   | `color_palette` | `create_ui_asset` | Free-text *hint*, not a lock. UI is out of scope (§5.4). |

   Every one of these needs an **already-approved asset** to reference, so none can bootstrap a
   region — the first asset of any class is generated unreferenced and carries the full palette
   risk. Consequence: palette conformance is a **post-generation indexed remap plus QA**
   (§5.2 step 2), not a generation parameter. This is the largest deviation from the brief's
   assumption, and it is why `ART_GENERATION_RUNBOOK.md` §5's checklist line 1 is load-bearing.

3. **`ART_BIBLE.yaml`'s `pixellab_defaults.negatives` has no field to occupy.** No tool in the
   surface accepts a negative prompt. The `negatives` string is unreachable as a parameter; the
   anti-goals it encodes survive only as QA rejection criteria. Do not fold negatives into the
   `description` string, which would spend prompt budget on tokens the model reads as *subject
   matter* ("no gradients" invites gradients). **AB-002's `pose_ref` inject is unreachable the
   same way.** Ruled: both stay as **advisory QA criteria** a reviewer applies
   — and, for `pose_ref`, as a Lane C reference input (§2.3). Neither needs an `AB-` amendment to
   restate what they already are in practice.

4. **Canvas ≠ content box, in both directions — and `size` is nominal for the subject too.**
   `create_character`'s `size` is the *character* size; its contract states the canvas comes out
   ~40% larger to leave animation headroom (its own example: 48 px character → ~68 px canvas).
   That is the *too-large* direction, and §5.2 step 1's crop handles it.

   **What the contract does not say, and the spike measured: the rendered SUBJECT also overshoots
   the requested `size`, by 4-12%.** Requesting `size: 32` produced a subject **36 px** tall on a
   48 px canvas — solid, no stray pixels — which does not fit a 32 px content box, and the only
   route back is a downscale barred twice (`no_sub_pixel`, `export_contract.forbidden`). Measured
   again at 28 -> 29, 80 -> 85 and 96 -> 88. **So request roughly 0.9x the content-box dimension
   and measure the result**, rather than requesting the box size and discovering the clip at export.
   This is the cheapest mistake in the library to make and one of the more expensive to notice.

   The **inverse** case shapes §2.2: `create_map_object`
   and `create_1_direction_object` both floor at a 32 px canvas which the subject fills, but an
   anchored part must occupy a *fraction* of the player frame. Cropping relocates, it does not
   rescale, and downscaling is barred by `ART_BIBLE.yaml` `no_sub_pixel` and
   `export_contract.forbidden`.

   **Ruled (issue #47): `sizing.player_frame` stays `small`, and the gap closes by keeping
   anchored parts off the object tools entirely (§2.2).** The earlier ruling here — generate the
   part at the tool's floor and size the *base body* up to match it — closed the gap on the wrong
   side. `sizing.player_frame` is a locked value the rest of the tree is measured against: the
   anchor map's coordinates are content-local to `cw = 32` (`CHARACTER_COMPOSITING.md` §4),
   `SPRITESHEET_SPEC.md` §5's pivot table and the whole `size_class` ladder are relative to it, and
   at the locked 640×360 render base (`ART_BIBLE.yaml` `pixel.resolution_policy`) a body scaled to
   a 32 px hat's proportions stands roughly a third of the screen tall with every monster dwarfed
   beside it. It also left no legal export: the only route from that canvas back to a 32×32 frame
   is a downscale, barred twice. A locked value does not yield to a tool's minimum canvas.

---

## 1. The shared parameter spine

Every call is built from this spine plus its own recipe row. Nothing here introduces a value;
each row binds an `ART_BIBLE.yaml` key to the enum member the MCP accepts — or marks the binding
absent.

### 1.1 Parameters

| Parameter | Value | Bound to | Note |
|---|---|---|---|
| `view` | `"side"` | the game's genre (`ART_BIBLE.yaml` `identity.genre`) | **Enum trap:** `create_character`, `create_map_object` and `create_8_direction_object` spell it `view: "side"`; `create_1_direction_object` spells it `view: "sidescroller"`. Two tools, two spellings, and every default is top-down. |
| `outline` | `"selective outline"` | `ART_BIBLE.yaml` `palette.outline.mode` | Exact enum match. Absent entirely from `create_1_direction_object`. Soft guidance per §0.1(1); every default is non-selective. |
| `shading` | the tool's **mid-range** member | no `ART_BIBLE.yaml` key — a generation knob, not art law | No enum member expresses a stepped ramp at the locked step count. The full domain is `flat` / `basic` / `medium` / `detailed shading` — and `create_sidescroller_tileset` adds a fifth, `highly detailed shading`, which is **unused**. Ruled: characters/objects take mid-range, the tileset is generated **one step flatter** so `readability.contrast` holds. |
| `detail` | the tool's **mid-range** member | — | `ART_BIBLE.yaml` `pixel.art_style` fixes outline treatment, not detail level; no key carries one, and none is needed. **Enum trap:** character/object tools use `"high detail"`, `create_sidescroller_tileset` uses `"highly detailed"`. Same ruling as `shading` — set together, tileset one step flatter. |
| `size` / `width` / `height` | the entity's `size_class` value | `ART_BIBLE.yaml` `sizing.size_classes` | Cited by key, never restated. Every class fits `create_character`'s standard-mode ceiling of 128 px, and stays fitting it: `boss` `[96,96]` is the ceiling of a closed five-class ladder (`ART_BIBLE.yaml` amendment **AB-004**), so no size ever forces `v3`. Output is still cropped per §5.2 step 1. |
| `text_guidance_scale` | tool default | — | Exists on `create_character` and the tileset tools **only** — not on `create_map_object` or `create_1_direction_object`. Raise only for a motif the model keeps dropping. |
| `n_directions` | `4` | `CHARACTER_COMPOSITING.md` §1 (one facing, stack mirrors) | The floor — the API has no `1`. Rotations beyond the kept facing are discarded (§5.2 step 5) but **not separately billed**: standard mode is one generation regardless of direction count. Ignored in `v3`/`pro`. |
| `mode` | `"standard"` (create) / `"v3"` (animate) | `ROLE_ART_QUARTERMASTER.md` complexity rubric | That doc routes mode by budget band — **subject to the §3.2 precondition**, which forbids `pro` for any entity with a locked frame budget. |

### 1.2 The `description` string

`ART_BIBLE.yaml` `pixellab_defaults` fixes what a description may contain: `style_prompt_core`
verbatim, plus only the injects listed in `per_asset_injects_only`, extended by amendment
**AB-002** for composited-part generation. The template — angle brackets mark a substitution,
everything else is literal:

```
description = <ART_BIBLE pixellab_defaults.style_prompt_core, pasted verbatim>
            + ", " + <subject / silhouette>
            + ", " + <motif — ART_BIBLE environment.biome_identity[<region>].motif for placed art>
            + ", " + <palette_accent — the ramp KEY from ART_BIBLE palette.ramps, by name>
            + ", " + <part-only clause, §2.2.1 — silhouette-exploration grids only>
```

Three rules, all inherited:

- **The core string is pasted, never paraphrased and never summarized.** It is a locked value in
  a change-controlled file; reproducing it in this doc would fork it (Law 2). Read it from
  `ART_BIBLE.yaml` at call time.
- **Name ramps, never hex.** The ramp key by name — the model cannot honor a hex value anyway
  (§0.1(2)), and restating hex here would violate Law 2 twice over. `palette.usage_rules` is
  judged **per part** for composites, per AB-002.
- **No negatives (§0.1(3)) and no IP names (§1.2.1) in the description.**

Of `per_asset_injects_only`'s members, `size_class` and `state_list` are carried as
*parameters* rather than prose (`size`, `frame_count`), `part_layer` survives as the layer named
in §2.2's `edit_description` and in §2.2.1's part-only clause, and `pose_ref` has no delivery
mechanism at all — it is an advisory QA criterion and a Lane C reference input, per §0.1(3).

### 1.2.1 The Maple-style lineage vs. the anti-clone rule

Rebillion's design lineage is explicitly the classic Maple-style side-scrolling MMO, and the tree
already records it where it changes behavior: foothold terrain with hand-painted chunks
(`ART_BIBLE.yaml` amendment **AB-001**, `MAP_TRAVERSAL.md`), the paper-doll composited player
sprite (**AB-002**, `CHARACTER_COMPOSITING.md` — "in the tradition of classic side-scrolling
MMOs"), the framed-box UI identity (`UI_ART_SPEC.md` — "same family as classic 2D MMOs, NOT a
copy"), and the ring-shaped hub world (`WORLD_PLAN.md`). That lineage is **structural law** and it
is why the recipes here look the way they do — one facing, feet-center pivot, layered stack,
on-grid built structures, non-tiled organic ground.

It is also the one thing that must never reach a `description` string. `ART_BIBLE.yaml`
`identity.anti_goals` carries "must NOT clone any existing IP" as a locked value, and
`UI_ART_SPEC.md` repeats the "NOT a copy" framing. Naming the IP in a prompt fails that value
twice over: it is the anti-goal stated literally, and it steers the generator toward recognizable
copies of protected character and tile art — which QA would then have to reject after paying for
it.

So the lineage is expressed **through the parameters and the genre vocabulary**, never through a
franchise name:

| Say this in the prompt | Not this |
|---|---|
| `view: "side"`, one facing, feet-center framing | any franchise or title name |
| "layered paper-doll part, just the \<layer\>, no body" | a named game's character or class |
| the `ART_BIBLE.yaml` `environment.biome_identity[<region>].motif` for the region | a named game's town, map, or region |
| the ramp key from `ART_BIBLE.yaml` `palette.ramps` | "the palette from \<game\>" |
| "framed pixel UI panel with chunky readable border" | a named game's UI |

A description containing a franchise name is a rejected call before it is sent, not a QA finding
after.

---

## 2. Part 1 — Modular equipment & appearance parts (paper-doll)

Binds to `CHARACTER_COMPOSITING.md`: the eleven-layer stack and z-order (§2), the animated /
anchored split (§3), the anchor law (§4), and the token economy (§9). Every part is authored
against `style_base_00`'s canonical pose set, at `ART_BIBLE.yaml` `sizing.player_frame`, with the
feet-center pivot of `SPRITESHEET_SPEC.md` §5 — **not** canvas center, which is what PixelLab
returns (§0.1(4)).

Part IDs come from `docs/ID_REGISTRY.md`'s "Appearance styles" block (`style_*`) or the worn
item's own `item_equip_NNNN`, standing in the `{entity_id}` position of `ART_BIBLE.yaml`
`export_contract.frame_naming` (AB-002; `CHARACTER_COMPOSITING.md` §6).

### 2.1 The base body — generated first, always

It defines the skeleton, the pose set, and the anchor map every other part is authored against
(`CHARACTER_COMPOSITING.md` §9). Nothing else in the wardrobe may generate before it has passed
QA **and been animated** (§3.4 — the anchor map needs frames, not rotations).

```
create_character(
  name         = "style_base_00",
  description  = <§1.2 template; subject = the neutral-undergarb base body of
                  CHARACTER_COMPOSITING.md §2; skin ramp = the canonical AB-002 swatch>,
  view         = "side",
  size         = <ART_BIBLE sizing.size_classes[ sizing.player_frame ]>,
  n_directions = 4,
  outline      = "selective outline",
  shading      = <§1.1 — the tool's mid-range member>,
  detail       = <§1.1 — the tool's mid-range member>,
  body_type    = "humanoid",
  proportions  = <set at the global wardrobe spike gate — JSON *string*, e.g.
                  '{"type": "preset", "name": "..."}'; a bare preset name is a rejected call>,
  mode         = "standard",
)
```

- `proportions` accepts a preset (`default`, `chibi`, `cartoon`, `stylized`, `realistic_male`,
  `realistic_female`, `heroic`) or custom ratios, and must be passed as a **JSON string**. **No
  doc in this tree fixes player body proportions, and none should** — it is a silhouette-identity
  decision (`ART_BIBLE.yaml` `readability.silhouette_first`) settled once for every humanoid
  asset, so it is made at the **global wardrobe spike gate** and not at a per-region exemplar
  gate. This doc pre-narrows nothing, deliberately.
- The base body ships one **canonical** skin ramp only. The remaining `style_skin_NN` swatches are
  palette remaps at import (`CHARACTER_COMPOSITING.md` §5) and cost **zero** generations — never
  generate a second base body for a skin tone.
- `climb` shows the character's back (`CHARACTER_COMPOSITING.md` §4.1). The 4-direction output
  includes a rear rotation; keep it as the climb reference rather than generating a second
  character.

### 2.2 Anchored parts — `cape`, `face`, `hair`, `head`, `shield`, `weapon`

**Six layers, not five** — `shield` is anchored exactly like `weapon` (`CHARACTER_COMPOSITING.md`
§2/§3.1: a rigid held shape, `idle` guard row required and `hit` braced optional, positioned by
`offhand_px`). It was missing from this list, which is how an operator working the recipe
generated no shield art at all for a slot carrying T1–T12 content. Which rows each layer authors,
which anchor positions it, and the `idle_00` fallback law are `CHARACTER_COMPOSITING.md` §3.1 and
§2 — read there, not here. This doc adds only the call and the one sidecar field the generator
cannot emit:

```
create_character_state(
  character_id     = <the QA-passed style_base_00 from §2.1>,
  edit_description = "<wearing | holding> <the part>",   # the part, and nothing else, changes
  use_color_palette_from_reference = true,
)
→ take the side-profile rotation, difference it against the base body's own matching
  rotation, and keep the changed pixels as the part-only layer.
```

**The scale gap is closed by never opening it (§0.1(4), issue #47).** `create_map_object` and
`create_1_direction_object` floor at a 32 px canvas the subject fills, so a hair or hat generated
that way arrives at whole-character scale rather than as a fraction of the player frame — and
nothing legal brings it back down (§5.2 step 1's crop relocates, it cannot rescale; downscaling is
barred twice by `ART_BIBLE.yaml` `no_sub_pixel` and `export_contract.forbidden`). **Ruled: anchored
parts do not use the object tools.** They are generated as edits of the approved base body — the
dressed-and-differenced route §2.3 considers and rejects *for animated parts*. Every reason in that
rejection is a frame-count reason (a full frame set per outfit, and no `jump`/`fall` base frames to
difference against); an anchored part authors **1–3 stills** (`CHARACTER_COMPOSITING.md` §3.1), so
none of them reaches this case. What the route buys:

- **Scale is the base body's by construction.** No floor, no gap, no crop-and-hope.
- **Registration is exact.** The part was drawn *on* the skeleton the anchor map is authored
  against — precisely what routing parts to Lane A would have lost.
- **Palette rides `use_color_palette_from_reference`**, so anchored parts are the one class that
  never carries §0.1(2)'s bootstrap palette risk.
- **`origin_px` falls out of the difference.** The changed-pixel bounding box's position *in the
  base frame* is the placement, so the sidecar value below is measured rather than eyeballed off a
  free-floating image.

### 2.2.0 ⚠ MEASURED: difference the ANCHOR REGION, not the whole sprite

The route above was measured at the wardrobe spike. Differencing the **whole sprite** fails —
`create_character_state` preserves identity, not pixels, so it re-renders the body and the
difference is a ghost of the whole character. Two hairstyles against a QA-passed base (2024 opaque
px, head band y[45..78]):

| Part | Changed px | Difference bbox | Below the head band |
|---|---|---|---|
| long braid | 1712 | y[47..134] | 1057 = **62%** |
| short crop | 1510 | y[47..134] | 692 = **46%** |

A part-only layer changes **zero** px below the head. The short crop settles it: a cropped haircut
cannot reach the feet, so what changed down there is not the part.

**Ruled: intersect the difference with the part's own anchor region** — `head_px` for `face`/
`hair`/`head`, `torso_px` for `cape`, `offhand_px` for `shield`, `grip_px` for `weapon` (§4 there).
The contamination is entirely body re-render and entirely outside that region, so it drops out.
Verified on the same two failures: clipping to the head band yielded 655 px of genuine hair that
composited correctly and survived the facing flip.

```
create_character_state(...) -> difference against the base's matching rotation
                            -> INTERSECT with the part's anchor region     <- the added step
                            -> crop to that region's bbox; its position in the base frame is origin_px
```

Scale, palette and `origin_px` still come free. **Pixel-exact registration does not** — the variant's
head may sit a pixel or two off, so verify the composite rather than assume it.

**Cost: ~24 generations per call**, ~10x a whole `v3` character. Against `CHARACTER_COMPOSITING.md`
§9's 56 anchored parts that is ~1,344 generations, so route through
`ROLE_ART_QUARTERMASTER.md` first. **Lane A** (author the part *on* the exported base frames) stays
the fallback: free, and exact by construction.

#### 2.2.1 The candidate-grid economy — silhouette exploration, not shippable parts

`create_1_direction_object` returns a **grid of candidates in one call**, and the count is set by
the *effective* size — smaller size, more candidates. That makes it the cheapest way to explore a
variant family's **silhouettes** (the hair, hat and weapon counts in `CHARACTER_COMPOSITING.md`
§9): which shapes read at all, before spending a `create_character_state` call on each.

**Its returns are references, never shipped parts.** It carries §2.2's 32 px floor, and §0.1(4)
rules that floor out for anchored parts — so a candidate is an authoring reference for the
`edit_description` of §2.2's call, or a Lane A pixel reference, and nothing else reaches an atlas.
Two facts govern the call, and they conflict:

- `size` and `style_images` are **mutually exclusive**. Passing both is a rejected call.
- When `style_images` is present it sets the output size — so the *reference's* dimensions decide
  the candidate count, not your intent.

So there are two recipes, not one, and the first cannot carry palette:

```
# Bootstrap — no approved sibling exists yet. Maximum candidates, zero style control.
create_1_direction_object(
  description       = <§1.2 template + part-only clause>,
  item_descriptions = [<one per candidate, length <= the count derived from size>],
  view              = "sidescroller",        # NOT "side" — this tool's enum differs (§1.1)
  size              = <small enough for the candidate count you want>,
)

# Follow-on — carries palette from an approved sibling. Candidate count follows the reference.
create_1_direction_object(
  description       = <§1.2 template + part-only clause>,
  item_descriptions = [<one per candidate>],
  view              = "sidescroller",
  style_images      = [<QA-passed sibling part — its size sets the grid; a large
                        reference collapses the grid toward a single candidate>],
)
→ get_object(object_id)                            # candidates land in `review` status
→ select_object_frames(object_id, indices=[...])   # each kept index becomes its own object
→ dismiss_review(object_id)                        # if none are worth keeping
```

- **This tool accepts no `outline`, `shading`, `detail` or `text_guidance_scale`.** `style_images`
  is its sole style control — which makes a QA-passed sibling mandatory for any part that must
  match, not optional. The bootstrap recipe has no style enforcement whatsoever and leans entirely
  on QA.
- It is priced at the surface's high end regardless of how many candidates come back, so a call
  that yields many and a call that yields one cost the same. Route the spend through
  `ROLE_ART_QUARTERMASTER.md` first — and note its rubric tiers "small objects" cheaply, which
  this tool is not; that row is corrected from a measured balance delta on first use.
- §2.2's scale rule applies here too — same floor, same consequence: exploration output, not a
  part. Route the shipped part through §2.2's `create_character_state` call.

### 2.3 Animated parts — `body`, `legs`, `boots`, `gloves` → Lane C

(`base` is **not** in this set — it is generated by §2.1.)

**No PixelLab primitive animates a part-only layer against an external skeleton.**
`animate_character` requires a `character_id` from `create_character`; a transparent shirt with no
body is not a character. `CHARACTER_COMPOSITING.md` §9's "pose-guided per-frame generation" names
an outcome no single parameter provides. This covers the great majority of the player frame budget
in that doc's §9 table, so it is not papered over with a plausible-looking call.

**Ruled: Lane C.** It is the only primitive in the verified surface that takes a
part-only layer without a `character_id` — Lanes A and B both require a whole character. It is
untested by definition; the **global wardrobe spike is where it gets tested**, and its failure
mode is a fallback to a static part, not a blocked batch. The three lanes as considered:

- **Lane C — keyframe interpolation (chosen).** `animate_character` and `animate_object` accept
  `custom_start_frame_base64` + `end_frame_base64` in `v3` mode and animate *between* the supplied
  poses. That is pose-guided generation in the literal sense and is the closest primitive in the
  surface. Whether alignment survives is what the spike measures.
- **Lane A — self-generate.** Author the animated equip parts per `ROLE_ART_QUARTERMASTER.md`'s
  Lane A contract, using the base body's frames as the pose guide. Zero PixelLab generations;
  carries `placeholder: true`. Retained as the budget-Red fallback, not the primary lane.
- **Lane B — dressed-and-differenced.** `create_character_state(character_id=<base body>,
  edit_description="wearing <the outfit>", use_color_palette_from_reference=true)` preserves the
  base body's identity and palette across rotations; animate that, then extract the part layer by
  differencing against the base body's matching frames. Rejected: it costs a full frame set per
  outfit and has no answer for `jump`/`fall`, whose base frames come from a *different* character
  (§3.2.1) and so cannot be differenced the same way. Both reasons are **frame-count** reasons and
  neither reaches a 1–3-still anchored part, which is exactly why §2.2 runs on this same mechanism
  and owns the differencing step this lane once had nowhere to put.

The alignment invariant is unchanged and non-negotiable: layer N frame `walk_03`
must overdraw layer M frame `walk_03` with **zero offset math** (`CHARACTER_COMPOSITING.md` §1). A
part that cannot hold the base body's pose at a given frame is an invalid part.

---

## 3. Part 2 — Frame-by-frame animation

Spritesheets are never hand-laid. Frames ride the character's fixed skeleton via
`animate_character`, which is what prevents the shimmer and inter-frame morph that free per-frame
generation produces. States and counts are `ANIMATION_STATES.md` §5's player row and
`ART_BIBLE.yaml` `animation.frame_budgets`; fps and hit-frame are `ANIMATION_TIMING.md`'s; atlas
packing is `SPRITESHEET_SPEC.md`'s. None of those numbers are restated here.

### 3.0 Before you send: owner review, and verify the template ⚠

**Owner directive: "if you want before you send any pixellab prompt send m before you send to
pixellab."** Every call goes to the owner for review before it is sent — the prompt text, the mode,
the frame count and the anchor frames. This costs nothing and it is the cheapest gate in the pass:
a rejected call is free, a rejected generation is not.

**And verify what a template actually animates before anchoring on it.** A template id reads like a
description and is not one. `pushing` sounds like the two-armed forward thrust a cast needs; what it
animates is a **deep forward lunge shoving a heavy object** — legs in a wide split, torso leaning
hard forward, both arms already extended in every frame with no coil to anchor against. Anchoring a
standing cast on it would have produced a character crawling forward. `fireball`, for the same
state, animates an **upright** charge-and-release with the feet planted, which is the shape wanted.

Both cost 1 generation. So: pull the candidate template, **look at its frames**, and only then pick
the anchor. Choosing off the name is guessing with extra steps.

### 3.1 The call

```
animate_character(
  character_id       = <from §2.1>,
  animation_name     = <one of the 12 ANIMATION_STATES.md §1 tokens — exact, never a synonym>,
  action_description = <movement/pose only, e.g. "walking"; no locations, no objects>,
  mode               = "v3",                  # REQUIRED — see §3.2
  directions         = [<the side-profile cardinal from §3.3's one-frame probe>],
  frame_count        = <§3.2 — computed against ART_BIBLE animation.frame_budgets>,
  keep_first_frame   = false,                 # v3 only; load-bearing, see below
)
```

- **`keep_first_frame: false` on every v3 call.** It defaults to `true`, which stores the input
  reference frame *in addition* to the generated ones. That is not just a count problem: the extra
  frame lands at index 0 and **shifts every subsequent index by one**, so the `hit_frame` recorded
  per `ANIMATION_TIMING.md` §3 points one frame late and the strike image desyncs from the damage
  signal (`CHARACTER_COMPOSITING.md` §4's `grip_pose` law). It also breaks
  `SPRITESHEET_SPEC.md` §2.2's column-index-equals-frame-index invariant. The parameter is
  **rejected** by `template` and `pro` modes, which manage frame storage themselves.
- `animation_name` must be the exact state token (`ANIMATION_STATES.md` §6 — "never an
  abbreviation or synonym"; `SPRITESHEET_SPEC.md` §7.2 requires the manifest's `states` keys to
  match). **No validator check covers this** — `docs/VALIDATION.md` check 6 validates a content
  file's `animation_states` field, not a clip name, and does not cover the player at all. It is a
  QA-gate responsibility.
- `action_description` carries movement only, per the tool's own contract. The style spine (§1.2)
  lives on `create_character`; re-injecting it here does nothing.
- **`mode` — `v3` is the default (owner directive: "more accurate and what I desire"), and two
  measured facts must be actively managed when using it.**

  1. **Cost is canvas-scaled, not flat.** `v3` bills `ceil(w*h*frames/65536)` per direction;
     template bills **1 per direction, flat**. At the AB-005 player frame: template **1** against
     `v3`'s **4** (4-frame idle) and **6** (6-frame walk). The gap widens with every size class
     above the player, so price a bulk run before opening it.
  2. **`action_description` must never stay vague, and must never name the EFFECT.** "walking"
     produced foot separations of 8, 9, **40**, 4, 8, 10 px — not a gait. Describe the *cycle*:
     which limbs alternate, what the weight does, what stays level, and that it ends where it
     began. And describe the **gesture, never the magic**: a `cast` briefed with "gather glowing
     energy" and "release the spell" came back with spiky FX bursts drawn around the character and
     168 source colours against a clean clip's 52. Projectiles and fx are **separate per-skill
     assets** (`ART_GENERATION_RUNBOOK.md` §4 -> `SKILL_ANIMATION.md`); a character clip is body
     movement only. Brief it as "both arms push forward to full extension, palms out" and the
     effect stays out of the frame.

  **Template mode is the reference source, not a rival.** Its clips ride an authored skeleton, so
  the cheapest way to get a real gait is: generate the template (1 generation), take its widest
  contact pose, and use that frame as `v3`'s interpolation anchor (§3.1.1). Template gait, `v3`
  fidelity. Several ids publish their frame count in the identifier (`walking-8-frames`,
  `cross-punch`, `lead-jab`, …); the rest do not, so check the stored count against the budget on
  arrival. **Never trust an unpublished count** — three of the five templates sampled at the
  spike came back outside their state's budget: `walking-2` -> 4 against `walk` [6,8],
  `lead-jab` -> 3 and `falling-back-death` -> 7 against `attack`/`die` [4,6]. As a *clip* each
  is an automatic reject; as a **pose source** the count is irrelevant, which is why §3.1.0
  separates the two uses — `lead-jab` was illegal as a clip and still supplied the stance that
  made `attack` work. `ai_freedom: 0` keeps the template pose rigid; template-only, ignored
  in `v3`.

### 3.1.0 The one rule that decides whether a v3 clip works: ANCHOR THE POSE

Measured across every clip the wardrobe spike generated: **`v3` follows a pose anchor reliably and
a limb description unreliably.** Same character, same mode, same budget — the difference is whether
the shape came from an image or from words.

| Clip | Shape came from | Result |
|---|---|---|
| `walk` | a template's contact pose, as `custom_start_frame_url` | two stride peaks, closed loop |
| `attack` | the neutral rotation, as start **and** end | clean jab, returns to guard |
| `idle` | the neutral rotation, as start **and** end | feet dead still, zero drift |
| `walk` (earlier) | the words "walking" | feet never separated more than 9 px |
| `cast` | the words "both arms push forward, palms out" | a crouch. Three times. |

So the recipe is not "write a better description" — that was tried to the runbook's retry ceiling and
failed on the same state three times. It is:

1. Generate the nearest **template** (1 generation, flat) purely to obtain a pose.
2. Pick the frame that holds the pose the state needs — the widest contact for a walk, the full
   extension for a strike.
3. Feed that frame to `v3` as `custom_start_frame_url` (and as `end_frame_url` too when the clip
   must close), and let the description carry only *style and intent*, never the limb geometry.

**A template is a pose source, not a candidate clip.** It does not matter that its frame count is
illegal (`lead-jab` returns 3 against `attack`'s [4,6]) or that its drawing carries effects the
brief forbids — neither survives into the interpolated output, because only the pose is used.
Deleting a template because its *rendering* is wrong throws away the one thing it was for.

**The anchors must BRACKET the action, not sit at one end of it.** This is where `start = end`
stops being free. It guarantees the clip closes and the legs cannot jump — but it also means the
model is told *where the action begins and finishes* and nothing about its middle, so the peak is
invented. Measured on `cast`, anchored `start = end = fireball`'s upright ready pose:

| | result |
|---|---|
| legs f0 vs f7 | `(106,111)` = `(106,111)` — identical, no jump |
| upright | height 114-121, steady — no crouch, no lunge |
| FX | 65 source colours (an FX-laden attempt was 168) |
| loop seam | 0.94x |
| **forward thrust** | **-3,-3,-7,-12,-16,-13,-8,+1 — never extends forward** |

Everything the anchors constrained came out right; the one thing they did not — the release —
came out as arms thrown sideways. So:

- **Loop states** (`idle`, `walk`, `climb`): `start = end`, and the *pose itself* is the whole
  content. Nothing is left to invent. This works.
- **A strike whose shape lives in the middle** (`attack`): `start = end` works **only** because a
  jab's extension is the trivially obvious interpolation between two guard poses.
- **An action with a distinctive release** (`cast`): `start = end` is not enough. Anchor
  `start = the ready pose, end = the template's actual release frame`. The clip then ends extended
  rather than closed — legal for a one-shot followed by `idle`, and the price of a real release.

**The anchor must carry EVERY invariant the clip must keep, not one of them.** Measured on `walk`
twice, failing in opposite directions: anchored on a template contact pose (stride, arms down) the
cycle strode 53 px but entered arms-down and popped against `idle`'s guard; re-anchored on the
guard *standing* stance the entry matched (w50 vs idle w54) but the stride collapsed to 8 px — the
tiptoe shuffle again, through the front door. Each anchor carried one invariant and the model
dropped the other. A state with two invariants (gait + guard) needs an anchor pose showing
**both**, and when no template holds that pose, author it via the §3.2.1 pose route and anchor on
that.

**Rule of thumb: if you cannot name the peak pose, you have not anchored the action — you have
anchored its punctuation.**

**For a gait, the anchor is the stride, never the neutral stance.** Measured twice: `walk`
anchored on standing-guard shuffled (8 px stride); the crawl variant anchored on neutral all-fours
inchwormed — body length pulsed 123→145→118 px as the model invented a kneel-then-lunge between the
identical endpoints. Both were cured the same way: author the mid-stride pose (§3.2.1) carrying the
gait's geometry — stride length, back line, guard — and anchor `start = end` on *that*. The cycle
then breathes around the stride instead of collapsing to, or lurching from, a standstill.

#### The two-half method — three pinned poses from two anchor slots

`animate_character` gives **two** anchor slots and an action needs **three** poses pinned: where it
starts, where it peaks, where it ends. Every failure in this section came from that shortfall. The
resolution is to generate the action as two calls and concatenate them:

```
call A   start = home pose   ->  end = peak pose    (frame_count/2)
call B   start = peak pose   ->  end = home pose    (frame_count/2)
concatenate A + B            ->  every keyframe is a real image, nothing invented
```

The clip then opens and closes on the **home pose** — one shared upright stance every state returns
to — so the state machine's cut between any two clips lands on identical pixels. That is how
transitions are bought in this tree: **there are no transition clips and there cannot be**, because
`ANIMATION_STATES.md` §1 fixes twelve tokens and forbids a thirteenth. Smooth state changes come
from a shared home pose, not from extra animation.

Two constraints before reaching for it:

- **v3's `frame_count` minimum is 4**, so two halves cost at least 8 frames. That fits `cast`
  ([4,8]) exactly and **overruns `attack` ([4,6])** — trim the two lowest-information frames after
  concatenating, or widen the budget by amendment.
- **Not every action needs it.** A jab's extension is the obvious interpolation between two guard
  poses, so `attack` reached a 46 px peak from a single `start = end = home` call. Spend the second
  call only where the peak is a pose the model would not otherwise find — a two-handed forward
  release being the measured example.

Exceptions that must NOT close on the home pose: `die` (ends dead), `jump`/`fall` (held poses whose
duration is a physics clock), and `hit` (a flinch, not a return).

**Corollary — anchor on the ACTION'S OWN stance, not on the neutral rotation.** For a one-shot
that must close, `start = end` is right (§3.1.1 rule 4) but *which* pose decides whether it works.
The neutral idle rotation produced a punch v3 had to invent around; the same call anchored on the
`lead-jab` template's own **stance frame** produced, measured on 6 frames:

| | result |
|---|---|
| feet at f0 vs f5 | `(109,115)` vs `(109,115)` — **pixel-identical**, no leg jump |
| forward reach | 0, -6, -7, **46**, -1, 0 — chamber, snap, retract |
| peak | **f3**, which is `ceil(0.6*6)-1` — no `hit_frame` override needed |
| loop seam | **0.47x** the interior mean |

The stance frame carries the legs, the weight and the guard the action starts from, so the model
interpolates *only the strike*. The neutral rotation carries none of that and leaves the whole
action to be invented. **Harvest the stance from the same template you harvest the extension from.**

**This is also how a specific look is honoured without naming an IP.** `identity.anti_goals` bars
cloning any existing IP and §1.2.1 makes a franchise name a rejected call before it is sent — but a
requested *look* is nearly always a requested *pose*, and poses have generic template names. A
two-handed charge-and-release beam is `pushing`; a straight punch is `lead-jab`. Anchor the pose,
describe nothing but style, and the reference never reaches the prompt.

### 3.1.1 Two motion checks nothing else in the tree performs ⚠

`tools/art_check.py` reads a sheet's *pixels* — palette, grid, frame count, registration, anchor.
It cannot see whether the frames form a **cycle**, and neither can
`ART_GENERATION_RUNBOOK.md` §5's checklist, which asks whether the required states are *present*,
not whether they animate. A clip can pass every existing gate and still be unusable. Both defects
below were found at the spike, on clips that passed `art_check` completely, and both are cheap to
measure from the exported frames:

**1. The loop seam.** For the three Loop states (`idle`, `walk`, `climb` —
`ANIMATION_STATES.md` §1.1), compare the pixel delta from the last frame back to frame 0 against
the mean delta of the interior steps. `v3` generates a sequence *forward from the reference pose*
and nothing constrains it to close, so it usually does not:

| Clip | seam / interior-mean | reads as |
|---|---|---|
| `v3`, 8-frame walk | **1.27x** | a visible pop every cycle |
| template `walking-8-frames` | 1.04x | closes |

Target roughly **<= 1.1x**. `v3`'s fix is its own interpolation mode — pass the same frame as both
`custom_start_frame_url` and `end_frame_url` and the motion must return to its origin. (Use the
`_url` forms, not `_base64`: the tool's contract warns that inline base64 is often truncated by MCP
clients at these canvas sizes, which corrupts the image silently.)

**2. Stride peaks — does the walk actually walk.** Measure the horizontal span of each frame's
bottom-most opaque row (the feet). A real 8-frame walk oscillates through **two** contact poses and
two passing poses, so the span sequence has **two clear maxima**. Measured at the spike:

| Clip | feet span per frame | peaks |
|---|---|---|
| `v3` "walking" | 9, 9, 5, 6, 7, 7, 3, 9 | **none** — the feet never separate |
| `v3`, gait described in detail | 9, 9, 5, 6, 7, 7, 3, 9 | **none** |
| template `walking-8-frames` | 8, 8, 6, **35**, 5, 6, 14, 14 | one, irregular |

A clip with no peak reads as shuffling or tiptoeing regardless of how good each individual frame
looks — which is the failure a static QA screenshot is structurally unable to catch, and the whole
reason this section exists. **A `walk` with fewer than two stride peaks is a reject.**

**3. `hit_frame` is MEASURED from the clip, not assumed from the formula.** For `attack`/`cast`,
measure each frame's **forward** extension — how far the sprite reaches past its own torso in the
facing direction — and write the peak frame into the manifest's `hit_frame`
(`SPRITESHEET_SPEC.md` §7.1). `ANIMATION_TIMING.md` §3.1's `ceil(0.6*n)-1` is an authoring
*default*, explicitly overridable, and it does not describe how generated punches actually land:

| Clip | forward reach per frame | peak | formula default |
|---|---|---|---|
| template `cross-punch` | 9, 11, 13, 21, 16, **22** | f5 | f3 |
| template `lead-jab` | 0, -7, **7** | f2 | f1 |
| a `v3` custom attack | 4, 15, 21, 13, 13, **24** | f5 | f3 |

All three peak late. Taking the default on faith fires the damage signal two frames before the fist
arrives, breaking `CHARACTER_COMPOSITING.md` §4's `grip_pose` law — the strike image and the damage
signal must land on the same frame. **Measure forward extension, not total width**: a guard pose
with both arms spread is wider than a single arm punching, so a width metric picks the wrong frame.
It did exactly that here and reported a false pass.

**4. One-shots that precede idle must close too.** `attack` and `cast` are followed by `idle`, so
they return to the guard pose or they snap — same interpolation fix as a loop, anchored on the
neutral rotation. `die` and `hit` are the exceptions: they must **not** return to standing.

Templates are **1 generation flat**, so sampling several gait templates and measuring them is the
cheapest way to find one that strides; the winner can then seed `v3`'s interpolation if `v3` output
is wanted for fidelity.

### 3.2 Frame count, and the `pro`-mode precondition ⚠

**`frame_count` is honored in `v3` mode only.** In `pro` mode it is *ignored* and replaced by a
constant derived from character size; in `template` mode the template's own count applies. So:

> **`pro` mode is forbidden for any entity carrying a locked frame budget** — which is every
> player and monster asset in the tree. It silently returns a size-derived frame count that no
> `ART_BIBLE.yaml` `animation.frame_budgets` range can accommodate, and nothing downstream catches
> it: `ART_GENERATION_RUNBOOK.md` §5's QA lines do not check frame count, and
> `SPRITESHEET_SPEC.md` confirms `docs/VALIDATION.md` has no atlas-manifest check. This constraint overrides `ROLE_ART_QUARTERMASTER.md`'s quality ladder, whose retry rule
> escalates *toward* `pro` after a QA rejection.

Within `v3`, the reachable counts are not free choice. The rule, computed at call time rather than
tabulated here (the budgets are locked values this doc must not fork):

```
reachable(state) = ART_BIBLE.animation.frame_budgets[state]  ∩  { even integers 4..16 }
```

Applying it to `ANIMATION_STATES.md` §5's player row yields three states whose intersection is
**empty** — `jump`, `fall`, and `hit` cannot be generated by `animate_character` at all. Two other
states admit exactly one legal value, pinning them to one end of a locked range — which is
**acceptable**: a range exists to bound choice, and a bound of one is a bound. The remaining four
are unconstrained within their budget.

#### 3.2.1 `jump` / `fall` — held poses, not clips

`ANIMATION_STATES.md` §1.1 already states that at these states' locked budget "play through once"
and "hold a pose" are functionally the same thing, and `ANIMATION_TIMING.md` §1 blesses the
single-frame case explicitly. A held pose is a **still**, so the correct primitive is not
`animate_character`:

```
create_character_state(
  character_id     = <base body>,
  edit_description = "<the jump rise pose | the descent pose>",
  use_color_palette_from_reference = true,
  seed             = <recorded, §5.2 step 7 — this is how a reject re-rolls deterministically>,
)
```

…then take the side-facing rotation as the state's frame. **Write the pose, not the verb.** The
spike's usable poses each name where every limb goes and what is off the ground — "airborne with
both feet well clear of the ground, knees bent and drawn up toward the chest, shins tucked back,
both arms swept upward past the shoulders" produced a jump on the first attempt; a bare "jumping"
is the same vague-description failure §3.1.0 measures for clips.

**Anything the pose is described as touching gets DRAWN.** A climb pose briefed as "hanging from a
vertical rope" came back with the rope rendered into the sprite, and the rope is map art
(`ART_BIBLE.yaml` `interactables.rope`), not character art. It cannot be removed by connected-
component analysis either — the hands grip it, so it is one component with the body. It came out
geometrically instead: rows whose opaque run is <= 7 px are rope-only and are cleared, which
strips the line above the hands and below the feet and leaves the few gripped pixels reading as
closed fingers. Budget the clean-up step, or brief the pose without naming the prop.

Two consequences the operator must carry, neither resolved:

- It collapses a locked range to its low end — the same acceptable pinning as the states above,
  not a de-facto narrowing.
- The frames come from a **different `character_id`**, so `CHARACTER_COMPOSITING.md` §1's
  zero-offset invariant is not guaranteed at these frames — `create_character_state` preserves
  *identity*, which is not pixel-exact skeleton alignment. The anchor map therefore has two
  authoring passes against two different entities (§3.4).

#### 3.2.2 `hit` — authored at its floor

`hit`'s budget maximum sits below `frame_count`'s floor, and is odd besides. Unlike jump/fall it is
a real flinch clip, not a held pose. Generating outside a locked `ART_BIBLE.yaml` budget is not
authorized by any doc, and trimming a generated clip back into range costs a beat of the motion
read. **Ruled:** the budget is unchanged and `hit` is authored at its **floor**,
not trimmed down from a longer generated clip. That count is outside `animate_character`'s
reachable set like `jump`/`fall`, so it is authored through §3.2.1's pose route rather than as a
generated clip — the flinch is posed, and the motion read comes from `ANIMATION_TIMING.md`'s
timing rather than from extra frames.

### 3.3 One facing

`CHARACTER_COMPOSITING.md` §1 fixes facing as a horizontal flip of the whole stack, never
per-layer, with anchors mirroring by that doc's own formula. Anchors are **pixel indices** in
`[0, cw-1]` and the mirror is `cw - 1 - x` (`SPRITESHEET_SPEC.md` §5's
*pivot* is a boundary coordinate, a different quantity that happens to share a formula shape).
That doc read `cw - x` until issue #47; the two were reconciled by flipping a real sprite and
measuring where a known column landed, not by arguing about 0-indexing, and `cw - 1 - x` won.
Exactly one profile facing is generated and
the engine mirrors it. `animate_character` in `v3` mode defaults to a single non-side rotation, so
`directions` is always passed explicitly. **Which cardinal corresponds to the side profile under
`view: "side"` is established by a mandatory one-frame probe before the first batch**, never
assumed — a wrong cardinal generates a full state set in the wrong rotation without erroring,
which is the most expensive failure in this library.

**PROBE RESULT — the side-profile cardinal is `east`, and its mirror is `west`.** Measured at the
compositing spike, not assumed, and obtained for **zero extra generations**: `create_character`
returns its rotations already named, so the four were measured directly instead of spending a probe
frame. Opaque bounding boxes at the old 32 px frame came back `south` 12x28, `east` **8x29**,
`north` 12x28, `west` **8x29** — the two profiles are the narrow pair, and `east` mirrored against
`west` agrees on 2284/2304 px (99.1%), so they are one profile generated as a near-mirrored pair.
Confirmed a second time on the first `animate_character` v3 call, which is what this section
actually asks the probe to establish. **`east` is the authored facing**; `north` is the rear
rotation §2.1 keeps as the `climb` reference. Re-run the measurement if the tool surface changes;
do not re-derive it from the name.

### 3.4 Generation order

Per `CHARACTER_COMPOSITING.md` §9, and it is an order, not a preference. The anchor map is the
hinge: it records, **per state per frame**, where each anchored layer attaches — so it cannot be
authored until the frames exist, and `create_character` alone returns only static rotations.

1. `create_character` → `style_base_00` (§2.1) → QA.
2. `animate_character` (§3.1) for every state whose count is reachable in `v3` (§3.2).
3. `create_character_state` (§3.2.1) for `jump` / `fall`, and for `hit` (§3.2.2).
4. **Now** author the anchor map by inspecting the frames from steps 2–3
   (`CHARACTER_COMPOSITING.md` §4) — a few dozen coordinate pairs, zero generated art, two source
   entities. Its arity comes from the frames actually generated, **not** from that doc's §4
   example, whose per-state counts §3.2's reachable set cannot produce.
5. Anchored parts (§2.2) — `create_character_state` edits of the approved base body, differenced;
   never the object tools, whose 32 px floor §0.1(4) rules out.
6. Animated equip parts (§2.3) via Lane C, proven at the wardrobe spike.
7. Pack to atlases per `SPRITESHEET_SPEC.md` §2. That contract is complete; this doc adds nothing.

Monsters, NPCs and bosses are **not** composited — they are single entities, generated per §4.6 and
animated with the same §3.1 call against their own required state set (`ANIMATION_STATES.md` §5).

---

## 4. Part 3 — Environment

AB-001 splits the environment in two, and the split decides the tool.

### 4.1 BUILT structures → seamless tileset

Towns, interiors, dungeon brickwork, platform props — everything AB-001 leaves on the tile grid.

```
create_sidescroller_tileset(
  lower_description      = <the platform/center material>,
  transition_description = <the surface/top layer>,
  transition_size        = <the tool's none | light | heavy steps>,
  tile_size              = {"width":  <ART_BIBLE environment.tile_grid_px>,
                            "height": <ART_BIBLE environment.tile_grid_px>},
  outline                = "selective outline",
  shading                = <§1.1 — one step flatter than the characters'>,
  detail                 = <§1.1 — one step flatter; this tool's enum spelling differs>,
  base_tile_id           = <the previous QA-passed tileset's base tile id, when chaining>,
  seed                   = <recorded per §5.2 step 7>,
)
```

- Purpose-built for the job: side-view, transparent background, flat platform surfaces, seamless —
  satisfying `ART_BIBLE.yaml` `environment.seamless` for exactly the category AB-001 leaves
  seamless.
- The two material descriptions are sourced from
  `ART_BIBLE.yaml` `environment.biome_identity[<region>].motif`, cited per region.
- **Chain within a region.** Generate the region's first tileset, read its base tile id from
  `get_sidescroller_tileset`, then pass it as `base_tile_id` on the next. This is the mechanism
  holding a region's look together across tilesets, and it partially compensates for §0.1(2)'s
  missing palette lock.
- `detail` here must not silently exceed what characters get — `ART_BIBLE.yaml`
  `readability.contrast` requires characters to read *above* tiles, so a maximum-detail background
  under a medium-detail character inverts the rule. The gate sets both together.

### 4.2 ORGANIC ground → hand-painted terrain chunks, NOT tiles

AB-001 is explicit: organic ground is **not** built from seamless tiles. It is hand-painted
`terrain_chunk` art snapped to `foothold` segments of arbitrary angle (`MAP_TRAVERSAL.md`, which
also keeps the tile grid as the measurement lens). Generating a chunk as a tileset would contradict
a landed amendment.

```
create_map_object(
  description = <§1.2 template; subject = a ground chunk reading as a continuous slope/ledge;
                 motif = ART_BIBLE environment.biome_identity[<region>].motif>,
  view        = "side",
  width  = <chunk span>, height = <chunk depth>,     # basic mode: up to the tool's 400 px cap
  outline     = "selective outline",
  shading     = <§1.1 — the tool's mid-range member>,
  detail      = <§1.1 — the tool's mid-range member>,
)
```

QA is `ART_GENERATION_RUNBOOK.md` §5 line 4 — the chunk must snap to its briefed foothold segment
with no visible seam or floating edge. Chunks generate **first** in a region (that runbook's §3
order), because every other class's ground-relative framing is judged against them.

⚠ **MEASURED AT THE SPIKE: this call does not produce a spanning ground chunk.** Two attempts at
128x48, the second with a prompt explicitly demanding a slab "filling the entire frame edge to
edge":

| Attempt | Opaque coverage | Columns occupied |
|---|---|---|
| 1 — "continuous gentle terrace" | 7.2% | 41..91 of 128 |
| 2 — "filling the entire frame edge to edge" | **0.5%** | 59..64 of 128 |

The prompt correction made it **worse**, which is the signature of a tool doing what it was built
to do rather than misunderstanding the brief: `create_map_object`'s own contract is a *discrete
object on a transparent background* ("wooden barrel", "stone fountain"). It centres a subject and
leaves margin. It has no notion of a span that must reach its own edges, and no parameter asks for
one. Two attempts is `ART_GENERATION_RUNBOOK.md` §6's ceiling, so this is a recipe question, not a
prompt-tuning one.

**Not ruled here** — the replacement route is an open choice with real consequences, and it is
recorded rather than guessed: (a) `create_sidescroller_tileset` is purpose-built for side-view
platform ground and seamless spans, but AB-001 rules organic ground is *not* tile-built, so using
it needs an amendment; (b) Lane A authoring, which is free and exact but hand-made; (c) generate
chunks as small *props* well inside the canvas and compose the span in-engine, which is what §4.4
already does for parallax bands. §4.3's set-pieces are unaffected — a barrel or a portal **is** a
discrete centred object, which is exactly what this tool makes well.

### 4.3 Static set-pieces

Buildings, portals, NPC stalls, ropes, ladders, reactors — `create_map_object` at `view: "side"`,
same spine. Behavior-carrying set-pieces take their visual tell from `ART_BIBLE.yaml`
`interactables`, cited by key.

### 4.4 Parallax layers

`ART_BIBLE.yaml` `environment.depth_layers` orders the bands and states the treatment. Generate
each band as its own `create_map_object` at `view: "side"`, and apply the desaturation/darkening as
a post-pass against the ramp — it is a palette operation, and per §0.1(2) no parameter performs it.

**Horizontal looping is not a generation problem.** `create_map_object` caps below the render width
in `ART_BIBLE.yaml` `pixel.resolution_policy`, and nothing in its contract makes output seamless —
that guarantee lives only on the tileset tools. Ruled: bands are **composited and
mirrored in-engine**, which is free and exact. A tiling post-pass was rejected — it would need a
seam-repair step nothing owns. Generate the band; do not chase a seamless one.

### 4.5 Style matching against an existing scene

`create_map_object` accepts a `background_image` plus an `inpainting` config (`oval` / `rectangle`
/ `mask`; mask convention **white = generate, black = preserve**). When a prop must sit inside an
already-approved scene, this matches its art style and auto-detects dimensions — the fourth palette
lever in §0.1(2)'s table. **This mode caps at 192×192**, well below basic mode's ceiling. It needs
an approved scene first, so it is a second-and-later-prop tool.

### 4.6 Monsters, NPCs, bosses

`create_character` per §2.1's shape, with:

- `size` = the entity's `ART_BIBLE.yaml` `sizing.size_classes` value;
- `body_type: "quadruped"` + `template` (`bear`/`cat`/`dog`/`horse`/`lion`) for four-legged mobs —
  humanoid `proportions` are ignored for these;
- the required state set from `ANIMATION_STATES.md` §5 driving §3.1's calls, including `telegraph`
  for elites/bosses and `phase_shift` for bosses;
- §3.2's `pro`-mode prohibition applies in full — bosses are exactly the tier
  `ROLE_ART_QUARTERMASTER.md`'s rubric routes toward `pro`, and exactly the tier whose frame
  budgets `pro` would violate;
- `telegraph` / `phase_shift` / `spawn` frame budgets are **canon** — the owner blessed them
  unchanged as `ART_BIBLE.yaml` amendment **AB-003**, and `ANIMATION_STATES.md` §2.2 restates them
  as blessed. `ART_GENERATION_RUNBOOK.md` §5's hold on those three states is lifted; batch-generate
  them like any other state.

---

## 5. Part 4 — Clean-pixel & export directives

### 5.1 What is already law (cited, not restated)

- **Prompt-side enforcement**: `ART_BIBLE.yaml` `pixellab_defaults.style_prompt_core`, reused
  verbatim per call (§1.2). Its companion `negatives` has no parameter to occupy — §0.1(3).
- **Import settings**: `ART_BIBLE.yaml` `export_contract.godot_import`, bound to a concrete named
  Godot preset by `SPRITESHEET_SPEC.md` §8.
- **Hard prohibitions**: `ART_BIBLE.yaml` `export_contract.forbidden`.
- **Atlas / naming / pivot**: `ART_BIBLE.yaml` `export_contract.atlas`, `frame_naming` and
  `pivot_export`, made concrete by `SPRITESHEET_SPEC.md` §2–§7.
- **QA gate and rejection loop**: `ART_GENERATION_RUNBOOK.md` §5, including its two-attempt bound
  before escalation.

### 5.2 What the export contract does **not** state — steps this library adds

Each exists because of a verified property of the generator. Nothing below overrides §5.1.

1. **Crop to content box and register EVERY FRAME on its own feet-center.** PixelLab returns a
   canvas larger than the requested character size (§0.1(4)). Every frame is cropped to its
   `SPRITESHEET_SPEC.md` §4 content box and positioned so the feet-contact line sits on §5's pivot
   row for that `size_class`. Cropping to the *sprite's* bounding box instead is the classic
   failure — it makes the character bob between states, the float/sink that `ART_BIBLE.yaml`
   `sizing.pivot`'s HARD-RULE comment exists to prevent.

   **Per-frame, not per-clip — measured.** It is tempting to compute one crop window from a
   reference frame and reuse it for the whole clip. That is wrong: `animate_character` v3 does not
   hold the feet line steady. The spike measured an `idle` whose four frames placed the feet at
   y=134, 134, 132, 132 on the raw canvas, and a `walk` drifting the same 2 px — so a shared window
   preserves the generator's drift as a visible bob. Register each frame independently.

   **Register on the feet, not on the bounding box centre.** The horizontal reference is the
   midpoint of the **bottom-most opaque row** — the literal reading of `pivot: feet-center`. The
   bbox centre shifts whenever an arm extends, a cape spreads or a weapon swings, which slides the
   whole body sideways mid-clip. After this step every frame's lowest opaque row is the content
   box's last row and its feet sit within a pixel of `cw/2`; `tools/art_check.py` check 5 is what
   proves it.
2. **Indexed palette remap — ONE palette per CHARACTER, not per clip.** Because no palette
   parameter exists (§0.1(2)), every accepted asset is remapped to `ART_BIBLE.yaml` `palette` ramps
   at import — the same build-step mechanism `CHARACTER_COMPOSITING.md` §5/§10 specifies for skin
   and hair swatches. A remap that cannot land on-ramp without visible damage is a **QA reject**,
   not a remap to force. Three things the spike measured about how to do it:

   - **Decide the mapping over every frame of every clip at once.** Deciding per clip lets the same
     surface land on different palette entries in different states, so the character changes colour
     when the state machine switches. Measured across five clips of one body: 20 colours in the
     union, 15 shared by all. (Different clips legitimately *use* different subsets — a raised arm
     exposes highlights a neutral pose does not — so the test is not "identical colour sets"; it is
     that one source colour always resolves to one target.)
   - **Restrict the targets to the asset's BRIEFED ramps — and to ONE ramp per surface.**
     `palette.usage_rules` is "1 dominant ramp + neutrals + <=1 accent per sprite", so a base body
     briefed as neutral undergarb on skin may reach neutrals and **one** skin ramp, nothing else.
     Two ways this goes wrong, both measured:
     *Too wide a family:* letting the whole bible in put a white shirt's blue-grey shading on
     `tide` (saturated cyan) and a **bald** character's scalp on `earth`, which renders as brown
     hair on a head that has none.
     *Too wide within a family:* allowing all five AB-002 skin ramps let the same body draw
     `#301a1c` (skin_04), `#9a5a4a` (skin_00) and `#bd7f55` (skin_03) at once — three skin tones
     competing on one character, which reads as the colour changing between states even though the
     mapping was shared. `CHARACTER_COMPOSITING.md` §5 already says it: the base body authors **one
     canonical skin ramp** and the other four are free remaps *of* it. Restricting to the canonical
     ramp took the whole character from 24 colours to **8** (one 4-step skin ramp plus neutrals),
     with 7 of the 8 shared by every clip.

   - **Match exposure to a reference frame before quantising.** A clip assembled from two `v3` calls
     arrives with the halves at different exposure: measured 71 vs 133 mean luminance across the
     join, which reads as a brightness pop mid-clip. Scaling each frame's luminance to the reference
     took the spread from **62 to 10** with no regeneration.

   Also cluster near-identical source colours before mapping, and gate low-saturation sources to
   the neutrals — `v3` regenerates every frame, so the same surface arrives 1-2 values different
   between frames and a plain nearest-RGB map turns that drift into a flicker.


3. **Frame reconciliation.** Confirm the stored frame count equals the authored `frame_count`
   **and that frame 0 is a generated frame, not the retained reference pose** — a retained
   reference shifts every index by one and desyncs `hit_frame` from `grip_pose` (§3.1). A
   count-only check catches the first failure and misses the second.
4. **Download before expiry.** `create_map_object` results **auto-delete after 8 hours**. Anything
   from §4.2–§4.5 not retrieved inside that window is lost and must be regenerated at full
   cost. Whether the same clock runs on `create_1_direction_object` review objects is unstated by
   the schema — treat it as if it does (§5.2 step 6).
5. **Discard unused rotations.** `n_directions` has no `1`. Keep the profile facing, discard the
   rest, and never let a stray rotation reach the atlas — it would land as an off-pose frame in a
   state row. (They are discarded, not separately billed — §1.1.)
6. **Resolve `review` status.** `create_1_direction_object` leaves candidate grids in `review`.
   Close every one with `select_object_frames` or `dismiss_review` before the batch ends — an
   unresolved grid strands the call's full cost.
7. **Record `seed` and this library's commit** in the per-job ledger `ART_GENERATION_RUNBOOK.md` §6
   owns, so a rejected asset re-rolls deterministically and every call is traceable to the schema
   revision it was written against (§0 — `git log` is the timestamp authority, Law 7).

### 5.3 What this library does not enforce

Cost, budget bands, lane routing, and the pre-call `get_balance` are `ROLE_ART_QUARTERMASTER.md`'s
in full. Batch order, region sequence, the exemplar and spike gates, and credential handling are
`ART_GENERATION_RUNBOOK.md`'s in full. A recipe here is only legal to execute once both have
cleared it.

One note that belongs to neither: **`get_balance` is also the authorization probe.** It is
authenticated, takes no arguments, and costs nothing, so the batch-opening balance check doubles as
proof the connector is authorized — letting `ART_GENERATION_RUNBOOK.md` §2's halt rule fire before
the exemplar spend rather than after it.

Several tools this library depends on are **unpriced** in `ROLE_ART_QUARTERMASTER.md`'s cost table
— follow that doc's own measure-on-first-use rule: price the
first call by balance delta and record it before any bulk run.

### 5.4 UI — proposals only

`UI_ART_SPEC.md` is locked and reached only through its `UA-` amendment channel. Two verified
collisions are recorded as **proposals for that channel**, not recipes:

- `create_ui_asset` produces a whole panel at a minimum size far above icon scale, aspect-gated,
  with no 9-slice output and no patch-margin parameter — its `pieces` field accepts only
  rounded-rect / circle / polygon. `UI_ART_SPEC.md` requires 3×3 nine-slice frames on its own
  `base_tile_px` / `corner_px` / `patch_margins` geometry. The tool cannot satisfy that contract
  directly; a slicing post-pass would have to. (That no 9-slice metadata is *returned* is
  consistent with the schema but not positively verifiable from it.)
- `create_font`'s `glyph_px` enum offers only four sizes. Cross-checked against `UI_ART_SPEC.md`'s
  text styles, **only one of its six styles** has a reachable glyph size. The upstream question is
  settled — **UA-005** rules the bitmap
  font original ("GameSans-Pixel", authored for this project), so no licensed-font path exists to
  generate against either.

---

## 6. Handoff map

| Question | Owner |
|---|---|
| What must the art look like? | `ART_BIBLE.yaml` (locked) |
| What shape does it export in? | `SPRITESHEET_SPEC.md` |
| Which states, how many frames? | `ANIMATION_STATES.md` + `ART_BIBLE.yaml` `animation.frame_budgets` |
| How fast, and which frame hits? | `ANIMATION_TIMING.md` |
| How do player layers stack and align? | `CHARACTER_COMPOSITING.md` |
| **Which tool call, with which parameters?** | **this doc** |
| In what order, under what credentials, past which QA gate? | `ART_GENERATION_RUNBOOK.md` |
| Is it worth the generations, and in which lane? | `ROLE_ART_QUARTERMASTER.md` |
| Does it pass? | `ROLE_ART_DIRECTOR.md` |

## Open Questions

- **None.** Every entry below is a landed ruling, kept for provenance; new unknowns are
  appended here per CLAUDE.md Law 4. This doc had no such section at all until issue #47, against
  `docs/VALIDATION.md` §7 — which meant `tools/oq_check.py` had nothing to guard on the one doc
  that drives every generation call.
- **Resolved (issue #47) — anchored parts route through `create_character_state`, not the object
  tools (§0.1(4), §2.2).** `ART_BIBLE.yaml` `sizing.player_frame` stays `small`; the earlier
  ruling sized the base body up to the object tools' 32 px floor, which contradicted a locked
  value and left no legal export path back to a 32×32 frame.
- **Resolved (issue #47) — the anchor mirror is `cw - 1 - x`.** `CHARACTER_COMPOSITING.md` §1 read
  `cw - x`; the two were reconciled by flipping a real sprite and measuring where a known column
  landed (§3.3). `tools/art_check.py` check 8 holds it from here so the fix cannot decay.
- **Resolved (issue #47) — `shield` is an anchored part and belongs in every enumeration
  (§2.2).** It was missing from this doc's list, from `CHARACTER_COMPOSITING.md` §3, and from the
  `pixellab-art-pass` skill, for a slot with T1–T12 authored content.
- **Resolved (issue #47) — the stack is eleven layers (§2).** `CHARACTER_COMPOSITING.md` §2's
  table is the count; this doc's "ten-layer" was a stale restatement.
- **Resolved (`ART_BIBLE.yaml` AB-004) — `boss` `[96,96]` is the size ceiling.** §1.1's
  "if resolved upward, forces `v3`" branch is closed; every class stays inside
  `create_character`'s 128 px standard-mode ceiling.
- **Resolved — everything else in this doc is a ruling stated in the section that owns it.** §0.1's
  four enforcement truths, §2.3's Lane C choice, §3.2's `pro`-mode prohibition, §3.2.1/§3.2.2's
  pose route, and §4.4's mirrored parallax bands are decisions, not gaps. The two items still
  outstanding are **measurements, not questions** — §3.3's side-profile cardinal probe and §5.3's
  first-use pricing of the unpriced tools — and each is recorded where it is taken.
