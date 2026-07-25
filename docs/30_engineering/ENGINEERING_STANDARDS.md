Godot **4.7** — the exact minor the client builds against, pinned at M0 (ES-009); 4.3 remains the
floor the design tree was written to, but no code targets it. GDScript statically typed.
Prime directives: (1) **data-driven always** — content is
Resources loaded at runtime, a new monster needs zero code; (2) **composition over inheritance** —
entities are scenes of small components; (3) **scenes are prefabs**; (4) **signals up, calls down**
via an EventBus; (5) **server-authoritative boundary drawn now** (tag every field client/server per
PERSISTENCE.md; combat math, drops, currency written to move server-side later); (6) **no magic
numbers/strings** (tunables in data, ids as `const`/`StringName`, stat names from GLOSSARY);
(7) **fail loud in dev** (`assert`, `push_error`); in prod, the **error contract table** below
(ES-008) — quarantine content, refuse saves.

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
error in dev, mirroring VALIDATION.md; in prod, the error-contract table below).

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

**Seeded RNG (ES-007):** the one seeded RNG service is **xoshiro128\*\***, implemented identically in
GDScript and Elixir. It is pure 32-bit — shifts, rotates, xor, multiplies by small constants — so
neither side needs 64-bit overflow masking, which is the asymmetry a bit-exactness bug would hide in.
Every arithmetic result masks to 32 bits (`M = 0xFFFFFFFF`); every `>>` is a logical shift on a value
already inside `[0, 2^32)`.

```
mix32(x)     = x ^= x >> 16; x = (x * 0x7FEB352D) & M; x ^= x >> 15
               x = (x * 0x846CA68B) & M; x ^= x >> 16; return x
rotl32(x, k) = ((x << k) | (x >> (32 - k))) & M
fnv1a32(s)   = h = 0x811C9DC5; for each ASCII byte b of s: h = ((h ^ b) * 0x01000193) & M; return h

seed_state(k) -> s[0..3]:                 # k = u32 stream seed
  for i in 0..3: k = (k + 0x9E3779B9) & M; s[i] = mix32(k)
  if s == [0, 0, 0, 0]: s[0] = 1          # the all-zero state is illegal and self-perpetuating

next() -> u32:
  r = (rotl32((s[1] * 5) & M, 7) * 9) & M
  t = (s[1] << 9) & M
  s[2] ^= s[0];  s[3] ^= s[1]
  s[1] ^= s[2];  s[0] ^= s[3]
  s[2] ^= t
  s[3] = rotl32(s[3], 11)
  return r

next53() -> float in [0, 1):
  hi = next() >> 5                        # 27 bits — FIRST draw
  lo = next() >> 6                        # 26 bits — SECOND draw
  return (hi * 67108864 + lo) / 9007199254740992.0

uniform(a, b) = a + (b - a) * next53()
```

`next53()` is spelled as two named lines deliberately: written inline, `(next() >> 5) * 2^26 +
(next() >> 6)` has no guaranteed evaluation order across languages, and swapping the two draws yields
a different, equally "correct" float — precisely how two correct integer cores still diverge. The
service exposes **only** `next()`, `next53()` and `uniform(a, b)`. There is no integer-range
primitive: a discrete choice (drop pool, spawn point, table row) compares one `next53()` against
cumulative normalized weights, so there is no modulo-bias convention left to disagree about.

**Streams.** One state per (run, stream), never interleaved; `stream_seed = run_seed ^ fnv1a32(name)`,
then `seed_state(stream_seed)`.

| Stream | `fnv1a32(name)` | Draws |
|---|---|---|
| `hit` | `0x02D2B8AA` | hit roll and its clamps (`10_systems/COMBAT_FORMULA.md` §3) |
| `crit` | `0x9654058D` | crit roll (`10_systems/COMBAT_FORMULA.md` §4) |
| `variance` | `0x0DD0B0BE` | the ±8 % damage variance (`10_systems/COMBAT_FORMULA.md` §7) |
| `drop` | `0xA9A58D8C` | pool selection, `rarity`, quantity (`10_systems/DROPS.md` §1/§7) |
| `spawn` | `0x3A224D98` | spawn point and timing (`10_systems/SPAWN.md` §3/§5) |
| `enhancement` | `0xD5E0CA91` | attempt success/fail (`10_systems/ENHANCEMENT.md` §3) |

The constants are listed so both ports can assert them before anything else — a wrong string encoding
is otherwise invisible until the vectors disagree. A new roller adds a row here; it never invents a
stream name at the call site.

**Run seed.** One `u32` per run — a run is one map/instance process lifetime server-side, one map
session in the solo build — drawn from the platform CSPRNG by whichever side owns that run's authority
(`10_systems/PERSISTENCE.md` §5). It is never sent to the client: a client that could seed a roll
could pre-empt it (`70_integrations/GAMEPLAY_SIMULATION.md` §3). A single draw is reproduced from
`(run_seed, stream, draw_index)` and nothing else; what a server audit record stores for a roll is
`70_integrations/DATABASE_PERSISTENCE.md` §3.4's to say. Test vectors pin `run_seed` explicitly
(`70_integrations/GAMEPLAY_SIMULATION.md` §3's `rng_stream_seed`) — the vectors do not pin the
algorithm, this section does.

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

**Error contract — dev vs prod (ES-008):** directive 7's "safe in prod" resolves to exactly two
stances, and every row below is one of them. **Quarantine over crash** for anything content-shaped:
log once, substitute something visibly wrong, keep the session alive — a player is never locked out
of a screen by one cut ID. **Refuse over guess** for anything save-shaped, currency-shaped, or
`server`-authority-shaped: do nothing, say so, keep the last good state — the split
`10_systems/PERSISTENCE.md` §6 already takes. "Dev" is any build with asserts live; "prod" is the
exported release build. The prod column is what the *same* call site does once asserts are compiled
out — never a second, silently different code path, and never a bare `null` for a caller to branch on.

| Condition | dev | prod |
|---|---|---|
| Unknown content ID from `Database` | `assert` | **Quarantine** — log once per unique ID, return the type's placeholder Resource (visibly wrong, never `null`); the session continues |
| Broken reference inside a loaded Resource | `assert` | **Quarantine** — drop the referencing row from the loaded set, log once; boot continues without it |
| Missing texture / audio for a resolved ID | `push_error` | **Quarantine** — substitute the placeholder asset, log once; never stall the frame |
| Missing scene / failed `change_scene` | `push_error` | **Refuse** — abort the transition, stay on the current scene, surface an error; at boot (no current scene) fall back to the title screen. Never a half-torn-down tree |
| Failed save write | `push_error` | **Refuse** — do not rename `slot_N.tmp`, so the previous good save stands (`10_systems/PERSISTENCE.md` §6); warn the player, retry at the next autosave trigger. Success is never reported for a write that did not land |
| Corrupt save read | `push_error` | **Refuse** — the slot reads "Corrupted — cannot load", is never offered as empty, never auto-deleted, and no partial recovery is attempted (`10_systems/PERSISTENCE.md` §6) |
| Unknown / future `save_version` | `push_error` | **Refuse** the load rather than truncate (`10_systems/PERSISTENCE.md` §8; ES-005 above) |
| Server request timeout | — | **Refuse** — roll the optimistic prediction back to the last acked authoritative state and surface a connection error; the client never self-resolves a `server` outcome. Clocks and retry policy are `70_integrations/NETWORK_PROTOCOL.md` §6/§10's |
| Server rejects a predicted action | — | **Accept the server, always** — snap to the authoritative delta, drop the prediction, play no client-invented failure branch (`70_integrations/GAMEPLAY_SIMULATION.md` §3/§14) |
| Unknown opcode received | `assert` | **Ignore + log**, keep the connection (`70_integrations/NETWORK_PROTOCOL.md` §10) — a newer server is the ordinary case, not a fault |
| Content file fails `.tres` conversion | build abort | n/a (build-time) — a build that cannot convert never ships |

A placeholder Resource and a placeholder asset are *required* to exist for every type, or "quarantine"
is a crash by another name; both are M0 deliverables.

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
· **ES-007** (owner directive, issue #29 "Pin the seeded RNG algorithm (xoshiro128\*\*)"): the
**seeded RNG** section above fixes the generator, the `next53()` int→float construction, the
stream-split table and the run-seed rule. Thirty-plus docs named "the one seeded RNG service" and
none named an algorithm, while `70_integrations/GAMEPLAY_SIMULATION.md` §3 said the *vectors* pin it
— a circle, since the vectors are written from whatever the first implementation happens to do. Two
"seeded" generators that cannot reproduce each other make the demanded bit-for-bit parity
unreachable, discovered only after the Elixir port exists. The contract lands here; both reference
implementations and the vectors remain coding-pass work. · **ES-008** (owner directive, issue #30
"Define the production error contract"): directive 7's "safe in prod" was the whole client production
contract — nothing defined "safe", while `30_engineering/CODING_PASS_BRIEF.md` handed the implementer
one unconditional behavior (every `Database` getter hard-errors) with no rule for which build gets
which. The **error-contract table** above now rules every prod cell under two stances, quarantine and
refuse, extending the split `10_systems/PERSISTENCE.md` §6 already took. The data-layer paragraph's
"broken ref = hard error" is scoped to dev by the same directive. This had to land before M0 because
every `Database` call site bakes the choice in; no error taxonomy, `Result` type, or exception
hierarchy is introduced — the table is the whole deliverable. · **ES-009** (owner directive,
issue #60 "4.7 is correct, pin it in ENGINEERING_STANDARDS as ES-009"): the opening line now
**pins Godot 4.7** instead of naming the `4.3+` floor. `30_engineering/CODING_PASS_BRIEF.md`'s
Open Questions had already ruled that the coding pass pins the exact minor **here**, through this
file's amendment channel, because the animation and IK API drift between 4.3 and 4.7 is an
engineering-standards fact rather than a brief detail — but the pin itself had never landed, so
the ruling pointed at a value that did not exist and M0 had to choose one to run at all. The
client, its CI toolchain (`.github/workflows/validate.yml` `GODOT_VERSION`) and
`project.godot`'s `config/features` all build against 4.7. Version only; no standard changed.

**Definition of Done:** data-driven, typed, tested, validates, respects client/server boundary,
uses only GLOSSARY tokens, no `push_error` on load, Open Questions resolved or logged.

## Open Questions

- **None.** Standards questions route through this file's amendment channel (CLAUDE.md Law 5);
  every landed change is logged above as an `ES-` amendment.
