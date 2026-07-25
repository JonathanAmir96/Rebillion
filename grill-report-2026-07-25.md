---
plugin: grill
version: 1.2.3
date: 2026-07-25
target: /home/jonathan-amir/Work/Rebillion (worktree: program-plan)
style: Hard-Nosed Critique + Roadmap (style 2), aimed at coding readiness
addons: assumptions audit, principle violations, compact & optimize
agents: architecture, testing, error-handling, security, contradiction-hunt
---

# Grill Report — Can we start coding?

**Short answer: not on Monday, but on Wednesday.** The design work is genuinely
above average — every load-bearing gameplay number is ruled, derived, and
arithmetically self-consistent across four documents. What is broken is the
*layer above the design*: the build gate that is supposed to prove content is
valid, and the summary documents the implementer reads first.

Three independent agents reproduced the same root defect without coordinating.
That is the finding that matters.

---

## The one defect that produces most of the others

`tools/validate.py` — the sole gate on 1,197 content files, the thing
`CODING_PASS_BRIEF.md:63` calls load-bearing ("*A failing validate must fail the
build — never import unvalidated content*") — **treats "I could not check this"
as "this is fine"** in four separate code paths.

Empirically reproduced, target repo untouched:

| Injected | Reported | Exit |
|---|---|---|
| 133 skill files overwritten with unparseable YAML | `0 failure(s), 26 warning(s)` | **0** |
| One monster file with a YAML syntax error | `0 failure(s)` | **0** |
| One monster file with an invalid UTF-8 byte | `0 failure(s)` | **0** |
| `schema:` key absent from a content file | *no output at all* | **0** |
| `schema:` key typo'd (`.mdx`) | `[WARN] ... file NOT checked` | **0** |
| `--allow-missing` (the documented batch flag) | raid-door gate silently off | **0** |

**204 content files (133 skills + 71 quests) have zero inbound references from
any other content file.** Those are the total blind spot: corrupt one and
nothing anywhere notices. The other 993 are caught only *incidentally*, by a
different file failing to resolve a reference — and the error names the innocent
file, never the broken one.

The irony is on the screen. `validate.py:1314-1316` carries this comment about
the *adjacent* skip path:

> `# A silent skip here is the worst failure mode available: the file passes with`
> `# 0 failures while being wholly unvalidated, which is indistinguishable from`
> `# success. Say something instead.`

The author diagnosed it exactly, fixed the neighbour, and left the parse-error
skip five lines above unguarded — and made the neighbour a `warn`, which
`validate.py:1405` (`return 1 if rep.has_fail() else 0`) never gates on.

**Everything downstream inherits this.** M0's Definition of Done is "all content
files convert to `.tres`". The converter will meet 133 destroyed files that the
validator green-lit.

---

## [CRITICAL] findings

### C1 — `validate.py` swallows unparseable YAML
`tools/validate.py:1303-1311`. `except Exception as e: continue` — `e` bound,
never used. Also `if not isinstance(data, dict): continue` on the next line.
**Fix:** `rep.fail(3, rel(f), 0, "unparseable: %s" % e)` before each `continue`.
**Effort: 15 min.** This is the highest-leverage 15 minutes in the repo.

### C2 — Missing or typo'd `schema:` key = unvalidated, build green
`tools/validate.py:1312-1322`. Absent key → `sch is None` → guard skipped →
zero output. Typo'd key → `rep.warn`, which never gates. `REQUIRED[kind]` can
never fire "missing required field `schema`" because the check is gated on the
key it validates. **Absent == pass.**
**Fix:** `rep.fail`; move the report outside `if sch is not None`; allowlist
`ART_BIBLE.yaml` (the one legitimate schema-less YAML — 1197 of 1198 validate).
**Effort: 15 min.**

### C3 — Unanchored ID validation → stored XSS in the generated wiki
`tools/validate.py:970-1000` — `id_category` does `startswith(pref + "_")`,
`parse_id_num` does `re.search(r"(\d+)$", idv)`. Nothing checks the middle.
`tools/wiki_gen.py:682` interpolates the id **raw** into a single-quoted
attribute; `wiki_gen.py:226` raw into an `href`. `esc()` at `wiki_gen.py:201-203`
does not escape `'`, so routing through it would not close the hole either.

```yaml
- id: "item_equip_0001'><script>alert(1)</script><b x='0001"
```
passes with `0 failure(s), 0 warning(s)`, exit 0, and lands verbatim in
`wiki/items/index.html`. Any contributor — or agent batch — who can land a
content YAML gets script execution in every wiki reader's browser.

**Fix at the root, one line in `check_id`:**
`if not re.fullmatch(r"[a-z0-9_]+", idv): rep.fail(...)`. Closes every
downstream sink at once. **Effort: 10 min.**

### C4 — `wiki_gen.py` writes outside `--out` (path traversal)
`tools/wiki_gen.py:443` (also 504, 536, 582) joins the YAML `id` straight into
a filesystem path. Reproduced: `id: ../../../../../ESCAPED_THE_WIKI` wrote five
levels above the output dir. C3's fix covers this too; add a realpath assert.
**Effort: 15 min.**

### C5 — The seeded RNG algorithm is specified nowhere, and the spec is circular
`CODING_PASS_BRIEF.md:46-47` states the requirement:
> the algorithm **must be specified**, not inherited from whatever `randi()` happens to do.

It is then never specified. `grep -r 'xorshift|pcg32|mersenne|splitmix|wyrand'`
across the whole tree returns **zero hits**. Thirty-plus docs reference "the one
seeded RNG service" as an architectural box; none names a generator, a seed
derivation, or a stream-splitting rule. `GAMEPLAY_SIMULATION.md:205-207` closes
the loop: *"the vectors pin the RNG algorithm"* — and the vectors are M2's
deliverable, so the algorithm is whatever the M2 developer happens to type.

Compounding: §7 variance is `rng.uniform(0.92, 1.08)`, a **float** draw. Even
given an identical integer core, GDScript's `randf_range` and Elixir's
`:rand.uniform_real` map bits to doubles differently. `GAMEPLAY_SIMULATION.md`
demands bit-for-bit parity.

**Failure:** M2 writes `CombatMath` on Godot's PCG32, authors vectors from its
output, ships green. The Elixir port uses `:rand` exsss. Neither can reproduce
the other from any seed. The parity CI goes red months later — the exact
divergence §0.1 exists to prevent.

**Fix:** pick xoshiro128\*\* or PCG32, ~30 lines of pseudocode into
`ENGINEERING_STANDARDS.md`, fix `uniform(a,b)` as
`a + (b-a) * (next_u64() >> 11) * 2^-53`, define stream separation for
hit/crit/variance/drop. **Change-controlled (Law 5) — needs an owner directive
and an `ES-` amendment. Must land BEFORE M2, not at it. Effort: 0.5–1 day.**

### C6 — The job roster is one full wave stale in the two docs the coding pass reads first
Canon (`docs/00_vision/SCOPE.md:22-23`, `JOBS.md:828`, `ID_REGISTRY.md:277`,
and disk): **5 lines, 14 specs, 133 skills → 20 JobData resources.**

| Says | Where | Reality |
|---|---|---|
| 15 job resources, 4 lines, 10 specs | `docs/20_schemas/job.schema.md:10,37,62,64` | 20 / 5 / 14 |
| 98 skills | `CODING_PASS_BRIEF.md:89`, `skill.schema.md:11` | 133 on disk |
| 15 jobs | `CODING_PASS_BRIEF.md:93` | 20 |
| lines = bulwark/keeneye/weaver/flicker | `memory/projectbrief.md:63` | + `ironfist` |
| one weapon per line | `job.schema.md:66,88` | 2–3 per line, 10 types |

Nothing catches it: `validate.py:204` notes *"20_schemas/job.schema.md is
deliberately absent — JobData is a derived Resource"*. It is the one schema with
zero content files and zero validator coverage. Meanwhile `validate.py:77-79`
already accepts `ironfist`, so content and validator agree and only the schema
is wrong.

**Failure:** `CODING_PASS_BRIEF.md:97` says *"the schema wins"*. The M5 dev
trusts `job.schema.md`, emits 15 resources, and finds 20 authored `ironfist`
skill files that no job can reference. **Effort: 1–2 h.**

### C7 — 84 equipment IDs are marked "Authored" and do not exist
`docs/ID_REGISTRY.md:118,130-146` lists the 6 new weapon types ×T1–T12
(`0401`–`0472`) and the `tower` shield class under a column headed **Authored**.
`grep -c "id: item_equip_0[45][0-9][0-9]"` → **0**. Highest minted equip ID is
`0376`. `SCOPE.md:25` propagates it as 316 equip items; disk has 232 — the gap
is exactly 84.

The content file was honest (`weapons.yaml:19-23`: *"STILL TO AUTHOR (flagged,
not silently skipped)"*). Law 4 was honored at the content layer and broken at
the summary layer.

**Worse — the same two ladders are minted at two different blocks.**
`ITEMS.md:339-343` puts `knuckle` at `0025`–`0030` and `armbow` at `0031`–`0036`
(T1–T6); `ID_REGISTRY.md:141,144` puts them at `0425`–`0436` / `0461`–`0472`
(T1–T12); `ITEMS.md:355` adds a *third* placement at `0303`–`0314`. IDs are
immutable (Law 3) — **whichever gets authored first permanently forecloses the
others.** **Effort: 1 h to rule + registry fix; 2 h content authoring.**

### C8 — The server schema cannot store five things the client calls persisted truth
`DATABASE_PERSISTENCE.md:113` claims total coverage: *"Every row of
`PERSISTENCE.md` §2 ... lands below."* Grep counts in that file: `ironfist` 0,
`spec` 0, `current_map` 0, `in_combat` 0, `rested_exp` 0.

| Client (`PERSISTENCE.md`) | Server (`DATABASE_PERSISTENCE.md`) |
|---|---|
| `:36` `nickname` | `:124` `name text unique` |
| `:37` `exp` / `exp_into_level` | `:140` `exp_total bigint` |
| `:39` `spec_rechoice_available_at` | **no column** |
| `:38` `rested_exp` + last-logout ts | **no column** |
| `:51` `current_map`/`spawn_point`/`transit` | **no column** |
| `:254` in-combat flag "survives logout" | **no column** |
| — | `:125` `job_line enum -- novice\|bulwark\|keeneye\|weaver\|flicker` (**no `ironfist`**) |

The in-combat one is an exploit, not a gap: `PERSISTENCE.md:254` says the flag
survives logout *specifically to stop quit-to-escape*, and there is nowhere for
it to survive. **Effort: 3–4 h.**

### C9 — Save import validates shape, never provenance
The local save at M6 is plaintext and unsigned. Import checks legality
(`≤` every structural ceiling) and never provenance; the anti-replay lock is
keyed on a field inside the attacker's own unsigned file.

**Exploit:** text-edit a save to Lv 82, 2,000,000,000 `shards`, a bank of +9
legendaries — ~9.2 years of max-rate farming per import, repeatable across slots
and accounts. **Effort: 0.5 day design + 1 day implementation. Decide before
M6 freezes the `GameState` shape.**

### C10 — The flagship gacha pack is unbuyable
`GACHAPON.md:123-124` sells a **10+1** ticket pack; `GACHAPON.md:43` caps
purchases at *"At most **10 tickets per account per week**"* — and the pack text
says the bonus counts. 11 > 10. This sits inside the amendment-locked set
(CLAUDE.md standing commitments), so it cannot be tuned away: it needs a `PA-`
amendment. **Effort: owner ruling, 15 min.**

---

## [HIGH] findings

### H1 — `oq_check.py` reports a false green from any directory except repo root
`tools/oq_check.py:55` `def open_questions(root=".")`, `:93` `found = open_questions()`.
Every other tool anchors on `REPO = dirname(dirname(abspath(__file__)))`; this
one trusts `cwd`. From `/tmp` it scans zero files and prints *"no open questions"*,
exit 0. It never reports how many files it scanned, so zero and clean are
indistinguishable. **Fix: one line + print the count. Effort: 10 min.**

### H2 — `oq_check.py` cannot see a nested bullet, or a second section
`oq_check.py:31` `BULLET = re.compile(r"^[-*] .*(?:\n(?![-*] |#).*)*", re.M)` —
an indented bullet starts with a space, so the lookahead passes and it is
absorbed as a *continuation* of the parent. If the parent opens
`- **Resolved —`, `CLOSED` matches the flattened text and the nested question
vanishes. Reproduced: a real question nested under a Resolved bullet → *"no open
questions"*, exit 0. Separately `:68` uses `SECTION.search`, not `finditer`, so
only the first `## Open Questions` per file is scanned.
**Fix:** `(?!\s*[-*] |#)` and `finditer`. **Effort: 30 min.**

### H3 — The documented batch flags disable the raid-door gate
`validate.py:1049`: `if scope is None and not allow_missing:` wraps both the
`dead_end` reconciliation **and** the `open_condition` raid-door check.
`tools/README.md:50` documents `--allow-missing` as the normal staged-batch flag,
and CLAUDE.md's workflow is region-scoped batches — **so the working invocation
never checks the doors.**

| invocation | open_condition failures | exit |
|---|---|---|
| `validate.py` | 1 | 1 |
| `validate.py --allow-missing` | 0 | **0** |
| `validate.py --scope 1-400` | 0 | **0** |

`CODING_PASS_BRIEF.md:181` warns an unimplemented `open_condition` check
"silently opens every door". The validator built to catch that has the same
fail-open shape one level up. **Effort: 30 min.**

### H4 — No unknown-field gate on portals; a typo'd `level_gate` opens arc-2
`validate_map()` (`validate.py:767-773`) checks only `kind` and `open_condition`
inside a portal. No `ALLOWED_PORTAL` set. Only **2** portals in the whole tree
carry `level_gate` (map_125 Lv 40 Deepway, map_318 Lv 70 arc-2). Reproduced:
`level_gate` → `level_gates` on map_318, exit **0**. A one-character typo opens
arc-2 to a Lv 1 character with a green build.

The validator already knows this argument — `validate.py:838` added exactly this
gate for item rows: *"Without this a typo'd key (`stacks` for `stack`) is a
silent no-op at .tres conversion."* Portals, `interactables`, `spawn_zones`, and
monster `abilities` never got it. **Effort: 1 h.**

### H5 — `OPERATIONS_RUNBOOK.md` does not exist; 11 docs resolve into it
`ls docs/70_integrations/OPERATIONS_RUNBOOK.md` → **No such file.** It is cited
as the owner of a *closed* question by `CODING_PASS_BRIEF.md:187`,
`TELEMETRY_ANALYTICS.md:206`, `AUTONOMOUS_MAINTENANCE.md:122`,
`GAMEPLAY_SIMULATION.md:547`, `GACHAPON.md:201` (the store kill-switch),
`SERVER_LOGGING_SPEC.md:525`, `ROLE_BACKEND_ENGINEER.md:22`, and four more.
`INCIDENTS.md` and `LIVE_OPS.md` are also cited and missing.

The dependency traces end to end and is broken:
`AUTONOMOUS_MAINTENANCE.md:43` → *"Unowned — the flagged APM gap"* →
`TELEMETRY_ANALYTICS.md:206` → *"**Resolved** — owned by a new
`70_integrations/OPERATIONS_RUNBOOK.md`"* → file does not exist.

**The word "Resolved" is what makes this dangerous.** `oq_check.py:27` accepts
any bullet opening `Resolved` as closed — so *deferring a question to a
non-existent document is scored by the guard as a landed ruling*, and
`CODING_PASS_BRIEF.md:172` then tells the implementer *"The design tree carries
no open questions."*
**Fix:** make `oq_check.py` fail when a Resolved bullet cites a path that does
not resolve (~20 lines; catches every future instance). **Effort: 1 h.**

### H6 — 83 live flags in doc bodies the guard cannot see
`oq_check.py` only reads text under a `## Open Questions` heading. Forward-
references to unresolved items in doc **bodies**: **83 across 45 docs**, while
the guard reports clean. Verified samples:

- `social/MARKET.md:27` — *"proceeds may route through MAIL.md (**flagged, unresolved**)"*; its own OQ section reads *"**None.** Every entry below is a landed ruling."*
- `NETWORK_PROTOCOL.md:492`, in the live `op_0903 shop_buy_request` row — *"no GAMEPLAY_SIMULATION.md section owns shop pricing — **flagged**"*. A money opcode whose price-validation authority is admitted unowned.
- `NETWORK_PROTOCOL.md:604` — the max-message-size DoS cap is *"an ops-tunable value with a fixed shape (**Open Questions**)"*.

The tree *does* flag diligently, in prose, where the only mechanism that
surfaces flags cannot reach. **Effort: 1 h for the check, 1 day to triage.**

### H7 — "safe in prod" is the entire client production error contract
`ENGINEERING_STANDARDS.md:7`: *"(7) **fail loud in dev** (`assert`,
`push_error`), safe in prod."* That is all of it. Six hits tree-wide for
`prod`/`production`/`release build`, four of them server docs restating the
slogan. Nothing defines "safe" for the Godot client.

Meanwhile `CODING_PASS_BRIEF.md:136` gives the opposite, unconditionally: *"Every
getter hard-errors on an unknown ID ... never a runtime `null` to branch on"* —
justified by *"a missing ID is a content bug the validator should already have
caught"*, which **C1 proves false**.

**Failure:** a player holding `item_equip_0431`, cut in a content patch, opens
their inventory. `Database.get_item()` hard-errors. The client crashes on
inventory open, every time, permanently.
**Fix:** one ~10-row table in ENGINEERING_STANDARDS — unknown content ID /
broken ref / missing scene / failed save write / server timeout × {dev, prod}.
**Change-controlled. Must land before M0** — every `Database` call site bakes in
the choice. **Effort: 0.5 day.**

### H8 — Client behavior on every network failure is unspecified
| Case | Status |
|---|---|
| Request timeout | **Unspecified.** Only server clocks exist (`NETWORK_PROTOCOL.md:184`, 15 s heartbeat / 30 s socket-dead). No client timeout, retry policy, or in-flight UI. |
| Server rejects a predicted action | **Unspecified.** Principle only (`GAMEPLAY_SIMULATION.md:225`). Nothing says what happens to the animation already played. |
| Disconnect mid-trade / enhancement / market-buy | **Unspecified per action.** `TRADING.md` never uses the word "disconnect". Server atomicity is solid; the client's screen is undefined. |
| Reconnect with diverged state | **Unspecified — sharpest gap.** `op_0002` carries `last_ack_seq` and no doc says what the server does with it. `op_0091 resume_accept` returns character/map/channel only — no snapshot, no delta. |
| Connection-error UI | **Unspecified.** `HUD.md:220-225` toasts are success/warning/info. |

The resume-resync decision **sets the snapshot format**, so it must land before
M0 freezes `GameState`. **Effort: 1–2 days.**

### H9 — Nothing verifies the YAML→`.tres` conversion is lossless
M0's DoD is *"All content files convert to `.tres`"*. Converting is not the
test. Grep for `.tres` near `verif|round|lossless|compar|diff|test` → nothing.
A converter that drops `evasion`, or writes `enhance_max` as a string, produces
a `.tres` that loads fine, resolves every reference, boots without `push_error`,
and is quietly wrong. Every DoD clause passes.

**The cheapest high-value test in M0:** load each `.tres` back, re-serialize to
a dict, assert deep-equality against the source YAML. One test, all 1,197 files,
every schema. **Effort: 2–3 h.**

### H10 — `item.schema.md` contradicts itself on the slot enum, and ships the wrong template
`:93` *"One of the **14** tokens"* · `:131` *"**9 tokens**"* · `:290` the
copyable authoring template lists **9**, omitting `shield`, `overall`, `earring`,
`face_accessory`, `eye_accessory` — the five slots the same file mints ID ranges
for at `:41-42`. Owner doc is unambiguous: `ITEMS.md:61` *"**Fourteen** slot
tokens across thirteen worn positions"*. Disk carries 14 distinct values.
`CODING_PASS_BRIEF.md:97` says "the schema wins" — but the schema loses to
itself. **Effort: 20 min.**

### H11 — Every count in the brief is stale, including M0's Definition of Done
| Brief says | Reality |
|---|---|
| `:64` "0 failures / **0 warnings** across **1 162** files" | `0 failures, 26 warnings`, **1,197** files |
| `:159` M0 DoD "All **1 162** content files convert" | 1,197 |
| `:89` skills 98 · `:93` jobs 15 | 133 · 20 |
| `:12` "~245 k words across **114** docs" | 236,662 words, **109** docs |
| `memory/progress.md:46` drop tables 235 | 240 files |

M0's DoD is literally uncheckable — convert 1,197 against a target of 1,162 and
you cannot tell whether 35 duplicated or the doc is wrong. And "a failing
validate must fail the build" collides with 26 warnings the brief says do not
exist: the CI author has to invent the warnings policy.
**Fix:** have the DoD cite `validate.py`'s own count, not a literal.
**Effort: 15 min + 30 min to rule whether warnings gate.**

### H12 — `md_graph.py` is structurally blind to broken links
`tools/md_graph.py:93` records an edge only when the target `resolved in
fileset` — a link to a missing file is silently dropped, so it reports
"Dead-ends: 0". Reproduced on a fake repo whose README links only to a
nonexistent path: `4/4 reachable, 1 component`, exit 0. This is why H5 went
unnoticed across 11 citations. **Effort: 20 min.**

### H13 — Movement anti-cheat is a ratchet
Reconciliation envelope edge-riding is by construction never "out of envelope",
yielding a permanent, silent ~2.25× movement speed that never trips the
anti-cheat signal. Platformers are trivially speedhacked; the reconciliation
section covers combat. **Effort: 0.5 day design.**

### H14 — Travel is a server-authority row with no validating section
Free travel across the whole coach and longship network — self-flagged in
`NETWORK_PROTOCOL.md` as the one `authority: server` row nobody assigned an
owner. Related: `client_hit_frame_time` is on the wire and no section reads it
(windup-free attacks). **Effort: 0.5 day.**

### H15 — §1 and §2, the two widest-blast-radius checks, have zero test coverage
`UNTESTED`: `scan_banned` (§1), `validate_map` (333 files), `validate_npc` (120),
`validate_quest` (120), `validate_drop_table` (240), `load_yaml`. Four of eight
schema validators cover **813 of 1,197 files** with no fixture. §2 is implemented
inline in `main()` (`validate.py:1379-1394`) and is untestable without running
the whole tree.

Both currently work (proven by injection). The risk is regression — a check that
stops firing looks exactly like clean content.

**Root cause of the whole validator cluster:** all nine `test_validate.py`
fixtures call `validate_*` directly. **Nothing tests `main()`'s intake path** —
which is precisely where C1, C2, H3 and the §1/§5 skips live. One fixture
asserting "an unparseable file produces a FAIL" would have caught all four.
**Effort: 3–4 h.**

---

## [MEDIUM] findings

- **M1** — `validate.py:625-629`: §1 banned-token scan `continue`s on `UnicodeDecodeError`, no output. Same silent-skip class as C1, separate path. *(20 min)*
- **M2** — `validate.py:1111-1113`: if entry `map_001` is absent, the entire §5 world-graph reachability check disables itself as a **warning**, exit 0. Reproduced with `--entry map_999`. Since batch runs are scoped by design, most runs skip it. *(5 min)*
- **M3** — `validate.py:173-188`: the §2 reference scan is digit-count-anchored (`mob_\d{3}`, `item_*_\d{4}`), so `npc_9999` matches nothing and is never checked against `defined`. Off-by-one-digit typos are invisible on every field except `target_map`. *(30 min)*
- **M4** — A 507-byte YAML alias bomb hangs CI to the 6-hour cap. `walk_strings` (`validate.py:596-605`) re-expands the shared DAG into a tree: depth 10 → ~3.5×10⁹ strings, RSS flat at 16 MB so it reads as a hang, not a crash. No timeout on the CI step. **Fix:** memoize on `id(node)`. *(30 min)*
- **M5** — `monster.schema.md:71` (bare `snake_case` ability ids, matching all 234 content files) contradicts its own landed ruling at `:290` (`mob_ability_<mob_NNN>_NN`). 143 authored abilities use the bare form. *(30 min)*
- **M6** — `wiki_gen.py:48` returns silently on a missing content dir. Reproduced: monsters removed → **580 pages, zero monsters, exit 0**. *(30 min)*
- **M7** — Save *format* migration is well specified (`PERSISTENCE.md` §8); save *content drift* is not. No ruling anywhere on a save holding a retired item/skill/quest/map ID. `Database.get_item()` hard-errors → those characters are unloadable, and §6 forbids the obvious workaround (*"the game never quietly discards a character"*). *(2 h, hits M6)*
- **M8** — M0's converter has no specified failure behavior. The implementer will write "skip and warn" — the pipeline default — and ship a game missing a monster. Compounds C1 directly. *(15 min doc + 1 h pipeline)*
- **M9** — **Three** fail-open defaults, not one: `MAP_INTERACTABLES.md:205` (`open_condition` absent = open), `map.schema.md:77` (`level_gate` absent = no gate), `MAP_CONNECTIONS.md:250` (absent = no gate) — plus `validate.py:1088` hardcoding the same. The validator covers only 5 hardcoded bonus-room IDs (`RAID_BONUS_ROOMS = set(range(325, 330))`); a new raid stage at a different map number escapes. *(2 h)*
- **M10** — Client error observability is a 3-value bucket. `TELEMETRY_ANALYTICS.md:119` `evt_client_disconnect` with `reason (crash/network/unknown)` is the *only* client error signal. No client log spec, no crash-report path, no statement of where `push_error` goes in a release export. `SERVER_LOGGING_SPEC.md` is excellent and entirely server-side — so at M0–M7 the observability spec covers the half that does not exist. *(0.5 day)*
- **M11** — §0.1 opens by quoting text ES-006 deleted. `CODING_PASS_BRIEF.md:32` quotes *"move server-side untouched"*; `ENGINEERING_STANDARDS.md:48` now reads *"ported ... against shared test vectors"*. Same residue at `BACKEND_ARCHITECTURE.md:144,248`, `GAMEPLAY_SIMULATION.md:227`, `systemPatterns.md:113`. *(15 min)*
- **M12** — `GAMEPLAY_SIMULATION.md:207-209` tells the M2 dev the rounding convention is unratified pending an owner ruling. It was ratified: `COMBAT_FORMULA.md:61` fixes round-half-up. The ruling at `:460` then mis-cites its own location ("stated in §12" — §12 is i-frames; the rule is §2). *(15 min)*
- **M13** — `JobData.skills` is not reconstructible from content: **0 of 133** skill files carry a `spec` key. The mapping exists only as prose ID windows in `JOBS.md:146-149`. M5's generator must hardcode integers parsed from a markdown sentence. *(1 h, or 30 min with a commented constant)*
- **M14** — §6's `open_condition` blocker is tagged M7, but all three non-default values are party/raid concepts (server-deferred) and all 21 authored instances are Millbrook raid maps. M7's slice is two Emberfoot maps. Retag as a go-wide/backend blocker. *(10 min)*
- **M15** — Art contradictions that make every generated sprite wrong (see ART QA section below).
- **M16** — Memory Bank contradicts disk and itself throughout. `progress.md:66` "E — Coding-pass briefs ⬜" while the brief is landed and gating both coding passes "⬜ after E"; `:12` "await tile-scale lock" vs `:68` "tile-scale locked", 56 lines apart; `systemPatterns.md:139-143` says flags S4/S6/S9/P9 are ruled while `activeContext.md:49-59` lists all four open — **two of five Bank files say "go", one says "stop"**; `progress.md:3` has a mangled empty bold (`"Status as of **, post md-audit**"`) from Law-7 date-stripping; `techContext.md:37` 103 opcodes vs 106; `projectbrief.md:89` "six laws" vs seven. *(1 h)*

---

## [LOW] findings

Grouped by file so they can be swept when touched.

- `tools/validate.py` — `:1026`/`:1069` `open(...).read()` with no context manager, inside a loop over ~330 maps, executed twice per map (leaks handles, double-reads every file). `:1270`/`:1277` trailing `--scope`/`--entry` raises `IndexError`, exit 1 — indistinguishable from a validation failure.
- `tools/regen_quest_exp.py` — `:249` `path.write_text()` inside the per-file loop: a failure at file 60 leaves 60 quests on the new curve and 60 on the old, no rollback, no backup. `:278` `return 1 if flags and args.apply else 0` — dry-run exits 0 even when it flagged unparseable files, so "regen ran clean" in CI is meaningless.
- `tools/wiki_gen.py` (782 lines) and `md_graph.py` (211) have zero tests; `wiki_gen` emits player-facing text and per `VALIDATION.md:12` was added to the §1 scan set *"when the generators were found emitting a banned token into player-facing wiki output"*. Neither it nor `regen_quest_exp.py` is in CI.
- `docs/10_systems/SPAWN.md:18` and `docs/15_maps_system/MAP_TRAVERSAL.md:25` — stale "see Open Questions" pointers into sections that carry no such entry.
- `docs/10_systems/ECONOMY.md` — `:222` 18 tonics/hour vs `:336` ≈10/hour; `:349` promises an etc/emberstone price section at §4.3, but §4.3 is "Travel fares (pointer)"; "Gilded Charter" (`:37,170`) is a name no owner doc or GLOSSARY defines.
- `docs/10_systems/MONETIZATION.md:69` premium goods **account**-bound vs `COSMETICS.md:28` character-bound.
- `docs/10_systems/GACHAPON.md:195` registers `capsule` as an interactable kind; `MAP_INTERACTABLES.md:23` lists 10 types, no `capsule`.
- `docs/10_systems/ITEMS.md:54,56` — asserts an ECONOMY open question that `ECONOMY.md:112-113` closed; hands out `item_use_0021`, already minted as the capsule ticket.
- `README.md:50` — job_lines mockup described as "19 jobs, the 4 lines, 10 specs"; the mockup itself says 5 lines / 14 specs.
- `docs/10_systems/LEVELING.md:15` "Lv 1–80" vs `WORLD_PLAN.md:65` "Arc 2 (Lv 40–82)".
- `ironfist` is content-incomplete while `progress.md` marks Content ✅ — 20 skills exist; `npc_121` (its instructor) and `quest_135`–`136` (its advancement) do not. CLAUDE.md:47 states every job line has a home ring town with its instructor.
- `EventBus` declares no pool-change signal though M3 is "Pools, death, recovery" — mitigated by the brief's own explicit "add only on demand" rule; noted so it is not mistaken for an omission.

---

## ART QA — answering "is the sprite OK?"

**A human gate exists and is good:** `ART_GENERATION_RUNBOOK.md` §5 is the
ROLE_ART_DIRECTOR QA checklist, §3 sets a region-scoped exemplar-first order
where one asset must pass before the bulk run opens. That discipline is right.

**What is missing is (a) correct source numbers and (b) any automated check.**

Five contradictions, each a number an implementer sets once in Godot import
settings and never revisits:

| # | Conflict | Consequence |
|---|---|---|
| A1 | `PIXELLAB_PROMPT_LIBRARY.md:276-283` generates the base body at the 32 px object floor; `ART_BIBLE.yaml:17` sets `player_frame` 32×32 | No resolution leaves the body at `size_class: small` |
| A2 | `CHARACTER_COMPOSITING.md:41` anchor mirror `cw - x`; `PIXELLAB_PROMPT_LIBRARY.md:485` `cw - 1 - x` | Every anchored part shifts 1 px on facing-flip |
| A3 | `ART_BIBLE.yaml:30` `ramp_steps: 4`; same file `:23-27` ramps carry 5 hexes | Wrong post-generation indexed remap |
| A4 | `shield` is an anchored layer at `CHARACTER_COMPOSITING.md:61`, missing from every anchored-parts enumeration (`:101`, `PIXELLAB:257`, `SKILL.md:85`) | An operator following the recipe generates **no shield art** |
| A5 | 11-layer stack (`CHARACTER_COMPOSITING.md:45`) vs "ten-layer" (`PIXELLAB:210`); scale 2×/3×/4× (`ART_BIBLE.yaml:13`) vs 1× and 6× (`DISPLAY.md:24,45`) | Composite order and import scale both ambiguous |

Plus: `ART_BIBLE.yaml:155` carries two live `open_questions:` entries, one closed
as UA-005 at `UI_ART_SPEC.md:135` — invisible to the gate because `oq_check.py:29`
only scans markdown `## Open Questions` sections, not YAML keys.
`PIXELLAB_PROMPT_LIBRARY.md` has no `## Open Questions` section at all, against
`VALIDATION.md:86`. And `.claude/skills/pixellab-art-pass/SKILL.md:80` tells the
operator *"the art docs carry no `## Open Questions` section"* when six of eight
do — while being README-reachable (so `md_graph.py` requires it) yet outside
`validate.py`'s scan set, so the one doc driving the art pass is ungated for
banned tokens.

**Recommended addition — `tools/art_check.py`, ~100 lines, no new dependency.**
Everything below is checkable from the PNG plus `ART_BIBLE.yaml`, with stdlib
only (`struct` reads a PNG header; a tiny zlib decode gets pixels):

1. Frame dimensions match the `size_class` the brief declared.
2. Sheet width is `frame_count × frame_w`, height a whole multiple of `frame_h`.
3. Distinct color count ≤ palette size; every color is in the ART_BIBLE ramp set.
4. Ramp step count per hue matches `ramp_steps`.
5. Pivot row (feet-center) is non-transparent — catches a floating sprite.
6. Corner pixel is fully transparent — catches an accidental opaque background.
7. Frame count matches `ANIMATION_TIMING.md`'s budget for that state.
8. For anchored parts: the anchor pixel exists and mirrors correctly (catches A2 forever).

Checks 1–3 and 5–6 catch the overwhelming majority of bad PixelLab returns
before a human looks. Wire it into the §5 gate as a pre-filter: **the art
director reviews only assets that already pass the machine check.**
**Effort: 1 day.**

---

## Executive summary

### Verdict

**The design is strong; the scaffolding around it is not.** Every load-bearing
gameplay coupling the brief names as its own biggest risk — `exp_to_next` ↔ TTK
↔ kills/hour, hit-frame ↔ damage, combat-state ↔ regen — is fully closed, with
arithmetic that reconciles across four documents and spot-checks clean
(`kills_per_level(1) = 27`, `27/336 = 0.080 h`, matching the table exactly;
`exp_to_next(1) = 108` as M5 requires). Tile scale IS locked at 16 px,
unanimously across eleven docs. Content↔schema agreement is *perfect* where it
is tested: 807 monster/map/drop_table files, 0 missing required fields, 0
undeclared keys, 0 type mismatches.

The risk is entirely in two layers. **The build gate** treats unvalidatable
files as validated — four silent-skip paths, three of them reproduced as green
builds over destroyed content. **The summary layer** — `CODING_PASS_BRIEF.md`,
`job.schema.md`, `item.schema.md`, `ID_REGISTRY.md`, and all five Memory Bank
files — describes a tree that existed before the Ironfist expansion, and both
gates are structurally blind to that class of drift: nothing checks a stated
count against `ls | wc -l`, and `md_graph.py` cannot see a link to a file that
does not exist.

An implementer starting M0 today builds against `1 162` files that are `1 197`,
a validator claimed clean that emits 26 warnings, a `15`-job schema that needs
`20`, and a promise that "the design tree carries no open questions" when 83
live flags sit in doc bodies the guard cannot read.

### Top 3 actions

1. **Two hours on `tools/validate.py` and `oq_check.py`** (C1, C2, C3, H1, H3).
   Every one is a `warn`→`fail` promotion or a one-line regex anchor. Until
   this lands, *no other verification in this repo means anything* — including
   the verification that the other fixes worked.
2. **Rule the seeded RNG algorithm** (C5) before anyone writes `CombatMath`.
   It is change-controlled, so it needs your directive and an `ES-` amendment.
   It is half a day now versus a full Elixir port rewritten months later, and
   nothing stochastic in the tree is testable until it lands.
3. **Reconcile the roster** (C6, C7, C8, H10, H11). 20 jobs / 133 skills /
   5 lines / 14 slots / 1,197 files — one pass across `job.schema.md`,
   `skill.schema.md`, `item.schema.md`, `ID_REGISTRY.md`, `CODING_PASS_BRIEF.md`,
   and `memory/`. Then add a count-assertion pass so it never rots again.

### Confidence

| Recommendation | Confidence | What would raise it |
|---|---|---|
| The four validator silent-skips are real | **High** — reproduced independently by three agents against copies | nothing; verified |
| XSS + path traversal in `wiki_gen` | **High** — payload constructed and confirmed end to end | is the wiki actually published anywhere? if not, drops to MEDIUM |
| RNG is unspecified | **High** — zero grep hits tree-wide for any PRNG name | nothing; verified |
| Roster staleness (20 vs 15) | **High** — disk counts, `SCOPE.md`, and `JOBS.md` all agree against the schemas | nothing; verified |
| Save-import provenance exploit | **Medium** — the design is read correctly, but the import path is unbuilt, so it is a prediction | write the import spec's threat model |
| Movement ratchet (2.25×) | **Medium** — follows from the envelope's shape; the exact multiplier is derived, not measured | a playtest with an instrumented client |
| "83 prose flags" count | **Medium** — the grep is broad; expect many to be stale prose | the 1-day triage |

### The single scariest thing

Not any one bug. It is **C1 + H5 composing**: the validator reports success on
content it never parsed, and the open-questions guard scores *"Resolved — owned
by `OPERATIONS_RUNBOOK.md`"* as a landed ruling for a file that was never
written. Both green lights are on. `CODING_PASS_BRIEF.md:172` then tells the
implementer, in writing, that the tree carries no open questions.

The tree's two guards do not just miss these — **they actively assert the
opposite.** That is worse than having no guards, because a project with no
guards gets checked by hand.

---

## Fixing Plan

### Phase 1 — Critical (do before any code is written)

**1.1 — `validate.py` intake path** *(C1, C2)*
- Fix: `validate.py:1303-1311` → `rep.fail(3, rel(f), 0, "unparseable: %s" % e)` before each `continue`; same for the `isinstance` guard. `:1312-1322` → `rep.fail`, move the report outside `if sch is not None`, allowlist `ART_BIBLE.yaml` by path.
- Files: `tools/validate.py`
- Effort: **30 min**

**1.2 — Anchor ID validation** *(C3, C4)*
- Fix: in `check_id`, `if not re.fullmatch(r"[a-z0-9_]+", idv): rep.fail(...)`. Add a realpath assert in `wiki_gen.page()`. Escape `'` in `esc()`.
- Files: `tools/validate.py`, `tools/wiki_gen.py`
- Effort: **30 min**

**1.3 — Test the intake path** *(H15 root cause)*
- Fix: fixtures asserting an unparseable file, a schema-less file, and a typo'd-schema file each produce a **FAIL**. These three tests are what stop 1.1 from regressing.
- Files: `tools/test_validate.py`
- Effort: **1 h**

**1.4 — Rule the seeded RNG** *(C5)* — **owner decision, change-controlled**
- Fix: pick xoshiro128\*\* or PCG32; ~30 lines of pseudocode + seed derivation + stream separation (hit/crit/variance/drop) + the int→float construction for `uniform(a,b)`.
- Files: `docs/30_engineering/ENGINEERING_STANDARDS.md` (`ES-` amendment)
- Effort: **0.5–1 day**

**1.5 — Rule the production error contract** *(H7)* — **owner decision, change-controlled**
- Fix: ~10-row table, {unknown content ID, broken ref, missing scene, failed save write, server timeout} × {dev, prod}.
- Files: `docs/30_engineering/ENGINEERING_STANDARDS.md` (`ES-` amendment)
- Effort: **0.5 day**

**1.6 — Reconcile the roster** *(C6, C7, C8, H10, H11)*
- Fix: 20 jobs / 5 lines / 14 specs / 133 skills / 14 slots / 1,197 files, propagated everywhere. Rule the `knuckle`/`armbow` ID block (three candidate placements, Law 3 makes the first one permanent). Add `ironfist` to the SQL `job_line` enum; add columns for spec, location, `rested_exp`, `in_combat`.
- Files: `docs/20_schemas/job.schema.md`, `skill.schema.md`, `item.schema.md`, `docs/ID_REGISTRY.md`, `docs/10_systems/ITEMS.md`, `docs/30_engineering/CODING_PASS_BRIEF.md`, `docs/70_integrations/DATABASE_PERSISTENCE.md`, `memory/*.md`
- Effort: **1 day**

**1.7 — Rule the gacha pack** *(C10)* — **owner decision, amendment-locked**
- Fix: 10+1 vs the 10/week cap. Either the bonus stops counting, or the pack becomes 9+1. Needs a `PA-` amendment.
- Files: `docs/10_systems/GACHAPON.md`
- Effort: **15 min**

### Phase 2 — High (this sprint)

**2.1 — `oq_check.py`, three fixes** *(H1, H2, H5)*
- `REPO`-anchor the default root + print the scanned-file count; `(?!\s*[-*] |#)` for nested bullets; `finditer` for multiple sections; **fail when a `Resolved` bullet cites a path that does not resolve.**
- Files: `tools/oq_check.py` · Effort: **1.5 h**

**2.2 — Gate coverage under batch flags** *(H3, H4, M9)*
- Gate only `dead_end` on scope; run `open_condition` always. Add `ALLOWED_*` key sets for portals, `interactables`, `spawn_zones`, monster `abilities`, mirroring the existing `ALLOWED_ROW`. Replace `RAID_BONUS_ROOMS = set(range(325,330))` with a data-driven rule.
- Files: `tools/validate.py` · Effort: **3 h**

**2.3 — Count assertions + broken-link reporting** *(the structural fix)*
- A pass asserting `ID_REGISTRY.md`'s "Authored" column against `ls | wc -l`; `md_graph.py` reports unresolvable link targets instead of dropping them. **This one item would have caught C6, C7, H5, H11 and most of M16 mechanically, at commit time.**
- Files: `tools/validate.py`, `tools/md_graph.py` · Effort: **3 h**

**2.4 — Surface the 83 prose flags** *(H6)*
- Fail on `(Open Questions)` / `flagged, unresolved` / `unowned` appearing outside an OQ section. Expect 83 hits; most are stale prose to delete, the residue is the real backlog.
- Files: `tools/oq_check.py` + triage · Effort: **1 h + 1 day triage**

**2.5 — Write `OPERATIONS_RUNBOOK.md`** *(H5)* — or demote the 11 citations to open questions. Also `INCIDENTS.md`, `LIVE_OPS.md`. · Effort: **backend deliverable, 1 day for a stub**

**2.6 — Lossless `.tres` round-trip test** *(H9, M8)*
- Load each `.tres`, re-serialize, deep-equal against source YAML. Specify converter failure behavior: abort the build, never emit a stub.
- Files: M0 pipeline + `CODING_PASS_BRIEF.md` §2 · Effort: **3 h**

**2.7 — Resume-resync + client network contract** *(H8)* — **must precede M0's `GameState` freeze**, because the resync decision sets the snapshot format. · Effort: **1–2 days**

**2.8 — Save-import provenance** *(C9)* · Effort: **0.5 day design**
**2.9 — Movement validation + travel authority + `client_hit_frame_time`** *(H13, H14)* · Effort: **1 day**
**2.10 — Art doc contradictions A1–A5** *(M15)* — **before any bulk art generation.** · Effort: **3 h**

### Phase 3 — Medium (next sprint)

- **3.1** Remaining validator skips: `UnicodeDecodeError` (M1), world-graph entry (M2), digit-anchored refs (M3), alias-bomb memoization + a CI timeout (M4). *(1.5 h)*
- **3.2** `tools/art_check.py` — the 8 machine checks, wired as a pre-filter to the §5 human gate. *(1 day)*
- **3.3** Backend milestone ladder B0–B7 — nine docs currently share one binary gate ("*implemented when the owner greenlights a live server*"). *(0.5 day)*
- **3.4** Expand the QA plan: `CODING_PASS_BRIEF.md` §7 is five items; add `open_condition` runtime honoring (M7 — **30 min and non-negotiable**), i-frame timing, regen rates, save round-trip, map-transition state leakage. *(1 day)*
- **3.5** Schema/ruling contradictions: M5 (ability ids), M12 (rounding), M13 (`spec` key on skills), M14 (retag the M7 blocker). *(2 h)*
- **3.6** Save content drift ruling (M7 in the medium list). *(2 h)*
- **3.7** Client observability spec (M10). *(0.5 day)*
- **3.8** `wiki_gen.py` empty-class failure (M6); Memory Bank reconciliation (M16). *(1.5 h)*
- **3.9** ES-006 wording residue in five files (M11). *(15 min)*

### Phase 4 — Low (when touching these files)

Grouped by file — see the [LOW] section. `tools/validate.py` (handles, CLI
IndexError) · `tools/regen_quest_exp.py` (atomicity, dry-run exit code) ·
`docs/10_systems/ECONOMY.md` (three internal conflicts) · `MONETIZATION.md` /
`COSMETICS.md` (bind scope) · `GACHAPON.md` / `MAP_INTERACTABLES.md` (`capsule`
kind) · `ITEMS.md` (stale OQ, ID collision) · `README.md:50` · `LEVELING.md:15`
· `ironfist` content completion (npc_121, quest_135–136).

### Dependency graph

- **Everything depends on 1.1–1.3.** Until the gate fails on unvalidatable content, no verification of any other fix is trustworthy.
- 1.4 (RNG) blocks M2 and the entire Elixir port. Must precede any `CombatMath` line.
- 1.5 (error contract) blocks M0 — every `Database` call site bakes in the choice.
- 1.6 (roster) blocks M4, M5, M6.
- 2.7 (resume resync) blocks M0's `GameState` shape freeze.
- 2.3 (count assertions) is what stops 1.6 from rotting again — pair them.
- 2.10 (art contradictions) blocks the art pass; 3.2 (`art_check.py`) should follow it, not precede it.
- 3.3 (backend ladder) depends on 1.6's DB schema reconciliation.

### Estimated total effort

| Phase | Effort |
|---|---|
| Phase 1 — Critical | **3.5 days** (of which ~1.5 is owner rulings, not agent work) |
| Phase 2 — High | **7 days** |
| Phase 3 — Medium | **4.5 days** |
| Phase 4 — Low | ~1 day, opportunistic |
| **Total** | **~16 days**, with Phase 1's first 2 hours carrying the most leverage |

**The 2-hour version:** 1.1 + 1.2 + H1 + H3. Four `warn`→`fail` promotions and
two regex anchors. That is the difference between a build gate and a green light.
