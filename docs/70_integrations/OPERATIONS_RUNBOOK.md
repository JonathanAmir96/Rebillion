# OPERATIONS_RUNBOOK.md — Operational Contracts: APM, Anti-Cheat, Kill-Switches, Incidents

References: 00_vision/GLOSSARY.md, docs/VALIDATION.md, 60_agents/AUTONOMOUS_MAINTENANCE.md,
70_integrations/TELEMETRY_ANALYTICS.md, 70_integrations/GAMEPLAY_SIMULATION.md,
70_integrations/BACKEND_ARCHITECTURE.md, 70_integrations/SERVER_LOGGING_SPEC.md,
70_integrations/CHAT_SOCIAL_BACKEND.md, 70_integrations/BUILD_DISTRIBUTION.md,
10_systems/GACHAPON.md (change-controlled, cited only),
60_agents/roles/ROLE_BACKEND_ENGINEER.md.

Owner doc for **the operational failure-response surface** — the half of live service that is
policy rather than gameplay. Eight docs across the tree resolve a question *into* this one; each
gets a section below.

**This doc owns contracts, not values.** Every number here is deliberately unset. Alert
thresholds, kick thresholds, on-call rotation and escalation policy are tuned against a running
server with real telemetry, and inventing them against a server that does not exist would be
guessing dressed as a spec (CLAUDE.md Law 4). What *is* fixed now is the shape: who produces each
signal, who consumes it, where the value lives, and what changing it costs. A section marked
**TBD-by-owner** has a settled contract and an unset number — that is the intended state until the
backend pass, not a gap.

**Values live in the ops config repo, not here.** Anything a live incident must change without
shipping a client build (§1's budgets, §2's thresholds, §3's flags, §5's rate ladders) is
config, signed off by the on-call owner and change-logged there. This doc records *which* knobs
exist and what each one governs; `70_integrations/SERVER_LOGGING_SPEC.md` §5 already sets that
precedent and this doc extends it to the rest of the operational surface.

## 1. APM and the budget-breach contract

`docs/60_agents/AUTONOMOUS_MAINTENANCE.md` §2 lists **APM / budget-breach alerts** as a trigger
class that wakes a repair agent. This section is that trigger's producer — the consumer existed
first, which is why the loop's budget-breach class ships **disarmed** until this contract has
values.

Measured surfaces (the *what*; each owning doc keeps its own definition):

| Surface | Signal | Producer |
|---|---|---|
| Simulation tick latency, P95/P99 | Per map/channel process, against a per-tick budget | `70_integrations/GAMEPLAY_SIMULATION.md` §1's tick model |
| Query latency, P95/P99 | Per statement class | `70_integrations/DATABASE_PERSISTENCE.md` §4 |
| Connection-pool saturation | Checked-out / total, sustained | `70_integrations/DATABASE_PERSISTENCE.md` |
| Memory growth | Per supervised process, slope over a window | `70_integrations/BACKEND_ARCHITECTURE.md` §1 |
| Throughput and CCU | Per node and per channel, against capacity | `70_integrations/WORLD_CHANNELS.md` §2 |

The contract, which is the part that binds:

1. **A breach is a sustained excursion, never a single sample.** A budget carries a threshold
   *and* a window; one slow tick is not an incident and paging on it trains the on-call to ignore
   the pager.
2. **Every breach emits the `AUTONOMOUS_MAINTENANCE.md` §2 payload** — stable dedup key,
   severity, evidence, secrets scrubbed. That payload shape is that doc's, not restated here.
3. **The dedup key is stable across restarts.** A flapping process must produce one incident, not
   one per restart.
4. **Budgets are config, not code.** Retuning a budget must never require a server release.
5. **This doc names the budget; the owning doc names the operation.** A budget is always
   *some doc's* number under observation — this section never invents a performance rule.

Budget values: **TBD-by-owner at the first backend milestone.** They are measured, not designed:
the honest first value is a percentile of observed production behavior, and there is no
production yet.

## 2. Anti-cheat thresholds

`70_integrations/GAMEPLAY_SIMULATION.md` rules that it owns the *signal* and this doc owns the
*response*. Its §2 reconciliation and §14 gate checks emit stably-named telemetry when a client
reports out-of-envelope movement or a gate-failing request; nothing there decides what happens
next, deliberately, because the response must be tunable without a client build.

The response ladder, in escalation order — each rung's threshold is **TBD-by-owner**:

| Rung | Effect | Reversible by |
|---|---|---|
| **Observe** | Signal recorded, counted per account; no player-visible effect | — (default state) |
| **Flag** | Account marked for review; feeds the GM queue (§4) | GM clearing the flag |
| **Correct** | Server forces the authoritative state (`GAMEPLAY_SIMULATION.md` §2's hard-snap) | Automatic |
| **Disconnect** | Session terminated; the account may reconnect | Automatic |
| **Lock** | Account barred pending review | GM only, §4 |

Binding rules regardless of threshold:

1. **No rung is automatic past Disconnect.** A lock is a human decision. An automated permanent
   penalty on a heuristic is how false positives become unrecoverable.
2. **Every rung above Observe is logged with its triggering evidence** per
   `70_integrations/SERVER_LOGGING_SPEC.md`, so a review can reconstruct the decision.
3. **Thresholds are per-signal, not global.** Movement-envelope breaches and gate failures are
   different populations with different false-positive rates.
4. **A threshold change is config** and takes effect without a release.

## 3. Kill-switches and feature flags

A live service needs to turn things off. Each flag below is required by an owning doc; this
section is where the flag is declared to exist and who may throw it.

| Flag | Governs | Required by | Throw authority |
|---|---|---|---|
| **Store SKU disablement, per region** | Real-money SKU availability in a given jurisdiction | `10_systems/GACHAPON.md` — a store that cannot be turned off per region is a compliance problem | Owner / on-call |
| **Capsule dispense** | The Cogwork Capsule draw path itself, independent of the store | `10_systems/GACHAPON.md` (change-controlled — this doc adds no cap, only an off switch) | Owner / on-call |
| **Market and trading** | Player-to-player value transfer | `70_integrations/DATABASE_PERSISTENCE.md` §4 — an exploit in a transfer path must be stoppable faster than a fix ships | On-call |
| **Chat channel** | Per-channel send, individually | `70_integrations/CHAT_SOCIAL_BACKEND.md` §2 | On-call / GM |
| **Instance entry** | Raid and instance creation | `10_systems/social/RAID.md` | On-call |

Contract:

1. **Server-side only.** A flag the client evaluates is not a kill-switch — the client is the
   attacker's machine.
2. **Off is always safe.** Throwing a flag never corrupts state; in-flight operations complete or
   roll back atomically per `70_integrations/DATABASE_PERSISTENCE.md` §4, and new ones are
   refused with a stated reason.
3. **A thrown flag is an incident** and gets a §6 entry, including the ones thrown deliberately.
4. **No flag weakens an amendment-locked cap.** The capsule flags can only make the capsule
   *less* available; `10_systems/GACHAPON.md`'s PA-series caps are not operationally tunable.

## 4. Hotfix, rollback, and GM tooling

`docs/60_agents/BACKEND_KICKOFF_PROMPT.md` lands hotfix, rollback and GM tooling here. The
contract, at the level the design tree can fix before the server exists:

- **Rollback is a first-class path, not an improvisation.** Every deploy has a named previous
  version that can be restored without a data migration; `70_integrations/BUILD_DISTRIBUTION.md`
  owns the artifact and versioning story, and the client's `save_version` compatibility rule is
  `10_systems/PERSISTENCE.md` §8's.
- **A hotfix that changes a rule changes its owning doc in the same change.** Otherwise the tree
  stops being the source of truth, which is the one failure the whole repo is arranged to
  prevent (CLAUDE.md).
- **GM actions are privileged, logged, and reversible where the data model allows.** Every GM
  mutation is attributed to a person, carries a reason, and lands in the audit log
  (`70_integrations/SERVER_LOGGING_SPEC.md`).
- **No GM action mints value outside the ledger.** A GM grant is a `wallet_ledger` row like any
  other (`70_integrations/DATABASE_PERSISTENCE.md` §3.2), never a direct balance write — the
  ledger is the truth and a GM is not an exception to it.

Tooling surface, staffing and on-call rotation: **TBD-by-owner at the backend pass.**

## 5. Chat escalation and lockout precedents

`70_integrations/CHAT_SOCIAL_BACKEND.md` §2 owns the report flow and the rate ladders;
`70_integrations/SERVER_LOGGING_SPEC.md` §5 already rules that its threshold values are
live-ops config recorded here. This section is that record's home.

- **Rate-limit ladders, mute durations, and the report-volume threshold that auto-queues an
  account** are config values under this doc, with change history. Values: **TBD-by-owner.**
- **A mute is automatic and time-bounded; a ban is not.** Same principle as §2 — an automated
  permanent penalty on a heuristic has no safe failure mode.
- **The report queue is durable.** Its schema is `70_integrations/DATABASE_PERSISTENCE.md` §3.3's
  and is a known gap there; this doc consumes the queue and does not define it.

## 6. Incident history

One line per closed incident, linking its fix commit — the record
`docs/60_agents/AUTONOMOUS_MAINTENANCE.md` §4/§5's ladder generates as it closes them.

It lives **here, as this section**, rather than as a standalone incidents file: it is a
by-product of the runbook's own procedures, it has no readership that does not also read the
runbook, and a second file would be a second thing to keep reachable for no benefit (Law 2). The
earlier ruling that named a standalone file is superseded by this section — the substance of that
ruling (incident history is a tree doc under `70_integrations/`, not a repo-root file, so the
connectivity law holds) is unchanged.

Entries land at the live arc. The log is **empty until there is a service to have incidents.**

## Open Questions

- **None.** Every entry below is a landed ruling, kept for provenance; new unknowns are
  appended here per CLAUDE.md Law 4.
- **Resolved — this doc is contracts-first and value-free by design.** Eight docs deferred a
  question here and were being scored as closed against a file that did not exist, which made
  `tools/oq_check.py` report a clean tree while the citations dangled. Writing the contracts now
  and leaving the numbers TBD-by-owner resolves that without inventing thresholds against a
  server that does not exist: an unset value with a named owner and a stated shape is a
  deliverable, an unwritten doc is a hole.
- **Resolved — incident history is §6 of this doc, not a standalone incidents file.** See §6.
- **Resolved — live-ops process has no doc of its own.** The autonomous repair loop is
  `docs/60_agents/AUTONOMOUS_MAINTENANCE.md`'s and the operational surface is this doc's;
  a third live-ops doc would restate both.
