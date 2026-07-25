# Rebillion — Design Documentation Tree

The **single repository** for **Rebillion**, a 2D side-scrolling MMORPG-style platformer
(Godot 4.3+ target): the design tree under `docs/`, and — per owner directive — the game code,
server, and generated art that implement it, which land here at the coding pass rather than in a
separate game repo (`CLAUDE.md`). The design tree was generated per the master brief in
`GENERATE.md` (kept outside this repo) and is the source of truth everything else is built
against.

Start here:

- `docs/00_vision/` — pillars, scope, and the canonical vocabulary (**GLOSSARY.md — tokens
  are law**)
- `docs/ID_REGISTRY.md` — reserved ID ranges · `docs/WORLD_PLAN.md` — region/map/monster
  allocation. **The Open-Questions backlog is empty** — every question the tree carried was
  ruled and closed in its owner doc, and the triaged index that existed to sort a 500-bullet
  pile went with it. `tools/oq_check.py` keeps it that way: it fails the build if any doc's
  `## Open Questions` section grows a bullet that is not a landed ruling.
- `docs/10_systems/` + `docs/15_maps_system/` — game rules (prose)
- `docs/20_schemas/` — entity shapes · `docs/50_content/` — values only, referencing the above
  (conventions in `docs/50_content/README.md`)
- `docs/30_engineering/` + `docs/40_assets/` — engineering standards and art/UI bible
  (change-controlled, `CLAUDE.md` Law 5) · `docs/30_engineering/CODING_PASS_BRIEF.md` — the
  build order (M0–M7 vertical slice), the YAML→`.tres` pipeline, the autoload API surfaces, and
  the schema→Resource map (**not** change-controlled; cites the standards, never restates them)
- `docs/40_assets/PIXELLAB_PROMPT_LIBRARY.md` — the per-asset-class PixelLab MCP call recipes
  (tool + parameters + description shape) the art pass generates from, entered through the
  `.claude/skills/pixellab-art-pass/SKILL.md` skill (not change-controlled)
- `docs/60_agents/` — coding-pass phase briefs, role charters, the autonomous-maintenance
  loop (`AUTONOMOUS_MAINTENANCE.md`), and the backend session kickoff
  (`docs/60_agents/BACKEND_KICKOFF_PROMPT.md`) · `docs/VALIDATION.md` — pass/fail rules
- `SESSION_KICKOFFS.md` — the four parallel coding-readiness tracks (what each owns, which
  issues it works, and the merge order), whose evidence is the critique in
  `grill-report-2026-07-25.md`. The issues themselves are the spec; both files are working
  documents for that push, not rules of the tree
- `docs/70_integrations/` — platform & pipeline design: backend, accounts/auth, telemetry,
  build/distribution, PixelLab art-pass runbook, the player-facing reference wiki
  (`docs/70_integrations/WIKI_EXPORT.md`), and the operational failure-response surface —
  APM budgets, anti-cheat response, kill-switches, GM tooling and the incident log
  ([`OPERATIONS_RUNBOOK.md`](docs/70_integrations/OPERATIONS_RUNBOOK.md))
- `tools/validate.py` — the
  batch validator, usage in `tools/README.md` (VALIDATION checks 1–6);
  `tools/md_graph.py` — the doc connectivity graph; `tools/wiki_gen.py` — static reference
  wiki built from `docs/50_content/` (gitignored `wiki/` output); `tools/regen_quest_exp.py`
  — the quest-`exp` regen vs `docs/10_systems/LEVELING.md` §1; `tools/oq_check.py` — fails if
  any doc carries an unresolved Open-Questions bullet
- `docs/mockups/` — non-binding HTML wireframe mock-ups; **start at `index.html`**, which links
  all eleven. The original six are referenced from `docs/40_assets/UI_ART_SPEC.md` (UA-003):
  `gameplay_scene_mockup.html`, `entry_roster_creation_mockup.html`,
  `town_hub_millbrook_mockup.html`, `inventory_character_windows_mockup.html`,
  `world_travel_mockup.html`, `raid_boss_hud_mockup.html`. Added (animated, honoring
  `prefers-reduced-motion`): `combat_combo_mockup.html` (combo layer + damage pipeline),
  `monster_ai_bestiary_mockup.html` (tier readouts, AI state machine, aggro/leash, telegraph
  floors, all 12 profiles), `core_mechanics_mockup.html` (traversal, elements, status row,
  i-frames), `monetization_mockup.html` (charter, Cogwork Capsule, cosmetic loadout,
  billboards), `job_lines_mockup.html` (all 20 authored jobs — `novice`, the 5 lines and the
  14 Lv-40 specializations — plus the 14 reserved per-spec 3rd-tier capstones, as tabbed,
  animated sprite cards).
  The `gameplay_scene_mockup.html` field scene also gained a motion pass.
  UI_ART_SPEC's UA-003 amendment still enumerates only the original six — extending that
  enumeration is an owner-directed edit to a change-controlled file (CLAUDE.md Law 5), flagged
  not made.
- `memory/` — the Memory Bank, the tree's live-state memory, read in order:
  [`projectbrief`](memory/projectbrief.md) → [`systemPatterns`](memory/systemPatterns.md) →
  [`techContext`](memory/techContext.md) → [`activeContext`](memory/activeContext.md) →
  [`progress`](memory/progress.md):
  distilled current-state context for future sessions and the coding pass. Generation
  *history* is not kept as a doc at all — it lives in `git log`

Rules of the tree: `CLAUDE.md` Laws 1–7 (glossary tokens · single source of truth · immutable
IDs · flag-don't-guess · change-controlled files · validate before landing · no dates in prose).

**There is only one canon.** The design tree has no versioned editions — every doc under `docs/`
is current as written. There are no version tags anywhere in the tree; owner directives are
the only change markers that matter.
