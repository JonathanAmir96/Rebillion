# systemPatterns.md — Architecture & Non-Negotiable Laws

> Memory Bank file 2/5. Backend decisions here were gated in the backend wave and audited
> against the owner's security/performance checklist.
> Owning docs win on detail; this file is the map.

## System architecture overview

**Topology** (`docs/70_integrations/BACKEND_ARCHITECTURE.md` §1): single logical world →
Godot clients → TLS → Edge/Gateway (Phoenix: TLS termination, token validation,
rate-limiting, presence, routing) → Auth service + World nodes (Elixir/OTP) + ephemeral
Instance workers + Social services + Persistence tier. Clients never reach the database.

- **Unit of simulation = the map.** One OTP-supervised process per live map/channel/
  instance; owns spawn zones, live mobs, status timers. Empty maps park their tick loop
  (~zero cost). A map crash loses only that map; OTP restarts it and players re-route to
  their last persisted point.
- **Room instancing** (owner requirement P4 — never one world loop): population
  *channels* are extra supervised processes of the same map (cap 5/map; occupancy 150
  town / 60 field); **raid gates are the only true instances** — one ephemeral worker
  per party, torn down on exit. Open-entry boss arenas are shared reset-when-empty maps
  (30 s grace), never per-party.
- **Tick model** (`GAMEPLAY_SIMULATION.md` §1): **20 Hz simulation / 10 Hz snapshot**;
  client physics 60 Hz. Timers are absolute-expiry timestamps checked per tick;
  cooldowns lazily checked at cast time.

**Server-authoritative physics/movement** (`GAMEPLAY_SIMULATION.md` §2): client
predicts at 60 Hz and reports position+velocity at 20 Hz; server runs one
accept-if-plausible reconciliation check per occupant per tick — ±½-tile slack +
displacement margin at the stat-capped speed + velocity-direction sanity. Small error
blends over 2–3 frames; gross divergence hard-snaps out-of-band. No world rollback.

**Server-authoritative damage** (`GAMEPLAY_SIMULATION.md` §5–§6): "I used Skill X" is a
*request*; the server checks cooldown, `essence_cost`, and targeting, then resolves via
the pure, stateless `CombatMath.resolve()` — hit events are queued and drained once per
tick in deterministic order through one seeded RNG service, written to the append-only
audit log, and pushed as events. `CombatMath` has bit-for-bit parity fixtures in both
GDScript (GUT) and Elixir (ExUnit).

**Mob AI** (`GAMEPLAY_SIMULATION.md` §13, `docs/10_systems/AI_BEHAVIOR.md`): the map
process owns every live mob's AI (8 states + 12 profiles + scripted boss phases), spawn
upkeep, respawn timers, and the off-screen spawn rule. The client only animates mobs.

**Database strategy** (`docs/70_integrations/DATABASE_PERSISTENCE.md`): **one PostgreSQL
database**, three schemas — `char` / `wallet` / `social` — each with a least-privilege
role. Chosen over separate databases precisely so value transfers (trades, market buys,
mail COD, enhance fees) commit as ordinary single-DB multi-schema **ACID transactions —
no 2PC**. Append-only `wallet_ledger` (balance = same-transaction sum of deltas);
append-only off-Postgres RNG audit log, written *before* the applying transaction.
Redis/ETS are cache tiers, **never truth**. Explicit row-lock/isolation discipline for
multi-row swap paths is **ruled and landed** in `DATABASE_PERSISTENCE.md` §4.1
(`SELECT … FOR UPDATE` before any eligibility check, one global lock order, a
`lock_timeout` refusal, mandatory parameterized SQL). Note: the owner checklist named Supabase/Colyseus as references;
**owner-confirmed that the Elixir/OTP + Phoenix + PostgreSQL decision
stands** — those names were illustrative only.

## Non-negotiable laws

### 1. Never Trust the Client
Every client→server packet is a statement of *intent*, never an outcome
(`NETWORK_PROTOCOL.md` §7). The `docs/10_systems/PERSISTENCE.md` §1 tag taxonomy is
complete and closed: `server` (sole truth: identity, exp, stats, inventory, wallet,
quests, skills, drops, combat results, cooldowns, social state) / `client` (never
synced: input, keybinds, camera, UI prefs) / `shared` (position+velocity only —
client predicts, server reconciles). The never-trust list (`PERSISTENCE.md` §7,
`GAMEPLAY_SIMULATION.md` §14): the client never mints items or `shards`, never
self-assigns drop results, never supplies derived stats as truth, never rerolls
enhancement, never skips a cost/cooldown/prerequisite gate. Every mutating packet must
cite its validating `GAMEPLAY_SIMULATION.md` section. Offline→online import is
fail-closed: re-derive level from raw exp + bounds-check everything; reject, don't
repair (`ACCOUNTS_AUTH.md` §2.4).

### 2. Multi-agent governance
Memory-bank workflow tiers, mapped onto the repo's routing law
(`docs/60_agents/roles/ORG.md` — route by **blast radius**, not volume):

- **Fable — Specs.** Owns specifications, architecture rulings, wave gates, and
  cross-system reconciliation (the Producer/Lead-Architect seat). Never bulk-generates.
- **Opus — Logic/Audit.** Hard problems that define rules others consume: formulas,
  curves, boss/arena design, backend architecture, coding-pass briefs, adversarial
  audits and QA gates.
- **Sonnet — Execution.** Medium judgment inside a fixed contract: map/quest/NPC
  batches, schema docs, doc reviews, feature implementation against a spec.
- **Haiku — mechanical fill** (template YAML, token scans, stubs), per ORG.md.

Escalation: unresolved ambiguity → file in the owning doc's `## Open Questions` and
escalate one tier via the producer — **never guess** (repo Law 4). Leads pre-compute
manifests so the tier below executes mechanically. Only the producer commits/pushes.

### 3. Token preservation
- **< 250 lines per file.** Memory files and new docs stay under 250 lines; split by
  concern rather than growing monoliths. (Repo convention: content files hold values +
  references only; link, never restate — Law 2.)
- **Diff-only output.** Agents editing existing files emit targeted diffs/edits, never
  full-file rewrites; one concern per commit; content commits separate from doc/rule
  commits.
- Exemplar-first batching: one real file per schema, then region-scoped parallel
  agents, each batch validator-gated (`python3 tools/validate.py`) before landing.

### 4. Standing repo laws (bind every agent — see `projectbrief.md`)
GLOSSARY tokens only · single source of truth · immutable IDs in `ID_REGISTRY.md`
blocks · change-controlled files (`ART_BIBLE.yaml`, `UI_ART_SPEC.md`,
`ENGINEERING_STANDARDS.md`) edited only on explicit owner direction, logged in their
`amendments` ledgers · every doc ends with `## Open Questions` · validate before
landing · US spelling.

## Client engineering patterns (locked — `docs/30_engineering/ENGINEERING_STANDARDS.md`)

- Godot 4.3+, statically-typed GDScript; data-driven always (new monster = zero code);
  composition over inheritance; signals up / calls down via EventBus.
- YAML → `.tres` Resources at **build time**; content Resources immutable at runtime;
  `Database` autoload hard-errors on broken refs at load.
- All damage math lives only in pure stateless `CombatMath`; all randomness through one
  seeded RNG service — both **ported** server-side against shared test vectors, never moved
  (the server is Elixir; ES-006).
- Solo build writes all state through the `GameState` facade so the backing store swaps
  from local file to gateway client at migration with calling code unchanged
  (`PERSISTENCE.md` §5).
- Object-pool hot paths; hierarchical state machines; canonical collision-layer enum;
  GUT tests + CI validator block merges.

## Process patterns (learned the hard way — apply to every wave)

- **A rendering inherits its source's changes.** Mock-ups, summaries, and index docs are
  *renderings* of canon, so a long branch silently accumulates drift as the owning docs
  move underneath it. Re-diff every rendering against its owning doc **at rebase time**,
  not just at authoring time. (A mock-up wave landed with three facts drawn from
  pre-rebase canon; all three were stale by merge.)
- **A doc that restates a log will rot.** Anything hand-maintained that mirrors another
  source goes stale at the next wave and nothing mechanical catches it — Law 2 is a
  staleness defense, not just a tidiness rule. This is why there is no decisions-log doc:
  history is `git log`; live state is this Bank.
- **A gate only protects what it walks.** `validate.py` scans `docs/` + root, so `memory/`
  is neither token- nor link-checked; `md_graph.py` had to be taught to prune nested git
  worktrees (a worktree's `.git` is a *file*, so a name-only skip walked into them and
  reported ~8x the real file count). When a count looks absurd, suspect the walker's
  scope before the tree.

## Open Questions

- **None.** All four backend-checklist flags are ruled in their owning docs, and this is the
  Bank's single answer on them — `activeContext.md` and `progress.md` defer here rather than
  keeping their own copy:
  - **Resolved — S4 / P2:** per-client area-of-interest filtering and snapshot
    delta-encoding are **adopted** (`70_integrations/NETWORK_PROTOCOL.md`,
    `GAMEPLAY_SIMULATION.md`, `WORLD_CHANNELS.md`).
  - **Resolved — S6 / S9:** row-lock, lock-order and parameterized-SQL discipline is
    **fixed** in `70_integrations/DATABASE_PERSISTENCE.md` §4.1.
  - **Resolved — P9:** APM is **owned** by `70_integrations/OPERATIONS_RUNBOOK.md` §1, whose
    contract has landed; only its budget *values* are outstanding, and they are measured
    against a running server rather than designed. Nothing in the client slice blocks on them.
  What remains genuinely open is not a flag but a **deliverable**: the `moderation_report`
  durable table owed to `70_integrations/DATABASE_PERSISTENCE.md` §3.3.
- **Resolved — `memory/` is in the validator's default scan scope**
  (`memory/activeContext.md`).
