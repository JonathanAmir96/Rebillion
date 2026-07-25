# activeContext.md — Current State, Priorities, Open Decisions

> Memory Bank file 4/5. Distills what the *next* session must know before generating
> anything. This is a **snapshot, not a log** — it states what is true now, never how it
> got that way. Wave-by-wave history lives in `git log`; do not
> replay it here (Law 2 — a restated log rots the moment the next wave lands).

## Current repository state

- **Single canon:** the five-island / two-arc world — 11 regions, 333 maps, 234 monsters,
  11 bosses, 5 raids, branching 2nd jobs, authored content Lv 1–80 (elites to 82), game
  cap 300 reserved. The tree reads as one design; no competing versions, no version tags.
- **content is complete for the whole world** and the strict validator
  (`python3 tools/validate.py`, entry `map_001`, global reachability) passes
  **0 failures**. Warnings are advisory and non-gating — run the tool for the live count
  rather than trusting a number written here.
- **One equipment batch is outstanding:** the six new weapon types and the `tower` shield
  class are reserved in `docs/ID_REGISTRY.md` and **unauthored** — names, flavor and per-row
  affix picks against a fixed recipe (`50_content/items/equip/weapons.yaml` header).
  `ironfist` content is likewise partial: its instructor NPC and advancement quests are
  reserved and unauthored.
- **backend-design suite is landed and gated** (`docs/70_integrations/`), and
  audited against the owner's security/performance checklist. All four filed flags
  (S4/P2, S6, S9, P9) are **ruled** — `systemPatterns.md`'s Open Questions section is the
  Bank's single answer and this file does not keep a second copy. Stack decision
  owner-confirmed.
- **Design layers on top of the base world** (each has an owner doc; read it, not a
  summary): social suite + `COSMETICS.md` · live-ops — `BATTLE_PASS.md` (Wayfarer's
  Charter) + `GACHAPON.md` (Cogwork Capsule) · `COMBO_SYSTEM.md` ·
  `CHARACTER_COMPOSITING.md` + `ACCOUNT.md` + `DISPLAY.md` · `UI_WINDOWS.md` ·
  `WORLD_MAP.md` (Island/World map view, derived visibility, view-only).
- **Amendments in force:** MON-001 · PA-001…003 (**PA-002**: capsule cap is account-wide;
  prizes *and* tickets bind-on-dispense — no vendor, no trade, no market listing) ·
  AB-001…003 · UA-001…006 · ES-001…006. The ledgers in each change-controlled file are
  authoritative; this line is a roster, not a summary of what each one says. Changing a
  PA- cap is a new amendment, not a tune.
- **Pacing retune is ratified and content matches it:** anchors and curve frozen in
  `LEVELING.md` §1; quest `exp` regenerated against it (`tools/regen_quest_exp.py`,
  120/120). Per-kill exp, monster stats, economy, drops, and TTK are curve-invariant.
- **Standing design critic:** the recurring review passes run against the live tree; their
  rulings land in the owning docs, and the runs themselves are in `git log`.

## Immediate priorities (ordered)

1. **The client coding pass.** `docs/30_engineering/CODING_PASS_BRIEF.md` is landed and
   gates it — start at its M0 and do not begin a milestone until the previous Definition of
   Done is literally true. Route to Opus-tier per ORG.md.
2. **Balance pass (D-gate retune).** ECONOMY prices/fees, tonic bite (overshoots
   ~20–30% target past Superior), DROPS anchors, WORLD_CHANNELS capacity targets
   (sized against the old two-island world), raid band vs Millbrook ceiling; input:
   the regenerated quest-`exp` table (`tools/regen_quest_exp.py`).
3. **Art pass.** PixelLab briefs per `ART_GENERATION_RUNBOOK.md` — no longer blocked:
   the 16 px tile-scale lock and the DISPLAY.md resolution law are resolved; the
   compositing spike gate (base body + 1 outfit + 2 hairs, COMPOSITING §9) runs first.
4. **Backend coding pass** (post-briefs): Elixir/OTP skeleton per the backend-wave suite;
   resolve the four audit flags before the affected subsystems are written.

## Active architectural gaps

The four backend-checklist flags (S4/P2, S6, S9, P9) are **ruled** — see
`systemPatterns.md`'s Open Questions section, which is the Bank's single answer. What is
left is one **deliverable**, not a design gap:

- **Report/moderation durable schema** missing from the `social` schema
  (`DATABASE_PERSISTENCE.md` §3.3) — the report queue has a consumer
  (`OPERATIONS_RUNBOOK.md` §5) and no table.

## Open technical decisions (by decider)

**Owner-priced (money/vendor calls — cannot be decided by agents):**
hosting vendor/region/managed-Postgres vs self-run · RNG-audit retention window ·
failover/replication topology · storefront + CI + code-signing vendors · SSO and email
providers · character-slot expansion pricing · platform priority sign-off
(Windows→macOS→Linux proposed).

**Design calls needed before/at the relevant coding step:**
- MARKET proceeds: wallet credit vs MAIL delivery (blocks market + mail code).
- Account/credential store placement: `char` schema vs dedicated `account` schema
  (default: separate).
- ~~Out-of-combat life/essence rest-regen: unowned rule (STATS/COMBAT shared OQ).~~
  **Resolved** — `COMBAT_FORMULA.md` §16 owns it (combat state + percent-of-max
  rates); the same section closes the `essence`-sustain gap. Downstream: ECONOMY tonic
  re-pricing, filed there.
- ~~`round(raw)` rounding convention.~~ **Ruled** — `COMBAT_FORMULA.md` §2 fixes round-half-up;
  `GAMEPLAY_SIMULATION.md` §3's parity vectors cite it rather than pinning it.
- Shop-pricing / coach-fare server-validation ownership (no sim section owns it).
- `world` chat channel promotion (proposed 1 msg/60 s) — CHAT.md + GLOSSARY call.
- Emberstone coverage gap: T11–T12 gear has no enhancement stone (Emberstone VI
  `item_etc_0198` reserved, unminted).
- COLLECTIONS set-completion `shards` grant needs a 4th-faucet ECONOMY amendment.
- Already resolved, listed so they are not re-opened: the FTUE Lv-8 gate (front-loaded
  grants verified, `ONBOARDING_FTUE.md` §2), the ITEMS/JOBS registry re-blocks, and all
  six md-audit calls (icon derived-implicit · SPAWN absolute-count model · `trigger_zones`
  · **shield/overall — was tracked debt, landed with the equipment wave** · Agent-3 runs
  AB-/UA-/ES- · coach 3+-tier is future headroom — all six applied to their owning docs).

**Known design debts (non-blocking, tracked in owning docs):** scroll content
(`item_use_0061`–`0078` reserved, vocabulary still GLOSSARY-Provisional; the validator
`item_use` ceiling was already raised to 0100 by the equipment wave, so minting
is unblocked) · `req_line` Provisional and unused · COLLECTIONS/AUDIO deep hooks · `map_109` `from_clockwork` chute
residue · wiki_gen.py generates no job pages yet (WIKI_EXPORT lists 7 page types).

## Ground rules for this workflow (owner-directed)

- Reliability over build speed; end-state is an **autonomously maintained** live game
  (`docs/60_agents/AUTONOMOUS_MAINTENANCE.md`).
- Memory Bank governance: Fable = specs/gates, Opus = logic/audit, Sonnet = execution,
  Haiku = mechanical fill (`memory/systemPatterns.md` §2; `docs/60_agents/roles/ORG.md`).
- Keep files < 250 lines, diff-only edits, one concern per commit, validator-gated.
- After any merge, re-run `tools/md_graph.py` (connectivity) and `tools/validate.py`.

## Open Questions

- **None.** The tree carries no open questions — every one was ruled and closed in its owner
  doc (owner directive), and `tools/oq_check.py` fails the build if a new unresolved bullet
  appears in any doc, `CLAUDE.md`, `README.md`, or here.
- **Resolved — `memory/` is in the validator's default scan scope.** `tools/oq_check.py` and
  `tools/validate.py`'s §1 token scan both cover it: this directory is the tree's live-state
  memory and is read by every future session, so a banned token or an unresolved question here
  costs exactly what it would in `docs/`.
