Owner Agent-3 (extends ART_BIBLE). Defines the original "framed-box" interface identity (bordered
dialog boxes, blocky bitmap font, ornate slot frames, composable guild crests) — same family as
classic 2D MMOs, NOT a copy. Binds to HUD.md and Godot Theme + NinePatchRect + FontFile.

**Prime rules:** everything framed is a 9-slice (no stretched bitmaps); pixel-perfect (integer
scale, nearest, whole-pixel positions); ONE Godot `Theme` resource holds all fonts/frames/colors;
palette-locked to ART_BIBLE; readability over ornament.

**9-slice frames:** 3x3, `base_tile_px: 8`, `corner_px: 8`, `patch_margins {8,8,8,8}`, edges TILE
(not stretch), center flat fill (no gradient). Variants share geometry, differ by trim:
`frame_window` (panels, bone fill, ornate corners), `frame_dialog` (NPC box, earth trim),
`frame_quest` (ribbon corner tab, arcane accent), `frame_system` (thin, stone), `frame_tooltip`
(thin dark), `frame_input` (sunken/inset), `frame_button` (raised, states), `frame_slot`
(inset square, rarity ring). Standard panel = title bar strip + 8px-inset content + footer buttons.

**Font (the blocky "rectangle" look):** original bitmap font "GameSans-Pixel", FontFile hinting
off / Nearest / mipmaps off, integer scale only, rectangular even letterforms, hard 1px shadow.
Styles: `ui_title` 16 bold, `ui_body` 12, `ui_small` 10, `ui_number` 12 bold **tabular** (live
stats don't jitter), `dmg_number` 14 bold 2px outline (elemental ramp color, crit larger+tinted),
`name_tag` 10 bold 1px outline. Effects: shadow/outline `#241726`, default `#fbf7ef`, link
`#54b0c6`, emphasis `#f6c34b`. Inline color tags in dialog/quest: item=emphasis, npc=link,
warn=`#c8461f`, good=`#3f9a45`.

**Windows:** NPC dialog (bottom-center, portrait slot, clickable keyword links, ▼ more-text
blinker); quest window+tracker (ribbon tab, objectives checklist, reward icons; compact top-right
tracker); text input (sunken, 1px caret, tide-dark selection); system toast (color-coded left
edge); tooltip (dark, item layout: name in rarity color→type/hands/req→**usable-by row**→stat
lines→flavor — the usable-by row is present on every class-restricted piece and renders **bold in
`emphasis`** when the viewer's own line can equip it, flat `ash` when it cannot, UA-006); confirm modal
(screen dimmer). Buttons: normal/hover(emphasis+glow)/pressed(sunken,+1px)/disabled(flat,desat);
sizes 64/96/128; icon-only squares 20/24/28 for HUD/skill bar.

**Slots & icons:** one inset-square construction, states empty/filled/selected/locked/cooldown;
rarity ring from rarity_code; cooldown wipe + ui_number seconds; quantity badge bottom-right;
empty equip-slot glyph shows slot type. Icons on 16/24 grids (UA-001; matches ART_BIBLE
iconography), 1px ink outline, single motif, readable at 16px; categories item/skill/buff_debuff/currency/quest/map_marker/emote. Buff/debuff
icons get a duration ring (buff=verdant edge, debuff=red edge).

**Tags/bubbles:** name tags on semi-transparent ink chip (player=white, npc=link, monster=ash /
elite=ember.light); player second line `[Guild] + 12px emblem`. Chat bubbles: rounded pixel bubble
with tail, channel tint (normal/party/guild/whisper). Boss: wide framed boss_bar, name in
ui_title, life in ember ramp, phase pips.

**Guild crest (composable — data, not an image):** `shield_shape + symbol + 2 palette colors`.
5 shapes (heater/round/banner/diamond/crest_ornate) × ~24 symbols (sword/shield/wing/flame/leaf/
wave/star/moon/skull/crown/anvil/bow/book/gem/wolf/dragon/anchor/key/eye/fist/tower/rune/bell/paw)
× palette. Symbol centered, 1px outline (readable at 12px). Render sizes 12/24/32/64. Stored per
guild (server-owned): `{shape, symbol, primary, accent}`; composited in-engine at any size.

**Cursor/minimap:** pixel cursor states (arrow/hand/attack/deny/loading); minimap in frame_system
top-right with marker icon set; map-name card on entry (frame_system, fades).

**Godot contract:** one `theme.tres` registering every FontFile, StyleBoxTexture (from 9-patch
PNGs, edges tile), color; Controls pick frames via `theme_type_variation`; guild crest = small
compositor scene stacking shape+symbol layers with palette `modulate`; all UI under a CanvasLayer
on an integer-scaled viewport.

**Export:** PNG RGBA palette-locked; 9-patch with marked 8px margins (document patch rect per
asset); UI atlas by category (frames/icons/crest_parts/cursor); Nearest/mipmaps off. Naming:
`ui_frame_{variant}`, `ui_button_{state}`, `ui_slot_{state}`, `ui_icon_{category}_{name}`,
`ui_crest_shape_{id}` / `ui_crest_symbol_{id}`, `ui_font_{style}`. PixelLab UI briefs inherit
ART_BIBLE defaults and inject only variant/motif, ramp accent, size, patch margins (if frame).

**Amendments:** UA-001 (owner-directed contradiction fix C-17): icon grids narrowed
16/24/32 → 16/24 to match ART_BIBLE's locked `iconography` ("16x16 or 24x24 icons"); no authored
asset or doc used a 32px icon grid. · UA-002 (owner-directed md audit): converted the trailing
Open-Questions paragraph to the `## Open Questions` heading every doc must end with
(CLAUDE.md Law 4 / `docs/VALIDATION.md` §7) — structural conformance only, no spec changed. ·
UA-003 (owner-directed md audit): the `docs/mockups/*.html` wireframes (gameplay
scene · entry/roster/creation · Millbrook hub · inventory+character windows · world map/travel ·
raid boss HUD) are referenced from here as **non-binding visual aids** — this spec and
ART_BIBLE.yaml remain the only binding UI/art law; where a mock-up and this spec differ, the
spec wins. · **UA-004** (owner-directed, grill roast): **accessibility floor**, below. ·
**UA-006** (owner-directed, the Ironfist expansion): the item tooltip's **usable-by row**, below.

## Accessibility floor (UA-004)

Accessibility had no owner in this tree: three orphan mentions, one designed feature
(`10_systems/CONTROLS.md`'s fully-rebindable keyboard), and no doc whose scope covered the rest.
This spec claims it, because it owns the surfaces involved. Four rules, binding on the art and
coding passes:

1. **Colour is never the only channel.** `10_systems/ELEMENTS.md` §5 makes element identity a
   palette ramp, and six elements is exactly where colourblind confusion starts; `10_systems/HUD.md`
   distinguishes Miss / Immune / Heal by tint alone. Every element and every damage-event class
   therefore carries a **glyph or shape** alongside its hue — on floating text, status icons, and
   the `boss_bar`. This must land **before** the art pass generates 234 monsters and the ramps
   lock: retrofitting it means re-deriving palettes and regenerating art.
2. **Reduced motion.** A player setting that disables screen shake (`10_systems/CAMERA.md` §7),
   the combo-counter flash (`10_systems/COMBO_SYSTEM.md` §7.1), and toast slide-in. The mock-ups
   already honour `prefers-reduced-motion`, so the intent existed without a home.
3. **Damage-number density.** A toggle for floating combat text (all / own only / off) — the
   accessibility twin of `10_systems/HUD.md`'s open "reduce toast frequency" question.
4. **Text size is fixed, and that is a stated consequence, not an oversight.**
   `10_systems/DISPLAY.md` §2 locks integer-only scaling on a 640×360 base and deliberately
   rejects a fractional escape hatch, so a UI text-scale slider cannot exist without breaking the
   integer law. The mitigation is the **bitmap font's own legibility at 1×** (this spec's open
   font choice) plus the largest-integer-factor window rule, not a scale control. If this proves
   insufficient, it is an `ART_BIBLE.yaml` amendment on the render base — the same constraint
   `10_systems/WRITING_STYLE.md` §7 flags for string expansion.

## Usable-by row + hands on the item tooltip (UA-006)

Owner directive, verbatim: *"per weapon when there's tooltip should see what supported (to which
class) — should bold it."*

The item tooltip layout gains a **usable-by row**, and its type line gains a **hands** field. With
ten weapon types hard-locked to five lines (`10_systems/ITEMS.md` §3/§3.1) plus the `bulwark`-only
`tower` shield class (ITEMS §2.3), a dropped weapon is now *usually* unusable by the character who
looted it — and the old layout (name → type/req → stat lines → flavor) gave no way to see that
without reading the type and already knowing the roster.

- **Layout** becomes: name in rarity color → type/**hands**/req → **usable-by row** → stat lines →
  flavor.
- **The row names the owning line** and renders **bold in `emphasis`** when the viewer's own line can
  equip the piece, **flat `ash`** when it cannot. Copy is identical in both states; only weight and
  color change. That is the point of the directive — usability must be a glance, not a lookup.
- **Class-agnostic pieces omit the row entirely** rather than print "all lines" on every armor drop.
  A row that is always true teaches nothing and costs a line on the majority of items.
- **Hands rides the type line** because handedness is what decides whether the `shield` slot stays
  available (ITEMS §2.4) — it belongs next to the type, not in the usable-by row.
- **`req_level` failure renders independently** of line failure, so "not yet" never reads as
  "not ever".

This amendment applies to **every** surface that raises an item tooltip — equip window, inventory
grid, vendor and market lists, drop popups (`10_systems/UI_WINDOWS.md` §2–§3). Rule and copy owner is
`10_systems/ITEMS.md` §3.2; this spec owns only the construction. The row is **derived** from
`weapon_type`/`shield_class` (`20_schemas/item.schema.md`), never authored in content.

## Open Questions

- **None.** This spec is change-controlled (CLAUDE.md Law 5); questions route through its
  amendment channel and every landed change is logged as a `UA-` amendment above. Every entry
  below is a landed ruling, kept for provenance.
- **Resolved (UA-005) — the bitmap font is original, not licensed.** "GameSans-Pixel" is
  authored for this project, which removes a shipping-license dependency entirely and is the
  only option consistent with P7's original-identity pillar. A licensed font would also put a
  redistribution clause between the project and every build
  (`70_integrations/BUILD_DISTRIBUTION.md`).
- **Resolved (UA-005) — guild crest counts are locked at 5 shapes × 24 symbols.** Exactly the
  sets enumerated above; `00_vision/GLOSSARY.md` carries the shape enum and this spec owns the
  symbol list. Locking them makes the crest a fixed-size composite the server can store as four
  fields (`10_systems/social/GUILD.md` §5) rather than an open-ended asset space.
- **Resolved (UA-005) — windows use fixed anchors, not dragging.** At a 640×360 render base
  (`10_systems/DISPLAY.md` §2) there is no screen room for a player to arrange windows usefully,
  and draggable windows need saved positions, an occlusion order and a reset affordance — real
  cost for no gain at this resolution. `10_systems/UI_WINDOWS.md` already assumes fixed anchors.
- **Resolved (UA-005) — the always-on HUD set is life/essence, the skill bar, the minimap and
  the chat dock; everything else is contextual or toggled.** `10_systems/HUD.md` owns which
  element sits where; this spec fixes only that the always-on set stays this small, because
  every permanent element spends the same scarce 640×360 frame the game is played in.
- **Resolved — accessibility floor (UA-004).** Colour is never the only channel, reduced
  motion, damage-number density, and the stated consequence that text size is fixed — see the
  section above.
