---
plugin: grill
version: 1.2.3
date: 2026-07-25
target: /home/jonathan-amir/Work/Rebillion/.claude/worktrees/m1-slice (@ 50879fa, post-M0)
style: Select All — styles 1-5 (Architecture Review, Hard-Nosed Critique, Multi-Perspective Panel, ADR, Paranoid Mode)
addons: all 8 (scale stress, hidden costs, principle violations, strangler fig, success metrics, before vs after, assumptions audit, compact & optimize)
agents: architecture, error-handling, security, testing, edge-cases
---

# Grill Report — M0 as the foundation for M1

**Verdict in one line: M0 is a good skeleton with an unexercised nervous system, and three
of its defects would have silently failed M1's Definition of Done.**

Scope note: the pre-existing Python tooling (`validate.py`, `wiki_gen.py`, `oq_check.py`,
`md_graph.py`) was roasted separately in `grill-report-2026-07-25.md` and its findings are
mostly closed issues #32-#39. This report targets the **M0 client code** (~1,400 LOC of
GDScript + the converter) and **the M1 plan's assumptions**. Where a tooling finding
resurfaces below it is because it directly gates M1.

A separate recon agent was not run. The orchestrator performed recon directly and handed the
verified inventory to all five deep-dive agents; that inventory is more precise than a fresh
survey and already contained three contradictions.

---

## 0. What was proven by execution, not argument

Every headline claim below was re-run by the orchestrator on **Godot 4.7.stable.official.5b4e0cb0f**
— the exact ES-009 pin — rather than accepted from a subagent. Two agent claims were revised
in the process; one was rejected. This section is the report's evidentiary spine.

### 0.1 A failed `assert` unwinds the function, so ES-008's placeholder return is dev-dead-code

```
current shape   -> ''              # assert unwound; `return "PLACEHOLDER"` never executed
void-helper fix -> 'PLACEHOLDER'   # assert still fires, caller's return path survives
```

`autoload/database.gd:129-140` returns `_placeholders[table_key]` *after* `assert(false, ...)`.
In a debug build that return never runs. ES-008 (`ENGINEERING_STANDARDS.md:148-149`) requires
"the *same* call site... never a second, silently different code path, and never a bare `null`
for a caller to branch on." The implementation delivers exactly that split, **inverted**: prod
degrades gracefully, dev hands out the bare `null`.

Same defect, two more sites: `database.gd:120-126` (`table.erase(key)` never runs in dev) and
`rng.gd:97-106` (a typo'd stream returns a permanent deterministic `0`).

### 0.2 The doc's derived `v0` does not produce the doc's headline apex in-engine

Measured with a real `CharacterBody2D`, real collision shapes, real floor, 60 Hz:

```
DOC   v0=358.0   apex=3.3114 tiles  dist=4.9349 tiles  ticks=37
FIXED v0=367.56  apex=3.4952 tiles  dist=5.0682 tiles  ticks=38
continuous check: v0^2/2g = 3.4918 tiles, T = 0.6242s
```

Two independent effects stack. **Rounding:** `MAP_TRAVERSAL.md:35-36` prints `≈1147` / `≈358`
where the exact values are `1146.88` / `358.4`; the printed pair yields 3.4918 tiles, missing
the 3.5 cap analytically. **Discrete integration:** semi-implicit Euler's half-step bias eats
another ~0.18 tiles. The correction `v0 + g·dt/2 = 367.56` restores apex to 3.4952.

The `edge-cases` agent independently derived the same rounding defect (C5) from pure arithmetic;
the `testing` agent independently measured the integration defect. They agree.

**This needs no doc change.** `MAP_TRAVERSAL.md:38-40` already rules that in-engine tuning "may
deviate slightly from the derived reference as long as it preserves the three headline figures;
those are the design contract, the derived pair is a starting point, not a separate lock."
Retuning `v0` *is* the doc's instruction. What M1 must add is the tick-rate pin — the correction
scales with `dt`, and `project.godot` has **no `[physics]` section at all**.

*Caveat recorded honestly:* the `testing` agent measured a deeper undershoot (2.9584 tiles) than
the orchestrator's rig (3.3114). The gap is real and comes from collision-shape size and landing
depenetration. The exact undershoot is rig-dependent; the *direction*, the *cause*, and the
*correction* reproduce identically. Final constants must be measured against M1's actual player
shape, not copied from either number.

### 0.3 `run` is not a legal state token

```
`idle` · `walk` · `jump` · `fall` · `climb` · `attack` · `cast` · `hit` · `die` ·
```

`GLOSSARY.md:83`, enforced at `tools/validate.py:62`. `ANIMATION_STATES.md:33` defines `walk` as
"Grounded horizontal locomotion: **player run input**" — the design already separates the input
name (`run_speed`) from the state name (`walk`). The M1 kickoff's `idle/run/jump/fall/climb`
seeds a Law 1 violation through every file. Cost to avoid: zero.

### 0.4 No out-of-bounds rule exists anywhere in the tree

```
grep -rniE 'out of bounds|kill plane|bottomless|below the map' docs/  ->  0
```

Zero hits across ~40,000 lines of design documentation, against
`MAP_TRAVERSAL.md:70-72`'s "**Falling from any height never damages the player**, regardless of
distance." A player who leaves the playfield falls forever: no damage, so no death; no death, so
no respawn; `position` is explicitly not persisted mid-run, so no recovery but killing the
process.

### 0.5 The tile→world anchor is undefined

`map.schema.md:32` fixes the grid ("integers, map-local, top-left origin").
`MAP_TRAVERSAL.md:16-19` fixes the entity pivot ("feet-center"). **Nothing connects them.** For
`spawn_points: [{id: main, tile: [8, 68]}]`, the feet-center pivot could legitimately be placed
at `(128,1088)`, `(136,1088)` or `(136,1104)`. This is the first line of M1 code and it is
currently a coin flip across 376 spawn points and 688 portal placements.

### 0.6 Three CI gates do not gate what they claim

| Line | Gate | Hole |
|---|---|---|
| `validate.yml:36` | `python3 tools/rng_reference.py` | Runs the **selftest**, never `--vectors \| diff` against `rng_vectors.json`. Only GDScript is pinned to the vectors; Python is pinned to itself. A changed constant in `rng_reference.py` passes green — proven by flipping one bit in `mix32`'s multiplier. |
| `validate.yml:70` | `git diff --exit-code -- data/` | `git diff` sees tracked files only. A `.tres` never `git add`ed is invisible; CI regenerates it into the workspace and every downstream gate consumes it. A fresh clone then boots `Database loaded 1196`. |
| `validate.yml:92` | `grep -q 'Database loaded'` | Asserts the string, not the count. 1196-of-1197 passes. |

### 0.7 Godot 4.7 pin is genuinely honored — `[GOOD]`

`project.godot:15` `config/features=PackedStringArray("4.7", ...)`, `validate.yml` `GODOT_VERSION: '4.7'`,
local binary `4.7.stable.official.5b4e0cb0f`. Project imports, boots, and passes `test_rng.gd`
(142 checks, 0 failures). No 4.3-era API in use.

### 0.8 Baseline gates are green

```
godot --headless --import       -> exit 0
godot --headless --quit-after 2 -> "Database loaded 1197 content resources." exit 0, no push_error
python3 tools/validate.py       -> 0 failure(s), 26 warning(s)
python3 tools/md_graph.py       -> 0 orphans, 0 unreferenced, 0 dead-ends
```

---

## 1. Style 1 — Architecture Review + Rewrite Plan

### 1.1 Redesign decisions

**D1. One generic map scene, not 333 authored scenes.** `scene_manager.gd:33` hard-codes
`res://maps/<map_id>.tscn`; `maps/` does not exist, so the method has never once succeeded. The
convention is not merely unimplemented, it is *redundant*: every positional element already
carries coordinates in `MapData`.

| Field | Present in | Carries geometry? |
|---|---|---|
| `spawn_points[].tile` | 333/333 | yes |
| `portals[].at.tile` / `.edge` | 333/333 | yes |
| `spawn_zones[].rect_tiles` | 275/333 | yes |
| `interactables[].at_tile` | 177/333 | yes |
| `moving_platforms[].path` | 5/333 | yes |
| `npcs[]` | 310/333 | **no — ids only, zero coordinates** |
| footholds / terrain | 0/333 | **absent by design** (SCOPE.md:103-106) |

Authoring both a `.tscn` and a `.tres` per map creates two sources of truth for the same portal
position, and no tool in the pipeline can see the divergence — `validate.py`, `roundtrip_check.py`
and the `data/` gate all stop at `data/`.

**D2. Geometry is a separate, geometry-only artifact.** `maps/geometry/<map_id>.tscn` holds
footholds and terrain chunks and nothing else. This is the one thing SCOPE.md legitimately
defers to hand-authoring; isolating it keeps the rest data-driven.

**D3. Movement integration is a pure function.** `step(position, velocity, input, dt) -> delta`,
Godot-type-free, with `move_and_slide()` used only to *apply* the result. Adopted not for the
speculative server-parity reason (see §1.9) but because it is the only way to assert the
traversal numbers headlessly without flake — and it is *less* code than inlining in
`_physics_process`.

**D4. Climb mount is edge-triggered.** Level-triggered mount plus level-triggered auto-dismount
oscillates at the physics tick rate (§5, C3).

**D5. `Database._lookup` fails through a `void` helper.** Contains the assert unwind so both
builds execute one path.

### 1.2 New architecture

```
maps/map.tscn  (ONE scene — the MAP_LAYERS §2 stack exists exactly once)
├── ParallaxBackground   sky 0.1x · mid 0.4-0.6x                 [no collision]
├── Playfield
│   ├── TileMapLayer decor_back                                   [none]
│   ├── Geometry ← instanced maps/geometry/<map_id>.tscn          [layer 1 world]
│   ├── TileMapLayer one_way                                      [layer 2]
│   ├── TileMapLayer climbable                                    [layer 8]
│   ├── Entities/  ← player, (M2 monsters)                        [layers 3-7, 9]
│   └── TileMapLayer decor_front                                  [none]
├── Foreground occluders  1.1-1.3x                                [none]
├── Interactables/  ← built from MapData.interactables            [layer 9]
├── Portals/        ← built from MapData.portals                  [layer 9]
└── Camera2D        ← bounds from MapData.size_tiles
```

Map-scoped systems are nodes *inside* this scene, so they reset on transition
(ENGINEERING_STANDARDS "Autoloads (sparingly)").

### 1.3 Data model changes

None in M1. Four schema gaps are identified and filed as issues rather than patched
(§4 ADR-006): NPC placement coordinates, the tile→world anchor, `layers_preset`'s deletion, and
`SPAWN.md`'s `walkable_extent_tiles`.

### 1.4 Reliability plan

Fix the assert unwind (§0.1); make `_broken_reference` drop the offending **row** rather than the
containing map (§5 C4); two-pass the reference validator so erasure cannot cascade; move
`loaded_count` after quarantine; guard `change_map` against re-entrancy.

### 1.5 Security plan

Widen `run_seed` from 32 to 128 bits (owner channel — ES-007 is change-controlled); rule the save
file format before M6 makes `ResourceLoader` the default; add `permissions: contents: read` to CI.
Nothing is exploitable in the current solo build; all three are cheap now and structural later.

### 1.6 Testing plan

`--headless --fixed-fps 60` + `await physics_frame` from a `SceneTree` script. Verified: 60 ticks
= exactly 1.000000 s simulated, whole process 142 ms. Traversal expectations live in
`tests/traversal_vectors.json` hand-transcribed from MAP_TRAVERSAL — never read from production
constants, or the test cannot fail. **Negative controls are mandatory**: without
`assert(not cleared(6.0))`, `gravity = 0` satisfies every positive assertion.

### 1.7 Performance plan

Nothing needed. Measured: 1197 resources load in **0.19 s** and cost **~25 MB**. Do not build lazy
loading; revisit at ~12,000 resources (~2 s / ~250 MB).

### 1.8 DX improvements

`tools/test.sh` containing the seven commands CI runs, and CI calls `bash tools/test.sh` — so
"what CI runs" and "what I can run locally" are the same string and cannot drift. Cache the
~110 MB Godot download and `.godot/`; add a concurrency group. Measured suite runtime is **8.5 s**
against a multi-minute download.

### 1.9 What to keep — and one recommendation rejected

Keep: committed `.tres` (measured 2.66 MB pack, 1 commit ever, self-verifying via the `data/`
gate); the converter parsing `@export` out of `resources/*.gd` so class and converter cannot
drift; the two-language round-trip; `_mul32`'s 16-bit split; `next53()` spelled as two named
lines; `EventBus` deliberately empty; `.remap` handling; `export_filter="all_resources"`.

**Rejected:** the `security` agent's recommendation that M1 adopt M2's cross-language parity
discipline and author language-neutral movement vectors. The docs require the server to
*plausibility-check* movement (`SERVER_LOGGING_SPEC.md:351`, `observed_ratio > 1.15`), which is far
weaker than bit-exact reproduction, and the reconciliation algorithm is explicitly deferred to a
doc that does not exist. A movement-vectors file for a server that does not exist is the
speculative dead flexibility the brief forbids. The *shape* recommendation (pure integration
function) is adopted on testability grounds instead.

### 1.10 Incremental migration path

M1 builds `maps/map.tscn` + `maps/geometry/map_013.tscn` and rewires `change_map`. No migration —
there is nothing to migrate, because the old convention never worked. Every subsequent map adds
one geometry artifact and zero code. This is the strangler fig (§6.4) applied before the thing to
strangle exists.

---

## 2. Style 2 — Hard-Nosed Critique + Roadmap

### 2.1 Critical flaws

1. **The error contract is backwards in the build everyone develops in** (§0.1).
2. **The map transition path has never executed** (`scene_manager.gd:33`), and M1's first action
   is to use it.
3. **The traversal constants do not produce the traversal contract** (§0.2).
4. **Three CI gates are decorative** (§0.6) — including one that lets a green `main` be
   non-runnable.
5. **The most fundamental question in a platformer — what happens when you fall off the world —
   has no answer** (§0.4).

### 2.2 The 80/20

Five changes, ~3 hours, remove most of the risk: the `_fail()` helper; `git status --porcelain`
in place of `git diff`; the RNG vectors diff; `project.godot`'s missing `[display]`/`[physics]`
keys; and naming the state `walk`.

### 2.3 Prioritized backlog

| # | Item | Impact | Risk | Effort |
|---|---|---|---|---|
| 1 | `_fail()` void helper — 3 sites | High | Low | 30 min |
| 2 | `git status --porcelain data/` replaces `git diff` | High | Low | 5 min |
| 3 | RNG vectors diffed against `rng_reference.py --vectors` | High | Low | 5 min |
| 4 | `project.godot`: 640x360, borderless, `[physics]` 60 Hz, `[input]`, importer defaults | High | Low | 30 min |
| 5 | Retune `v0` to hit 3.5 tiles against M1's real player shape | High | Med | 1 h |
| 6 | Generic map scene + rewire `change_map` | High | Med | 4 h |
| 7 | `tests/test_database.gd` — ES-008 is 100% untested | High | Low | 2 h |
| 8 | Climb mount edge-triggered | High | Low | 15 min |
| 9 | Two-pass `_validate_references`; drop the row not the map | High | Low | 1 h |
| 10 | Boot gate asserts the count | Med | Low | 10 min |
| 11 | `Rng.begin_run` on map change | Med | Low | 5 min |
| 12 | `RngCore extends RefCounted` — stop leaking 58 objects | Med | Low | 30 min |
| 13 | Cache Godot + `.godot/`; concurrency group | Med | Low | 25 min |
| 14 | `tools/test.sh` single entry point | Med | Low | 15 min |
| 15 | Out-of-bounds leash (pending the doc ruling) | Med | Low | 5 lines |

### 2.4 Red flags

Three autoloads have **zero callers**. Eight `Database` getters, never exercised. `GameState`:
30 fields, 0 methods, 0 callers. A test suite that exits 0 while printing `ERROR:`. A boot gate
that greps a string containing a number and ignores the number.

### 2.5 Quick wins

**Under 1 day:** items 1-4, 8, 10-11, 14 above. **Under 1 week:** the rest of the backlog plus
M1's movement suite.

---

## 3. Style 3 — Multi-Perspective Panel

**Staff backend.** (1) Fix the assert unwind — an error contract that behaves differently in the
build you develop in is worse than no contract. (2) One generic map scene; 333 copies of a node
stack is shotgun surgery waiting for its first ES amendment. (3) `begin_run` per map session, or
the Elixir port's draw indices diverge from map 2 onward. *Risk:* the generic scene is more
indirection than a junior expects on day one.

**Security.** (1) Widen `run_seed` to 128 bits — a 32-bit seed with a published stream XOR means
one observed `variance` draw recovers `drop` and `enhancement`. (2) Rule the save format before
M6 defaults to `ResourceLoader` on an attacker-writable `user://` path. (3) `permissions: contents: read`.
*Risk:* all three are pre-emptive; none is exploitable today, so they compete with visible work.

**SRE.** (1) The `data/` gate cannot see untracked files — a green `main` can be non-runnable.
(2) Assert the boot *count*, not the string. (3) Cache the 110 MB download that dwarfs an 8.5 s
suite. *Risk:* none; these are pure wins.

**Performance.** Nothing to do. Boot is 0.19 s / 25 MB for 1197 resources. The one real concern
is the double pixel-snapping jitter (§5 M8) — a *perceived* performance problem that is actually
a rendering-settings problem. *Risk:* over-optimizing a project whose measured numbers are fine.

**Product.** The DoD is unusually well-chosen — every clause is mechanically checkable. But two
gaps break the player's experience regardless of green tests: falling off the world with no
recovery, and being unable to drop through any one-way platform a rope passes through. Both are
one-sentence rulings. *Risk:* rulings are owner-channel and may block.

**Junior-dev advocate.** `_lookup` reads as "unknown ids return a placeholder" and does the
opposite in the build I run. I will write a call site, watch it crash, and add the null check the
contract forbids — and I will be *right* to, given what I observed. Fix the unwind or the
contract erodes from the call-site end within one milestone. Also: seven commands across two
languages to run "the tests", documented only inside a YAML file.

**Unified plan.** Everyone converges on the assert unwind as #1 — it is the only finding named by
backend, SRE, and the junior advocate independently. Security's items are genuinely
owner-channel and go out as issues rather than blocking M1. Performance's abstention is a real
result: stop worrying about load time. The disagreement is scope — Product wants the doc rulings
before M1, Backend wants M1 shipped. Resolution: **build M1 against the DoD, file the rulings as
issues, and implement the out-of-bounds leash as a code-side safety net that a later ruling can
tighten** — it is 5 lines and prevents the only unrecoverable state found.

---

## 4. Style 4 — Architecture Decision Records

**ADR-001 — One generic map scene driven by `MapData`.**
*Context:* `scene_manager.gd:33` assumes one `.tscn` per map; `maps/` does not exist; 90% of map
content is already coordinate-bearing data. *Decision:* one `maps/map.tscn`, plus
`maps/geometry/<map_id>.tscn` for hand-authored footholds only. *Alternatives:* 333 authored
scenes (rejected — two sources of truth per portal, invisible to every validator); hybrid
(rejected — the split has no principled boundary). *Consequences:* a new map needs zero code and
one art artifact. *Migration:* none; the old path never worked.

**ADR-002 — Retune `v0` to satisfy the headline figures in-engine.**
*Context:* §0.2. *Decision:* solve `v0` empirically against M1's real player shape so measured
apex ≥ 3.5 tiles; pin `physics_ticks_per_second=60`. *Alternatives:* use the doc's derived pair
(rejected — misses both caps); change the doc (rejected — unnecessary,
`MAP_TRAVERSAL.md:38-40` already authorizes retuning). *Consequences:* the derivation must be
recorded in code with its `##` citation, and the tick rate becomes load-bearing.

**ADR-003 — Movement integration is a pure function.**
*Context:* physics must be assertable headlessly. *Decision:* `step(pos, vel, input, dt) -> delta`;
`move_and_slide()` applies it. *Alternatives:* inline in `_physics_process` (rejected — untestable
except through the engine); full cross-language vectors (rejected — M2 scope, speculative).
*Consequences:* one extra indirection; tests can target kinematics *and* the real body.

**ADR-004 — Climb mount is edge-triggered; the state is `walk` not `run`.**
*Context:* §0.3, §5 C3. *Decision:* mount on `is_action_just_pressed`; name the locomotion state
`walk`. *Consequences:* holding the climb key at a rope end no longer livelocks; no Law 1
violation.

**ADR-005 — `_fail()` contains the assert unwind.**
*Context:* §0.1. *Decision:* `func _fail(msg) -> void: push_error(msg); assert(false, msg)`.
*Alternatives:* delete the asserts (rejected — directive 7 mandates them); `OS.is_debug_build()`
branch (rejected — a second definition of "dev" that can drift from `assert`'s own compile-out).
*Consequences:* both builds execute one path, which is literally what ES-008 asks for.

**ADR-006 — Doc and schema defects become issues, never code-side workarounds.**
*Context:* CLAUDE.md's preamble and the M1 brief both require it. *Decision:* the out-of-bounds
rule, tile anchor, walkable grade, `S`-chord collision, water drop-through, §1.1 envelope,
`layers_preset`, NPC coordinates, `SPAWN.md`'s `walkable_extent_tiles`, and the two ES-007
defects all go out as GitHub issues. *Consequences:* M1 ships with documented assumptions rather
than invented rules.

**ADR-007 — M1 uses the on-grid TileMapLayer stack, and defers arbitrary-angle footholds.**
*Context:* `MAP_LAYERS.md` §2 assigns terrain to a `TileMapLayer`; `MAP_TRAVERSAL.md:43-46`
specifies arbitrary-angle segments. A `TileMapLayer` cannot hold one. *Decision:* M1's map is
`map_013`, a stone-corridor **dungeon** — and `MAP_TRAVERSAL.md:46-48` rules that "built
structures (towns, interiors, platform props) stay on-grid." So M1 is on-grid legitimately, and
the conflict is deferred to the first organic outdoor map. *Consequences:* M1 does not resolve
the contradiction; it is filed (ADR-006) and avoided.

**ADR-008 — Placeholder rig now, PixelLab spike when authorized.**
*Context:* AB-002 forbids a baked sheet; PixelLab exposes only OAuth tools, unauthenticated.
*Decision:* build the 11-layer rig with correct seams and placeholder textures; the brief's
ruled fallback. *Consequences:* the renderer is placeholder-backed and the PR says so; swapping
in real art is per-layer and touches no logic.

**ADR-009 — Traversal expectations live in a JSON vectors file.**
*Context:* a test that reads `Player.RUN_SPEED` cannot fail when `RUN_SPEED` changes. *Decision:*
`tests/traversal_vectors.json`, hand-transcribed from MAP_TRAVERSAL, reusing the
`rng_vectors.json` pattern. *Consequences:* the numbers are pinned to the doc, not the code.

**ADR-010 — Negative controls are mandatory alongside every positive assertion.**
*Context:* `gravity = 0` passes every positive movement assertion. *Decision:* each number ships
with a control past the cap. *Consequences:* the suite tests a discriminating gate rather than an
always-green one — the discipline `tools/test_validate.py:385` already established.

---

## 5. Style 5 — Paranoid Mode: Edge Case Risk Matrix

Ranked by Risk (Impact x Likelihood). Findings deduplicated across agents; strongest evidence kept.

| # | Scenario | Likelihood | Impact | Risk | Component | File |
|---|---|---|---|---|---|---|
| 1 | Dev returns bare `null` from every Database getter; the crash is indistinguishable from an ES-008 refusal | High | High | **CRITICAL** | Database | `autoload/database.gd:129-140`, `scene_manager.gd:32-33` |
| 2 | No out-of-bounds rule + no fall damage → unrecoverable infinite fall, reachable 4 ways | High | High | **CRITICAL** | Traversal | `MAP_TRAVERSAL.md:70-72`; grep: 0 hits tree-wide |
| 3 | Climb mount and auto-dismount both true at rope ends → 60 Hz FSM livelock | High | High | **CRITICAL** | Climb FSM | `MAP_TRAVERSAL.md:99, 101` |
| 4 | One stale portal ref cascades map erasure in filename-sort order across 333 maps | Med | High | **CRITICAL** | Database | `autoload/database.gd:112-126` |
| 5 | `git diff` cannot see untracked `data/` → green CI, non-runnable `main` | Med | High | **CRITICAL** | CI | `.github/workflows/validate.yml:70` |
| 6 | RNG vectors never diffed against the Python reference → parity claim is one-sided | Med | High | **CRITICAL** | CI / Rng | `.github/workflows/validate.yml:36` |
| 7 | Derived `v0` misses both authored caps (measured 3.31 / 4.93 tiles) | High | High | **CRITICAL** | Traversal | `MAP_TRAVERSAL.md:35-36` + §0.2 |
| 8 | Fixed 0.3 s drop-through window vs. half gravity → ejection in all 30 `water_physics` maps | High | Med | **HIGH** | Traversal §3/§7 | `MAP_TRAVERSAL.md:83-85, 161-162` |
| 9 | Tile→world anchor undefined vs. feet-center pivot → 16 px spawn ambiguity | High | Med | **HIGH** | Map schema | `map.schema.md:32` |
| 10 | 32-bit `run_seed` → all six streams recoverable from one observed draw | Med | High | **HIGH** | Rng | `autoload/rng.gd:46-48` |
| 11 | Drop-through window re-armable → permanent passthrough by mashing | High | Med | **HIGH** | Traversal §3 | `MAP_TRAVERSAL.md:85` |
| 12 | `S` chord collision: a rope through a one-way platform blocks drop-through entirely | High | Med | **HIGH** | Controls / Climb | `CONTROLS.md:20-21` |
| 13 | `run` is a 13th animation token; validator rejects it | High | Med | **HIGH** | FSM naming | `GLOSSARY.md:83`; `validate.py:62` |
| 14 | `project.godot` never sets 640x360 → integer scaler works from 1152x648 | High | Med | **HIGH** | Display | `project.godot:27-32` |
| 15 | No `[physics]` section → tick rate unpinned, and the `v0` correction scales with it | High | Med | **HIGH** | Physics | `project.godot` |
| 16 | `begin_run` never called on map change → draw-index divergence from map 2 | High | Med | **HIGH** | Rng | `autoload/rng.gd:42` |
| 17 | `_state_of` mints an undefined stream in prod and persists it | Med | High | **HIGH** | Rng | `autoload/rng.gd:97-106` |
| 18 | `as` casts reintroduce `null` in all 8 getters | Low | High | **HIGH** | Database | `database.gd:145-183` |
| 19 | `_validate_references` self-disables on schema drift; boot still reports success | Med | High | **HIGH** | Database | `autoload/database.gd:106` |
| 20 | Empty/missing content dir → 120 errors naming innocent files, 0 naming the cause | Med | Med | **HIGH** | Database | `autoload/database.gd:83-97` |
| 21 | ES-007 claims no 64-bit masking needed; `0x846CA68B` overflows signed 64 | Med | High | **HIGH** | Standards | `ENGINEERING_STANDARDS.md:55-56` |
| 22 | Walkable grade never filed → default 45° `floor_max_angle` → stuck in `fall` | Med | Med | **HIGH** | Traversal | `MAP_TRAVERSAL.md:49-50` vs `:167-193` |
| 23 | §1.1 passes gaps unreachable by ~1.7x; no validator implements the envelope | High | Med | **HIGH** | Validation | `MAP_TRAVERSAL.md:57-64` |
| 24 | Drop-through mask timer survives death, respawn, and map change | Med | Med | **HIGH** | Traversal §3 | `MAP_TRAVERSAL.md:83` |
| 25 | Re-entrant `change_map`; `_pending_spawn` conflates 3 cases | Med | Med | **HIGH** | SceneManager | `scene_manager.gd:20-23, 31-45` |
| 26 | `Vector2` is f32 client-side; Elixir has only f64; no tolerance ruled | High | Med | **HIGH** | GameState | `game_state.gd:129-134` |
| 27 | Save format unowned; Godot's default at M6 is code execution from `user://` | Med | High | **HIGH** | Persistence | `PERSISTENCE.md:177` → nowhere |
| 28 | Boot gate asserts a string, not the count | High | Low | **MED** | CI | `validate.yml:92` |
| 29 | Double pixel snapping → 1 px player-vs-background jitter at 2.1333 px/frame | High | Low | **MED** | Rendering | `project.godot:53-54` + `CAMERA.md:65-66` |
| 30 | Coyote time spends 0.23 tiles of the apex budget; chord `Space` double-books the jump buffer | Med | Med | **MED** | Controls | `CONTROLS.md:95-96` |
| 31 | `test_rng.gd` hangs 10 min on a bad vectors file; the guard is unreachable | Low | Med | **MED** | Tests | `tests/test_rng.gd:22-26` |
| 32 | Converter wipes `data/` before writing; dup check runs after the write | Low | High | **MED** | Build | `yaml_to_tres.py:161-166` |
| 33 | YAML 1.1: `010` → `8`; `-.inf` → unloadable `.tres`; ungated | Low | High | **MED** | Build | `yaml_to_tres.py:84` |
| 34 | Roundtrip cannot catch a dropped field whose authored value equals the default (258 live files) | Med | Med | **MED** | Tests | `roundtrip_check.py:32-34` |
| 35 | `coerce` never recurses → 17 nested paths mix int/float for the same key | High | Low | **MED** | Build | `yaml_to_tres.py:99-105` |
| 36 | `loaded_count` summed before quarantine | High | Low | **MED** | Database | `database.gd:53-59` |
| 37 | RNG test leaks 58 objects, prints `ERROR:`, exits 0 | High | Low | **MED** | Tests | `tests/test_rng.gd` |
| 38 | Duplicate id at runtime silently drops one resource; count unchanged | Low | Med | **MED** | Database | `database.gd:97` |
| 39 | Wrong-class `.tres` absorbed into the wrong table without a word | Low | Med | **MED** | Database | `database.gd:83-97` |
| 40 | Boot dead-end: title fallback unreachable because `current_scene` is non-null | Med | Med | **MED** | SceneManager | `scene_manager.gd:36-37` |
| 41 | No dismount rule for horizontal loss-of-overlap with a climbable | Med | Low | **MED** | Climb FSM | `MAP_TRAVERSAL.md:101-103` |
| 42 | Moving platforms: `speed` unbounded, `path` not distinct, "parented motion" is the wrong idiom, no crush rule | Low | Med | **MED** | Traversal §5 | `map.schema.md`; `MAP_TRAVERSAL.md:119` |
| 43 | Autoload order puts `Rng` last; a boot-time roll draws from a zero-seeded stream | Low | Med | **MED** | Autoloads | `project.godot:21-25` |
| 44 | No caching; every PR runs the full pipeline twice | High | Low | **MED** | CI | `validate.yml:8-10, 53-61` |
| 45 | Export path never exercised; `.remap`/PCK enumeration is untested inference | Low | Med | **MED** | Database | `database.gd:88-92` |
| 46 | Shared mutable Resources; "immutable at runtime" documented 8x, enforced 0x | Med | Low | **MED** | Database | `database.gd:62-81` |
| 47 | `uniform()` has one hardcoded test pair, no cross-language vectors | Med | Med | **MED** | Rng tests | `tests/test_rng.gd:65-66` |
| 48 | `client`/`server` tags are comments with no enforcement | Med | Low | **MED** | GameState | `game_state.gd:9-11` |
| 49 | CI declares no `permissions:` block | Low | Med | **LOW** | CI | `validate.yml:12-19` |
| 50 | Unpinned PyYAML/Python while `data/` bytes depend on `repr()` float formatting | Low | Med | **LOW** | CI | `validate.yml:23, 27` |
| 51 | `yaml_to_tres.py` write sink lacks the containment belt `wiki_gen.py` has | Low | Low | **LOW** | Build | `yaml_to_tres.py:123-137` |
| 52 | `_rotl32` overflows for `k >= 31` (unused today) | Low | Low | **LOW** | Rng | `autoload/rng.gd:132-133` |

---

## 6. Add-on pressure tests

### 6.1 Scale stress — 100x traffic, team doubles

**1 map → 333** breaks at the *node stack*, not the loader: 333 authored scenes is ~4,000
duplicated nodes, and any ES amendment touching the stack becomes a 333-file edit no tool can
verify. ADR-001 prevents this for free, now. The loader is fine — 0.19 s measured.

**1 player → MMO:** `GameState` is a per-process singleton holding one character. The
`client`/`server` tags are the right instinct; the *container* is wrong. `position`/`velocity`
live on the save facade and invite the M1 player controller to write global state every physics
tick.

**Team doubles:** the binding constraint is that **no autoload API has any compile-time or
test-time gate**. Verified three ways — mistyped autoload calls resolve at runtime even with
`class_name`, and `--check-only` exits 0 while printing `Compilation failed`, so it cannot be a CI
gate. With one author this is survivable; with four it means every rename is a silent break.

**Content 10x:** ~12,000 resources projects to ~2 s boot / ~250 MB. That is the trigger to
reconsider, and not before.

### 6.2 Hidden costs

1. **Debugging.** Four of six realistic content faults produce no output or output naming the
   wrong file. MTTR for "one of 1197 is subtly wrong" is minutes if it is a broken reference and
   **days** if it is a duplicate id, wrong class, empty directory, or silently-defaulted field —
   because the boot is byte-identical to a healthy one.
2. **Onboarding.** `_lookup` reads as the opposite of what it does in the build a newcomer runs.
   The contract erodes from the call-site end.
3. **Velocity.** M1 multiplies Database call sites from one to dozens. Every fix here is ~10x
   cheaper before that than after.
4. **CI economics.** A 110 MB download and a full re-import wrap an 8.5 s suite, twice per PR.
5. **Review theatre.** 1197 committed `.tres` mean the only real reviewer is the `data/` gate —
   which has a hole (§0.6).

### 6.3 Principle violations

- **SRP:** `GameState` mixes account-scoped client prefs with the per-character server record in
  one flat namespace (`game_state.gd:136-143`) — different files, lifetimes, and trust levels.
- **Dependency inversion:** `Database` addresses its own members by string via `get()`
  (`database.gd:56, 102-103`), defeating static typing in the file that most needs it; the dir→type
  map is restated in three places.
- **Least privilege:** CI declares no `permissions:` block; `Rng` exposes `drop`/`crit`/`enhancement`
  as globals callable from any client script.
- **Don't repeat yourself:** the dir→type mapping (×3); the `data/` root path spelled two ways.
- **Fail fast:** inverted — the *dev* build is the one that continues with corrupt state.

### 6.4 Strangler fig

The genuinely lucky property here is that **there is nothing to strangle**: `change_map` has
never succeeded, `maps/` does not exist, and no map scene has been authored. The migration is
therefore a greenfield choice made once, at M1, at zero cost — and deferred it becomes a
333-file rewrite. The strangler pattern's usual cost (running two systems in parallel) does not
apply. Take the free option.

### 6.5 Success metrics

| Metric | Definition | Source | Target |
|---|---|---|---|
| CI wall clock | p50 of green runs on `main` | `gh run list --json` | < 3 min |
| Flake rate | same `headSha`, differing conclusions | `gh run list` grouped | < 1%, baselined **before** M1 adds physics |
| Lead time | merge time − first branch commit | `git log` + `git merge-base` | trend only |
| MTTR on `main` | red run → next green run | `gh run list --branch main` | < 1 h |
| Defect rate | `fix(` commits ÷ feature commits per milestone | `git log --oneline` | trend only |

One `tools/ci_metrics.py`, ~40 lines, run manually at each milestone close. **Do not measure line
coverage** — with 860 LOC of mostly field declarations it would read ~90% while ES-008 is
entirely untested.

### 6.6 Before vs after

```
BEFORE                                    AFTER
Database ──1197 .tres──> tables           Database ──1197 .tres──> tables
   │  (8 getters, 0 callers)                 │  (getters exercised by tests/test_database.gd)
SceneManager ─> "res://maps/<id>.tscn"    SceneManager ─> maps/map.tscn + inject MapData
   └─ DIR DOES NOT EXIST, always false       └─ map.tscn instances maps/geometry/<id>.tscn
GameState (30 vars, 0 callers)            GameState (server record) + player node owns pos/vel
EventBus (0 signals)                      EventBus (map_changed, emitted by the arriving scene)
Rng.begin_run once at boot                Rng.begin_run per map session
main.tscn -> prints 2 lines, stops        main.tscn -> change_map(map_013) -> playable
```

### 6.7 Assumptions audit

| # | Assumption M0 baked in | Status | Cheapest validation |
|---|---|---|---|
| 1 | 1197 resources at boot is affordable | **VALIDATED** — 0.19 s / 25 MB | done |
| 2 | One `.tscn` per map is the right unit | **FALSE** — 90% is already data | build the generic scene; see if map #2 needs code |
| 3 | Committed `.tres` is cheap and self-verifying | **VALIDATED** (2.66 MB pack) but the gate has a hole | `git status --porcelain` |
| 4 | Content ids are globally unique | **TRUE**, enforced at build | already gated |
| 5 | Exported builds resolve `.tres` via `.remap` | **UNVERIFIED — never run** | one CI export step |
| 6 | `Database`'s public API works | **UNVERIFIED — 0 callers, 0 tests** | `tests/test_database.gd` |
| 7 | Quarantine keeps a session alive | **FALSE in dev** — the path is unreachable | assert it in the smoke test |
| 8 | A run = a process lifetime | **FALSE per ES-007** — a run is a map session | move `begin_run` |
| 9 | The 640x360 policy is honored | **FALSE** — no viewport size set | read `project.godot` |
| 10 | The derived `v0` produces the headline apex | **FALSE** — measured 3.31 tiles | §0.2 |
| 11 | Godot 4.7 everywhere | **VALIDATED** | done |

### 6.8 Compact & optimize

| Delete / replace | Where | Saves |
|---|---|---|
| `_TABLES` + 3 `get()` reflection sites | `database.gd:14-22, 56, 102-103` | 12 lines, restores static typing |
| `schema` + `references` fields | `resources/*.gd`, `yaml_to_tres.py` | **151 KB of shipped payload** (8.8%), 16 doc lines — runtime never reads them |
| `layers_preset` | `map_data.gd:35` + schema | a dead field x333 (issue, not M1 code) |
| `"res://maps/%s.tscn"` | `scene_manager.gd:33` | prevents ~332 duplicated scenes |
| `Rng extends Node` → `RefCounted` core | `rng.gd:1` | 58 leaked objects; makes it testable |
| `roundtrip_check.py:45-47` | dead at top level | ~5 lines |
| Seven test commands → `tools/test.sh` | CI + local | removes drift |

Nothing in M0 reimplements a Godot built-in. `Rng` deliberately avoids
`RandomNumberGenerator` and the reasoning (`rng.gd:6-10`) is correct.

---

## 7. Executive Summary

**Verdict.** M0 is a genuinely well-reasoned skeleton — the converter parsing `@export` out of the
Resource classes, the two-language round-trip, the integer-only RNG vectors, and the deliberately
empty EventBus are all better than typical. Its defining weakness is that **almost none of it has
ever executed**: three of five autoloads have zero callers, eight `Database` getters are
unexercised, and the one code path M1 depends on most (`change_map`) has never once succeeded.
The biggest risk is not any single bug but that the error contract behaves *backwards in the
build everyone develops in*, so the first person to write a Database call site will observe a
crash and "fix" it by violating the contract.

**Top 3 actions.** (1) Contain the assert unwind — 30 minutes, and it is the only finding named
independently by three agents. (2) Rewire `change_map` to one generic scene before M1 sets a
precedent — free now, a 333-file migration later. (3) Replace `git diff` with
`git status --porcelain` in the `data/` gate — 5 minutes, and it is the only finding that lets a
green `main` be non-runnable.

**Confidence.**

| Recommendation | Confidence | What would raise it |
|---|---|---|
| Assert unwind is real and inverts ES-008 | **High** — reproduced on 4.7.stable | — |
| Derived `v0` misses the apex | **High** on direction/cause; **Medium** on magnitude | measure against M1's final player shape (planned) |
| CI gate holes | **High** — `git diff` semantics are definitional | — |
| One generic map scene is correct | **High** — 90% of map content is coordinate-bearing | build it; see if map #2 needs code |
| `run_seed` entropy weakness | **High** on the fact; **Medium** on urgency | it is unexploitable pre-server |
| Out-of-bounds softlock | **High** on absence; **Medium** on reachability | reachable in M1 only via spawn placement |
| Movement needs M2's parity discipline | **Low — rejected** | a written reconciliation algorithm would change this |

**Paranoid Verdict — the scariest thing found.** The chain that ends in an *infinite, undamaging,
unrecoverable fall*. The design commits in writing to no fall damage at any height and has never
written down what the bottom of a map is — a tree-wide grep returns literally zero hits. That is
safe only while nothing can put the player outside the playfield, and at least four mechanisms
can: a spawn id resolving to nothing places the player at origin outside the terrain
(`take_pending_spawn()` returns the same `&""` for "consumed" and "never set", and `Database`
never validates `portals.target_spawn`); a drop-through window expiring while the body is still
inside the platform lets depenetration pick an arbitrary exit; a moving platform pushing a player
into geometry has no crush rule anywhere; and a foothold steeper than the unfiled walkable grade
leaves the player pinned in a `fall` that never ends. Any of the four produces a fall that cannot
damage, cannot kill, cannot respawn, and is explicitly not persisted. It is invisible to every
headless test M1 plans to write, and it is produced entirely by the **absence** of a rule.

---

## Fixing Plan

Every item traces to a finding above. Items marked **[M1]** are in this milestone; **[ISSUE]**
goes to the owner channel; **[LATER]** is filed and scheduled.

### Phase 1: Critical fixes (do immediately)

**1.1 [M1] Contain the assert unwind** — §0.1
*Fix:* add `func _fail(msg: String) -> void: push_error(msg); assert(false, msg)`; replace the
three `assert(false, m); push_error(m)` pairs. *Files:* `autoload/database.gd` (2 sites),
`autoload/rng.gd` (1). *Effort:* 30 min.

**1.2 [M1] Rewire `change_map` to one generic scene** — ADR-001
*Fix:* delete `"res://maps/%s.tscn"`; load `maps/map.tscn` and inject `MapData`; instance
`maps/geometry/<map_id>.tscn` from inside it. *Files:* `autoload/scene_manager.gd`,
`maps/map.tscn`, `maps/map.gd`, `maps/geometry/map_013.tscn`. *Effort:* 4 h.

**1.3 [M1] Fix the `data/` CI gate** — §0.6
*Fix:* `git status --porcelain data/ | tee /dev/stderr | (! grep -q .)`. *Files:*
`.github/workflows/validate.yml`. *Effort:* 5 min.

**1.4 [M1] Diff the RNG vectors against the Python reference** — §0.6
*Fix:* `python3 tools/rng_reference.py --vectors | diff -u - tests/rng_vectors.json`. *Files:*
`.github/workflows/validate.yml`. *Effort:* 5 min.

**1.5 [M1] Retune `v0`; pin the tick rate** — §0.2, ADR-002
*Fix:* solve `v0` empirically against M1's real player shape; add
`[physics] common/physics_ticks_per_second=60`; record the derivation with its `##` citation.
*Files:* `project.godot`, the player's constants. *Effort:* 1 h.

**1.6 [M1] `project.godot` display chain** — §5 #14
*Fix:* `window/size/viewport_width=640`, `viewport_height=360`, `mode=3`, `borderless=true`; add
`[input]` for the six M1 actions; add `[importer_defaults]` for Filter OFF / Mipmaps OFF / Fix
Alpha Border ON. *Effort:* 30 min.

**1.7 [M1] Name the locomotion state `walk`** — §0.3. *Effort:* 0 (just don't type `run`).

**1.8 [M1] Climb mount is edge-triggered** — §5 #3
*Fix:* mount on `is_action_just_pressed`, not held. *Effort:* 15 min.

**1.9 [M1] Two-pass reference validation; drop the row, not the map** — §5 #4
*Fix:* collect broken keys in pass 1, erase in pass 2; erase the offending portal from
`portals`, not the key from `_maps`. *Files:* `autoload/database.gd:112-126`. *Effort:* 1 h.

### Phase 2: High-priority (this sprint)

**2.1 [M1] `tests/test_database.gd`** — ES-008 is 100% untested. Assert: unknown id returns
non-null with `id == "MISSING"`; logs once per unique id; broken ref drops the row not the map;
`loaded_count` equals the source YAML count. *Effort:* 2 h.

**2.2 [M1] Movement suite with negative controls** — ADR-009/010. `--fixed-fps 60` +
`await physics_frame` + a tick-budget watchdog; expectations from
`tests/traversal_vectors.json`. *Effort:* 1-2 days.

**2.3 [M1] Boot gate asserts the count** — `grep -q "Database loaded $(find docs/50_content -name '*.yaml' | wc -l)"`. *Effort:* 10 min.

**2.4 [M1] `Rng.begin_run` per map session** — §5 #16. *Effort:* 5 min.

**2.5 [M1] Out-of-bounds leash** — §0.4. A code-side safety net a later ruling can tighten:
below `size_tiles.h + N`, return to the map's `main` spawn. *Effort:* 5 lines.

**2.6 [ISSUE] `run_seed` entropy** — widen 32 → 128 bits. ES-007 is change-controlled (Law 5);
owner channel. *Effort:* ~10 lines once ruled.

**2.7 [ISSUE] Save file format** — rule `store_var`/`allow_objects=false` or JSON before M6
defaults to `ResourceLoader` on `user://`.

**2.8 [LATER] `RngCore extends RefCounted`** — stop leaking 58 objects; add the `ERROR` grep to
the RNG and round-trip CI steps. *Effort:* 30 min.

### Phase 3: Medium (next sprint)

**3.1** `_validate_references` schema-drift guard (`database.gd:106`) — 15 min.
**3.2** `if table.is_empty(): _fail(...)` in `_load_dir` — kills the 0-of-120 attribution
failure — 10 min.
**3.3** Duplicate-id and wrong-class guards in `_load_dir` — 30 min.
**3.4** `loaded_count` after quarantine — 15 min.
**3.5** Converter atomic-rename; move the dup check before the write — 45 min.
**3.6** Cache Godot + `.godot/`; add a concurrency group — 25 min.
**3.7** `tools/test.sh` single entry point — 15 min.
**3.8** Roundtrip default-masking hole (258 live files) — 30 min.
**3.9** `change_map` re-entrancy guard; `has_pending_spawn()` — 30 min.
**3.10** Delete `_TABLES` reflection; hold dictionaries directly — 30 min.
**3.11** Strip `schema`/`references` from shipped resources — 151 KB — 30 min.
**3.12** Double pixel-snapping jitter — snap the camera only — 1 setting.

### Phase 4: Low-priority cleanup (when touching these files)

*`.github/workflows/validate.yml`:* `permissions: contents: read`; pin PyYAML and Python; assert
`godot --version`; add `WARNING` to the boot grep.
*`autoload/rng.gd`:* `_rotl32` guard for `k >= 31`; `_state_of` must not persist an invented
stream.
*`tools/yaml_to_tres.py`:* containment belt on the write sink; widen the `@export` regex to match
`@export_range`; catch `FileNotFoundError`; recurse `coerce`; gate YAML 1.1 number resolution.
*`tools/roundtrip_check.py`:* delete the dead `extra`-keys branch; group failures by key before
truncating at 40.
*`autoload/game_state.gd`:* split account-scoped prefs from the per-character record; move
`position`/`velocity` onto the player node.

### Issues to file (doc/schema — never patched in code)

1. Out-of-bounds / kill-plane rule — MAP_TRAVERSAL (**blocks nothing in M1; leashed in code**)
2. Tile→world anchor vs. feet-center pivot — map.schema.md (**M1 assumes bottom-center**)
3. Walkable grade / `floor_max_angle` — MAP_TRAVERSAL:49-50 promises an OQ that was never filed
4. `S` chord: drop-through vs. climb-down priority — CONTROLS/MAP_TRAVERSAL
5. Drop-through window under `water_physics` — MAP_TRAVERSAL:83-85 vs :161-162
6. §1.1's caps pass physically unreachable gaps (`R = 2.8X − 0.56X²`)
7. `SPAWN.md`'s `walkable_extent_tiles` cites footholds and a `validate.py` computation that do
   not exist
8. `layers_preset` is a dead field — one value, never defined, cannot have a second
9. `map.npcs` carries ids with no coordinates — 310 maps will be hand-placed
10. ES-007: `run_seed` is 32 bits (owner channel)
11. ES-007: the "no 64-bit masking needed" claim is false — `0x846CA68B` overflows signed 64
12. Save file format is unowned — PERSISTENCE:177 delegates to a doc that never takes it

### Dependency graph

- 1.2 (generic map scene) depends on 1.1 — `change_map`'s only Database call site null-derefs
  until the unwind is contained.
- 2.1 (`test_database.gd`) depends on 1.1 — the behavior it asserts is unreachable in dev today.
- 1.9 depends on 1.1 — fixing the unwind *activates* the cascade, which is currently dev-dead-code.
- 2.2 (movement suite) depends on 1.5 and 1.6 — the numbers and the tick rate must be pinned first.
- 2.5 (leash) depends on 1.2 — spawn placement is where the player can land out of bounds.

### Estimated total effort

| Phase | Effort |
|---|---|
| Phase 1 | ~1.5 days |
| Phase 2 | ~2.5 days (of which the movement suite is 1-2) |
| Phase 3 | ~1 day |
| Phase 4 | opportunistic |
| Issues | owner-channel; not on this critical path |
| **Total** | **~5 days**, of which **~3 is M1 itself** |
