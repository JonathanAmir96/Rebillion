# tools/ — content validator, doc graph, wiki generator, quest-exp regen, issue sync

`validate.py` implements the `docs/VALIDATION.md` pass/fail contract (§1–§6) for
content batches. **Python 3 standard library only** — it uses PyYAML if it
is importable and otherwise falls back to a small tolerant YAML reader built into
the file, so it runs on a bare `python3` with no `pip install`.

`wiki_gen.py` builds a hiddenstreet-style static HTML reference wiki from the
minted content (`docs/50_content/`): one cross-linked page per monster (stats,
dodge %, abilities, boss phases, animation notes, drops, spawn maps), map
(portals, spawn zones, NPCs, layout brief), NPC, and quest, plus item/skill
catalogs and region indexes. Same dependency policy as the validator (stdlib;
PyYAML optional — it reuses `validate.load_yaml`). The output directory is
disposable build output and is gitignored — regenerate at will:

```
python3 tools/wiki_gen.py [--out DIR]     # default DIR = wiki/
```

The wiki asserts nothing of its own (CLAUDE.md law 2): every number is read from
the content files, so a wrong wiki value means a wrong YAML value — fix it there.

`regen_quest_exp.py` mechanically regenerates the 120 quest files' `exp` rewards
against `docs/10_systems/LEVELING.md` §1's ratified curve (the pacing
retune handoff): it parses each quest's authored `pct` from the `exp:` line's
inline comment, round-trip-verifies it against the old curve, recomputes
`round(pct * exp_to_next(L))`, refreshes the comment's numbers, flags (never
clamps) out-of-band pcts, and prints the before/after table plus the
ONBOARDING_FTUE §2 Emberfoot budget check. Self-tests against the LEVELING §1 /
QUESTS §4 tables before touching anything; stdlib only.

```
python3 tools/regen_quest_exp.py [--apply] [--table-out PATH]   # default: dry run
```

`gen_issues.py` syncs the build program to GitHub labels, milestones, and issues from
`docs/30_engineering/program/*.yaml` (rules in `docs/30_engineering/PROGRAM_PLAN.md`).
GitHub issues are a **derived artifact**, the same way `.tres` is: the manifests are the
source of truth and this script reproduces GitHub state from them. Idempotent — every
generated issue carries a hidden marker holding its manifest key, so a re-run patches
rather than duplicates. Every milestone is synced (the roadmap is free); only a milestone
whose `issues:` list is non-empty gets issues filed, per PROGRAM_PLAN.md §9. Each of those
also gets its `owner_gate` as a tick-off task list — the play-it-yourself check that
actually closes the milestone. Needs `GITHUB_TOKEN` to write; stdlib plus PyYAML.

```
python3 tools/gen_issues.py [--apply] [--repo owner/name] [--track client|backend|art|qa]
```

## Usage

```
python3 tools/validate.py [--scope A-B] [--entry map_NNN] [--allow-missing] [paths...]
```

- `paths...` — files/directories to check. **Default** (no paths): scans
  `docs/`, `CLAUDE.md`, and `README.md`.
- `--scope A-B` — limit the §5 world-graph check to maps whose number is in
  `[A, B]` (region-local mode, e.g. `--scope 201-244` for Frostpeak).
- `--entry map_NNN` — declare the world-graph entry map for the §5 reachability
  check (default `map_001`). Use the batch's own entry for a region-local run,
  e.g. `--entry map_204`.
- `--allow-missing` — treat unresolved §2 references as **warnings** instead of
  failures (for staged batches whose referenced files land in a later batch).

Exit code: **0** = pass (no failures), **1** = fail. Warnings never fail the run.
Output is grouped by check number, each line as `[FAIL|WARN] file:line — message`.

Content files are auto-discovered: any `.yaml`/`.yml` under the scanned paths whose
front-matter `schema:` resolves to a known `docs/20_schemas/*.schema.md`. Everything
else (prose docs, `ART_BIBLE.yaml`, etc.) is scanned only for §1.

## Which VALIDATION.md check maps to which code

| Check | VALIDATION.md | Code |
|---|---|---|
| **§1** Forbidden tokens | Banned legacy terms may appear only in `docs/VALIDATION.md`; case-sensitive whole words | `scan_banned()` + `BANNED` / `BANNED_RE`. Runs over every text file in the scan set; exempts exactly `docs/VALIDATION.md` and `tools/validate.py` (both must spell the tokens to define them). The scan set includes `tools/` — generators emit player-facing text too. |
| **§2** Referential integrity | Every `mob/map/item/npc/quest/skill/drop_mob/pool` id mentioned in a field must resolve | `REF_RE` + the `defined{}` id universe + the reference walk in `main()`. `--allow-missing` downgrades to warnings. The doc-name `references:` list and `schema:` value are excluded from the scan; the literal `shards` is not an id. |
| **§3** Schema conformance | Front-matter `id`/`schema`/`references`; `schema` resolves; required fields present; no unknown fields; enums from their owner registry; one `tileset` per `biome`; no near-synonym `bgm`/`ambience` tags | `REQUIRED{}` (per-schema required-field lists — **the one place to edit** when a schema changes), `ALLOWED{}` (unknown-field gate), `REGISTRY{}` (every enum token list, each commented with its owner doc), the per-schema `validate_*()` functions, and `check_map_art_tags()` (whole-corpus, so a `--scope` run skips it). |
| **§4** ID uniqueness + range | Globally unique, correct prefix format, in reserved block; mob tier layout (a boss slot may not hold a normal) | `check_id()` + `ID_RANGES`, duplicate detection in the `defined{}` build, and the tier↔slot check in `validate_monster()` via `MOB_BLOCKS` / `mob_tier()`. |
| **§5** World-graph soundness | Portals target an existing map + spawn; every map reachable from the entry; `dead_end` reconciled across the whole graph (fails on `door`/`edge`, warns on transport kinds); `open_condition` required and value-checked on portals into raid content | `check_world_graph()` + `--scope` / `--entry`. Runs only over the maps present in the batch. |
| **§6** Asset contract | Animated entities declare `animation_states` from ANIMATION_STATES tokens; the per-class required-state floor (`MONSTER_STATE_FLOOR`, offensive-clip and immobile-profile cases in code; `phase_shift` on every `boss` unconditionally); element affinity sets disjoint; skill `animation` named `<id>_cast`, actives only | `validate_monster()` (`REGISTRY["animation_state"]`, `MONSTER_STATE_FLOOR`) and the naming/kind checks in `validate_skill()`. |
| **§7** Prose length | `flavor`, `npc.dialog.*`, `quest.offer_text`/`complete_text` ≤2 sentences (WRITING_STYLE §5) | `check_flavor_length()` + `count_sentences()`. **Warn-only by design** — a splitter is not accurate enough on in-world prose to block a build. |

Two whole-tree checks run only on a full (unscoped) invocation, because a scoped batch
would see one half of a pair: `check_map_art_tags()` and `check_region_island_table()`
(10_systems/WORLD_MAP.md §3's table must cover every region slug, or `island_of()` is
undefined for those maps).

The Open-Questions backlog is empty and enforced separately by `tools/oq_check.py`,
which fails if any doc's `## Open Questions` section grows a bullet that is not a
landed ruling.

## Extending

- **New/changed enum token** → edit the one set in `REGISTRY` (each carries an
  owner-doc comment).
- **New/changed required field** → edit that schema's list in `REQUIRED` (and
  `ALLOWED` if a new optional field is added, or it will be reported as unknown).
- **New schema** → add it to `SCHEMA_BY_PATH`, `REQUIRED`, `ALLOWED`, and write a
  `validate_<kind>()`; register it in `VALIDATORS`.
- **ID range change** (only via a new ID_REGISTRY commit) → edit `ID_RANGES`,
  `MAP_BLOCKS`, `MOB_BLOCKS`.

## Notes on interpretation

The validator follows `docs/VALIDATION.md` and the owning schema docs where the
task brief and a doc differed; see the QA report / schema Open Questions for the
specific calls (e.g. drop-table `chance` allows a raw float per DROPS.md; the
world-graph reachability/`dead_end` semantics; scope of the §2 reference scan).
Deep budget checks (stat ±15%, price formulas, affix pe) and cross-file
world-graph reconciliation are schema-doc rules layered on top of these globals
and are intentionally out of this first-pass tool's scope.
