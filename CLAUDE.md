# CLAUDE.md — Working Rules for This Repository

Rebillion is the **single repository** for a 2D side-scrolling MMORPG platformer (Godot 4.3+
target). It holds the design-documentation tree under `docs/` and — per owner directive — the
game code and generated art that implement it: the Godot project and the server land here at the
coding pass, in the structure `docs/30_engineering/ENGINEERING_STANDARDS.md` fixes. **There is no
separate game repo.** `docs/` stays the source of truth; code and art are built against it, never
the reverse — a rule that looks wrong from the code side is an Open Question for the owning doc,
not a code-side workaround. Read `README.md` for the tree map and the `memory/` Memory Bank for
current state.

## Laws (apply to every edit, human or agent)

1. **Tokens are law.** Use only `docs/00_vision/GLOSSARY.md` tokens for stats, resources,
   currency, and shared enums. The banned legacy-genre terms are listed in
   `docs/VALIDATION.md` §1 — that file is the only place they may appear.
2. **Single source of truth.** Rules live in one system doc; entity shapes in one schema;
   content files hold values + references only. Link, never restate.
3. **IDs are immutable** and must sit inside their `docs/ID_REGISTRY.md` block. Extend
   ranges in a new commit if needed; never renumber.
4. **Flag, don't guess.** Unknown token/rule/number → add to the owning doc's
   `## Open Questions` (every doc ends with that section). The backlog is currently **empty**
   — every question was ruled and closed (owner directive), closed entries kept as
   `- **Resolved — ...**` bullets — and `tools/oq_check.py` fails the build on any bullet that
   is not a landed ruling. Flagging is still correct; it is just no longer silent.
5. **Change-controlled files:** `docs/40_assets/ART_BIBLE.yaml`,
   `docs/40_assets/UI_ART_SPEC.md`, `docs/30_engineering/ENGINEERING_STANDARDS.md`
   (owner Agent-3 / master brief). Agents do not edit them on their own initiative —
   proposals go through the Open-Questions channels. Edits land only on **explicit owner
   direction** and every such edit is recorded in the file's `amendments` log
   (`AB-`/`UA-`/`ES-` ids) with the directive that authorized it. **No date** — `git log`
   is the timestamp authority (see Law 7).
6. **Validate before landing:** `python3 tools/validate.py` (rules in `docs/VALIDATION.md`)
   runs on every content batch. US spelling everywhere.
7. **No dates in prose.** Do not stamp docs with the date a decision landed — not in
   headings, amendment ledgers, or provenance asides. They add no ordering information the
   commit history does not already carry, and they rot. The one exception is a date that is
   *data*: example timestamps and log-partition paths in
   `docs/70_integrations/SERVER_LOGGING_SPEC.md`.

## World shape

Five islands, two authored arcs (Lv 1–82; game cap 300). **Arc 1:** Emberfoot Isle
(training) → Harborwind Ferry → Harthmoor Isle, a Victoria-style **ring** of towns around
the Clockwork Ruins center, with Sunken Depths as a coastal spur. **Arc 2:** the level-gated
Deepway surfaces on Frostpeak Isle; Arcane Reach and Voidshore complete the far isles,
reached by the paid scheduled longship network. All travel is paid or gated — **no free
warps**. Each job line has a home ring town with its instructor. Maps follow the WORLD_PLAN
monster-gradient law; terrain is footholds + painted chunks
(`docs/15_maps_system/MAP_TRAVERSAL.md`, ART_BIBLE amendment AB-001).

**Counts, level bands, rosters, prices, and curves are not restated here** (Law 2) — they
live in `docs/WORLD_PLAN.md` and the owning system doc under `docs/10_systems/` (social
systems under `docs/10_systems/social/`, map rules under `docs/15_maps_system/`).

Standing commitments that constrain every wave:

- **Monetization is cosmetic-only** (`docs/10_systems/MONETIZATION.md`, amendment MON-001),
  with one bounded exception: the Cogwork Capsule gacha
  (`docs/10_systems/GACHAPON.md`, PA-001/PA-002). Its caps — power ceiling, free-earn rate,
  weekly account cap, published odds, pity, bind-on-dispense, no real-money→`shards` bridge
  — are **amendment-locked**. Changing one is a new pillar amendment, not a tune.
- **Social/economy systems are designed but server-deferred.** The interim build is solo
  behind a server-authoritative boundary (`docs/10_systems/PERSISTENCE.md`).
- **Player sprites are composited** paper-doll layers, never one baked sheet
  (`docs/40_assets/CHARACTER_COMPOSITING.md`, AB-002) — generation cost is linear in parts,
  not combinations.
- **Raids** (`docs/10_systems/social/RAID.md`) are the instanced co-op runs, each with a
  distinct signature mechanic; one party per raid per channel
  (`docs/70_integrations/WORLD_CHANNELS.md` §2.1).
- **The Wayfarer's Charter** battle pass (`docs/10_systems/BATTLE_PASS.md`) is bought with
  `shards` on a level-banded ladder (`docs/10_systems/ECONOMY.md` §4.4). Real money never
  touches it.
- **New equipment slots are folded into an existing budget, never added on top**
  (`docs/10_systems/ITEMS.md` §8/§9) — extra worn positions, not extra power, with affix
  eligibility restricted to keep it that way. Every slot is authored across the whole T1–T12
  ladder; equipment is never arc-2-only.
- **One canon, no versioned editions.** `v2`/`v3` tags are stripped tree-wide. Do not
  reintroduce them — use owner directives as change markers. (PixelLab's `mode: "v3"` and
  MAP_TRAVERSAL's `v0` are real values, not tags.)

## Git & generation workflow

- `main` is the single source of truth; finished work lands on `main`. Session work lands on
  its designated feature branch, pushed with `git push -u origin <branch>` and merged to
  `main` when done. One concern per commit; content commits separate from doc/rule commits.
- Generation runs in gated waves: vision → systems → schemas/assets → content → coding-pass
  briefs. A wave lands its *rules* in the owning doc and its *state* in the `memory/` Bank;
  whatever it could not decide goes to the owning doc's `## Open Questions` — where
  `tools/oq_check.py` will fail the build until it is ruled. No wave report
  is required.
- Live generation state — what has landed, what is next — lives in the `memory/` Memory Bank;
  read it there rather than a copy here. **Wave history is `git log`, and nothing else.** There
  is no decisions-log doc: `memory.md` duplicated the commit history, went stale, and was
  removed — do not recreate it. `docs/wave_reports/` is **gitignored, not forbidden**: write
  one locally if it helps a session, but it never lands in the repo.
- PixelLab (art generation, later pass): the claude.ai PixelLab connector, authorized
  interactively by the owner via `/mcp` — no API token is stored in this repo or the
  environment. Call recipes live in `docs/40_assets/PIXELLAB_PROMPT_LIBRARY.md`; run the
  pass through the `pixellab-art-pass` skill.

## For future Claude sessions

Start by reading: `README.md` → `docs/00_vision/GLOSSARY.md` → `docs/WORLD_PLAN.md` →
`memory/` (Memory Bank, in file order: `projectbrief` → `systemPatterns` → `techContext` →
`activeContext` → `progress` — distilled current-state context for future sessions and the
coding pass). When continuing content generation, follow the established batch pattern:
region-scoped sub-agents, exemplar-first, validator-gated.

**Doc connectivity (rule):** every markdown doc must be **reachable from `README.md`** by
following links — README's "Start here" section is the tree's index (there is no `docs/` index
file; README is the root). Run `python3 tools/md_graph.py` to rebuild the link graph and
BFS-check it; it must report one connected component with zero unreferenced files. After any
wave that adds docs — especially a
parallel-session merge — re-run it and link any new "unreferenced" file from its natural index
(that is exactly how the integrations/equipment/consistency wave reports and the role files
first slipped in undiscoverable).

**Staffing sub-agents:** use the virtual-studio role charter in `docs/60_agents/roles/`
(`ORG.md` = org chart + model routing: easy→Haiku, medium→Sonnet, hard→Opus, route by
blast radius). Invoke as: "Act as ROLE_X per docs/60_agents/roles/ROLE_X.md" — the role
file fixes mission, owned files, reading list, deliverable contract, and tier.
