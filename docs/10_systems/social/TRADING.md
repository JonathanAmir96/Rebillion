# TRADING.md — Direct Player Trade

References: 00_vision/GLOSSARY.md, 00_vision/PILLARS.md, 10_systems/JOBS.md, 10_systems/ITEMS.md,
10_systems/INVENTORY.md, 10_systems/ECONOMY.md, 10_systems/ENHANCEMENT.md, 10_systems/QUESTS.md,
10_systems/COMBAT_FORMULA.md, 10_systems/SKILL_SYSTEM.md, 10_systems/social/CHAT.md,
10_systems/social/MARKET.md, 10_systems/PERSISTENCE.md, docs/ID_REGISTRY.md

Owner doc for **direct player-to-player trade**: the invite/accept handshake, the dual-confirm
escrow that swaps two offers atomically, what may and may not be offered, and the guards against
scams and abuse. Trading is a synchronous, face-to-face exchange between two present characters —
it is not the future asynchronous listings board (`10_systems/social/MARKET.md`), which has no
live handshake and its own escrow shape. Item categories and `rarity` are `10_systems/ITEMS.md`;
carried inventory and the `shards` wallet are `10_systems/INVENTORY.md`; `shards` faucets/sinks are
`10_systems/ECONOMY.md`. This doc owns only the trade session itself and never restates those.

## 1. Requirements to open a trade

Both characters must satisfy every row below the instant the trade window opens, and the session
auto-cancels the moment any of them stops holding (§3):

| Requirement | Value | Rationale |
|---|---|---|
| Character `level` | both ≥ **Lv 8** | The 1st job advancement (`10_systems/JOBS.md` §1) — a novice has cleared the tutorial band (`00_vision/PILLARS.md` P2) before handling player exchanges. |
| Same map | both on the same `map_NNN` | No cross-map trading; keeps the exchange face-to-face. |
| Proximity | within **4 tiles** | Placeholder tile count pending the px scale lock (`40_assets/ART_BIBLE.yaml`), the same open item as `10_systems/COMBAT_FORMULA.md` §10 / `10_systems/SKILL_SYSTEM.md` §6. |
| Session state | neither already in an active trade | One trade session per character at a time (§5). |

## 2. Invite / accept flow

1. **Invite** — Player A targets Player B (in-world target, or a roster/whisper entry per
   `10_systems/social/CHAT.md`) and sends a trade request. Requires §1 at send time.
2. **Accept / decline** — B sees an accept/decline prompt. Declining, or a **30 s** timeout,
   cancels the request with no state change on either side.
3. **Window opens** — on accept, both clients open a paired trade window; §1 is re-validated at
   this instant and continuously afterward (§3).

## 3. The escrow session — offer, lock, confirm, atomic swap

Each side builds its own offer independently and privately:

| Field | Limit |
|---|---|
| Item slots | 8 (subject to §4 tradeability and the recipient's `10_systems/INVENTORY.md` tab having room) |
| `shards` | 0 up to the offering character's full wallet; a swap that would push the receiving wallet over the `10_systems/INVENTORY.md` §3 cap is rejected before it executes, never silently truncated |

State machine (both sides progress independently until the final step):

| Step | Action | Effect |
|---|---|---|
| Offer | either side adds/removes items or sets a `shards` amount | freely editable |
| **Lock** | a side clicks Lock | that side's offer is frozen; unlocking to edit again clears **both** sides' Confirm (the scam guard, §5) |
| **Confirm** | once **both** sides are locked | a Confirm control appears for both; each must explicitly confirm |
| **Swap** | the instant both Confirms land | the server executes one atomic transfer — both offers change hands together or neither does; no partial state is ever visible to either client |
| Cancel | either side, any time before Swap | session closes; every item/`shards` amount stays exactly where it was — nothing is transferred pre-swap |

An idle session (no Lock/Confirm/Cancel from either side) auto-cancels after **120 s**, returning
both sides to their normal inventory state untouched.

## 4. What can be offered — untradeable policy

**Decision: boss uniques are tradeable; quest items are never tradeable.**

| Category | Tradeable? |
|---|---|
| Boss unique equipment (`item_equip_0201`–`0222`, `10_systems/ITEMS.md` §11) | **Yes** — no special-case removal; enhancement level and affixes travel with the item (Open Questions). |
| A one-off `item_etc` minted solely for a quest's `collect` step (`10_systems/QUESTS.md` §3.1, first bullet) | **No** — hardcoded, never offerable, regardless of any other flag. |
| An ordinary shared regional material a quest also targets (`10_systems/QUESTS.md` §3.1, first bullet) | Tradeable — it is an ordinary `etc` item with independent vendor/trade value; a quest wanting some of it does not revoke that (`10_systems/QUESTS.md` §3.1 already confirms non-questers loot/use the same material normally). |
| Any item dispensed by the Cogwork Capsule, and capsule tickets (`10_systems/GACHAPON.md` §3/§7) | **No** — bound on dispense by owner amendment PA-001 (`10_systems/MONETIZATION.md`). The same SKU obtained from an ordinary drop stays tradeable, so this is a per-instance mark, not an item-definition rule (Open Questions). |
| Any item a capsule-dispensed **consumable was applied to** — an equip enhanced with a capsule emberstone, or carrying an affix line written by a capsule scroll (`10_systems/GACHAPON.md` §7) | **No** — the bind **propagates to the target**. Without this, binding the prize is defeated by spending it: the consumable is destroyed by the very operation that moves its value into a tradable item, and the row above makes enhancement level and affixes travel with that item. Per-instance, irreversible, and warned before the apply. |
| Other ordinary `equip`/`use`/`etc` items | Tradeable by default. |
| `shards` | Always tradeable, subject to the receiving wallet cap (§3). |

The concrete `tradeable`/`untradeable` field belongs on the item schema (the schema pass,
`20_schemas/item.schema.md`, authored, but does not yet define this field) — this doc fixes the
**policy** the field must encode, not the field itself (Open Questions).

## 5. Scam guards & rate limits

- **Re-confirm on change** — any edit to a locked offer (via unlock) clears both sides' Confirm
  state (§3). This is the core defense against a last-second bait-and-switch: nobody can confirm
  against an offer that has since changed.
- **Trade log** — every completed trade is written to a server-side log (both character IDs, full
  offer contents, timestamp) for anti-fraud review; a short recent-trades list is player-visible
  client-side.
- **Session exclusivity** — one active trade session per character (§1); a second invite sent or
  received while already in a session is refused.
- **Cooldown** — a **5 s** cooldown after any trade closes (completed or canceled) before that
  character may open another.
- **Volume ceiling** — a first-pass soft cap of **20 completed trades/hour** per character, an
  anti-bot/anti-farming ceiling pending real economy telemetry (Open Questions).

## Server Dependency

An atomic two-sided swap needs a single transaction authority both clients trust — a peer client
cannot safely execute its own half and assume the other side honored theirs. Every field a trade
session touches (both offers, lock/confirm state, the swap, the trade log) is `authority: server`
(`10_systems/PERSISTENCE.md` §1–§2; `00_vision/PILLARS.md` P6). **The interim solo build ships the
entire trade system present but dormant**: the invite/offer/escrow UI exists in the client but
there is no second character ever present to trade with, so no session ever opens.

## Open Questions

- **None.** Every entry below is a landed ruling, kept for provenance; new unknowns are
  appended here per CLAUDE.md Law 4.
- **Resolved — the Lv 8 floor, 4-tile proximity, 8 offer slots and every §3/§5 timeout stand as
  authored.** This doc owns them with `10_systems/ECONOMY.md`; they retune against live
  telemetry, which is operations rather than an open design question.
- **Resolved — `tradeable` is an optional boolean on `20_schemas/item.schema.md`, evaluated
  **per item instance**.** Absent = tradable. Per-instance is required, not preferred: PA-001
  binds a capsule-dispensed prize while the same SKU from ordinary play stays tradable, and a
  per-definition flag cannot express that.
- **Resolved — capsule prizes set `tradeable: false` at dispense**
  (`10_systems/GACHAPON.md` §7), and PA-003 propagates the bind to the target of a
  capsule-dispensed consumable — applying a bound emberstone or scroll binds the item it is
  applied to, closing the route where the bind was spent into a tradable equip and the
  `enhance_level` sold on.
- **Resolved — a quest-minted `etc` item is marked untradeable by the same per-item
  `tradeable: false` flag**, authored on the row. Not an ID-range rule: `docs/ID_REGISTRY.md`'s
  `item_etc` blocks are regional, and carving a "quest-minted" sub-range would make the ID
  encode a property that can change.
- **Resolved — `enhance_level` and soft-pity counters travel with a traded item.** They are
  persisted per-instance state (`70_integrations/DATABASE_PERSISTENCE.md`'s `item_instance`),
  and resetting them on trade would destroy value the market prices —
  `10_systems/ENHANCEMENT.md` confirms the counters are item state, not character state.
- **Resolved — no per-trade `shards` ceiling beyond the receiving wallet cap.** One guard, in
  one place. A second ceiling would need its own tuning against the first and would block
  legitimate high-value trades that the wallet cap already bounds.
- **Resolved — trade logs retain 1 year** (`70_integrations/SERVER_LOGGING_SPEC.md`'s economy
  channel), with a short recent-history list exposed to the player. Economy disputes surface
  late, which is why that channel is the longest-retained.
- **Resolved — the trade window uses `frame_window` and opens from the target's context
  menu**, with no reserved keybind (`10_systems/HUD.md` §8, `10_systems/CONTROLS.md` §1). A
  trade always starts by picking a person, so a keybind has nothing to act on.
