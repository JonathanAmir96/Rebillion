# design/player_walk — novice walk cycle (design study)

An 8-frame `walk` cycle for the player, authored in the **limbless idiom**: detached hands and
feet, no arm or leg geometry. Requested as "Rayman pixel art walk animation"; Rayman is Ubisoft's
character and `docs/40_assets/ART_BIBLE.yaml` `identity.anti_goals` already forbids cloning
existing IP, so this is the idiom applied to an original Rebillion novice, not that character.

**Why it sits outside `docs/`.** This is generated art, which the current generation run's scope
excludes, and it is not blessed content. Nothing here is referenced by `docs/VALIDATION.md`,
`docs/ID_REGISTRY.md`, or any schema. Promote it into `docs/40_assets/` only by a deliberate
decision to widen that scope.

## Contents

| File | What it is |
|---|---|
| `gen_sprites.mjs` | Composes the frames from seven part stamps at whole-pixel offsets. Pure node, no deps. |
| `walk_strip.png` | 256x32 — the eight 32x32 frames, left to right. The shipped asset. |
| `walk_sil.png` | 256x32 — same frames flattened to `neutrals.ink`, for the silhouette check. |
| `*.dc.html` | Five artboards for the design canvas (see below). |
| `canvas.json` | Artboard layout for the canvas. |

Regenerate the strips with `node gen_sprites.mjs`. It also writes `_contact_sheet.png`, an 8x
frames-over-silhouettes sheet for eyeballing changes; both it and the seeded canvas HTML are
gitignored as build outputs.

## What is locked vs. what was chosen

Everything numeric is read from the tree, not picked:

- `32x32`, feet-center pivot `(16, 32)` — `ART_BIBLE.yaml` `sizing` (`player_frame: small`)
- 8 frames — top of the locked `animation.frame_budgets.walk` `[6,8]`; also what makes `cols = 8`
  in `SPRITESHEET_SPEC.md` §2.3's worked player example
- 9 fps, 0.889 s per cycle, loop — `ANIMATION_TIMING.md` §1
- selective `#241726` outline, 4 stepped ramp values, light top-left — `ART_BIBLE.yaml`
  `palette.outline` / `shading`
- row 1 of a 512x512 atlas, `player_walk_00`..`07` — `SPRITESHEET_SPEC.md` §2–§6

Two decisions are this study's own, and are open to revision:

1. **Tide as the dominant ramp.** The first arc is Emberfoot, whose tiles use the ember ramp;
   dressing the player in that ramp sinks them into their own map. Tide is the far side of the
   wheel and gives the highest foreground contrast `readability.contrast` allows. It costs
   contrast in Tidewatch alone.
2. **The limbless build itself.** Cheap to animate, trivially reskinnable per job line (the mitts
   are where `blade`/`bow`/`staff`/`dirk` mount), and it holds a readable silhouette at 32 px that
   a jointed figure of the same size does not. It is also a strong art-direction commitment that
   would propagate to every NPC and humanoid monster — not settled by any doc in the tree.

## Open questions

- The player still has no minted `entity_id` (`ANIMATION_STATES.md` and `SPRITESHEET_SPEC.md` both
  flag it; no `player.schema.md` exists). Every name here uses the illustrative literal `player`
  those docs use. Minting the real prefix renames the sheet, the sidecar and all eight frames.
- Whether the limbless idiom is the game's character direction or only a study for this state.
- The other eight player rows (`idle`, `jump`, `fall`, `climb`, `attack`, `cast`, `hit`, `die`) are
  unauthored; the atlas board shows them reserved and empty.
