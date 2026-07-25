Godot 4.3+; GDScript statically typed. Prime directives: (1) **data-driven always** — content is
Resources loaded at runtime, a new monster needs zero code; (2) **composition over inheritance** —
entities are scenes of small components; (3) **scenes are prefabs**; (4) **signals up, calls down**
via an EventBus; (5) **server-authoritative boundary drawn now** (tag every field client/server per
PERSISTENCE.md; combat math, drops, currency written to move server-side later); (6) **no magic
numbers/strings** (tunables in data, ids as `const`/`StringName`, stat names from GLOSSARY);
(7) **fail loud in dev** (`assert`, `push_error`), safe in prod.

**Project structure:** `autoload/` (EventBus, GameState, Database, SceneManager — few singletons);
`resources/` (Resource classes = schemas as code); `data/` (.tres converted from 50_content YAML);
`entities/` (one base scene per type, data-driven); `systems/` (combat, spawn, loot, skills);
`components/` (Life, Hurtbox, Hitbox, StateMachine, StatusStack); `ui/`, `maps/`, `assets/`,
`tests/`. Naming: snake_case files/vars, PascalCase classes/nodes, SCREAMING_SNAKE consts, `_`
private. Every referenced script declares `class_name`. One folder = one feature.

**Data layer:** `20_schemas/*` map 1:1 to Resource classes; `50_content/*.yaml` → `.tres` at
build time (a tool script, not runtime). Runtime loads `.tres` only. Content Resources are
immutable at runtime — a live entity holds a *reference* to its data + separate mutable state. A
central `Database` autoload owns all lookups and validates references on load (broken ref = hard
error, mirrors VALIDATION.md).

**Entity pattern:** one `monster.tscn` + `monster.gd` driven by injected `MonsterData`; spawner
calls `setup(data)` before adding to tree. Shared behavior in components, not entity scripts.
Player and Monster share components but are separate scenes.

**State machines:** explicit hierarchical SM node; states are separate scripts named with
`StringName` consts. **Climbing (ropes/ladders) is a first-class state implemented once** per
MAP_TRAVERSAL.md — no per-map reimplementation. Logic state requests animation; the animation's
**hit-frame** (ANIMATION_TIMING) emits the signal combat listens for — damage never on a duplicate timer.

**Autoloads (sparingly):** EventBus (pure signal declarations, no logic), GameState (save facade,
client/server tags), Database (content lookups), SceneManager (transitions), optional Audio/Input.
Scene-local systems (spawn, loot) are nodes in the map scene so they reset on map change.

**Save migration (ES-005):** `save_version` is an integer starting at **1**. Migrations are an
ordered list of **pure** `v(n) -> v(n+1)` functions — dict in, dict out, no node access, no
`Database` lookups, no side effects — and load runs them in sequence from the file's version to
the build's. Rules: every version bump ships its migration **in the same commit** that changes the
shape; the facade **refuses to write** a save before the identity migration for the current
version exists; an unknown *future* `save_version` refuses to load rather than truncating
(`10_systems/PERSISTENCE.md` §8); an unrecognized *field* is a migration bug, never ignorable
input. Autosave writes to `slot_N.tmp` and **atomically renames**, so a truncated write can never
destroy the previous good save. Migrations are the one place a fixture test is mandatory: one
round-trip per version step.

**Combat:** all damage math in a pure stateless `CombatMath` class (numbers in, numbers out, no
node access) implementing COMBAT_FORMULA.md — the only place the formula exists, so it can be
**ported server-side against shared test vectors** (ES-006). Hurtbox/Hitbox are Area2D; nodes decide *when* (frame events), CombatMath
decides *how much*. All randomness through one seeded RNG service (server-verifiable later).

**Performance:** object-pool monsters/projectiles (no instantiate/queue_free in hot paths);
`preload()` parse-time refs, `load()` only deferred content, never in `_process`; prefer signals
over polling; gameplay in `_physics_process`, visuals in `_process`; sleep off-screen mobs with
VisibleOnScreenEnabler2D; one TileMapLayer stack per map per MAP_LAYERS.

**Pixel rendering (match SPRITESHEET_SPEC):** Default Texture Filter = Nearest;
per-texture Filter OFF / Mipmaps OFF / Fix Alpha Border ON; enable 2D pixel snapping; integer
window scaling; **pivot = feet-center**; pixel-snapped camera.

**Collision layers (canonical, expose as a `Layers` enum — no raw bits in scripts):** 1 world,
2 one_way, 3 player_body, 4 monster_body, 5 player_hit, 6 monster_hit, 7 pickups, 8 climbable,
9 interactable. One-way platforms + climbables implemented once in components.

**GDScript style:** static typing everywhere (`:=` for inferred locals); script order class_name→
extends→doc→signals→enums→consts→@export→public→private(`_`)→@onready→lifecycle→public methods→
private; `StringName` for frequent identifiers; guard clauses; functions <~30 lines; no deep node
paths (use `@onready`+`%UniqueName` or injection); disconnect signals on teardown; `##` doc every
public method + Resource field.

**Testing/validation:** GUT tests for CombatMath, drop rolls, leveling curve, status stacking,
content-load integrity. A content validator implements VALIDATION.md (token scan, referential
integrity, schema conformance, ID uniqueness, world-graph) and blocks merges in CI.

**VCS/agent hygiene:** gitignore `.godot/`; one concern per commit; content commits separate from
code; a schema change updates Resource class + validator + content + doc together, or files an
Open Question; never edit ART_BIBLE (Agent-3 only) or read-only docs (copy locally).

**Amendments:** ES-001 (owner-directed contradiction fix C-27c): the survival-pool
component is named `Life` (was `Health`), per prime directive 6's stat-names-from-GLOSSARY rule
and the `life` token. · ES-002 (owner-directed md audit): added the closing
`## Open Questions` section required of every doc (CLAUDE.md Law 4 / `docs/VALIDATION.md` §7) —
structural conformance only, no standard changed. · ES-003 (owner directive "the
wave reports should not be part of the repository"): dropped ES-001's citation of the
now-removed per-wave report directory. Provenance for that fix is the commit history; the
amendment's substance is unchanged and no standard was touched. · **ES-004**
(owner-directed, grill roast): `SPRITE_PIPELINE` struck from the pixel-rendering citation — it
names a doc that has never existed in the tree, leaving `40_assets/SPRITESHEET_SPEC.md` to
self-appoint as its satisfier (that doc's Open Questions said so explicitly). The name is
**retired tree-wide**; where `40_assets/ART_BIBLE.yaml`'s AB-001 `followup` uses it, read
`SPRITESHEET_SPEC`. No standard changed. · **ES-005** (owner-directed, grill roast): the
**save-migration framework**'s minimum shape is fixed above. `10_systems/PERSISTENCE.md` §8
delegated it here and this file had never mentioned `migration` or `save_version`, while every
save written before the framework existed would have to be migrated by it — an ordering hazard
that bricks early-tester characters at the first schema change. Shape only; the concrete
migrations remain coding-pass work. · **ES-006** (owner-directed, open-questions closure): the
combat section's "move server-side **untouched**" now reads "**ported** server-side against
shared test vectors" — the server stack is Elixir (`30_engineering/CODING_PASS_BRIEF.md` §0.1),
so no GDScript class moves anywhere. The rule being protected is unchanged: one pure stateless
home for the formula, and the two implementations pinned to each other by shared vectors.

**Definition of Done:** data-driven, typed, tested, validates, respects client/server boundary,
uses only GLOSSARY tokens, no `push_error` on load, Open Questions resolved or logged.

## Open Questions

- **None.** Standards questions route through this file's amendment channel (CLAUDE.md Law 5);
  every landed change is logged above as an `ES-` amendment.
