#!/usr/bin/env python3
"""Rebillion content validator — implements docs/VALIDATION.md checks 1-6.

Python 3 stdlib only. PyYAML is used if importable; otherwise a small tolerant
YAML reader (below) parses the block+flow subset our content files use, so the
tool runs on a bare python3.

Usage:
    python3 tools/validate.py [--scope A-B] [--entry map_NNN] [--allow-missing] [paths...]

Exit 0 = pass, 1 = fail. See tools/README.md for the check<->code map.
"""
import os
import re
import sys

try:
    import yaml as _yaml
except Exception:
    _yaml = None

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------------------
# REGISTRY — every enum token list, with the owner doc that mints it. Change a
# token in exactly one place here when its owner doc changes.
# ---------------------------------------------------------------------------
def _s(*x):
    return set(x)


REGISTRY = {
    # owner: 10_systems/ELEMENTS.md (GLOSSARY Elements)
    "element": _s("neutral", "fire", "frost", "nature", "arcane", "shadow"),
    # owner: 10_systems/STATUS_EFFECTS.md (GLOSSARY Status effects + cleanse tags)
    "status": _s("burn", "poison", "chill", "freeze", "stun", "root", "silence",
                 "blind", "sunder", "weaken", "empower", "fortify", "swiftness",
                 "regen", "clarity", "veil", "burn_type", "poison_type",
                 "chill_type", "control_type", "sense_type", "curse_type"),
    # owner: 10_systems/AI_BEHAVIOR.md (GLOSSARY AI profiles)
    "ai_profile": _s("passive_wanderer", "timid_grazer", "aggressive_charger",
                     "territorial_guard", "ambush_lurker", "ranged_skirmisher",
                     "aerial_swooper", "pack_hunter", "support_caller",
                     "kamikaze_burster", "stationary_turret", "boss_scripted"),
    # owner: 20_schemas/monster.schema.md (GLOSSARY Entity tiers)
    "monster_tier": _s("normal", "elite", "boss"),
    # owner: 10_systems/ITEMS.md (GLOSSARY Rarity)
    "rarity": _s("common", "uncommon", "rare", "epic", "legendary"),
    # owner: 40_assets/ART_BIBLE.yaml sizing.size_classes (GLOSSARY Size classes)
    "size_class": _s("tiny", "small", "medium", "large", "boss"),
    # owner: 10_systems/SKILL_EFFECTS.md (GLOSSARY Skill effect ops) — all 14
    "op": _s("deal_damage", "apply_status", "cleanse_status", "heal",
             "restore_essence", "grant_shield", "knockback", "pull", "dash",
             "leap", "taunt", "summon_entity", "passive_stat_bonus", "on_hit_proc"),
    # owner: item.schema.md restriction of the op registry (use rows only)
    "use_op": _s("heal", "restore_essence", "cleanse_status", "apply_status",
                 # SKILL_EFFECTS §7.5 — item-only; the return scroll's mechanic
                 "recall"),
    # owner: 10_systems/SKILL_SYSTEM.md (GLOSSARY Skill targeting)
    "targeting": _s("melee_arc", "line", "projectile", "aoe_circle", "self", "party"),
    # owner: 40_assets/ANIMATION_STATES.md (GLOSSARY Animation states)
    "animation_state": _s("idle", "walk", "jump", "fall", "climb", "attack", "cast",
                          "hit", "die", "telegraph", "phase_shift", "spawn"),
    # owner: 15_maps_system/MAPS_SYSTEM.md (GLOSSARY Map types)
    "map_type": _s("field", "dungeon", "town", "interior", "arena", "secret"),
    # owner: 10_systems/ITEMS.md (GLOSSARY Equipment slots)
    "slot": _s("weapon", "shield", "head", "body", "legs", "overall", "boots", "gloves",
               "cape", "ring", "amulet", "earring", "face_accessory", "eye_accessory"),
    # owner: 10_systems/ITEMS.md (GLOSSARY Weapon types)
    "weapon_type": _s("blade", "spear", "bow", "crossbow", "armbow", "staff",
                      "wand", "dirk", "claw", "knuckle"),
    # owner: 10_systems/ITEMS.md §2.3 (GLOSSARY Shield classes)
    "shield_class": _s("buckler", "tower"),
    # owner: 10_systems/ITEMS.md §2.4 (GLOSSARY Hands)
    "hands": _s("one_handed", "two_handed"),
    # owner: 10_systems/JOBS.md (GLOSSARY Job lines) — no novice weapon line
    "weapon_line": _s("bulwark", "keeneye", "weaver", "flicker", "ironfist"),
    # owner: 10_systems/JOBS.md (GLOSSARY Job lines) + novice
    "skill_line": _s("bulwark", "keeneye", "weaver", "flicker", "ironfist", "novice"),
    # owner: 10_systems/JOBS.md job bands
    "skill_tier": _s("novice", "first", "second", "third"),
    # owner: docs/WORLD_PLAN.md (GLOSSARY Region slugs)
    "region": _s("emberfoot", "millbrook", "verdant", "tidewatch", "gloomwood",
                 "ashfall", "sunken", "clockwork", "frostpeak", "arcane_reach", "voidshore"),
    # owner: map.schema.md / MAP_INTERACTABLES.md / MAP_CONNECTIONS.md
    "portal_kind": _s("edge", "door", "coach", "longship"),
    # owner: 15_maps_system/MAP_INTERACTABLES.md (portal/loot_drop excluded here)
    "interactable_type": _s("climbable", "reactor", "sign", "lore_marker", "inn_bed",
                            "storage_chest", "coach_station", "quest_object"),
    # owner: 15_maps_system/MAP_TRAVERSAL.md hazard tiers
    "hazard_tier": _s("minor", "standard", "severe"),
    # owner: map.schema.md
    "layers_preset": _s("standard"),
    # owner: item.schema.md category token set
    "category": _s("equip", "use", "etc"),
    # owner: skill.schema.md
    "skill_kind": _s("active", "passive"),
    # owner: npc.schema.md role enum
    "role": _s("merchant", "innkeeper", "blacksmith", "enchanter", "banker",
               "quest_giver", "coach_clerk", "pier_officer", "guide", "handler", "flavor"),
    # owner: npc.schema.md services enum
    "service": _s("inn_rest", "storage", "enhance", "coach", "longship"),
    # owner: quest.schema.md
    "quest_type": _s("main", "side"),
    # owner: quest.schema.md step types
    "step_type": _s("kill", "collect", "talk", "reach"),
    # owner: 10_systems/DROPS.md chance buckets (a raw float in [0,1] is also legal)
    "chance": _s("guaranteed", "common", "uncommon", "rare", "epic", "legendary"),
    # owner: drop_table.schema.md
    "rarity_source": _s("elite", "boss", "raid"),
}

# §1 banned tokens (docs/VALIDATION.md §1). Case-sensitive whole words. Only
# docs/VALIDATION.md may spell them.
BANNED = ["STR", "DEX", "INT", "LUK", "HP", "MP", "meso", "mesos"]
BANNED_RE = re.compile(r"(?<![A-Za-z0-9_])(" + "|".join(BANNED) + r")(?![A-Za-z0-9_])")

# ---------------------------------------------------------------------------
# ID_REGISTRY.md ranges + mob tier layout.
# ---------------------------------------------------------------------------
# Map region blocks: (slug, lo, hi)
MAP_BLOCKS = [
    ("emberfoot", 1, 16), ("millbrook", 17, 42), ("verdant", 43, 70),
    ("tidewatch", 71, 97), ("gloomwood", 98, 124), ("ashfall", 125, 151),
    ("sunken", 152, 176), ("clockwork", 177, 200), ("frostpeak", 201, 244),
    ("arcane_reach", 245, 284), ("voidshore", 285, 324),
]
# Raid bonus rooms (10_systems/social/RAID.md §6.E) — one per raid, each belonging to its
# raid's region but placed in an appended extension range, because every region block above
# is contiguous and full (CLAUDE.md Law 3: extend ranges, never renumber).
MAP_EXT_BLOCKS = [
    ("millbrook", 325, 325), ("clockwork", 326, 326),
    ("frostpeak", 327, 327), ("voidshore", 328, 328),
    ("arcane_reach", 329, 329),
    # Junction-field extension range (owner directive 2026-07-25) — wide crossroads fields, one
    # per host ring region; same two-disjoint-ranges rationale as the raid rooms above.
    ("millbrook", 330, 330), ("verdant", 331, 331),
    ("tidewatch", 332, 332), ("ashfall", 333, 333),
]
# Mob region blocks: (slug, normal_lo, normal_hi, elite_lo, elite_hi, boss)
MOB_BLOCKS = [
    ("emberfoot", 1, 10, 11, 11, 12), ("millbrook", 13, 24, 25, 26, 27),
    ("verdant", 28, 43, 44, 46, 47), ("tidewatch", 48, 63, 64, 66, 67),
    ("gloomwood", 68, 83, 84, 86, 87), ("ashfall", 88, 103, 104, 106, 107),
    ("sunken", 108, 123, 124, 127, 128), ("clockwork", 129, 144, 145, 149, 150),
    ("frostpeak", 151, 170, 171, 177, 178), ("arcane_reach", 179, 198, 199, 205, 206),
    ("voidshore", 207, 226, 227, 233, 234),
]
# Category overall numeric ranges (prefix -> (lo, hi, digit_width))
ID_RANGES = {
    "map": (1, 333, 3), "mob": (1, 234, 3), "drop_mob": (1, 234, 3),
    "npc": (1, 121, 3),   # 121: npc_121 is the ironfist instructor, appended past the
                          # former 120 cap (ID_REGISTRY.md) because every region block is minted.
    # quest caps at 139, not 120: ID_REGISTRY.md appends quest_121-132 (3rd-tier job,
    # reserved), quest_133-134 (raid_orrery intro/handler) and quest_135-139 (the ironfist
    # line's 1st/2nd/3rd advancement family). The stale 120 ceiling was
    # rejecting registry-reserved IDs, i.e. blocking good content. Raise WITH the registry
    # — QUESTS.md's proposed 247 is a future expansion; do not pre-raise and lose the guard.
    "quest": (1, 139, 3),
    "item_equip": (1, 500, 4), "item_use": (1, 100, 4), "item_etc": (1, 200, 4),
    "item_cosmetic": (1, 80, 4),
    "season": (1, 50, 3),
    "skill": (1, 80, 3),  # per line; novice caps at 10 but 1-80 is the block
    "pool_equip": (1, 11, 2),
    # Appearance styles (ID_REGISTRY.md "Appearance styles — style_<category>_NN"): each
    # category carries its own block, so each is its own prefix here. base/skin/haircolor
    # are 0-based; hair/face are 1-based.
    "style_base": (0, 4, 2), "style_hair": (1, 40, 2), "style_face": (1, 20, 2),
    "style_skin": (0, 9, 2), "style_haircolor": (0, 9, 2),
}

# Reference-scan regex: any content ID token that must resolve (§2).
REF_RE = re.compile(
    r"\b("
    # Digit-agnostic (\d+, not \d{3}): the counts used to be exact, so `npc_9999` matched
    # NOTHING and was never checked against `defined` at all. An off-by-one-digit typo was
    # invisible on every field except target_map. Width is check_id's job (§4); collecting
    # the token is this regex's, and a wrong-length ID must still be collected so it can
    # fail to resolve below.
    r"mob_\d+|map_\d+|npc_\d+|quest_\d+|drop_mob_\d+"
    r"|item_(?:equip|use|etc|cosmetic)_\d+"
    r"|season_\d+"
    r"|style_(?:base|haircolor|hair|face|skin)_\d+"
    r"|skill_(?:bulwark|keeneye|weaver|flicker|ironfist|novice)_\d+"
    r"|pool_equip_r\d+"
    # Raid bonus-room tables (10_systems/social/RAID.md §6.E). Non-numeric IDs, so they are
    # invisible to id_category()/check_id() below — listing them here is what makes a map's
    # `drop_table_ref` actually resolve, per VALIDATION.md §2.
    # Match the SHAPE, not the five valid slugs — a typo must still be collected here so it
    # fails to resolve below. Matching only valid names would make typos invisible.
    r"|drop_raid_bonus_[a-z_]+"
    r")\b"
)
# The five legal raid-bonus table slugs, checked by name since they carry no numeric suffix.
RAID_BONUS_TABLES = {
    "drop_raid_bonus_undervault", "drop_raid_bonus_mainspring",
    "drop_raid_bonus_deepfrost", "drop_raid_bonus_orrery",
    "drop_raid_bonus_voidtide",
}

SCHEMA_BY_PATH = {
    "20_schemas/monster.schema.md": "monster",
    "20_schemas/map.schema.md": "map",
    "20_schemas/item.schema.md": "item",
    "20_schemas/skill.schema.md": "skill",
    "20_schemas/npc.schema.md": "npc",
    "20_schemas/quest.schema.md": "quest",
    "20_schemas/drop_table.schema.md": "drop_table",
    # NOTE: 20_schemas/job.schema.md is deliberately absent — JobData is a derived Resource,
    # not a 50_content file, and that schema exempts itself from check 3's front-matter trio.
    # But an unregistered schema is a SILENT skip below, which is indistinguishable from
    # success, so KNOWN_SCHEMA_FILES makes the skip loud instead of quiet.
}
# Every schema doc that exists in the tree. A content file naming one of these but not in
# SCHEMA_BY_PATH is reported rather than skipped; a file naming something else entirely is a
# typo and is also reported. Either way the validator never silently passes on a file it did
# not actually check.
KNOWN_SCHEMA_FILES = set(SCHEMA_BY_PATH) | {"20_schemas/job.schema.md"}
# The only YAML in the tree that legitimately carries no `schema:` key — it is an authored
# spec, not a content file. Allowlisted BY PATH on purpose: a general "no schema key means
# skip" escape hatch is exactly the fail-open this gate exists to close.
SCHEMALESS_OK = {"docs/40_assets/ART_BIBLE.yaml"}

# Required top-level fields per schema (front-matter + always-required content
# fields). Conditional fields (tier-gated, type-gated) are handled in code.
# Edit these lists here when a schema's required-field set changes.
REQUIRED = {
    "monster": ["id", "schema", "references", "name", "tier", "element", "level",
                "size_class", "stats", "ai_profile", "animation_states",
                "drop_table", "flavor"],
    "map": ["id", "schema", "references", "name", "region", "map_type",
            "level_band", "biome", "tileset", "size_tiles", "bgm",
            "layers_preset", "spawn_points", "platform_brief", "flavor"],
    "item": ["id", "schema", "references", "items"],
    "skill": ["id", "schema", "references", "name", "line", "tier", "kind",
              "targeting", "cost", "cooldown", "level_data", "flavor"],
    "npc": ["id", "schema", "references", "name", "region", "map", "role",
            "dialog", "flavor"],
    "quest": ["id", "schema", "references", "name", "region", "quest_type",
              "giver_npc", "level_requirement", "recommended_level", "steps",
              "rewards", "flavor", "offer_text", "complete_text"],
    # drop_table has two shapes; presence of 'pools' vs 'owner' distinguishes.
    "drop_table": ["id", "schema", "references"],
}
MONSTER_STATS_REQ = ["life", "power", "armor", "warding", "precision", "evasion", "exp"]

# Allowed keys INSIDE an items[] row, per category (§3 "no unknown fields", §6 "no stored
# `icon` field"). The top-level gate below only ever iterated top-level keys, so item rows
# — where nearly every icon lives — accepted `icon:` and arbitrary typos silently. That made
# VALIDATION.md §77's "the unknown-field gate now enforces the ruling" false. Note `icon` is
# absent from every set on purpose: icons are derived, never stored (owner ruling).
# §6 required animation-state floor per entity class. 40_assets/ANIMATION_STATES.md §5 calls
# this "the set VALIDATION check 6 enforces" — it did not. Only the elite/boss `telegraph`
# line existed, so a boss declaring [idle, telegraph] passed and its die/spawn/phase_shift
# clips were never briefed to the art pass (the most expensive art in the tree).
# Two rows of §5's matrix are conditional, so they are applied in code rather than listed:
#   - the offensive clip is `attack` OR `cast`. §5.1's "plus `cast`" reads additive, but no
#     authored caster carries both and 8 authored monsters use `cast` alone; content is right.
#   - `walk` does not apply to an immobile profile — a `stationary_turret` has no
#     patrol/chase/flee movement to animate (§5.3 covers aerial, but never immobile).
MONSTER_STATE_FLOOR = {
    "normal": {"idle", "hit", "die"},
    "elite": {"idle", "hit", "die", "telegraph", "spawn"},
    "boss": {"idle", "hit", "die", "telegraph", "spawn"},
}
IMMOBILE_PROFILES = {"stationary_turret"}

# 15_maps_system/MAP_INTERACTABLES.md §2.1 — runtime state gates on a portal.
OPEN_CONDITIONS = {"always", "party_raid_entry", "stage_objective_complete",
                   "raid_finale_cleared"}
# Maps that must never be entered through an ungated door (20_schemas/map.schema.md rule 3).
# Bonus rooms hang off PUBLIC arenas, so an ungated door there is a solo farm of perilous-tier
# scrolls and raid_token. raid_orrery's stages (map_277-279) are deliberately ABSENT: they are
# shared open-world dungeons whose authored portals are the ordinary ones (RAID.md §4).
# RAID_BONUS_ROOMS was `set(range(325, 330))` — a literal range, so a new raid stage at a
# different map number silently escaped the gate. It is now derived from map topology in
# check_world_graph (a map whose every inbound edge starts in a finale arena).
RAID_STAGE_MAPS = set(range(38, 41)) | set(range(195, 198)) | set(range(240, 243)) \
    | set(range(320, 323))
RAID_FINALE_ARENAS = {42, 200, 244, 284, 324}

# Allowed keys inside a map's nested object rows and a monster ability row, from the
# sub-field tables in 20_schemas/map.schema.md and 20_schemas/monster.schema.md. The §3
# unknown-field gate ran at top level and (since ALLOWED_ROW) on item rows only, so every
# nested row accepted any key: `level_gates: 70` for `level_gate` opened arc-2 to a Lv 1
# character with a green build, and only 2 portals in the whole tree carry `level_gate` at
# all. Same argument the item-row gate already makes at ALLOWED_ROW below.
ALLOWED_PORTAL = {"id", "kind", "at", "target_map", "target_spawn", "level_gate",
                  "open_condition", "route_id", "fare_ref", "cadence_s",
                  "sail_duration_s", "dead_end"}
ALLOWED_INTERACTABLE = {"type", "id", "at_tile", "params"}
ALLOWED_SPAWN_ZONE = {"id", "rect_tiles", "mobs", "max_concurrent", "respawn_override"}
ALLOWED_ZONE_MOB = {"mob", "count"}
ALLOWED_ABILITY = {"id", "name", "targeting", "cooldown", "telegraph_s", "effects",
                   "animation_note"}

ITEM_ROW_COMMON = {"id", "name", "category", "rarity", "req_level", "price", "flavor"}
ALLOWED_ROW = {
    "equip": ITEM_ROW_COMMON | {"slot", "tier", "stats", "enhance_max", "line_hint",
                                "weapon_type", "shield_class", "unique_of"},
    "use": ITEM_ROW_COMMON | {"effects", "use_cooldown", "stack"},
    "etc": ITEM_ROW_COMMON | {"source_hint", "stack"},
}

# Allowed top-level keys per schema (unknown top-level key = §3 fail).
ALLOWED = {
    "monster": set(REQUIRED["monster"]) | {
        "weak_to", "resists", "immune_to", "ai_params", "abilities", "phases",
        "respawn_override", "summon_owner", "animation_notes"},
    "map": set(REQUIRED["map"]) | {
        "water_physics", "ambience", "portals", "moving_platforms", "spawn_zones",
        "interactables", "npcs", "arena_config",
        # 10_systems/WORLD_MAP.md §2's curation override. It was absent here, so the field
        # its owner doc documents was unconditionally rejected — good content blocked, and a
        # designer following that doc would conclude their own file was wrong.
        "world_map"},
    "item": set(REQUIRED["item"]),
    "skill": set(REQUIRED["skill"]) | {"max_level", "prerequisites", "animation"},
    "npc": set(REQUIRED["npc"]) | {"shop", "services", "portrait"},
    "quest": set(REQUIRED["quest"]) | {"turn_in_npc", "prereqs"},
    "drop_table": {"id", "schema", "references", "owner", "rows", "pools"},
}


# ---------------------------------------------------------------------------
# Tolerant YAML reader (used only when PyYAML is absent).
# ---------------------------------------------------------------------------
def _strip_comment(s):
    out, q, i = [], None, 0
    while i < len(s):
        c = s[i]
        if q:
            out.append(c)
            if c == q:
                q = None
        elif c in "\"'":
            q = c
            out.append(c)
        elif c == "#" and (i == 0 or s[i - 1] in " \t"):
            break
        else:
            out.append(c)
        i += 1
    return "".join(out).rstrip()


def _scalar(tok):
    tok = tok.strip()
    if tok == "" or tok in ("~", "null", "Null", "NULL"):
        return None
    if len(tok) >= 2 and tok[0] == tok[-1] and tok[0] in "\"'":
        return tok[1:-1]
    if tok in ("true", "True", "false", "False"):
        return tok.lower() == "true"
    try:
        return int(tok)
    except ValueError:
        pass
    try:
        return float(tok)
    except ValueError:
        pass
    return tok


def _parse_flow(s, i):
    while i < len(s) and s[i] == " ":
        i += 1
    if i >= len(s):
        return None, i
    if s[i] == "{":
        d, i = {}, i + 1
        while i < len(s):
            while i < len(s) and s[i] in " ,":
                i += 1
            if i < len(s) and s[i] == "}":
                return d, i + 1
            k, i = _read_flow_key(s, i)
            while i < len(s) and s[i] in " :":
                i += 1
            v, i = _parse_flow(s, i)
            d[k] = v
        return d, i
    if s[i] == "[":
        a, i = [], i + 1
        while i < len(s):
            while i < len(s) and s[i] in " ,":
                i += 1
            if i < len(s) and s[i] == "]":
                return a, i + 1
            v, i = _parse_flow(s, i)
            a.append(v)
        return a, i
    # bare scalar until , } ] (respecting quotes)
    start, q = i, None
    while i < len(s):
        c = s[i]
        if q:
            if c == q:
                q = None
        elif c in "\"'":
            q = c
        elif c in ",}]":
            break
        i += 1
    return _scalar(s[start:i]), i


def _read_flow_key(s, i):
    start, q = i, None
    while i < len(s):
        c = s[i]
        if q:
            if c == q:
                q = None
        elif c in "\"'":
            q = c
        elif c == ":":
            break
        i += 1
    return _scalar(s[start:i].strip()), i


def _split_kv(content):
    q = None
    for i, c in enumerate(content):
        if q:
            if c == q:
                q = None
        elif c in "\"'":
            q = c
        elif c == ":" and (i + 1 >= len(content) or content[i + 1] == " "):
            return content[:i].strip(), content[i + 1:].strip()
    if content.endswith(":"):
        return content[:-1].strip(), ""
    return content.strip(), None


def _fallback_load(text):
    raw = text.split("\n")
    cur = [0]

    def indent(line):
        return len(line) - len(line.lstrip(" "))

    def skip():
        while cur[0] < len(raw):
            if _strip_comment(raw[cur[0]]).strip() == "":
                cur[0] += 1
                continue
            return True
        return False

    def value_of(v, parent_indent):
        v = v.strip()
        if v == "":
            return parse_block(parent_indent + 1)
        if v[0] in "|>":
            return parse_block_scalar(parent_indent, v)
        if v[0] in "{[":
            return _parse_flow(v, 0)[0]
        return _scalar(v)

    def parse_block_scalar(parent_indent, marker):
        fold = marker[0] == ">"
        body, base = [], None
        while cur[0] < len(raw):
            line = raw[cur[0]]
            if line.strip() == "":
                body.append("")
                cur[0] += 1
                continue
            ci = indent(line)
            if ci <= parent_indent:
                break
            if base is None:
                base = ci
            body.append(line[base:])
            cur[0] += 1
        out = "\n".join(body).strip("\n")
        return out.replace("\n", " ") if fold else out

    def parse_block(min_indent):
        if not skip():
            return None
        line = raw[cur[0]]
        ind = indent(line)
        if ind < min_indent:
            return None
        content = _strip_comment(line)[ind:]
        if content.startswith("- ") or content.strip() == "-":
            return parse_seq(ind)
        return parse_map(ind)

    def parse_seq(ind):
        arr = []
        while skip():
            line = raw[cur[0]]
            if indent(line) != ind:
                break
            content = _strip_comment(line)[ind:]
            if not (content.startswith("- ") or content.strip() == "-"):
                break
            j = 1
            while j < len(content) and content[j] == " ":
                j += 1
            rest = content[j:]
            item_indent = ind + j
            if rest == "":
                cur[0] += 1
                arr.append(parse_block(ind + 1))
            elif _split_kv(rest)[1] is not None and rest[0] not in "{[\"'":
                k, v = _split_kv(rest)
                cur[0] += 1
                arr.append(parse_map(item_indent, seed=(k, value_of(v, item_indent))))
            else:
                cur[0] += 1
                arr.append(value_of(rest, ind))
        return arr

    def parse_map(ind, seed=None):
        d = {}
        if seed is not None:
            d[seed[0]] = seed[1]
        while skip():
            line = raw[cur[0]]
            if indent(line) != ind:
                break
            content = _strip_comment(line)[ind:]
            if content.startswith("- "):
                break
            k, v = _split_kv(content)
            if v is None:
                cur[0] += 1
                continue
            cur[0] += 1
            d[k] = value_of(v, ind)
        return d

    return parse_block(0)


def load_yaml(text):
    if _yaml is not None:
        return _yaml.safe_load(text)
    return _fallback_load(text)


# ---------------------------------------------------------------------------
# Violation collection.
# ---------------------------------------------------------------------------
class Report:
    def __init__(self):
        self.items = []  # (check, sev, file, line, msg)

    def add(self, check, sev, path, line, msg):
        self.items.append((check, sev, path, line, msg))

    def fail(self, check, path, line, msg):
        self.add(check, "FAIL", path, line, msg)

    def warn(self, check, path, line, msg):
        self.add(check, "WARN", path, line, msg)

    def has_fail(self):
        return any(i[1] == "FAIL" for i in self.items)

    def render(self):
        titles = {
            1: "§1 Forbidden tokens", 2: "§2 Referential integrity",
            3: "§3 Schema conformance", 4: "§4 ID uniqueness & range",
            5: "§5 World-graph soundness", 6: "§6 Asset contract",
            7: "§7 Prose length (warn-only)",
        }
        # A check number with no title printed nothing while still counting toward the
        # totals — a warning nobody could read. Say so rather than swallowing it.
        untitled = sorted({i[0] for i in self.items} - set(titles))
        for chk in untitled:
            titles[chk] = "§%s (no title registered — add one to Report.render)" % chk
        fails = sum(1 for i in self.items if i[1] == "FAIL")
        warns = sum(1 for i in self.items if i[1] == "WARN")
        for chk in sorted(titles):
            group = [i for i in self.items if i[0] == chk]
            if not group:
                continue
            print("\n== %s ==" % titles[chk])
            for _, sev, path, line, msg in sorted(group, key=lambda x: (x[2], x[3])):
                loc = "%s:%d" % (path, line) if line else path
                print("  [%s] %s — %s" % (sev, loc, msg))
        print("\n%d failure(s), %d warning(s)." % (fails, warns))


# ---------------------------------------------------------------------------
# Helpers.
# ---------------------------------------------------------------------------
def rel(path):
    try:
        return os.path.relpath(path, REPO)
    except ValueError:
        return path


def find_line(raw_lines, key):
    pat = re.compile(r"^\s*" + re.escape(key) + r"\s*:")
    for n, line in enumerate(raw_lines, 1):
        if pat.match(line):
            return n
    return 0


def mob_tier(n):
    for slug, nl, nh, el, eh, boss in MOB_BLOCKS:
        if nl <= n <= nh:
            return "normal"
        if el <= n <= eh:
            return "elite"
        if n == boss:
            return "boss"
    return None


def walk_strings(node, seen=None):
    """Yield every string scalar in a parsed structure.

    Memoized on id(): safe_load shares an aliased node cheaply, but re-expanding the
    shared DAG into a tree is exponential. A 507-byte depth-10 YAML alias bomb expands to
    ~3.5e9 strings, each fed to REF_RE — flat 16 MB RSS, so it presents as a hang, not a
    crash, and runs CI to its 6-hour cap. Visiting an alias once is equivalent here: the
    caller collects into a set.
    """
    if isinstance(node, str):
        yield node
        return
    if not isinstance(node, (dict, list, tuple)):
        return
    if seen is None:
        seen = set()
    if id(node) in seen:
        return
    seen.add(id(node))
    for v in (node.values() if isinstance(node, dict) else node):
        yield from walk_strings(v, seen)


def check_row_keys(rep, path, line, label, rows, allowed):
    """§3 unknown-field gate for a list of nested object rows."""
    for row in rows or []:
        if not isinstance(row, dict):
            continue
        for k in sorted(set(row) - allowed):
            rep.fail(3, path, line, "%s: unknown field '%s'" % (label, k))


def enum_check(rep, path, line, field, value, key):
    allowed = REGISTRY[key]
    if value not in allowed:
        rep.fail(3, path, line, "%s: '%s' not in %s registry" % (field, value, key))


# ---------------------------------------------------------------------------
# §1 banned-token scan.
# ---------------------------------------------------------------------------
# Extensions that are legitimately not text. Anything ELSE that fails to decode is a file
# §1 could not scan, and §1 is this tree's Law-1 enforcement — silence there is the same
# defect as the intake skips: "I could not check this" reported as "this is fine".
BINARY_EXTS = {"png", "jpg", "jpeg", "gif", "webp", "ico", "bmp", "svgz", "pdf", "zip",
               "gz", "tar", "ttf", "otf", "woff", "woff2", "mp3", "ogg", "wav", "bin",
               "pyc", "pyo", "so", "dll", "res", "import", "ctex"}


def scan_banned(rep, files):
    for path in files:
        if path.rsplit(".", 1)[-1].lower() in BINARY_EXTS:
            continue
        # VALIDATION.md is the one doc allowed to name the banned tokens (it defines them);
        # this file must spell all eight to build BANNED_RE, so it is exempt for the same
        # reason. Nothing else is — `tools/` used to be outside the scan set entirely, which
        # is how tools/wiki_gen.py came to emit `HP` into player-facing wiki output.
        if rel(path) in ("docs/VALIDATION.md", "tools/validate.py"):
            continue
        try:
            with open(path, "r", encoding="utf-8") as fh:
                lines = fh.read().split("\n")
        except UnicodeDecodeError as e:
            # A UTF-16-saved doc or a Latin-1 em-dash used to skip the banned-token scan in
            # total silence. Failing (not warning) because warnings do not gate: the tree
            # ships 26 of them and exits 0, so the warn channel is demonstrably ignored.
            # BINARY_EXTS above is the escape hatch, by extension, not by shrug.
            rep.fail(1, rel(path), 0, "not valid UTF-8 (%s); NOT scanned for banned tokens"
                     % e)
            continue
        except OSError as e:
            rep.fail(1, rel(path), 0, "unreadable (%s); NOT scanned for banned tokens" % e)
            continue
        for n, line in enumerate(lines, 1):
            for m in BANNED_RE.finditer(line):
                rep.fail(1, rel(path), n, "forbidden token '%s'" % m.group(1))


# ---------------------------------------------------------------------------
# Per-schema field / enum validation (§3, plus §4 tier, §6 assets).
# ---------------------------------------------------------------------------
def check_effects(rep, path, line, effects, op_key):
    if not isinstance(effects, list):
        return
    for eff in effects:
        if not isinstance(eff, dict):
            continue
        op = eff.get("op")
        if op is not None and op not in REGISTRY[op_key]:
            rep.fail(3, path, line, "effects op '%s' not in %s registry" % (op, op_key))
        if "element" in eff and eff["element"] is not None:
            enum_check(rep, path, line, "effects.element", eff["element"], "element")
        if "status" in eff and eff["status"] is not None:
            if eff["status"] not in REGISTRY["status"]:
                rep.fail(3, path, line, "effects status '%s' not in status registry" % eff["status"])


def targeting_shape(t):
    if isinstance(t, dict):
        return t.get("shape")
    return t


def validate_monster(rep, path, ln, data):
    idn = parse_id_num(data.get("id"))
    tier = data.get("tier")
    if tier is not None:
        enum_check(rep, path, ln, "tier", tier, "monster_tier")
    if data.get("element") is not None:
        enum_check(rep, path, ln, "element", data["element"], "element")
    for f in ("weak_to", "resists", "immune_to"):
        for e in data.get(f) or []:
            if e not in REGISTRY["element"]:
                rep.fail(3, path, ln, "%s: '%s' not an element" % (f, e))
    if data.get("size_class") is not None:
        enum_check(rep, path, ln, "size_class", data["size_class"], "size_class")
    if data.get("ai_profile") is not None:
        enum_check(rep, path, ln, "ai_profile", data["ai_profile"], "ai_profile")
    stats = data.get("stats")
    if isinstance(stats, dict):
        for s in MONSTER_STATS_REQ:
            if s not in stats:
                rep.fail(3, path, ln, "stats missing required '%s'" % s)
    elif "stats" in data:
        rep.fail(3, path, ln, "stats must be a map")
    # abilities gating (elite/boss iff present)
    ab = data.get("abilities")
    if tier in ("elite", "boss"):
        if not ab:
            rep.fail(3, path, ln, "tier %s requires >=1 abilities row" % tier)
    elif ab:
        rep.fail(3, path, ln, "abilities forbidden on tier normal")
    check_row_keys(rep, path, ln, "abilities", ab, ALLOWED_ABILITY)
    for a in ab or []:
        if isinstance(a, dict):
            t = targeting_shape(a.get("targeting"))
            if t is not None and t not in REGISTRY["targeting"]:
                rep.fail(3, path, ln, "abilities targeting '%s' not a shape token" % t)
            check_effects(rep, path, ln, a.get("effects"), "op")
    # monster.schema.md rule 3 (marked **hard**): no element may appear in more than one of
    # weak_to/resists/immune_to. Previously unimplemented — a monster simultaneously
    # weak to, resistant to and immune to the same element passed, and COMBAT_FORMULA defines
    # no resolution order for that, so it is a genuine runtime contradiction.
    aff = {k: set(data.get(k) or []) for k in ("weak_to", "resists", "immune_to")}
    for a, b in (("weak_to", "resists"), ("weak_to", "immune_to"), ("resists", "immune_to")):
        both = sorted(aff[a] & aff[b])
        if both:
            rep.fail(3, path, ln, "element(s) %s appear in both %s and %s "
                     "(monster.schema rule 3)" % (", ".join(both), a, b))
    # phases iff boss_scripted
    if data.get("phases") and data.get("ai_profile") != "boss_scripted":
        rep.fail(3, path, ln, "phases present but ai_profile is not boss_scripted")
    for ph in data.get("phases") or []:
        if isinstance(ph, dict) and ph.get("base_profile"):
            enum_check(rep, path, ln, "phases.base_profile", ph["base_profile"], "ai_profile")
    # §4 tier <-> ID slot
    if idn is not None and tier is not None:
        expect = mob_tier(idn)
        if expect and expect != tier:
            rep.fail(4, path, ln, "mob_%03d is a %s slot but tier=%s" % (idn, expect, tier))
    # §6 asset contract
    states = data.get("animation_states") or []
    if isinstance(states, list):
        for st in states:
            if st not in REGISTRY["animation_state"]:
                rep.fail(6, path, ln, "animation_states: '%s' not an ANIMATION_STATES token" % st)
        floor = set(MONSTER_STATE_FLOOR.get(tier) or ())
        prof = data.get("ai_profile")
        # AI_BEHAVIOR.md §12: kamikaze_burster is the one normal-tier profile that telegraphs.
        if prof == "kamikaze_burster":
            floor.add("telegraph")
        if prof not in IMMOBILE_PROFILES:
            floor.add("walk")
        # Every `boss` needs `phase_shift` unconditionally: 40_assets/ANIMATION_STATES.md §5.4
        # and 20_schemas/monster.schema.md rule 8 now agree. The clip is an asset requirement;
        # gating it on the `enter_telegraph` behavior flag meant the art pass could not tell
        # from the roster what to generate.
        if tier == "boss":
            floor.add("phase_shift")
        missing = sorted(floor - set(states))
        if missing:
            rep.fail(6, path, ln, "tier %s missing required animation_states: %s"
                     % (tier, ", ".join(missing)))
        if tier is not None and not ({"attack", "cast"} & set(states)):
            rep.fail(6, path, ln, "must declare an offensive clip: 'attack' or 'cast'")
    # §6 animation_notes keys ⊆ animation_states (monster.schema rule 11)
    notes = data.get("animation_notes")
    if notes is not None and not isinstance(notes, dict):
        rep.fail(6, path, ln, "animation_notes must be a map of state -> description")
    for k, v in (notes or {}).items():
        if k not in (states or []):
            rep.fail(6, path, ln,
                     "animation_notes key '%s' not in this file's animation_states" % k)
        if not isinstance(v, str) or not v.strip():
            rep.fail(6, path, ln, "animation_notes['%s'] must be a non-empty string" % k)


def validate_map(rep, path, ln, data):
    if data.get("region") is not None:
        enum_check(rep, path, ln, "region", data["region"], "region")
        n = parse_id_num(data.get("id"))
        if n is not None:
            blocks = [b for b in MAP_BLOCKS + MAP_EXT_BLOCKS if b[0] == data["region"]]
            if blocks and not any(lo <= n <= hi for _, lo, hi in blocks):
                rep.fail(4, path, ln, "map_%03d not in region %s block(s) %s"
                         % (n, data["region"],
                            ", ".join("[%d,%d]" % (lo, hi) for _, lo, hi in blocks)))
    if data.get("map_type") is not None:
        enum_check(rep, path, ln, "map_type", data["map_type"], "map_type")
    if data.get("layers_preset") is not None:
        enum_check(rep, path, ln, "layers_preset", data["layers_preset"], "layers_preset")
    check_row_keys(rep, path, ln, "portal", data.get("portals"), ALLOWED_PORTAL)
    check_row_keys(rep, path, ln, "interactable", data.get("interactables"),
                   ALLOWED_INTERACTABLE)
    check_row_keys(rep, path, ln, "spawn_zone", data.get("spawn_zones"), ALLOWED_SPAWN_ZONE)
    for z in data.get("spawn_zones") or []:
        if isinstance(z, dict):
            check_row_keys(rep, path, ln, "spawn_zone.mobs", z.get("mobs"), ALLOWED_ZONE_MOB)
    for p in data.get("portals") or []:
        if isinstance(p, dict) and p.get("kind") is not None:
            enum_check(rep, path, ln, "portals.kind", p["kind"], "portal_kind")
        if isinstance(p, dict) and p.get("open_condition") is not None:
            if p["open_condition"] not in OPEN_CONDITIONS:
                rep.fail(3, path, ln, "portals.open_condition '%s' not one of %s"
                         % (p["open_condition"], "/".join(sorted(OPEN_CONDITIONS))))
    for it in data.get("interactables") or []:
        if isinstance(it, dict) and it.get("type") is not None:
            if it["type"] not in REGISTRY["interactable_type"]:
                rep.fail(3, path, ln, "interactables type '%s' invalid (portal/loot_drop excluded)" % it["type"])
    ac = data.get("arena_config")
    if data.get("map_type") == "arena" and not ac:
        rep.fail(3, path, ln, "map_type arena requires arena_config")
    if data.get("map_type") != "arena" and ac:
        rep.fail(3, path, ln, "arena_config forbidden on non-arena map")
    if isinstance(ac, dict):
        for hz in ac.get("hazards") or []:
            if isinstance(hz, dict) and hz.get("tier") is not None:
                enum_check(rep, path, ln, "hazards.tier", hz["tier"], "hazard_tier")


def validate_item(rep, path, ln, data):
    stem = os.path.basename(path).rsplit(".", 1)[0]
    rows = data.get("items")
    if not isinstance(rows, list):
        rep.fail(3, path, ln, "items must be a list")
        return
    for row in rows:
        if not isinstance(row, dict):
            continue
        cat = row.get("category")
        rid = row.get("id", "?")
        if cat is not None:
            enum_check(rep, path, ln, "items[%s].category" % rid, cat, "category")
        if row.get("rarity") is not None:
            enum_check(rep, path, ln, "items[%s].rarity" % rid, row["rarity"], "rarity")
        if row.get("slot") is not None:
            enum_check(rep, path, ln, "items[%s].slot" % rid, row["slot"], "slot")
        if row.get("weapon_type") is not None:
            enum_check(rep, path, ln, "items[%s].weapon_type" % rid, row["weapon_type"], "weapon_type")
        # 10_systems/ITEMS.md §2.3 — the `shield` slot's two classes. Only a shield may carry it.
        if row.get("shield_class") is not None:
            enum_check(rep, path, ln, "items[%s].shield_class" % rid, row["shield_class"], "shield_class")
            if row.get("slot") != "shield":
                rep.fail(3, path, ln, "items[%s].shield_class is only valid on slot 'shield'" % rid)
        if row.get("line_hint") is not None:
            if row["line_hint"] not in REGISTRY["weapon_line"]:
                rep.fail(3, path, ln, "items[%s].line_hint '%s' not a job line" % (rid, row["line_hint"]))
        t = row.get("tier")
        if cat == "equip" and not (isinstance(t, int) and 1 <= t <= 12):
            # T1-T12 per ITEMS.md §4 (arc 1 T1-T6, arc 2 T7-T12)
            rep.fail(3, path, ln, "items[%s].tier must be int 1-12" % rid)
        # required-by-category
        if cat == "equip":
            for f in ("slot", "tier", "stats", "enhance_max"):
                if f not in row:
                    rep.fail(3, path, ln, "equip row %s missing '%s'" % (rid, f))
        elif cat == "use":
            for f in ("effects", "use_cooldown", "stack"):
                if f not in row:
                    rep.fail(3, path, ln, "use row %s missing '%s'" % (rid, f))
            check_effects(rep, path, ln, row.get("effects"), "use_op")
        elif cat == "etc":
            for f in ("source_hint", "stack"):
                if f not in row:
                    rep.fail(3, path, ln, "etc row %s missing '%s'" % (rid, f))
        for f in ("id", "name", "rarity", "req_level", "price"):
            if f not in row:
                rep.fail(3, path, ln, "item row %s missing '%s'" % (rid, f))
        # §3 unknown-field gate, at ROW level. Without this a typo'd key (`stacks` for
        # `stack`) is a silent no-op at .tres conversion, and a stored `icon:` slips past
        # the owner ruling the top-level gate was believed to enforce.
        allowed = ALLOWED_ROW.get(cat)
        if allowed:
            for k in row:
                if k not in allowed:
                    rep.fail(3, path, ln, "item row %s: unknown field '%s'%s"
                             % (rid, k, " (icons are derived, never stored)"
                                if k == "icon" else ""))
        # §4 row id range/prefix
        check_id(rep, path, ln, row.get("id"))


def validate_skill(rep, path, ln, data):
    if data.get("line") is not None:
        if data["line"] not in REGISTRY["skill_line"]:
            rep.fail(3, path, ln, "line '%s' not a job line" % data["line"])
    if data.get("tier") is not None:
        enum_check(rep, path, ln, "tier", data["tier"], "skill_tier")
    if data.get("kind") is not None:
        enum_check(rep, path, ln, "kind", data["kind"], "skill_kind")
    t = targeting_shape(data.get("targeting"))
    if t is not None and t not in REGISTRY["targeting"]:
        rep.fail(3, path, ln, "targeting '%s' not a shape token" % t)
    # §6: SKILL_ANIMATION.md naming — `<skill_id>_cast`, actives only. Previously this
    # was presence-only, so a misnamed clip (or one on a passive) passed and the art pass would
    # generate an asset nobody loads, at real PixelLab cost. All 98 authored skills already
    # comply, so this locks in existing practice rather than demanding new work.
    anim, kind, sid = data.get("animation"), data.get("kind"), data.get("id")
    if kind == "active":
        if not anim:
            rep.fail(6, path, ln, "active skill requires an animation id")
        elif isinstance(sid, str) and anim != "%s_cast" % sid:
            rep.fail(6, path, ln, "animation '%s' must be '%s_cast' (SKILL_ANIMATION.md naming)"
                     % (anim, sid))
    elif kind == "passive" and anim:
        rep.fail(6, path, ln, "passive skill must not carry an animation id (actives only)")
    for row in data.get("level_data") or []:
        if isinstance(row, dict):
            check_effects(rep, path, ln, row.get("effects"), "op")


def validate_npc(rep, path, ln, data):
    if data.get("region") is not None:
        enum_check(rep, path, ln, "region", data["region"], "region")
    if data.get("role") is not None:
        enum_check(rep, path, ln, "role", data["role"], "role")
    for s in data.get("services") or []:
        if s not in REGISTRY["service"]:
            rep.fail(3, path, ln, "services: '%s' not a service token" % s)
    dlg = data.get("dialog")
    if isinstance(dlg, dict) and "greeting" not in dlg:
        rep.fail(3, path, ln, "dialog missing required 'greeting'")


def validate_quest(rep, path, ln, data):
    if data.get("region") is not None:
        enum_check(rep, path, ln, "region", data["region"], "region")
    if data.get("quest_type") is not None:
        enum_check(rep, path, ln, "quest_type", data["quest_type"], "quest_type")
    for st in data.get("steps") or []:
        if isinstance(st, dict) and st.get("type") is not None:
            if st["type"] not in REGISTRY["step_type"]:
                rep.fail(3, path, ln, "steps type '%s' invalid" % st["type"])
    rw = data.get("rewards")
    if isinstance(rw, dict):
        if "shards" not in rw:
            rep.fail(3, path, ln, "rewards missing 'shards'")


def validate_drop_table(rep, path, ln, data):
    if "pools" in data:  # pools.yaml shape
        pools = data.get("pools")
        if data.get("id") != "drop_pools":
            rep.fail(3, path, ln, "pools file id must be 'drop_pools'")
        for pool in pools or []:
            if isinstance(pool, dict) and pool.get("region") is not None:
                enum_check(rep, path, ln, "pools.region", pool["region"], "region")
        return
    # drop_mob shape (and the raid-bonus shape, which reuses owner+rows)
    for f in ("owner", "rows"):
        if f not in data:
            rep.fail(3, path, ln, "drop table missing '%s'" % f)
    idv = data.get("id")
    if isinstance(idv, str) and idv.startswith("drop_raid_bonus"):
        # 20_schemas/drop_table.schema.md: id must be one of the five minted slugs, and `owner`
        # is a raid token rather than a mob_NNN (the one place that field is not a mob).
        if idv not in RAID_BONUS_TABLES:
            rep.fail(4, path, ln, "raid bonus table id '%s' not one of %s"
                     % (idv, ", ".join(sorted(RAID_BONUS_TABLES))))
        owner = data.get("owner")
        if isinstance(owner, str) and owner != idv.replace("drop_raid_bonus_", "raid_"):
            rep.fail(3, path, ln, "raid bonus table owner '%s' does not match id '%s'"
                     % (owner, idv))
    for row in data.get("rows") or []:
        if not isinstance(row, dict):
            continue
        ch = row.get("chance")
        if isinstance(ch, str):
            if ch not in REGISTRY["chance"]:
                rep.fail(3, path, ln, "rows chance '%s' not a bucket token" % ch)
        elif isinstance(ch, (int, float)):
            if not (0 <= ch <= 1):
                rep.fail(3, path, ln, "rows chance float %s out of [0,1]" % ch)
        rs = row.get("rarity_source")
        ispool = isinstance(row.get("ref"), str) and row["ref"].startswith("pool_equip_")
        if rs is not None:
            if rs not in REGISTRY["rarity_source"]:
                rep.fail(3, path, ln, "rows rarity_source '%s' invalid" % rs)
            if not ispool:
                rep.fail(3, path, ln, "rarity_source only allowed on pool-ref rows")
        elif ispool:
            rep.fail(3, path, ln, "pool-ref row missing rarity_source")


VALIDATORS = {
    "monster": validate_monster, "map": validate_map, "item": validate_item,
    "skill": validate_skill, "npc": validate_npc, "quest": validate_quest,
    "drop_table": validate_drop_table,
}


# ---------------------------------------------------------------------------
# §4 ID format / range.
# ---------------------------------------------------------------------------
def parse_id_num(idv):
    if not isinstance(idv, str):
        return None
    m = re.search(r"(\d+)$", idv)
    return int(m.group(1)) if m else None


def id_category(idv):
    if not isinstance(idv, str):
        return None
    # "style_haircolor" before "style_hair" so the longer prefix wins; likewise the
    # item_* family is spelled out rather than matched on a bare "item".
    for pref in ("drop_mob", "item_equip", "item_use", "item_etc", "item_cosmetic",
                 "pool_equip", "style_base", "style_haircolor", "style_hair",
                 "style_face", "style_skin", "season",
                 "map", "mob", "npc", "quest", "skill"):
        if idv.startswith(pref + "_") or (pref == "pool_equip" and idv.startswith("pool_equip_r")):
            return pref
    return None


ID_CHARSET = re.compile(r"[a-z0-9_]+")


def check_id(rep, path, ln, idv):
    if not isinstance(idv, str):
        return
    # ID validation was anchored only at the ENDS — id_category() checks a prefix,
    # parse_id_num() a trailing \d+ — so the middle was unconstrained. Every downstream
    # consumer treats an ID as safe: tools/wiki_gen.py interpolates it raw into HTML
    # attributes and joins it straight into a filesystem path. An id of
    # `item_equip_0001'><script>…<b x='0001` passed with 0 failures, and
    # `../../../ESCAPED` escaped id_category() entirely (returns None -> early return).
    # The charset gate goes FIRST, before the category lookup, so an unrecognized shape
    # cannot skip it. This one line closes every downstream sink at once.
    if not ID_CHARSET.fullmatch(idv):
        rep.fail(4, path, ln, "id %r contains characters outside [a-z0-9_]" % idv)
        return
    cat = id_category(idv)
    if cat is None:
        return
    lo, hi, width = ID_RANGES[cat]
    num = parse_id_num(idv)
    if num is None:
        rep.fail(4, path, ln, "id '%s' has no numeric suffix" % idv)
        return
    # width check
    suffix = re.search(r"(\d+)$", idv).group(1)
    if len(suffix) != width:
        rep.fail(4, path, ln, "id '%s' should be zero-padded to %d digits" % (idv, width))
    if not (lo <= num <= hi):
        rep.fail(4, path, ln, "id '%s' number %d out of range [%d,%d]" % (idv, num, lo, hi))


# ---------------------------------------------------------------------------
# §5 world-graph.
# ---------------------------------------------------------------------------
def check_world_graph(rep, maps, entry, scope, allow_missing=False, whole_tree=True):
    # maps: {map_id: (path, data)}
    def in_scope(mid):
        if scope is None:
            return True
        n = parse_id_num(mid)
        return n is not None and scope[0] <= n <= scope[1]

    present = {m: v for m, v in maps.items() if in_scope(m)}
    if not present:
        return
    spawns = {}  # map_id -> set of spawn ids
    for mid, (path, data) in present.items():
        sp = set()
        for s in data.get("spawn_points") or []:
            if isinstance(s, dict) and s.get("id") is not None:
                sp.add(s["id"])
        spawns[mid] = sp
    # portal target checks
    for mid, (path, data) in present.items():
        ln = find_line(open(path, encoding="utf-8").read().split("\n"), "id")
        for p in data.get("portals") or []:
            if not isinstance(p, dict):
                continue
            tm = p.get("target_map")
            ts = p.get("target_spawn")
            if tm and tm not in maps:
                if allow_missing:
                    rep.warn(5, rel(path), ln,
                             "portal '%s' targets not-yet-authored map %s (allow-missing)"
                             % (p.get("id"), tm))
                else:
                    rep.fail(5, rel(path), ln,
                             "portal '%s' targets missing map %s" % (p.get("id"), tm))
            elif tm and ts is not None:
                if tm in spawns and ts not in spawns[tm]:
                    rep.fail(5, rel(path), ln, "portal '%s' targets missing spawn '%s' on %s"
                             % (p.get("id"), ts, tm))
    # Topology is derived from the FULL map set, never the scoped view: a --scope batch sees
    # one half of a border pair, and deriving these facts from `present` is what let the
    # raid-door gate depend on the batch boundary.
    edges = {(mid, p["target_map"])
             for mid, (_, data) in maps.items()
             for p in (data.get("portals") or [])
             if isinstance(p, dict) and p.get("target_map")}
    inbound = {}
    for a, b in edges:
        inbound.setdefault(b, set()).add(parse_id_num(a))
    # A bonus room is a `secret` map whose every inbound edge originates in a raid finale
    # arena (10_systems/social/RAID.md §6.E: one per raid, hanging off its finale). Derived
    # rather than the literal `set(range(325, 330))` so a new raid stage at a different map
    # number cannot silently escape the gate — and derived from map_type + TOPOLOGY rather
    # than from the open_condition value, so deleting a gate cannot delete the map from the
    # set it is checked against. `map_type` is load-bearing: a finale arena's ordinary return
    # edge into the dungeon it came from also has finale-only inbound, and those targets are
    # `dungeon`. Matches the five hardcoded rooms exactly on the authored tree.
    bonus_rooms = {parse_id_num(m) for m, src in inbound.items()
                   if src and src <= RAID_FINALE_ARENAS
                   and m in maps and maps[m][1].get("map_type") == "secret"}
    # A map whose every inbound edge originates inside the raid chain is itself inside the
    # instance — a side-room, not an entrance. Returning from one needs no gate, because
    # the character is already in the instance. map_323 (the Last Hoard, a `secret` off
    # voidtide's stage 3) is the authored case. Derived rather than listed so a future
    # side-room does not need a code change; settles in a few passes for nested rooms.
    instance_internal = set(RAID_STAGE_MAPS)
    for _ in range(4):
        for mid2 in maps:
            srcs = inbound.get(mid2)
            if srcs and srcs <= instance_internal:
                instance_internal.add(parse_id_num(mid2))

    # map.schema rule 3: a door that crosses INTO raid-instance content must carry the right
    # state gate. This ran inside the `scope is None and not allow_missing` guard below —
    # and tools/README.md documents --allow-missing as the normal staged-batch flag, so the
    # WORKING invocation never checked the doors at all. It needs only the two map numbers,
    # so an out-of-scope or not-yet-authored target is no reason to skip it either. Runs
    # unconditionally now; CODING_PASS_BRIEF §181's "silently opens every door" was the gate
    # itself, one level up.
    for mid, (path, data) in sorted(present.items()):
        ln = find_line(open(path, encoding="utf-8").read().split("\n"), "id")
        for p in data.get("portals") or []:
            if not isinstance(p, dict) or not p.get("target_map"):
                continue
            sn, tn = parse_id_num(mid), parse_id_num(p["target_map"])
            want = None
            if tn in bonus_rooms:
                want = "raid_finale_cleared"
            elif sn in RAID_STAGE_MAPS and tn in RAID_STAGE_MAPS | RAID_FINALE_ARENAS:
                want = "stage_objective_complete"      # the locked stage exit
            elif tn in RAID_STAGE_MAPS and sn not in instance_internal:
                want = "party_raid_entry"              # herald door, from outside
            got = p.get("open_condition", "always")
            if want and got != want:
                rep.fail(5, rel(path), ln,
                         "portal '%s' -> %s needs open_condition: %s (has %s)"
                         % (p.get("id"), p["target_map"], want, got))

    # §5 dead_end reconciliation (20_schemas/map.schema.md rule 3): a portal whose destination
    # carries no return portal MUST declare `dead_end: true`, and a paired portal must NOT.
    # The schema calls this "checked globally at world-graph reconciliation" and
    # tools/README.md claimed it was honored — neither was true, while `dead_end` appears in
    # 265 authored maps. Whole-tree only: a --scope run sees just one half of a border pair,
    # and a staged batch has not authored the return leg yet. THIS skip is legitimate.
    if scope is None and not allow_missing:
        for mid, (path, data) in present.items():
            ln = find_line(open(path, encoding="utf-8").read().split("\n"), "id")
            for p in data.get("portals") or []:
                if not isinstance(p, dict):
                    continue
                tm = p.get("target_map")
                if not tm or tm not in present:
                    continue
                paired, declared = (tm, mid) in edges, bool(p.get("dead_end"))
                # `coach`/`longship`/`ferry` pairing is a property of the transport NETWORK,
                # not of a portal object: the return leg is another station's menu entry, not
                # a mirrored portal, and one deck services several routes (docs/WORLD_PLAN.md's
                # open "shared vessel vs per-route instance" question, owner MAP_CONNECTIONS).
                # So those warn; `door`/`edge` pairing is concrete and fails.
                report = rep.warn if p.get("kind") in ("coach", "longship", "ferry") else rep.fail
                if not paired and not declared:
                    report(5, rel(path), ln,
                           "portal '%s' -> %s has no return portal; must set dead_end: true"
                           % (p.get("id"), tm))
                elif paired and declared:
                    report(5, rel(path), ln,
                           "portal '%s' -> %s is paired but sets dead_end: true"
                           % (p.get("id"), tm))

    # reachability from entry
    if entry not in present:
        # The most expensive check in the suite — every map reachable from map_001 across
        # 333 maps — used to disable itself as a WARNING and report success. It disappears
        # if map_001 is renamed, has its schema key broken, or falls outside the batch.
        # A scoped or single-file run legitimately cannot see the entry; a whole-tree run
        # that cannot find it has lost the check, which is a failure.
        report = rep.fail if (scope is None and whole_tree) else rep.warn
        report(5, "world-graph", 0,
               "entry %s not in checked map set; reachability skipped" % entry)
        return
    adj = {mid: [] for mid in present}
    for mid, (path, data) in present.items():
        for p in data.get("portals") or []:
            if isinstance(p, dict) and p.get("target_map") in present:
                adj[mid].append(p["target_map"])
    seen, stack = set(), [entry]
    while stack:
        cur = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        stack.extend(adj.get(cur, []))
    for mid in present:
        if mid not in seen:
            rep.fail(5, rel(present[mid][0]), 0, "map %s unreachable from %s" % (mid, entry))


# ---------------------------------------------------------------------------
# File discovery.
# ---------------------------------------------------------------------------
def iter_files(paths, exts=None):
    for p in paths:
        if os.path.isfile(p):
            # The ext filter applied to walked entries only, so an explicitly-named path
            # (CLAUDE.md and README.md are two of the default scan roots) reached the YAML
            # intake regardless. Harmless while an unparseable file was silently dropped;
            # once that skip fails loudly, every .md in the scan set is a false failure.
            if exts is None or p.rsplit(".", 1)[-1] in exts:
                yield p
        elif os.path.isdir(p):
            for root, _, names in os.walk(p):
                if os.sep + ".git" in root:
                    continue
                for n in sorted(names):
                    if exts is None or n.rsplit(".", 1)[-1] in exts:
                        yield os.path.join(root, n)


# Sentence enders, ignoring the abbreviations and initials that fool a naive splitter.
_ABBREV = r"(?<!\bMr)(?<!\bMrs)(?<!\bMs)(?<!\bDr)(?<!\bSt)(?<!\bvs)(?<!\be\.g)(?<!\bi\.e)"
_SENTENCE_END = re.compile(_ABBREV + r"[.!?](?:[\"')\]]*)(?:\s|$)")


def count_sentences(s):
    return len([m for m in _SENTENCE_END.finditer(s.strip())]) or (1 if s.strip() else 0)


def check_flavor_length(rep, path, ln, data):
    """WARN when a player-facing prose field runs past its 2-sentence house cap.

    docs/VALIDATION.md §7 keeps this warn-only on purpose: a sentence splitter is not
    accurate enough on in-world prose to fail a build. It is still worth saying out loud —
    the cap was a documented rule with nothing reading it.
    """
    fields = [("flavor", 2)]
    for key, cap in fields:
        v = data.get(key)
        if isinstance(v, str) and count_sentences(v) > cap:
            rep.warn(7, path, ln, "%s runs %d sentences (house cap %d)"
                     % (key, count_sentences(v), cap))
    dialog = data.get("dialog")
    if isinstance(dialog, dict):
        for k in ("greeting", "idle", "farewell"):
            v = dialog.get(k)
            if isinstance(v, str) and count_sentences(v) > 2:
                rep.warn(7, path, ln, "dialog.%s runs %d sentences (house cap 2)"
                         % (k, count_sentences(v)))
    for key in ("offer_text", "complete_text"):
        v = data.get(key)
        if isinstance(v, str) and count_sentences(v) > 2:
            rep.warn(7, path, ln, "%s runs %d sentences (house cap 2)"
                     % (key, count_sentences(v)))


def check_region_island_table(rep):
    """10_systems/WORLD_MAP.md §3's region->island table must cover every region slug.

    That doc derives `island` from `region` rather than authoring it, so a slug missing from
    the table leaves `island_of()` undefined for every map in that region.
    """
    path = os.path.join(REPO, "docs", "10_systems", "WORLD_MAP.md")
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as fh:
        text = fh.read()
    m = re.search(r"^\| Island \| Regions \(slugs\) \|\s*$(.*?)(?=^\s*$)", text, re.M | re.S)
    if not m:
        rep.fail(2, "docs/10_systems/WORLD_MAP.md", 1,
                 "§3 region->island table not found; island_of() has no source")
        return
    covered = set(re.findall(r"`([a-z_]+)`", m.group(1)))
    missing = sorted(REGISTRY["region"] - covered)
    if missing:
        rep.fail(2, "docs/10_systems/WORLD_MAP.md", 1,
                 "§3 region->island table omits region slug(s): %s" % ", ".join(missing))
    extra = sorted(covered - REGISTRY["region"])
    if extra:
        rep.fail(2, "docs/10_systems/WORLD_MAP.md", 1,
                 "§3 region->island table names unknown region slug(s): %s" % ", ".join(extra))


# A registry table row that declares a numeric ID range and an authored count, e.g.
#   | Accessories, arc 1 (cape/ring/amulet) | `0141`–`0176` | 16 |
# The two trailing cells are the machine-readable part; the leading prose is not.
_REG_ROW = re.compile(r"^\|.*\|\s*`0*(\d+)`\s*[–-]\s*`0*(\d+)`\s*\|\s*(\d+)\s*\|\s*$")
# The section heading that names the ID family those rows belong to, e.g.
#   ## Items — `item_equip_0001`–`0500`
_REG_HEAD = re.compile(r"^#+\s.*?`([a-z_]+)_\d+`")


def check_registry_counts(rep, defined):
    """docs/ID_REGISTRY.md's `Authored` column vs. the IDs actually on disk.

    §4 checked that an authored ID falls INSIDE its declared range. Nothing checked the
    other direction — that a range marked `Authored: 72` contains 72 files. So the registry
    could claim 84 equip IDs (`0401`-`0484`) that do not exist, under a column headed
    Authored, and every gate in the repo stayed green. This is the one machine-readable
    count in the tree and the one that decides whether content exists; prose counts
    elsewhere are a doc fix, not a check.
    """
    path = os.path.join(REPO, "docs", "ID_REGISTRY.md")
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    prefix = None
    for n, line in enumerate(lines, 1):
        head = _REG_HEAD.match(line)
        if head:
            prefix = head.group(1)
        row = _REG_ROW.match(line)
        if not (row and prefix):
            continue
        lo, hi, claimed = int(row.group(1)), int(row.group(2)), int(row.group(3))
        found = 0
        for idv in defined:
            if not idv.startswith(prefix + "_"):
                continue
            num = parse_id_num(idv)
            if num is not None and lo <= num <= hi:
                found += 1
        if found != claimed:
            rep.fail(4, "docs/ID_REGISTRY.md", n,
                     "%s %d-%d: registry claims %d authored, found %d on disk"
                     % (prefix, lo, hi, claimed, found))


def _near_synonym(a, b):
    """True for tag pairs that differ only cosmetically (amb_wind vs amb_windy).

    Catches the drift 15_maps_system/MAPS_SYSTEM.md worried about — a second tag minted for
    a sound that already has one — without needing a catalog file anyone has to maintain.
    Prefix-with-short-suffix, or a one-character edit, on tags of the same family.
    """
    if a == b:
        return False
    lo, hi = (a, b) if len(a) <= len(b) else (b, a)
    if hi.startswith(lo) and len(hi) - len(lo) <= 2:
        return True
    if len(a) != len(b):
        return False
    return sum(1 for x, y in zip(a, b) if x != y) == 1


def check_map_art_tags(rep, maps):
    """One tileset per biome, and no near-synonym bgm/ambience tags.

    15_maps_system/MAP_LAYERS.md fixes one tileset per biome; MAPS_SYSTEM.md gives the tag
    catalog to 40_assets/. Both were rules with nothing enforcing them.
    """
    by_biome = {}
    for mid, (path, data) in sorted(maps.items()):
        biome, tileset = data.get("biome"), data.get("tileset")
        if not (isinstance(biome, str) and isinstance(tileset, str)):
            continue
        first = by_biome.setdefault(biome, (tileset, path))
        if first[0] != tileset:
            rep.fail(3, path, 1,
                     "biome '%s' uses tileset '%s' here but '%s' in %s — "
                     "MAP_LAYERS.md fixes one tileset per biome"
                     % (biome, tileset, first[0], first[1]))
    tags = {}
    for mid, (path, data) in sorted(maps.items()):
        for field in ("bgm", "ambience"):
            v = data.get(field)
            if isinstance(v, str):
                tags.setdefault(field, {}).setdefault(v, path)
    for field, seen in tags.items():
        names = sorted(seen)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                if _near_synonym(a, b):
                    rep.fail(3, seen[b], 1,
                             "%s tag '%s' is a near-synonym of '%s' (%s) — one tag per cue"
                             % (field, b, a, seen[a]))


def main(argv):
    scope = None
    entry = "map_001"
    allow_missing = False
    paths = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--scope":
            i += 1
            m = re.match(r"(\d+)-(\d+)$", argv[i])
            if not m:
                print("bad --scope (use A-B)")
                return 2
            scope = (int(m.group(1)), int(m.group(2)))
        elif a == "--entry":
            i += 1
            entry = argv[i]
        elif a == "--allow-missing":
            allow_missing = True
        elif a.startswith("--"):
            print("unknown flag %s" % a)
            return 2
        else:
            paths.append(a)
        i += 1

    if not paths:
        scan_paths = [os.path.join(REPO, "docs"),
                      os.path.join(REPO, "tools"),   # generators emit player-facing text too
                      os.path.join(REPO, "memory"),  # live-state memory every session reads
                      os.path.join(REPO, "CLAUDE.md"),
                      os.path.join(REPO, "README.md")]
    else:
        scan_paths = [p if os.path.isabs(p) else os.path.join(os.getcwd(), p) for p in paths]

    rep = Report()

    # §1 over all text files in scan set.
    scan_banned(rep, list(iter_files(scan_paths)))

    # Content files: yaml with a resolvable known schema front-matter key.
    content = []  # (path, data, raw_lines)
    for f in iter_files(scan_paths, exts={"yaml", "yml"}):
        # A file that does not parse, is not a mapping, or names no registered schema was
        # silently dropped here: never validated, never counted, never NAMED. 0 failures on a
        # file nobody checked is indistinguishable from success, and the only symptom was some
        # *other* file failing to resolve a reference into it. Absent must not read as pass.
        try:
            with open(f, "r", encoding="utf-8") as fh:
                text = fh.read()
            data = load_yaml(text)
        except Exception as e:
            rep.fail(3, rel(f), 0, "unparseable: %s: %s" % (type(e).__name__, e))
            continue
        if not isinstance(data, dict):
            rep.fail(3, rel(f), 0, "not a YAML mapping (got %s)" % type(data).__name__)
            continue
        sch = data.get("schema")
        if sch not in SCHEMA_BY_PATH:
            if rel(f) in SCHEMALESS_OK:
                continue
            rep.fail(3, rel(f), find_line(text.split("\n"), "schema"),
                     "schema %r has no validator; file NOT checked%s" % (
                         sch, " (known schema, deliberately unregistered)"
                         if sch in KNOWN_SCHEMA_FILES else
                         " — missing 'schema:' key?" if sch is None else " — typo?"))
            continue
        content.append((f, data, text.split("\n")))

    # Build defined-ID universe (§2/§4).
    defined = {}  # id -> path (first)
    for path, data, _ in content:
        kind = SCHEMA_BY_PATH[data["schema"]]
        ids = []
        if kind == "item":
            for row in data.get("items") or []:
                if isinstance(row, dict) and isinstance(row.get("id"), str):
                    ids.append(row["id"])
        elif kind == "drop_table" and "pools" in data:
            for pool in data.get("pools") or []:
                if isinstance(pool, dict) and isinstance(pool.get("id"), str):
                    ids.append(pool["id"])
        else:
            if isinstance(data.get("id"), str):
                ids.append(data["id"])
        for idv in ids:
            if idv in defined:
                rep.fail(4, rel(path), 0, "duplicate id '%s' (also in %s)" % (idv, rel(defined[idv])))
            else:
                defined[idv] = path

    # Per-file §3/§4/§6 validation.
    maps = {}
    for path, data, raw in content:
        kind = SCHEMA_BY_PATH[data["schema"]]
        rln = find_line(raw, "id") or 1
        rp = rel(path)
        # §3 front-matter + schema resolution
        sch = data["schema"]
        if not os.path.exists(os.path.join(REPO, "docs", sch)):
            rep.fail(3, rp, find_line(raw, "schema") or rln, "schema '%s' does not resolve" % sch)
        if "references" not in data:
            rep.fail(3, rp, rln, "missing front-matter 'references'")
        # §3 required fields
        for f in REQUIRED[kind]:
            if f not in data:
                rep.fail(3, rp, rln, "missing required field '%s'" % f)
        if kind == "drop_table" and "pools" not in data and "owner" not in data:
            rep.fail(3, rp, rln, "drop table must carry 'owner'+'rows' or 'pools'")
        # §3 unknown top-level fields
        for k in data:
            if k not in ALLOWED[kind]:
                rep.fail(3, rp, rln, "unknown top-level field '%s'" % k)
        # §7 flavor-length lint (warn-only by design)
        check_flavor_length(rep, rp, rln, data)
        # §4 id format/range (row ids handled inside item validator)
        if kind != "item":
            check_id(rep, rp, rln, data.get("id"))
        # schema-specific
        VALIDATORS[kind](rep, rp, rln, data)
        if kind == "map" and isinstance(data.get("id"), str):
            maps[data["id"]] = (path, data)

    # §2 referential integrity.
    for path, data, raw in content:
        rp = rel(path)
        rln = find_line(raw, "id") or 1
        refs = set()
        # walk everything except the doc-name 'references' list and 'schema'.
        scan = {k: v for k, v in data.items() if k not in ("references", "schema")}
        for s in walk_strings(scan):
            for m in REF_RE.finditer(s):
                refs.add(m.group(1))
        for r in sorted(refs):
            if r not in defined:
                if allow_missing:
                    rep.warn(2, rp, rln, "reference '%s' unresolved (allow-missing)" % r)
                else:
                    rep.fail(2, rp, rln, "reference '%s' does not resolve to a content file" % r)

    # §5 world-graph.
    if maps:
        check_world_graph(rep, maps, entry, scope, allow_missing, whole_tree=not paths)
        check_map_art_tags(rep, maps)
    if not paths:
        # whole-tree only: a scoped batch run must not fail on a doc it did not touch
        check_region_island_table(rep)
        if scope is None:
            # ...and a --scope run's `defined` is a partial universe, so every range
            # outside the batch would read as 0 authored.
            check_registry_counts(rep, defined)

    rep.render()
    return 1 if rep.has_fail() else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
