# PROGRAM_PLAN.md — the four tracks, their milestones, and what gates each one

References: `30_engineering/CODING_PASS_BRIEF.md` (owns the client slice's build order and its
Definition of Done per milestone), `30_engineering/ENGINEERING_STANDARDS.md` (change-controlled),
`70_integrations/BACKEND_ARCHITECTURE.md`, `70_integrations/ART_GENERATION_RUNBOOK.md`,
`docs/VALIDATION.md`, `docs/60_agents/roles/ORG.md`, `memory/progress.md`.

**What this doc owns:** the shape of the whole build — four parallel tracks, the milestones in
each, the owner-validation gate that closes a milestone, and the dependency edges between them.
**What it does not own:** the client slice's build order or its per-milestone Definition of Done,
both of which are `CODING_PASS_BRIEF.md` §5's and are cited here, never restated (Law 2); any rule
in `ENGINEERING_STANDARDS.md`; any design value in `10_systems/`, `15_maps_system/`, or
`70_integrations/`.

**Why it exists.** `CODING_PASS_BRIEF.md` is a vertical slice and says so — its §1 prime rule is
"vertical slice before breadth," and §5 ends by deferring everything past M7 to a single sentence,
"then go wide." That sentence covers 332 maps, 233 monsters, every UI window, 120 quests, 19 jobs,
98 skills, 5 raids, and the entire social suite. It also carries no art milestones and no backend
milestones at all, while `memory/progress.md` tracks "Art pass" and "Backend coding pass" as one
line each. This doc is the ladder for the other three quarters.

**The slice ladder is not renumbered.** C-M0…C-M7 keep `CODING_PASS_BRIEF.md` §5's identifiers and
Definitions of Done verbatim. The brief's content counts were re-checked against the tree and hold
exactly, so there is nothing to restate, and renumbering would break every citation pointing at it.

**Four tracks rather than one ladder** because the gates differ in kind: art is attended-only and
waits on an operator, backend waits on design debt the client does not share, and test work gates
two tracks at once. Folding them into one sequence would serialize work that has no real
dependency and hide the three gates that actually matter.

## 1. Machine-readable manifest is the source of truth for rows

The per-milestone and per-issue **rows** live in `docs/30_engineering/program/*.yaml`, one file per
track. This doc owns the *rules and the dependency graph*; the YAML owns the *values*, the same
split the tree already uses between `10_systems/` and `50_content/` (Law 2). `tools/gen_issues.py`
derives GitHub labels, milestones, and issues from those files — issues are a **derived artifact**,
like `.tres`, and are regenerable from the manifest at any time.

## 2. Two gates per milestone, and they are not the same gate

Every milestone carries both. A milestone is not closed until both pass.

**The mechanical gate (`check:` on each issue)** is CI's and the agent's: does it convert, does it
resolve, does the vector pass, is boot free of errors. It is objective, automatable, and proves the
code does what the docs say. It cannot tell you whether the game is any good.

**The owner gate (`owner_gate:` on each milestone)** is yours, and it exists because this project is
built by agents faster than any human can read the diffs. It is a short scripted play session —
launch, do these things, observe these things — written so it takes minutes and yields an
unambiguous yes or no. Rules that keep it useful:

1. **It is played, not read.** Never "review the migration code"; always "quit mid-dungeon,
   relaunch, and confirm you are standing where you left off with the same essence."
2. **Every step names what you should see.** A step whose expected observation is missing is not a
   gate, it is a chore.
3. **It is allowed to fail on feel.** The mechanical gate proves conformance to the docs; the owner
   gate is where "this jump is technically 5 tiles and still feels wrong" gets caught. A feel
   failure is a real failure — it goes back as an Open Question against the owning design doc, not
   as a silent tuning change in code.
4. **No milestone's owner gate depends on art.** Placeholder art must be enough to answer it, or
   the client track becomes hostage to the art track.

## 3. The issue-authoring contract (binding on every generated issue)

1. **Cite, never restate.** An issue body names the owning doc and section and links to it. It
   never copies a design value into itself — a number inlined in an issue is a second source of
   truth that goes stale the moment the balance pass runs, and the balance pass is queued
   (`memory/activeContext.md`). "Implements `10_systems/LEVELING.md` §1" is correct; pasting the
   curve into the issue is a Law 2 violation.
2. **Acceptance criteria are mechanical checks, not design prose.** "Boot is `push_error`-free",
   "every content ID resolves through `Database`", "the shared vectors pass in both suites" are
   checks. Restating what the vectors *contain* is not.
3. **Every issue carries its ORG.md route** as a `tier:` label, so an agent picking it up knows
   its own model tier without re-deriving blast radius.
4. **A design question found mid-issue is an Open Question on the owning doc**, not a decision
   made in code and not a note in the issue thread (Law 4, and `tools/oq_check.py` gates it).
5. **Locked files stay locked.** An issue that would need `ART_BIBLE.yaml`, `UI_ART_SPEC.md`, or
   `ENGINEERING_STANDARDS.md` to change routes through that file's amendment channel first
   (Law 5) — the issue blocks, it does not work around.

## 4. Track C — Client (Godot, `ROLE_GAMEPLAY_DEVELOPER`)

**C-M0 … C-M7 are `CODING_PASS_BRIEF.md` §5's milestones, unchanged.** Slice complete = all eight
running as one loop on Emberfoot Isle (§5). Breadth opens only after the slice closes:

| Milestone | Scope | Implements |
|---|---|---|
| **C-M8** | Content breadth — all maps and monsters load, spawn, and are traversable | `15_maps_system/*`, `10_systems/SPAWN.md`, `docs/WORLD_PLAN.md` |
| **C-M9** | UI windows + HUD | `10_systems/UI_WINDOWS.md`, `HUD.md`, `INVENTORY.md`, `DISPLAY.md`, `WORLD_MAP.md` |
| **C-M10** | NPCs, dialog, quests | `10_systems/QUESTS.md`, `20_schemas/npc.schema.md`, `10_systems/WRITING_STYLE.md` |
| **C-M11** | Jobs, full skill set, combo layer | `10_systems/JOBS.md`, `SKILL_SYSTEM.md`, `SKILL_EFFECTS.md`, `COMBO_SYSTEM.md` |
| **C-M12** | Items, enhancement, scrolls, economy sinks | `10_systems/ITEMS.md`, `ENHANCEMENT.md`, `SCROLLS.md`, `ECONOMY.md` |
| **C-M13** | Status effects, elements, AI profiles, boss phases | `10_systems/STATUS_EFFECTS.md`, `ELEMENTS.md`, `AI_BEHAVIOR.md` |
| **C-M14** | Account, roster, character creation, runtime compositing | `10_systems/ACCOUNT.md`, `40_assets/CHARACTER_COMPOSITING.md` |
| **C-M15** | FTUE, audio, camera and controls polish | `10_systems/ONBOARDING_FTUE.md`, `AUDIO_DESIGN.md`, `CAMERA.md`, `CONTROLS.md` |
| **C-M16** | Collections, cosmetics, charter, capsule | `10_systems/COLLECTIONS.md`, `COSMETICS.md`, `BATTLE_PASS.md`, `GACHAPON.md` |
| **C-M17** | Social client surfaces | `10_systems/social/*` — **gated on B-M8 + B-M9** |
| **C-M18** | Raid client, 5 signature mechanics | `10_systems/social/RAID.md` — **gated on B-M10 + C-M17** |

## 5. Track B — Backend (Elixir/OTP, `ROLE_BACKEND_ENGINEER`)

**B-M0 is a hard gate and is documentation work, not code.** The four filed architecture flags and
the unwritten ops runbook must land before the subsystems they govern are written — `activeContext`
says "resolve before coding that area," and each one shapes code that is expensive to retrofit.

| Milestone | Scope | Implements |
|---|---|---|
| **B-M0** | Close the design debt: S4/P2 interest filtering + delta encoding, S6/S9 DB lock discipline, P9 APM ownership, the moderation/report durable schema, and author `70_integrations/OPERATIONS_RUNBOOK.md` | `NETWORK_PROTOCOL.md`, `WORLD_CHANNELS.md`, `DATABASE_PERSISTENCE.md`, `TELEMETRY_ANALYTICS.md` — `ROLE_INTEGRATION_ENGINEER`, not this track's engineer |
| **B-M1** | OTP skeleton, supervision tree, gateway/login tier | `70_integrations/BACKEND_ARCHITECTURE.md` §1–§2 |
| **B-M2** | Accounts, auth, sessions, roster, reconnect | `70_integrations/ACCOUNTS_AUTH.md` |
| **B-M3** | Persistence: schema, transaction boundaries, `save_version` migrations | `70_integrations/DATABASE_PERSISTENCE.md`, `10_systems/PERSISTENCE.md` §8 |
| **B-M4** | Wire protocol: envelope, opcode catalog, reconciliation cadence | `70_integrations/NETWORK_PROTOCOL.md`, `docs/ID_REGISTRY.md` opcode block |
| **B-M5** | `CombatMath` Elixir port, asserted against the shared vectors | `70_integrations/GAMEPLAY_SIMULATION.md` §3 — **gated on Q-M1** |
| **B-M6** | Simulation tick: combat, skills, status, spawn, AI server-side | `70_integrations/GAMEPLAY_SIMULATION.md` §2/§4 |
| **B-M7** | World channels, map instances, handoff | `70_integrations/WORLD_CHANNELS.md` |
| **B-M8** | Chat and social services | `70_integrations/CHAT_SOCIAL_BACKEND.md` |
| **B-M9** | Economy services: market, mail, trading, wallet + ledger | `10_systems/social/MARKET.md`, `MAIL.md`, `TRADING.md`, `10_systems/ECONOMY.md` |
| **B-M10** | Party, party finder, raid instancing | `10_systems/social/PARTY.md`, `PARTY_FINDER.md`, `RAID.md` |
| **B-M11** | Ops: APM, telemetry, live-ops, autonomous-maintenance wiring | `70_integrations/TELEMETRY_ANALYTICS.md`, `docs/60_agents/AUTONOMOUS_MAINTENANCE.md` |

## 6. Track A — Art (PixelLab, `ROLE_ART_DIRECTOR` + `ROLE_ART_QUARTERMASTER`)

**This track is attended-only** and cannot be scheduled, CI-run, or handed to a background agent:
the connector authorizes interactively and there is no token path
(`70_integrations/ART_GENERATION_RUNBOOK.md` §1/§2). Every milestone here needs an operator, which
makes the owner gate and the work itself the same session.

Region order and within-region class order are the runbook's §3 and are not re-derived here.

| Milestone | Scope |
|---|---|
| **A-M0** | Compositing spike — base body + 1 outfit + 2 hairs (`40_assets/CHARACTER_COMPOSITING.md` §9). **Hard gate on every later A milestone**: it is what validates the paper-doll cost model (AB-002) |
| **A-M1** | Player wardrobe global batch, arc 1 |
| **A-M2 … A-M12** | Per-region batches, R1–R11 in the runbook's §3 order, each exemplar-gated per asset class |
| **A-M13** | UI global batch — opens after R1 + R2 per §3's threshold |
| **A-M14** | Projectiles and fx (`40_assets/SKILL_ANIMATION.md` owns the brief) |
| **A-M15** | Atlas packing tool — a coding-pass tool, never a generation spend (runbook §6) |

## 7. Track Q — Test & QA (`ROLE_QA_VALIDATOR` + `ROLE_SECURITY_ENGINEER`)

The tree's existing test rules are five one-liners scattered across `ENGINEERING_STANDARDS.md`,
`CODING_PASS_BRIEF.md` §7, `GAMEPLAY_SIMULATION.md` §3, ES-005, and `ROLE_GAMEPLAY_DEVELOPER.md`.
Content validation is genuinely finished and running in CI; **code** testing has no owner doc.
Q-M0 fixes that, and gates the rest of this track.

| Milestone | Scope |
|---|---|
| **Q-M0** | Author `30_engineering/TESTING_STRATEGY.md` — the missing owner doc. Seeded by `CODING_PASS_BRIEF.md` §7; `GAMEPLAY_SIMULATION.md` §3 is the rigor to match |
| **Q-M1** | The shared vector fixture set — `CombatMath`, drop roller, enhancement roller (`GAMEPLAY_SIMULATION.md` §3). **Gates C-M2 and B-M5**: it is the artifact both suites assert against |
| **Q-M2** | GUT harness in CI, plus content-load integrity across every ID |
| **Q-M3** | Save-migration fixtures — one round-trip per version step (ES-005, mandatory) |
| **Q-M4** | Client integration tests: map load, portal + arrival spawn, state-machine transitions, hit-frame-to-damage wiring |
| **Q-M5** | Backend ExUnit: transaction atomicity, concurrency and lock order, replay/dedup, rate limits |
| **Q-M6** | Performance budgets and APM acceptance criteria — the standards' Performance clause has no measurable thresholds today |
| **Q-M7** | Art QA automation: palette ramp, pivot, frame count checked programmatically against `ART_BIBLE.yaml` (§5's gate stays human for judgment) |
| **Q-M8** | Security review gates — every red-team scenario mapped to a test hook (`ROLE_SECURITY_ENGINEER.md`) |
| **Q-M9** | Playtest and balance validation harness: time-to-kill, kills per hour, and faucet/sink measured against stated intent |

## 8. Dependency graph and the critical path

```
Q-M0 ──► Q-M1 ──┬──► C-M2 … C-M7 ──► C-M8 … C-M16 ──► C-M17 ──► C-M18
                │                                        ▲          ▲
C-M0 ─► C-M1 ───┘                                        │          │
                                                         │          │
B-M0 ─► B-M1 ─► B-M2 ─► B-M3 ─► B-M4 ─► B-M5 ─► B-M6 ─► B-M7 ─► B-M8 ─► B-M9 ─► B-M10 ─► B-M11
                                   ▲                                    │          │
                                   └── Q-M1 ────────────────────────────┴──────────┘

A-M0 ─► A-M1 ─► A-M2 … A-M12 ─► A-M13 ─► A-M14 ─► A-M15      (parallel; blocks no C milestone)
```

Three rules the graph encodes:

- **Art never blocks the client.** The slice and all breadth milestones run on placeholder art;
  A-track output replaces placeholders as it lands. Art is the one track that can start today.
- **Q-M1 is the highest-leverage single item in the program.** It gates C-M2 and B-M5 both, and
  it is the only thing standing between two independent combat implementations and a silent
  cross-language divergence.
- **B-M0 is doc work and can run in parallel with the whole client slice.** It belongs to
  `ROLE_INTEGRATION_ENGINEER`, not the backend engineer, so it costs the client track nothing.

## 9. Filing discipline — do not create the whole backlog at once

The full program is on the order of 150 issues. Only a milestone whose predecessors have closed
gets its issues filed: an issue written against an unproven ladder is archaeology, and the slice
is what proves how big a milestone actually is. `tools/gen_issues.py` is therefore idempotent and
incremental by design — re-running it after a manifest edit syncs the delta and creates nothing
twice.
