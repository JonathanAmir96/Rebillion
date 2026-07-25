---
name: pixellab-art-pass
description: Use when generating any game art for Rebillion through the PixelLab MCP — sprites, monsters, NPCs, terrain chunks, tilesets, set-pieces, parallax, or player paper-doll parts. Also use when asked to run an art batch, pick PixelLab parameters, write a generation prompt, or QA a generated asset.
---

# Rebillion art pass (PixelLab MCP)

**This pass has not started, and its output never lands here.** It triggers only once the
region's `50_content/*` YAML has passed `docs/VALIDATION.md` checks 1–6, and generated binaries
go to the future game project repo, never this design tree (RUNBOOK §1).

Generating art here is gated. Three docs must clear a call before it is sent, and they are not
interchangeable. Read them in this order — do not start from memory, the tool surface changes.

1. `docs/40_assets/PIXELLAB_PROMPT_LIBRARY.md` — **which tool, which parameters, which
   description shape.** Start here; every recipe is in it.
2. `docs/70_integrations/ART_GENERATION_RUNBOOK.md` — batch order, region sequence, exemplar and
   spike gates, credentials, QA/rejection loop.
3. `docs/60_agents/roles/ROLE_ART_QUARTERMASTER.md` — cost, budget band, Lane A vs Lane B.

The visual law itself is `docs/40_assets/ART_BIBLE.yaml` (locked), plus `SPRITESHEET_SPEC.md`,
`ANIMATION_STATES.md`, `ANIMATION_TIMING.md`, `CHARACTER_COMPOSITING.md`. Cite by key; never
restate a value; never edit a change-controlled file (`CLAUDE.md` Law 5).

## Before the first call

- **`get_balance` first — it is both the auth check and the budget check.** It is authenticated,
  takes no arguments, and costs nothing. If it fails, the connector is not authorized: stop and
  ask the owner to re-authorize via `/mcp` (RUNBOOK §2). Never work around it. Read it again
  before any call over ~10 generations, and never route on a balance from another batch — a
  parallel agent may have spent it.
- **Connector, not a token.** PixelLab authorizes through the owner's claude.ai login. Never ask
  for or accept a pasted token — no tool consumes one, and the only fields that would take the
  string ship it to a third party and persist it there.
- **Re-read the live MCP schemas every batch.** The library's §0 enums, limits and defaults were
  read off the server at whatever revision `git log` shows for that file; PixelLab ships changes.
  Diff the live surface against §0 and correct the library first, then generate.
- **`view: "side"` on everything, always explicit.** Every tool in the surface defaults to a
  top-down angle, and every `outline` defaults to a non-selective mode — omitting either silently
  produces a rejected asset. Watch the spelling: `create_1_direction_object` says
  `"sidescroller"`, everything else says `"side"`.
- **Never name an IP in a prompt.** `ART_BIBLE.yaml` `identity.anti_goals` locks "must NOT clone
  any existing IP". The Maple-style lineage is expressed through parameters and genre vocabulary —
  library §1.2.1. A description with a franchise name is rejected before it is sent.

## Never use `pro` mode on an animation

`animate_character` in `pro` mode **ignores `frame_count`** and substitutes a size-derived
constant, which no `ART_BIBLE.yaml` `animation.frame_budgets` range can accommodate. Nothing
downstream catches it — the runbook's QA lines do not check frame count and `VALIDATION.md` has no
atlas-manifest check, so it surfaces in the coding pass as wrong clip lengths and `hit_frame` indices
pointing into clips that no longer have that shape.

This overrides the quartermaster's quality ladder, which escalates *toward* `pro` after a QA
rejection. `v3` for every animation, every time.

## The traps that silently break output

Full detail in library §0.1 and §5.2.

1. **Canvas ≠ content box, both ways.** Output is larger than the requested character size — crop
   every frame to its `SPRITESHEET_SPEC.md` §4 content box and register the feet-contact line on
   §5's pivot row. Crop to the *content box*, not the sprite's bounding box, or the character bobs
   between states. The inverse case — the 32px object floor — is why anchored parts do not come
   from the object tools at all (below).
2. **No palette parameter exists.** Conformance is a post-generation indexed remap plus QA, never
   a generation-time guarantee. Style params are soft; `shading` is ignored outright in `v3`/`pro`;
   `create_1_direction_object` has no style params at all.
3. **`keep_first_frame: false` on every v3 `animate_character` call.** It defaults true and stores
   the reference frame at index 0, shifting every later index by one — which desyncs `hit_frame`
   from the weapon's `grip_pose`, not just the atlas column count. Rejected by `template`/`pro`.
4. **`create_map_object` output auto-deletes after 8 hours.** Download inside the batch session.
5. **Close every `review`-status candidate grid** with `select_object_frames` or `dismiss_review`
   before the batch ends — an unresolved grid strands the call's full cost.
6. **Discard unused rotations** so no off-pose frame reaches the atlas, and **record the `seed`**
   so a rejected asset can be re-rolled deterministically.

## Nothing is blocked — apply these rulings, do not re-litigate them

The whole backlog was ruled and closed (owner directive). Every art doc **does** end with a
`## Open Questions` section — read it, because that is where a doc records what it ruled and why —
and it is closed: `tools/oq_check.py` fails the build on any bullet that is not a landed ruling. A
value you cannot find is a ruling you have not read, not a gap to flag. Read the recipe, not a
backlog. The rulings that decide a call:

- **Anchored parts** (`cape`/`face`/`hair`/`head`/`shield`/`weapon` — **six**, `shield` included):
  generated as `create_character_state` edits of the approved base body and differenced out, never
  through the object tools. Those floor at a 32px canvas the subject fills, which no legal step
  brings back to the locked 32×32 player frame — downscaling is barred twice. The state route keeps
  scale, skeleton registration and palette by construction, and hands you `origin_px` for free
  (library §0.1(4), §2.2). `create_1_direction_object` grids are silhouette **exploration**, not
  shippable parts (§2.2.1).
- **Animated equip parts** (`body`/`legs`/`boots`/`gloves`): **Lane C** —
  `custom_start_frame_base64` + `end_frame_base64` in `v3`. The only primitive that takes a
  part-only layer without a `character_id`. Untested by definition; the wardrobe spike tests it and
  the failure mode is a fallback to a static part, not a stopped batch (§2.3).
- **`shading` / `detail`:** the tool's **mid-range** member, and the tileset one step **flatter** so
  characters read above tiles (`readability.contrast`). Neither has an `ART_BIBLE.yaml` key and
  neither needs one — generation knobs, not art law (§1.1).
- **`hit`:** budget unchanged, authored at its **floor** rather than trimmed from a longer clip. Out
  of `animate_character`'s reachable set like `jump`/`fall`, so it comes from the §3.2.1 pose route.
- **`telegraph`/`phase_shift`/`spawn`:** canon under `ART_BIBLE.yaml` amendment **AB-003**, blessed
  unchanged. The runbook's old hold on those three states is lifted — generate them normally.
- **Parallax:** bands are composited and **mirrored in-engine**. Do not chase a seamless band; no
  tool produces one (§4.4).
- **Anchors** are pixel indices in `[0, cw-1]` and mirror as `cw - 1 - x` — measured on a real
  sprite flip, not derived. `cw - x` shifts every anchored layer 1px when the character turns, and
  a static QA screenshot cannot see it. Anchor-map arity comes from the frames you actually
  generated, not `CHARACTER_COMPOSITING.md` §4's example.
- **Scale factors** are integer-only at any factor from 1x up (`ART_BIBLE.yaml` AB-004);
  `10_systems/DISPLAY.md` §2 picks the factor. **`shading.ramp_steps: 4`** is the per-surface
  shading budget, not a ramp's length — `palette.ramps` entries are 5-color pools (AB-004).

**Two things still gate the first batch, and neither is a decision — both are measurements:**

- **Probe the side-profile cardinal** with one frame before anything else. `v3` defaults to a
  non-side rotation, and a wrong cardinal generates a whole state set in the wrong rotation
  *without erroring* — the most expensive failure in the library. Record the result in library §3.3.
- **Price the unpriced tools** by balance delta on first use — `create_map_object` (the most-used
  tool here), `create_character_state`, and the tileset tools carry no vendor cost. Measure before
  any bulk run, and record it in `ROLE_ART_QUARTERMASTER.md`'s table.

`proportions` is not unset either — it is decided **at the global wardrobe spike gate**, once for
every humanoid asset, and the library pre-narrows it deliberately.

## Order of work

Base body → **animate it** → `create_character_state` for jump/fall/hit → **then** author the
anchor map from those frames → anchored parts → animated parts → atlas packing. The anchor map
records per-state-per-frame positions, so it cannot be authored from `create_character`'s static
rotations — that ordering error will stall step 1 or produce guessed coordinates nothing validates.
Packing is a coding-pass tool reading exported named frames; a regenerated atlas must never cost a
PixelLab call.

Within a region: terrain chunks → structure tilesets → monsters → NPCs → items/icons. UI is global
and last, and goes through the `UA-` amendment channel, never authored ad hoc.

**Run `python3 tools/art_check.py <sheet.png> --class <size_class>` before submitting anything to
the QA gate** — add `--state <token>` when the sheet is one animation state, `--frames N` when the
brief declared a count, and `--anchor x,y` for an anchored part's `origin_px`. It is stdlib-only,
offline and free; it fails on off-palette or anti-aliased color, a wrong frame grid, a frame count
outside `ART_BIBLE.yaml` `animation.frame_budgets`, a floating sprite, an opaque background, and an
anchor that will not survive the facing mirror. A reviewer's time is the scarce thing; do not spend
it on a defect a regex could have caught (RUNBOOK §5).

Exemplar gate per asset class per region: generate exactly one, pass QA, then bulk. A reject sends
the brief back — bulk never starts on a rejected exemplar. `delete_animation` before any re-roll.
Two regeneration attempts is the runbook's ceiling and the budget band lowers it — one re-roll in
Green, none in Yellow/Red. At that point it is a spec question, not a prompt-tuning one.
