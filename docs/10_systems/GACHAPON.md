# GACHAPON.md — The Cogwork Capsule (Bounded Real-Money Gacha)

References: 00_vision/GLOSSARY.md, 00_vision/PILLARS.md, 00_vision/SCOPE.md,
10_systems/MONETIZATION.md, 10_systems/COSMETICS.md, 10_systems/BATTLE_PASS.md,
10_systems/ECONOMY.md, 10_systems/DROPS.md, 10_systems/ITEMS.md, 10_systems/ENHANCEMENT.md,
10_systems/SCROLLS.md, 10_systems/INVENTORY.md, 10_systems/PERSISTENCE.md,
15_maps_system/MAP_INTERACTABLES.md, docs/ID_REGISTRY.md, docs/WORLD_PLAN.md

Owner doc for the **gachapon system**, in-world the **Cogwork Capsule**: salvaged vending
automata from the Clockwork Ruins, restored by Millbrook tinkers, that dispense a random prize
per **capsule ticket** (`item_use_0021`). Tickets are earned free (charter lanes, rare world
drops) **and purchasable for real money** — the game's only real-money product, permitted by
owner amendment **PA-001**: the single bounded exception to
`10_systems/MONETIZATION.md`'s MON-001 cosmetic-only charter, logged there and in
`00_vision/PILLARS.md`, and bounded by the §1 caps. This doc owns the machine, ticket sources, odds/pity, prize-pool rules, and the
containment guardrails. The prize pool's values are content
(`50_content/gacha/capsule_pool.yaml`); shards economy interactions are recorded in
`10_systems/ECONOMY.md` §6; authority is `10_systems/PERSISTENCE.md`'s.

**Amendment PA-004 (owner).** The §1.3 weekly cap counts **bought** tickets only. §6's 10+1 pack
read "bonus ticket included in the count", which put 11 tickets against a cap of 10 and made the
flagship SKU unbuyable as specified. The bonus ticket is **dispensed, not bought** — §1.3's own
wording is "may be bought with real money", and a dispensed ticket was never bought — so it does
not consume the cap. PA-004 reads the cap as already written rather than raising it: the published
ceiling stays **10 bought per account per week**, the pack shape stays 10+1, and no other cap, odds
row, or pool rule changes. Like PA-002 and PA-003 it loosens nothing and adds no SKU. Authorized by
owner directive: repo issue #31.

## 1. The PA-001 containment caps (non-negotiable design bounds)

The owner accepted **small** pay-for-convenience, not a pay-to-win economy. Every cap below is
load-bearing; a change to any of them is a new pillar-amendment decision, not a content-pass tune:

### 1.1 Power ceiling

Every stat-relevant prize must be obtainable through ordinary play at
comparable rates: consumables, emberstones, gear-modification scrolls
(`10_systems/SCROLLS.md` SKUs, `item_use_0061`–`0078` — owner-approved as the capsule's
"rare hit"), and equipment rolls capped at rarity **`rare`** from the player's existing
region pools. **Never** dispensed: `epic`, `legendary`, boss uniques, or any capsule-only
stat item. Capsule exclusives are cosmetics only (§5).

### 1.2 Earnable free

Tickets flow from the Wayfarer's Charter (both lanes,
`10_systems/BATTLE_PASS.md` §5.1) and as a rare world drop — a paying player accelerates
pulls, never accesses content others cannot reach.

### 1.3 Purchase cap

At most **10 tickets per account per week** may be **bought** with real money
— **account-wide, not per character** (owner amendment **PA-002**, logged in
`10_systems/MONETIZATION.md`; `70_integrations/ACCOUNTS_AUTH.md` §2.2's 4 character slots
would otherwise make the true bound 40/week). No bulk discounts beyond §6's single small
pack bonus, whose bonus ticket is dispensed rather than bought and so does not count against this
cap (**PA-004**, §6); no "limited-time" pressure mechanics, ever.

### 1.4 Published odds + pity

The machine's UI displays the full §5 odds table before every
pull; the §5 pity guarantee is stated there too.

### 1.5 No real-money ↔ `shards` bridge

Tickets can never be bought, sold, traded, or listed
for `shards` (§3), and every dispensed prize is **bound on dispense** (§7):
**non-vendorable AND never tradable AND never listable** on the market. Vendor value 0
alone is not sufficient — **42% of pulls** (gear-modification scrolls 10%, emberstone
caches 20%, equipment rolls 12%; §5) are ordinary tradable inventory items, so under
vendor-0 only, `10_systems/social/MARKET.md` would let a paying player list them and
receive `shards`. That is a player-run real-money → `shards` route, and it defeats this
cap just as surely as a vendor would. Both properties are required by PA-001
(`10_systems/MONETIZATION.md`); with both, money can never become `shards`, so
`10_systems/ECONOMY.md` §1's faucet law is untouched.

## 2. The machine

One Cogwork Capsule stands in **Millbrook** (the social heart, P3) at launch; additional ring-town
machines may be placed later. It is a town interactable
(`15_maps_system/MAP_INTERACTABLES.md` — a `capsule` interactable kind is owed there, Open
Questions); interacting opens the capsule panel: ticket count, odds table, pity progress, pull
button (single or 10-pull; a 10-pull is ten independent §5 rolls, no changed odds).

## 3. Capsule tickets — `item_use_0021`

An ordinary `item_use` inventory item (etc-tab stack rules per `10_systems/INVENTORY.md`),
consumed one per pull. Buy/sell value **0**: never vendorable, never `shards`-purchasable, and
**never tradable or listable** — a purchasable ticket is a premium good, and
`10_systems/MONETIZATION.md` §2.2 (which PA-001 leaves binding) forbids market laundering of
those. Free-earned and bought tickets stack indistinguishably, so the bind applies to all of them.

| Source | Amount | Notes |
|---|---|---|
| Charter free lane | 4 / season | `10_systems/BATTLE_PASS.md` §5.1 |
| Charter gilt lane | +8 / season | gilt total 12/season |
| Rare world drop | ≈ 1 per 6–8 h at-level play (owner-set band) | drop-table row, the content pass (`10_systems/DROPS.md`) |
| Real-money pack (live build only) | ≤ 10 bought / week / **account**, +1 dispensed with the 10+1 pack | §1.3 (PA-002, PA-004), §6; the solo build has **no store** |

## 4. Pull resolution

One ticket → one server-side roll against the season-agnostic prize pool
(`50_content/gacha/capsule_pool.yaml`, schema `20_schemas/capsule_pool.schema.md`).
Equipment prizes reuse the existing `pool_equip_rNN` roll of the character's current region band
(`10_systems/DROPS.md` mechanics, P4 — compose, don't enumerate) with rarity clamped to ≤
`rare`. Consumable and emberstone prizes are band-appropriate to the character's `level`
(same banding the charter lanes use); scroll prizes draw a `10_systems/SCROLLS.md` SKU whose
`slot_family` matches gear the character owns, tier-weighted per §5.

## 5. Odds & pity (first-pass numbers)

| Prize band | Odds | Contents |
|---|---|---|
| Consumable bundle | 55% | band tonics / foods / utility scrolls, small stacks |
| Emberstone cache | 20% | band emberstone (`item_etc_0193`–`0197`), 1–3 |
| Gear-modification scroll | 10% | one of `10_systems/SCROLLS.md`'s 18 SKUs (`item_use_0061`–`0078`), matched to the character's gear; `scroll_tier` weighted `steady` 60 / `bold` 30 / `perilous` 10 |
| Equipment roll | 12% | `pool_equip_rNN` at character band, rarity ≤ `rare` |
| **Capsule cosmetic** | 3% | one capsule-exclusive cosmetic (`item_cosmetic_0049`–`0064`) |

- **Pity:** a capsule cosmetic is guaranteed within **40 pulls** (the `capsule_pity`
  per-character counter, resets on any cosmetic hit). A capped buyer (§1.3) reaches pity in
  ≈ a month; a free gilt player (12 tickets/season) reaches it across seasons or by luck.
- Capsule cosmetics are the machine's identity: **exclusive cosmetics are allowed** (the
  power-parity rules of PA-001 and `10_systems/BATTLE_PASS.md` §5.2 govern stats, not looks).
  They are `10_systems/COSMETICS.md` unlock entries in any of its §2 categories, displayed
  through that doc's §5 appearance loadout — zero stats, character-bound, no vendor/trade
  value (COSMETICS §1). Duplicate cosmetic rolls re-roll once against the capsule list; a
  full-collection duplicate falls back to an emberstone cache.
- All numbers first-pass; retune at the D gate. The odds table as *displayed* must always match
  the served pool (a validation rule for `capsule_pool.schema.md`).

## 6. The real-money SKU (live build only)

- Packs: **1** ticket, **5** tickets, and **10+1** tickets (the sole bonus, §1.3) — subject to
  the 10-per-week **account-wide** purchase cap. The bonus ticket is **dispensed, not bought**,
  and does not consume that cap (amendment **PA-004**): a 10+1 buyer spends the full weekly
  allowance of 10 bought tickets and holds 11.
- Real-currency pricing is a store/business decision, not a design number — owner sets it at
  live-ops launch (Open Questions). This doc fixes only the caps and pack shapes.
- The interim solo build ships **no store**: tickets come only from the charter and world drops,
  and the SKU/purchase-cap machinery is dormant behind the server boundary (§7).
- The Gilded Charter remains `shards`-purchased — real money never touches the battle pass
  (`10_systems/BATTLE_PASS.md` §1).

## 7. Economy & authority guardrails

- **Bind on dispense — no vendor, no trade, no market listing.** Every dispensed prize is
  marked, at dispense time, **non-vendorable and untradeable and unlistable** — exactly what
  PA-001 requires, since it holds `10_systems/MONETIZATION.md` §2.2 over the capsule unchanged
  and §2.2 bars trade and market listing both. Vendor-0 alone would leave the
  §1.5 hole open. Enforcement adds **no new mechanism**: the vendor flag plus
  `10_systems/social/TRADING.md` §4's already-pending `tradeable`/`untradeable` item-schema
  field, set false at dispense (market listings inherit it —
  `10_systems/social/MARKET.md` reuses TRADING's policy). Both must be **per-instance, not
  per-item-definition**: the same scroll SKU is tradable from an ordinary drop and bound from
  a capsule (`20_schemas/item.schema.md` / `10_systems/INVENTORY.md`, schema-pass addition — Open
  Questions). Combined with §1.5, the capsule adds **no `shards` faucet**
  (`10_systems/ECONOMY.md` §6) and no player-run route from real money into `shards`.
- **The bind propagates to what the prize is spent on (owner directive).** Binding the prize alone
  did not close §1.5, because 30% of the pool is *consumables that are destroyed by the operation
  that moves their value into a different item*: an emberstone is consumed to raise
  `enhance_level` (`10_systems/ENHANCEMENT.md` §4), a gear-mod scroll is consumed to write an
  affix line — and `10_systems/social/TRADING.md` §4 makes boss uniques tradeable with
  "enhancement level and affixes travel with the item". So buy tickets → apply the bound prizes to
  an unbound tradable equip you already own → list it → receive `shards`. The bound inputs were
  destroyed and never touched the market; the laundered value did. This is the vendor-0 hole
  (§1.5) reopened one indirection deeper. **Rule: applying any capsule-dispensed consumable to an
  item sets that item instance's bind.** The target becomes non-vendorable, untradeable and
  unlistable from that moment, using the same per-instance mark — no new mechanism. The client
  must **warn before the apply** ("this will bind the item"), since it is irreversible and the
  player may prefer an ordinary drop-sourced scroll. An already-bound target is unaffected.
- All capsule state is `authority: server` (`10_systems/PERSISTENCE.md` §2): pull rolls, pity
  counter, weekly purchase-cap counter (**account-scoped** per §1.3, unlike the per-character
  `capsule_pity` counter; stored as an `account_time_gate` row,
  `70_integrations/DATABASE_PERSISTENCE.md` §3.1, resetting on `10_systems/PERSISTENCE.md` §2.1's
  week boundary; it increments by **bought** tickets only, so a 10+1 pack advances it by 10, not
  11 — PA-004), and SKU entitlements/receipts. The client never rolls a
  prize (PERSISTENCE §7's "no self-assigned drop" rule applies verbatim). Ticket counts live in
  ordinary server-authoritative inventory.
- Capsule state (pity, cap counters, receipts) is **excluded from the offline→online import**
  (PERSISTENCE §9), same stance as charter state.

## 8. Compliance (design obligations, not legal advice)

Real-money random rewards carry store and regulatory obligations the design must support:
odds disclosure in-UI before purchase and pull (§1.4 makes this structural), age-rating label
changes (in-game purchases + random items), and restricted markets where paid loot boxes are
limited or banned — the SKU must be regionally disableable, with the machine falling back to
earned-tickets-only mode (which the solo build already is). A proper legal/compliance review
before live-ops launch is flagged in Open Questions.

## Open Questions

- **None.** Every entry below is a landed ruling, kept for provenance; new unknowns are
  appended here per CLAUDE.md Law 4. Changing any §1 cap is a new pillar amendment, not a tune.
- **Resolved — pack pricing is a live-ops owner decision; this doc fixes caps and shapes only**
  (§6). The 10-tickets-per-account-per-week ceiling (§1.3, PA-002) binds whatever the price is.
- **Resolved — bind-on-dispense is a per-instance flag on `20_schemas/item.schema.md`.**
  `tradeable` is per **item instance**, not per definition — a dispensed prize binds while the
  same SKU from ordinary play stays tradable, which a definition-level flag cannot express.
  Vendor-0 alone was insufficient: 42% of pulls are ordinary tradable items and
  `10_systems/social/MARKET.md` would have let a paying player list them for `shards`. Both
  properties are required (§1.5). Cosmetics need no flag — they are unlock entries, not
  inventory objects (`10_systems/COSMETICS.md` §3).
- **Resolved — ticket packs are direct-priced, not priced in `gleam`.** A currency layer between
  money and tickets obscures the per-pull cost, and §1.5 forbids a real-money↔`shards` bridge —
  routing through a second currency invites exactly that comparison. The §1.3 weekly cap binds
  either way.
- **Resolved — `capsule` is registered as an interactable kind**
  (`15_maps_system/MAP_INTERACTABLES.md` §2).
- **Resolved — the world-drop ticket rate is 1 per ≈7 h, from all at-level normals.** Inside the
  owner-set 6–8 h band and drawn from normals rather than elites only, so the free path does not
  quietly require elite-farming; `10_systems/DROPS.md` carries the row at the content pass.
- **Resolved — regional SKU disablement is a server-side feature flag**, owned by
  `70_integrations/OPERATIONS_RUNBOOK.md` at the live arc. A store that cannot be turned off per
  region is a compliance problem, so the flag is required — it is just not designed here.
- **Resolved — `20_schemas/capsule_pool.schema.md` and `50_content/gacha/capsule_pool.yaml` are
  owed at the schema/content passes**, with `00_vision/SCOPE.md` totals already updated. The
  odds table they encode is fixed in §5.
