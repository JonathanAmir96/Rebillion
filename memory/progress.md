# progress.md — Status Matrix & Milestones

> Memory Bank file 5/5. A status snapshot, not a log — `git log` is the history (Law 7:
> no dates in prose). Validator state: `python3 tools/validate.py` strict → **0 failures**;
> warnings are advisory and non-gating, so run the tool rather than trusting a count here.
> Legend: ✅ Fully Defined · 🟡 Partially Defined (usable, flagged gaps) · ⬜ Not Started.

## Design systems (`docs/10_systems/`, `15_maps_system/`)

| System | Status | Notes |
|---|---|---|
| Stats / Combat formula | ✅ | Monster budget load-bearing; move/attack cadence resolved against the locked 16 px tile grid (AB-001) |
| Leveling / pacing | ✅ | Curve frozen ≤ Lv 100; quest `exp` content regenerated against it (`tools/regen_quest_exp.py`) |
| Jobs (novice→1st→2nd branching) | ✅ | 5 lines, 14 specs, 20 authored jobs; 3rd tier is per-spec, named-and-reserved only (future arcs) |
| Skill system + effects | ✅ | Heal/shield scaling + summon-cap details flagged |
| Death penalty / Enhancement / Scrolls | ✅ / ✅ / 🟡 | Scrolls designed; content not minted (blocks reserved) |
| Drops / Economy / Items / Inventory | 🟡 | Complete rules; all numbers first-pass, retune at balance pass. Items: the six new weapon types + `tower` shield are **reserved, unauthored** (ID_REGISTRY) |
| Mob AI / Spawn / Status effects / Elements | ✅ | 12 profiles, boss phase contract, telegraph law |
| Maps system (footholds, traversal, layers, connections) | ✅ | AB-001 foothold model; minor `map_109` residue |
| Social suite (party/raid/guild/chat/mail/market/trading/party-finder) | ✅ (design) | **Server-deferred**; fees/limits jointly owed with ECONOMY |
| Combo system (`COMBO_SYSTEM.md`) | ✅ | Momentum/burst chaining; magnitudes to balance pass; HUD §7.1 counter |
| Appearance / entry / display (`CHARACTER_COMPOSITING.md`, `ACCOUNT.md`, `DISPLAY.md`) | ✅ | Paper-doll composite law (AB-002), 4-slot roster + check-name, 640x360 integer-scale fullscreen |
| Persistence boundary (authority tags) | ✅ | §4 resolved by delegation to GAMEPLAY_SIMULATION §2 |
| Monetization / Collections / Audio / FTUE / Lore / Camera / HUD / Controls | 🟡 | Designed; tile-scale-dependent values + deep hooks open |

## Backend design (`docs/70_integrations/`, the backend wave — all landed & gated)

| Doc | Status | Notes |
|---|---|---|
| BACKEND_ARCHITECTURE | ✅ | Stack owner-confirmed; hosting/vendor owner-priced |
| GAMEPLAY_SIMULATION | ✅ | Tick/reconciliation/combat pipeline; tolerances want playtest |
| NETWORK_PROTOCOL | ✅ | 106 opcodes minted (103 + entry-flow trio); interest-filtering + delta encoding **adopted** (flag S4/P2 ruled) |
| DATABASE_PERSISTENCE | ✅ | Row-lock + SQL discipline **fixed** in §4.1 (flags S6/S9 ruled); moderation table still owed (§3.3) |
| ACCOUNTS_AUTH | ✅ | Import pipeline fully specified; vendor OQs |
| WORLD_CHANNELS | ✅ | Capacity targets sized against the two-island world — re-check at balance pass |
| CHAT_SOCIAL_BACKEND | ✅ | Rate ladders first-pass |
| TELEMETRY_ANALYTICS | 🟡 | Balance telemetry done; APM/ops **owned** by `OPERATIONS_RUNBOOK.md` §1 (flag P9 ruled), thresholds TBD-by-owner |
| BUILD_DISTRIBUTION | 🟡 | Pipeline designed; storefront/CI/signing/platform sign-off open |

## Content (`docs/50_content/` — content pass complete, validator-clean)

| Type | Count | Type | Count |
|---|---|---|---|
| Maps | 333 | NPCs | 120 |
| Monsters | 234 (178N/45E/11B) | Quests | 120 (exp regenerated) |
| Drop tables | 240 files (234 mob + 5 raid bonus + 1 pools) | Skills | 133 over 6 folders (5 lines + novice) |
| Items | 232 equip minted (T1–T12 ladder incl. `shield`/`overall`/`earring`/`face`/`eye`, uniques, raid gear), consumables | Schemas | 8, all authored |

Counts are `ls \| wc -l` at the time of writing and move with every content batch; the
authority is the tree, and the only count that gates anything is M0's, which computes its
own (`CODING_PASS_BRIEF.md` §5). Not minted (reserved blocks): the **six new weapon types
and the `tower` shield class** — 84 IDs, the largest outstanding batch — plus scrolls
`item_use_0061`–`0100`, Emberstone VI `item_etc_0198`, raid cosmetics/titles, and
`ironfist`'s instructor NPC and advancement quests. Every reserved range is in
`docs/ID_REGISTRY.md`; this file does not restate them.

## Phases & milestones

| Phase | Scope | Status |
|---|---|---|
| A — Vision | Pillars, scope, glossary | ✅ |
| B — Systems | All system docs | ✅ |
| C — Schemas/assets | 8 schemas, spritesheet/animation specs | ✅ (gate resolutions logged) |
| D — Content | Full-world content, both arcs | ✅ strict-validated 0/0 |
| F/G/H — Integrations, equipment, consistency | Merged from parallel sessions | ✅ |
| I — Backend design suite | 70_integrations + opcode registry | ✅, checklist-audited |
| Sync audits | full-tree sync; MD connectivity (all files BFS-reachable, `tools/md_graph.py`); backend checklist; **repo-wide md audit** | ✅ |
| **Memory Bank** | `memory/` persistent context (this directory) — the tree's only live-state memory; history is `git log` + wave reports | ✅ |
| **Quest-exp regen** | Mechanical regen vs retuned curve (`tools/regen_quest_exp.py`, 120/120, FTUE budget verified) | ✅ (md audit) |
| **E — Coding-pass briefs** | `30_engineering/CODING_PASS_BRIEF.md` (M0–M7 ladder, autoload APIs, data pipeline); the OQ rollup index was retired in favor of `tools/oq_check.py` (VALIDATION §7) | ✅ — gates both coding passes |
| **Balance pass** | Economy/tonics/drops/capacity retune | ⬜ after E |
| **Art pass** | PixelLab generation per runbook (compositing spike gate first) | ⬜ unblocked — 16 px tile scale + resolution laws locked |
| **Backend coding pass** | Elixir/OTP server per the B-ladder; the four checklist flags are already ruled (`systemPatterns.md`), so this pass *implements* them rather than deciding them | ⬜ |
| **Client coding pass — M0** | Godot project skeleton + data pipeline: 8 Resource classes, 5 autoloads, YAML→`.tres` converter, all content converting, `Database` loading at boot, validator gating CI, `push_error`-free boot, plus the #51 round-trip test | ✅ |
| **Client coding pass — M1–M7** | Godot per ENGINEERING_STANDARDS + `CODING_PASS_BRIEF.md` §5. M1 is gated on the compositing spike (AB-002) | ⬜ next |
| Live ops / autonomous maintenance | `70_integrations/OPERATIONS_RUNBOOK.md` (contracts landed, values TBD-by-owner) + `60_agents/AUTONOMOUS_MAINTENANCE.md` repair-loop wiring | ⬜ deferred to coding pass |

## What "done" means for the next milestones

- **The client coding pass:** M0–M7 of `CODING_PASS_BRIEF.md` §5 running as one loop on
  Emberfoot Isle, each milestone's Definition of Done literally true before the next starts.
- **Balance pass:** first-pass numbers replaced with ratified ones in owning docs only;
  content untouched except regenerated values.

## Open Questions

- **None owned here.** The tree carries no open questions; `tools/oq_check.py` keeps it that
  way.
