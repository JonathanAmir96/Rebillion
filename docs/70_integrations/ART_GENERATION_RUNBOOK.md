# ART_GENERATION_RUNBOOK.md — Operating the Future PixelLab Art-Generation Pass

References: docs/00_vision/GLOSSARY.md, docs/VALIDATION.md, docs/40_assets/ART_BIBLE.yaml,
docs/40_assets/UI_ART_SPEC.md, docs/40_assets/SPRITESHEET_SPEC.md,
docs/40_assets/CHARACTER_COMPOSITING.md, docs/40_assets/PIXELLAB_PROMPT_LIBRARY.md,
docs/40_assets/ANIMATION_STATES.md, docs/40_assets/ANIMATION_TIMING.md,
docs/15_maps_system/MAP_TRAVERSAL.md, docs/WORLD_PLAN.md, docs/ID_REGISTRY.md,
docs/60_agents/roles/ORG.md, docs/60_agents/roles/ROLE_ART_DIRECTOR.md,
docs/60_agents/roles/ROLE_INTEGRATION_ENGINEER.md, docs/70_integrations/BUILD_DISTRIBUTION.md

Owner doc for **operating** the PixelLab MCP generation pass once content lands — batch
order, credential handling, brief sourcing, and the QA/rejection loop. It does not restate any
visual law: palette ramps, size classes, biome identity, and the AB-001 terrain model stay
`docs/40_assets/ART_BIBLE.yaml`'s (change-controlled); 9-slice/font/window geometry stays
`docs/40_assets/UI_ART_SPEC.md`'s (change-controlled); atlas/frame/pivot shape and hit-frame/fps law stay
`docs/40_assets/SPRITESHEET_SPEC.md` and `docs/40_assets/ANIMATION_TIMING.md`'s. This doc only
sequences the work and gates it, per this role's runbook remit
(`docs/60_agents/roles/ROLE_INTEGRATION_ENGINEER.md`).

## 1. Scope and trigger

This pass is triggered once the content pass (`50_content/*` YAML — maps, monsters, NPCs, items,
skills) has landed and passed `docs/VALIDATION.md` checks 1–6 for the region(s) in scope; it did
not run during the design-doc generation that produced that content. Inputs are strictly: the
validated `50_content/*` YAML for those regions (source of entity IDs, `tier`, `element`,
`size_class`-implying stats, `animation_states`) and the locked `40_assets/*` specs (the generation
brief, §4). Outputs are generated sprite, tile, and UI assets **committed to this repo** under the
Godot project's `assets/` tree (`30_engineering/ENGINEERING_STANDARDS.md` project structure,
`docs/70_integrations/BUILD_DISTRIBUTION.md` §1) — per owner directive there is no separate game
repo (`CLAUDE.md`), so this pass writes into the tree it lives in and asset binaries have a home
here. The staging discipline survives that change and is the reason it does: generate to a staging
directory, run §5's QA gate, and commit only what passes. A rejected asset never reaches the
`assets/` tree.

**The pass is attended-only.** §2's connector authorizes interactively against the owner's login
and there is no token fallback, so an unattended run (cron, CI, a background agent) has no
credential path — by design, not by omission. Scheduled art generation is out of scope: §2's halt
rule fires and the batch waits for an operator.

## 2. Credentials

PixelLab is reached exclusively through the PixelLab MCP tools, authorized as the **claude.ai
PixelLab connector** — the owner authenticates it interactively (`/mcp` → *claude.ai Pixellab
AI* → authorize) against their own claude.ai login. **No API token is consumed by any PixelLab
MCP tool** — verified across the whole tool surface, so there is none to hold: not in
the repo, not in an environment variable, not in Claude Code settings
(verified against the live MCP; the `PIXELLAB_SECRET` env-var plan this section
previously described was a forward guess that never materialized). Rules, no exceptions:

- **Never ask the owner to paste a PixelLab token**, and never accept one if offered — there is
  no field that consumes it, so a pasted token is pure exposure with zero benefit. If a token
  reaches a transcript, treat it as leaked (final rule below).
- No credential value is **ever** committed to this repo, pasted into a doc, a commit message, a
  log line, a generation prompt, or a chat transcript that could be persisted as an artifact.
  This survives the auth-model change unchanged — it now covers the connector's OAuth
  credentials rather than an API key.
- **If the connector is not authorized, or the MCP tools reject the session**, the runbook halts
  before any generation call — no batch starts, no exemplar is requested. Ask the owner to
  re-authorize via `/mcp`; escalate on the
  `docs/60_agents/roles/ROLE_INTEGRATION_ENGINEER.md` path if that fails. Never substitute a
  hardcoded value or a placeholder credential to "keep moving."
- **The batch-opening `get_balance` is the authorization check** — it is authenticated, takes no
  arguments, and costs nothing, so the balance reading
  `docs/60_agents/roles/ROLE_ART_QUARTERMASTER.md`'s protocol already requires at the start of
  every batch doubles as proof the connector is live. Run it before the exemplar, so the halt rule
  above fires ahead of any spend rather than after a failed generation call.
- **`list_projects` returns git clone URLs that may embed a push credential.** Never paste its raw
  output into a doc, a batch run log (§6), a commit message, or anywhere else persisted — the
  no-credential-in-artifacts rule above covers it, and this is the one read-only call that can
  produce a live credential as ordinary output.
- **Revocation on suspicion of exposure**: if the connector authorization is ever suspected
  compromised, stop the pass immediately, notify the owner, and do not resume generation until
  the owner has revoked and re-authorized the connector. **Note the blast radius**: the connector
  grant sits downstream of the owner's whole claude.ai login, not a vendor-scoped key. If the
  login itself is what is suspected, revoking the connector is *not* sufficient remediation — the
  owner rotates claude.ai credentials and invalidates active sessions first, then re-authorizes;
  otherwise an attacker holding a live session satisfies the resume condition as easily as the
  owner does.

## 3. Batch order — region-scoped, exemplar-first

Generation follows the same region-scoped, exemplar-first, validator-gated discipline the earlier
content waves used: nothing bulk-generates before a small, representative sample has cleared QA.

**Region order** follows `docs/WORLD_PLAN.md`'s numbering exactly — Emberfoot Isle (`emberfoot`,
R1) first (it is the training island; its assets set the palette/silhouette baseline before
anything harder), then Millbrook, Verdant, Tidewatch, Gloomwood, Ashfall, Sunken, Clockwork,
Frostpeak Isle (R9), Arcane Reach (R10), Voidshore (R11) in that order. A later region never
generates ahead of an earlier one still failing QA.

**Global batch — the composited player wardrobe** runs once, before R1's monster batch (the
player is on screen everywhere): per-part generation per
`docs/40_assets/CHARACTER_COMPOSITING.md` §9 — its spike gate first (base body + 1 outfit +
2 hairs to validate pose-guided part alignment), then the arc-1 wardrobe — exported per
`docs/40_assets/SPRITESHEET_SPEC.md`'s Player exception (part ID in the `{entity_id}` position).

**Within one region**, asset classes run in this order:

1. **Terrain chunks** (AB-001 hand-painted ground art) — first, because every other class's
   ground-relative framing (pivot, scale read) is judged against them.
2. **Structure tilesets** (towns, interiors, dungeon brickwork, platform props — the 16px-grid
   built environment AB-001 leaves unchanged).
3. **Monsters** (`mob_NNN`, normals → elites → boss, in that tier order).
4. **NPCs** (`npc_NNN`).
5. **Items and icons** (equipment, use/etc icons, drop-visual sprites).
6. **UI** — last, and only once per the whole project, not once per region: UI is a shared
   global system (`docs/40_assets/UI_ART_SPEC.md`), so it exemplar-and-bulk-generates on its own
   schedule rather than in per-region reruns. It starts **after Emberfoot + Millbrook** — those two
   exercise the full rarity ramp and enough element variety to prove the icon and rarity-ring
   rules, which is the threshold's whole purpose.

**The exemplar gate, per asset class per region:** generate exactly one representative asset (one
terrain chunk, one normal-tier monster, etc.), submit it to the ROLE_ART_DIRECTOR QA gate (§5).
Only a **pass** verdict opens the bulk run for the rest of that class in that region. A **reject**
sends the brief back for correction (§5) before a second exemplar attempt — bulk never starts on
a rejected exemplar's brief.

## 4. Brief-template mapping

Every generation job cites exactly one `40_assets/*` doc as its brief and QA contract; this doc
mints no new visual rules, only points at the owner. **The concrete call for every row below —
tool, parameters, and `description` shape — is `docs/40_assets/PIXELLAB_PROMPT_LIBRARY.md`**;
that doc also records which recipes are currently blocked and must not be batch-generated.

| Asset type | Generation brief / QA contract (owner, cited not restated) |
|---|---|
| Character, monster, NPC sprites (all states) | `40_assets/SPRITESHEET_SPEC.md` (atlas/frame/pivot shape) + `40_assets/ANIMATION_STATES.md` (required state set per entity class, §5 there) + `40_assets/ANIMATION_TIMING.md` (fps/hit-frame law, informs frame count choice) + `40_assets/ART_BIBLE.yaml` `sizing`/`palette`/`shading` (size class, ramp, cel-shading) |
| Terrain chunks | `40_assets/ART_BIBLE.yaml` amendment `AB-001` (hand-painted, foothold-snapped ground art) + `15_maps_system/MAP_TRAVERSAL.md` (the foothold segments/gap budgets the chunk art must visually read against — arbitrary angles, no seamless-tile assumption) |
| Structure tilesets (towns/interiors/dungeon brickwork/props) | `40_assets/ART_BIBLE.yaml` `environment.tile_grid_px` + `AB-001`'s carve-out that the 16px grid still governs these |
| UI (frames, buttons, windows, tags, cursor, guild-crest parts) | `40_assets/UI_ART_SPEC.md` (9-slice geometry, font, color roles, naming) |
| Items / icons | `40_assets/ART_BIBLE.yaml` `rarity_code` (ring/tint colors) + `40_assets/UI_ART_SPEC.md` icon-grid rules (16/24/32px, single motif) |
| Projectiles / fx | `40_assets/SKILL_ANIMATION.md` (fx clip families, naming, per-skill ids) + `40_assets/ART_BIBLE.yaml`'s general `pixel`/`palette`/`shading` rules. No separate brief is owed. |

`ART_BIBLE.yaml`'s `pixellab_defaults` (`style_prompt_core`, `negatives`,
`per_asset_injects_only`) is the shared prompt scaffold underneath every row above — each brief
injects only its own silhouette/palette-accent/motif/size-class/state-list, never rewrites the
core style prompt.

## 5. QA checklist (ROLE_ART_DIRECTOR gate)

**Pre-filter first: `python3 tools/art_check.py <sheet.png> --class <size_class>`.** Nothing
reaches the human lines below until it exits 0. The tool reads the sheet's pixels against
`docs/40_assets/ART_BIBLE.yaml` and fails on the mechanical defects a static review cannot see —
off-palette or anti-aliased color, a frame grid that does not match the declared `size_class`, a
frame count outside the state's budget (`--state`), a sprite floating above its pivot, an opaque
background, and an anchored part whose `origin_px` does not survive the `cw - 1 - x` facing mirror
(`--anchor x,y`). It is stdlib-only and runs offline, so it costs nothing per asset and is never a
reason to skip a line below. It **replaces no judgment**: palette *identity*, silhouette read, and
foothold fit are human calls and stay human calls. A machine pass is permission to be reviewed,
not a verdict.

Every generated asset, exemplar or bulk, is then checked against all of the following before it is
accepted. Any single failure is a reject, never a "close enough" pass
(`docs/60_agents/roles/ROLE_ART_DIRECTOR.md` Definition of done):

1. **Palette-ramp conformance** — the asset's dominant ramp matches its `biome_identity` (terrain,
   tilesets) or its declared element/rarity accent (monsters, items); no off-palette color without
   a landed `AB-NNN` amendment.
2. **Size-class silhouette** — content-box dimensions match the entity's `size_class`, pivot sits
   at feet-center, and the asset reads correctly in solid-black silhouette.
3. **Required animation states present** — the exported state set matches
   `40_assets/ANIMATION_STATES.md` §5's required set for the entity's class; elites and bosses
   include `telegraph` (`docs/VALIDATION.md` §6); bosses additionally include `phase_shift`.
4. **Terrain-chunk foothold fit** — a terrain chunk snaps cleanly to the foothold segment(s) it
   was briefed against (arbitrary angle, per `AB-001`/`MAP_TRAVERSAL.md`), with no visible seam or
   floating edge at the snap points.
5. **Export contract conformance** — PNG RGBA, transparent background, correct atlas padding/
   extrusion, and frame naming exactly matching `{entity_id}_{state}_{NN}`.

**Rejection loop:** a failing asset is regenerated against the same brief with a corrected
prompt injection first. If a second attempt fails for the same reason, that is treated as a brief
or spec gap, not a generator problem — escalate to ROLE_ART_DIRECTOR's amendment channel
(`ART_BIBLE.yaml` `amendments[]`) or Open-Questions channel (`UI_ART_SPEC.md`). **Locked files are
never edited directly** by this pass or by this role, regardless of how clear the fix seems —
only their owner's channel may land a change.

## 6. Bookkeeping

**Naming/manifest.** Every generated asset ties back to its content ID through
`ART_BIBLE.yaml`'s `export_contract.frame_naming` (`{entity_id}_{state}_{NN}`) and, for animated
entities, the atlas manifest sidecar (`40_assets/SPRITESHEET_SPEC.md` §7, `<entity_id>.atlas.yaml`
beside `<entity_id>.png`). `entity_id` is always the entity's own registered ID
(`mob_NNN`/`npc_NNN`/`item_equip_NNNN`/etc. per `docs/ID_REGISTRY.md`) — no ad hoc naming. A batch
run log records, per job: content ID, brief doc + version cited, PixelLab job ID, the QA
verdict (§5), and — where the tool accepts one — the `seed` plus the
`40_assets/PIXELLAB_PROMPT_LIBRARY.md` commit the call was written against (§0), so a rejected
asset can be re-rolled deterministically against a corrected prompt and anyone can tell which
schema revision a call was written against. Enough for anyone to trace a shipped asset back to the
exact brief it was generated against.

**Packing is not this pass's job.** The bulk stage exports raw named frames only; assembling
them into atlases is a coding-pass tool, because packing is deterministic from the frames plus
`40_assets/SPRITESHEET_SPEC.md`'s contract and therefore belongs where it can be re-run for free.
A regenerated atlas must never cost a PixelLab call.

**Batch sizing is measured, not predicted.** PixelLab publishes no concurrency or credit-cost
model in the MCP surface, so `docs/60_agents/roles/ROLE_ART_QUARTERMASTER.md` records measured cost
per tool after each first use and sizes the next batch from it — that role's standing job, not a
number guessed here.

**Failure modes and retry stance:**

| Failure | Response |
|---|---|
| Generation quota / rate limit exhausted | Pause the batch at the current asset; resume in the next available window. Never fall back to a manual, QA-bypassing asset to "unblock" the batch. |
| Generation drift (output ignores palette/silhouette/state brief after 2 regeneration attempts) | Stop retrying; escalate per §5's rejection loop — this is a brief/spec question, not a prompt-tuning one. |
| MCP/service outage | Halt the batch entirely; retry once the service is confirmed healthy. No partial-batch "best effort" landing. |
| Connector unauthorized or session rejected — at batch start **or** mid-batch | Halt immediately per §2; do not continue on cached/previously-successful auth state. The start-of-batch case is caught by §2's `get_balance` probe before any spend; the mid-batch case surfaces on a failing call. |

Bounded retries only (2 regeneration attempts per asset before escalation, per §5); an asset is
never shipped "close enough" to a failed checklist line.

## Open Questions

- **None.** Every entry below is a landed ruling, kept for provenance; new unknowns are
  appended here per CLAUDE.md Law 4. This doc had no such section at all until issue #47, against
  `docs/VALIDATION.md` §7.
- **Resolved (issue #47) — §5 opens with a machine pre-filter, `tools/art_check.py`.** The human
  checklist is unchanged and still decides; the tool only spends a reviewer's attention on assets
  that already pass the mechanical lines. It is stdlib-only and runs offline, so it costs nothing
  per asset and cannot become a reason to skip §5.
- **Resolved — the pass is attended-only and has no unattended credential path (§2).** Scheduled
  or CI-triggered generation is out of scope by design, not by omission.
- **Resolved — generated binaries land in this repo under the Godot project's `assets/` tree
  (§1).** Per owner directive there is no separate game repo; the staging discipline survives and
  is what keeps a rejected asset out of that tree.
- **Resolved — batch sizing and per-tool cost are measured, not predicted (§6).**
  `docs/60_agents/roles/ROLE_ART_QUARTERMASTER.md` records measured cost after each first use.
