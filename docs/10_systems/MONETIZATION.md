# MONETIZATION.md — Cosmetic-Only Monetization Direction (MON-001)

References: 00_vision/PILLARS.md, 00_vision/SCOPE.md, 00_vision/GLOSSARY.md,
10_systems/ECONOMY.md, 10_systems/ITEMS.md, 10_systems/INVENTORY.md, 10_systems/PERSISTENCE.md,
15_maps_system/MAP_INTERACTABLES.md, 15_maps_system/MAPS_SYSTEM.md, 40_assets/ART_BIBLE.yaml,
docs/WORLD_PLAN.md

**Status: direction-only, server-deferred.** Fixed by owner amendment **MON-001**
, which also amends `00_vision/PILLARS.md` (anti-pillars) and `00_vision/SCOPE.md`
(out-of-scope wording). This run authors **no** store content, no premium items, no store UI,
and no schema fields — everything here waits for a live-service arc with real servers
(`10_systems/PERSISTENCE.md`). The doc exists so every other system reserves the right seams
now instead of retrofitting them later.

**Amendment PA-001 (owner).** One bounded exception to §2's charter: the
**Cogwork Capsule** gacha SKU (`10_systems/GACHAPON.md`) — real-money capsule-ticket packs
whose random prizes may include limited, ordinary-play-obtainable power (equip rolls ≤
`rare`, gear-modification scrolls, emberstones) alongside capsule cosmetics. PA-001
overrides, for this single SKU only, §2.1 (in-play-obtainable power, never exclusive), §2.3
(consumable prizes), and §2.4 (paid randomness — with published odds and pity); §2.2 and
§2.5 apply to the capsule unchanged (prizes vendor at 0 and are never tradable; no
real-money↔`shards` path). The full cap set lives in `10_systems/GACHAPON.md` §1; changing
any cap — or adding any second SKU under this exception — is a new owner amendment, not a
tune. Everything else in this doc stands as written.

**Amendment PA-002 (owner).** The PA-001 purchase cap becomes **account-wide**:
`10_systems/GACHAPON.md` §1.3's "10 tickets per character per week" now reads **10 tickets per
account per week**. The cap was written per character while its scope waited on an account
system; `70_integrations/ACCOUNTS_AUTH.md` §2.2 then granted **4 character slots at launch**
(owner directive), making the effective bound 40 tickets/week/account — 4× the cap
PA-001 intended. PA-002 therefore **tightens** PA-001; it loosens nothing, adds no SKU, and
changes no other cap. It is logged as an amendment rather than applied as a tune because
PA-001's own text makes any change to a `10_systems/GACHAPON.md` §1 cap a new owner amendment.

**Amendment PA-003 (owner).** PA-001's bind-on-dispense is extended: **the bind propagates to any
item a capsule-dispensed consumable is applied to** (`10_systems/GACHAPON.md` §7,
`10_systems/social/TRADING.md` §4). PA-001 bound the *prize*, but 30% of the pool is consumables
destroyed by the very operation that moves their value elsewhere — an emberstone consumed to raise
`enhance_level`, a scroll consumed to write an affix line — and those properties travel with a
tradable item. So the closed route was: buy tickets → apply the bound prizes to an unbound equip
→ list it → receive `shards`. The bound inputs never touched the market; the laundered value did.
This is §1.5's vendor-0 hole reopened one indirection deeper, and it made §2.2's "no real-money →
`shards` path" false as written. PA-003 therefore **tightens** PA-001, exactly as PA-002 did; it
loosens nothing, adds no SKU, and changes no cap. It costs the player a real choice — a
capsule scroll binds the item it improves, so an ordinary drop-sourced scroll is now the one to
use on gear you might trade — so the apply is warned before it commits.

## 1. Owner intent

Community health outranks revenue. The game's draw is the social, cozy-grind loop
(`00_vision/PILLARS.md` P2/P6); pay-to-win would trade that away for short-term income and is
rejected outright. Monetization is therefore **cosmetic-only**, plus in-world sponsor/supporter
placements that live inside the fiction of the world.

## 2. The no-pay-to-win charter (hard rules)

Every future store decision is validated against these five rules; a purchase that fails any
one of them is out, regardless of revenue.

### 2.1 No purchased power

Nothing bought with real money may carry or modify any
GLOSSARY stat (primary, derived, or otherwise), damage, defense, or combat behavior.
Premium goods are purely presentational in effect (zero-stat): rendering/appearance fields
are `client`-authority per `10_systems/PERSISTENCE.md` tagging, while ownership/entitlements
are server-authoritative (§5).

### 2.2 No market laundering

Premium goods are account-bound: never tradable, never listable
on the market (`10_systems/social/MARKET.md`). **The bind follows the value, not just the
object** — a premium consumable that is *spent* on an ordinary item binds that item too
(`10_systems/GACHAPON.md` §7, amendment **PA-003**). Without that, binding the good is defeated
by spending it: the consumable is destroyed by the operation that moves its value into a tradable
equip, and `10_systems/social/TRADING.md` §4 makes enhancement level and affixes travel with the
item. With it, there is no real-money → `shards` path.

### 2.3 No grind shortcuts

No `exp` boosts, drop-rate boosts, or inventory/storage expansions
for real money. Default: excluded entirely (Open Questions).

### 2.4 No paid randomness

No gacha/loot-box mechanics for real money; every premium item is a
direct, priced purchase.

### 2.5 Currency separation

`shards` remain earned in-world only (`10_systems/ECONOMY.md`);
the premium currency (`gleam`, provisional — §4) never converts to or from `shards` in
either direction.

## 3. Revenue streams (direction)

### 3.1 Cosmetic layer

A separate **appearance layer** of zero-stat cosmetic slots rendered above the equipment
slots (`10_systems/ITEMS.md` equipment-slot tokens). Wearing a cosmetic changes look only;
the equipped gear keeps supplying all stats. Ownership is server-authoritative; rendering is
`client`. The slot list is **not** designed here — it landed in
`10_systems/COSMETICS.md` §5, the owner doc for the earned cosmetic system; a future premium
store sells into that same layer under this doc's charter, minting its own reserved ID block
(never `10_systems/COSMETICS.md`'s earned blocks). The paper-doll layer ordering must still be
settled before the coding pass fixes the character render pipeline.

### 3.2 Sponsor & supporter billboards

Town maps (`map_type: town`, starting with the Millbrook hub — `docs/WORLD_PLAN.md`) reserve
in-world **billboard** placements: a future interactable type to be added by amendment to
`15_maps_system/MAP_INTERACTABLES.md`. Two tenancy modes:

- **`shards` rental (in-game, not revenue).** Players and guilds rent a billboard to show a
  guild crest or message. This is a social feature and a `shards` **sink** — the fee lands as
  a `10_systems/ECONOMY.md` §2 row in a future amendment (flagged there).
- **Real-money sponsor/supporter placements.** A paying supporter or sponsor gets a billboard
  slot in a main town. All creatives are produced **in-world**: pixel art conforming to
  `40_assets/ART_BIBLE.yaml` (palette, resolution, tone), themed to the world's fiction. No
  external ad-network integration, no programmatic banners, no off-tone brand assets —
  rejected both for identity (P7) and because programmatic in-game ad revenue is negligible
  below very large player counts.

### 3.3 Explicitly rejected

Pay-to-win of any kind (§2) · programmatic/ad-network in-game advertising (§3.2) ·
subscriptions that gate content or power · paid convenience (repair fees, energy systems,
revive tokens) · durability systems introduced as a monetization hook
(`10_systems/DEATH_PENALTY.md` already rejects durability outright).

## 4. Premium currency (provisional)

`gleam` — proposed Provisional GLOSSARY token (pending promotion at a gate). Bought
with real money only; spends only in the cosmetic/supporter store; account-bound; never
trades, never converts to `shards` (§2.5). Semantics beyond this paragraph (denominations,
pricing) are deferred to the live-service arc.

## 5. Server authority

All premium entitlements (owned cosmetics, active billboard tenancies, `gleam` balances) are
server-authoritative (`10_systems/PERSISTENCE.md`); the client renders entitlements it is
told about and asserts nothing. The solo interim build ships **none** of this.

## Open Questions

- **None.** Every entry below is a landed ruling, kept for provenance; new unknowns are
  appended here per CLAUDE.md Law 4. Changing a PA-001/PA-002/PA-003 cap is a new pillar
  amendment, never a tune.
- **Resolved — `gleam` is the premium-currency token**, canonical vocabulary owned by this doc.
  It never converts to or from `shards` in either direction (§2.2).
- **Resolved — extra character slots are the only permitted convenience purchase, and none is
  sold this run.** Anything touching `exp`, drops, or inventory capacity is out (§2.3): those
  are in-world power however they are framed. Slots are not, because a fifth character starts
  at Lv 1 with nothing.
- **Resolved — billboards are a `sign`-kind interactable with a per-town placement budget of 3,
  rented for `shards`.** The interactable shape reuses the existing type
  (`15_maps_system/MAP_INTERACTABLES.md`) rather than minting a `billboard` kind for a
  static image with a link; `10_systems/ECONOMY.md` owns the rental as a §2 sink row when the
  live arc lands. Nothing is authored this run.
- **Resolved — store pricing, regional pricing and refunds are live-service operations.** They
  are procurement and policy, not design-tree content; the charter caps that bound them
  (PA-001/PA-002/PA-003) are fixed and are the part this tree owns.
