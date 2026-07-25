#!/usr/bin/env python3
"""Known-bad fixtures for tools/validate.py.

Why this exists: every check below was, at some point, asserted by a doc and absent from
the code — `dead_end` "honored" per tools/README.md, the animation matrix "enforced" per
ANIMATION_STATES.md §5, the unknown-field gate "enforcing" the icon ruling per
VALIDATION.md §77. A check that silently does nothing passes code review and passes a
clean run; only a fixture that expects it to fire catches it.

Each test feeds a deliberately-broken structure to a validator and asserts it complains.
No framework: plain asserts, run with `python3 tools/test_validate.py`.
"""
import contextlib
import io
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate as V  # noqa: E402


def run(fn, data, kind_args=()):
    """Run one validator over `data`; return the list of FAIL messages."""
    rep = V.Report()
    fn(rep, "fixture.yaml", 1, data, *kind_args)
    return [i[4] for i in rep.items if i[1] == "FAIL"]


def fires(msgs, needle):
    return any(needle in m for m in msgs)


# --- §3 item rows: unknown fields, and the icon ruling -----------------------------
def test_item_row_unknown_field():
    base = {"id": "item_use_0099", "name": "X", "category": "use", "rarity": "common",
            "req_level": 1, "price": {"buy": 1, "sell": 1}, "effects": [],
            "use_cooldown": 1.0, "stack": 1}
    assert not fires(run(V.validate_item, {"items": [dict(base)]}), "unknown field"), \
        "a well-formed use row must pass"

    stored_icon = dict(base, icon="ui_icon_item_HAND_STORED")
    msgs = run(V.validate_item, {"items": [stored_icon]})
    assert fires(msgs, "unknown field 'icon'"), msgs
    assert fires(msgs, "derived, never stored"), "the icon message should say why"

    typo = dict(base, stacks=1)          # `stacks` for `stack`: silent no-op at .tres time
    assert fires(run(V.validate_item, {"items": [typo]}), "unknown field 'stacks'")


# --- §3 shield_class: enum-checked, and only ever on slot `shield` (ITEMS.md §2.3) -
def test_shield_class():
    def eq(**kw):
        d = {"id": "item_equip_0177", "name": "X", "category": "equip", "rarity": "uncommon",
             "req_level": 1, "price": {"buy": 1, "sell": 1}, "slot": "shield", "tier": 1,
             "stats": {}, "enhance_max": 9}
        d.update(kw)
        return {"items": [d]}

    assert not run(V.validate_item, eq(shield_class="buckler")), "buckler on a shield must pass"
    assert not run(V.validate_item, eq(shield_class="tower")), "tower on a shield must pass"
    assert not fires(run(V.validate_item, eq()), "unknown field"), \
        "shield_class is optional — omitting it must not trip the allowlist"
    assert fires(run(V.validate_item, eq(shield_class="kite")), "shield_class"), \
        "an off-registry class must fail the enum"
    # the whole point of the field is that `tower` is bulwark-only armor; putting it on a
    # non-shield slot would smuggle a class lock onto class-agnostic gear.
    assert fires(run(V.validate_item, eq(slot="body", shield_class="tower")),
                 "only valid on slot 'shield'")


# --- §6 animation-state floor per entity class ------------------------------------
def _mob(**kw):
    d = {"id": "mob_001", "tier": "normal", "ai_profile": "territorial_guard",
         "animation_states": ["idle", "walk", "attack", "hit", "die"],
         "weak_to": [], "resists": [], "immune_to": []}
    d.update(kw)
    return d


def test_animation_state_floor():
    assert not run(V.validate_monster, _mob()), "a complete normal mob must pass"

    # a boss declaring only [idle, telegraph] used to pass: die/spawn/phase_shift missing
    msgs = run(V.validate_monster, _mob(
        tier="boss", ai_profile="boss_scripted",
        phases=[{"base_profile": "territorial_guard"}],
        abilities=[{"id": "a", "targeting": "melee_arc"}],
        animation_states=["idle", "telegraph"]))
    for needed in ("die", "spawn", "phase_shift", "hit"):
        assert fires(msgs, needed), (needed, msgs)

    # kamikaze_burster is the documented normal-tier telegraph exception (§5.2)
    assert fires(run(V.validate_monster, _mob(ai_profile="kamikaze_burster")), "telegraph")

    # an immobile profile legitimately has no `walk`, and must not be forced to declare one
    assert not fires(run(V.validate_monster, _mob(
        ai_profile="stationary_turret",
        animation_states=["idle", "attack", "hit", "die"])), "walk")

    # `cast` satisfies the offensive-clip rule in place of `attack` (caster profiles)
    assert not fires(run(V.validate_monster, _mob(
        animation_states=["idle", "walk", "cast", "hit", "die"])), "offensive clip")
    assert fires(run(V.validate_monster, _mob(
        animation_states=["idle", "walk", "hit", "die"])), "offensive clip")


# --- §3 monster.schema rule 3 (marked "hard"): affinity sets are disjoint ----------
def test_element_affinity_disjoint():
    msgs = run(V.validate_monster, _mob(weak_to=["frost"], resists=["frost"],
                                        immune_to=["frost"]))
    assert fires(msgs, "weak_to and resists"), msgs
    assert fires(msgs, "immune_to"), msgs
    assert not fires(run(V.validate_monster, _mob(weak_to=["frost"], resists=["ember"])),
                     "appear in both")


# --- §6 skill animation naming: <skill_id>_cast, actives only ---------------------
def _skill(**kw):
    d = {"id": "skill_bulwark_001", "kind": "active", "animation": "skill_bulwark_001_cast"}
    d.update(kw)
    return d


def test_skill_animation_naming():
    assert not run(V.validate_skill, _skill())
    assert fires(run(V.validate_skill, _skill(animation="wrong_name")), "must be")
    assert fires(run(V.validate_skill, _skill(kind="passive")), "must not carry")
    assert fires(run(V.validate_skill, _skill(animation=None)), "requires an animation")


# --- §4 ID ranges: registry-reserved IDs accepted, out-of-block rejected -----------
def test_id_ranges():
    def bad(idv):
        rep = V.Report()
        V.check_id(rep, "fixture.yaml", 1, idv)
        return [i[4] for i in rep.items if i[1] == "FAIL"]

    assert not bad("quest_133"), "ID_REGISTRY reserves quest_133-134; must not be blocked"
    # The ironfist advancement family (1st/2nd/3rd rites) extended the quest cap 134 -> 139.
    assert not bad("quest_139"), "ID_REGISTRY reserves quest_135-139; must not be blocked"
    assert bad("quest_140"), "past the registry cap must still fail"
    # ironfist is the fifth job line; its skill block runs 001-080 like every other line.
    assert not bad("skill_ironfist_020")
    assert not bad("skill_ironfist_080"), "the per-line skill block extends to 080"
    assert bad("skill_ironfist_081"), "past the per-line skill block must fail"
    # The six new weapon ladders + the tower shield ladder extended item_equip 0400 -> 0500.
    assert not bad("item_equip_0484"), "ID_REGISTRY reserves 0401-0484; must not be blocked"
    assert bad("item_equip_0501"), "outside the equip block must fail"
    assert not bad("npc_121"), "npc_121 is the ironfist instructor (registry extension)"
    assert bad("npc_122"), "past the npc cap must still fail"
    assert not bad("item_cosmetic_0080")
    assert bad("item_cosmetic_9999"), "outside the cosmetic block must fail"
    assert not bad("style_hair_40")
    assert bad("style_hair_99"), "outside the style_hair block must fail"
    assert not bad("style_haircolor_09"), "longer prefix must win over style_hair"
    assert not bad("season_050")
    assert bad("season_051")
    # ID validation used to be anchored only at the ends, so the middle was free: these
    # reached wiki_gen's HTML attributes and filesystem paths verbatim.
    assert bad("item_equip_0001'><script>alert(1)</script><b x='0001"), "XSS payload"
    assert bad('mob_002" onmouseover="alert(1)" data-x="002'), "attribute break"
    # id_category() returns None for this, so it must be rejected BEFORE that lookup
    assert bad("../../../../../ESCAPED_THE_WIKI"), "path traversal"
    assert not bad("drop_raid_bonus_undervault"), \
        "a legal non-numeric id must survive the charset gate"


# --- §5 dead_end reconciliation (map.schema rule 3) -------------------------------
def test_dead_end_reconciliation():
    def graph(maps):
        rep = V.Report()
        present = {m: ("docs/50_content/maps/%s.yaml" % m, d) for m, d in maps.items()}
        V.check_world_graph(rep, present, "map_001", None)
        return [i[4] for i in rep.items if i[1] == "FAIL"]

    def mp(*portals):
        return {"spawn_points": [{"id": "main"}], "portals": list(portals)}

    def door(pid, tgt, dead=None):
        p = {"id": pid, "kind": "door", "target_map": tgt, "target_spawn": "main"}
        if dead is not None:
            p["dead_end"] = dead
        return p

    # paired both ways, neither flagged: clean
    assert not graph({"map_001": mp(door("a", "map_002")),
                      "map_002": mp(door("b", "map_001"))})
    # one-way and NOT declared -> fail
    assert fires(graph({"map_001": mp(door("a", "map_002")), "map_002": mp()}),
                 "must set dead_end: true")
    # one-way and declared -> clean
    assert not graph({"map_001": mp(door("a", "map_002", True)), "map_002": mp()})
    # paired but declared dead_end -> fail
    assert fires(graph({"map_001": mp(door("a", "map_002", True)),
                        "map_002": mp(door("b", "map_001"))}), "paired but sets dead_end")

    # transport kinds warn rather than fail: pairing is a network property, not a portal one
    coach = {"id": "c", "kind": "coach", "target_map": "map_002", "target_spawn": "main"}
    assert not graph({"map_001": mp(coach), "map_002": mp()}), \
        "coach/longship asymmetry must warn, never fail"


# --- §5 open_condition coverage (map.schema rule 3) -------------------------------
def test_open_condition_gates():
    def graph(maps):
        rep = V.Report()
        present = {m: ("docs/50_content/maps/%s.yaml" % m, d) for m, d in maps.items()}
        V.check_world_graph(rep, present, "map_001", None)
        return [i[4] for i in rep.items if i[1] == "FAIL"]

    def mp(*portals, **kw):
        return dict({"spawn_points": [{"id": "main"}], "portals": list(portals)}, **kw)

    def door(pid, tgt, cond=None, dead=True):
        p = {"id": pid, "kind": "door", "target_map": tgt, "target_spawn": "main",
             "dead_end": dead}
        if cond:
            p["open_condition"] = cond
        return p

    # a bonus-room door with no gate is the solo-farm hole: must fail. The bonus room is
    # DERIVED (a `secret` map whose every inbound edge starts in a finale arena), not a
    # hardcoded map-number range, so a new raid stage at a different number cannot escape.
    world = {"map_001": mp(door("a", "map_042", dead=False)),
             "map_042": mp(door("b", "map_001", dead=False), door("c", "map_325")),
             "map_325": mp(map_type="secret")}
    assert fires(graph(world), "needs open_condition: raid_finale_cleared")

    # map_type is load-bearing in that derivation: a finale arena's ordinary return edge
    # into its dungeon also has finale-only inbound, and must NOT demand the raid gate.
    ordinary = dict(world)
    ordinary["map_325"] = mp(map_type="dungeon")
    assert not graph(ordinary), graph(ordinary)

    # ...and with the right gate, clean
    world["map_042"] = mp(door("b", "map_001", dead=False),
                          door("c", "map_325", "raid_finale_cleared"))
    assert not graph(world)

    # the WRONG gate is still a failure — presence is not enough
    world["map_042"] = mp(door("b", "map_001", dead=False),
                          door("c", "map_325", "party_raid_entry"))
    assert fires(graph(world), "needs open_condition: raid_finale_cleared")

    # a side-room reachable only from inside the chain is instance-internal: returning
    # into a stage map from it needs no gate (map_323, the Last Hoard, is the real case)
    inner = {"map_001": mp(door("h", "map_038", "party_raid_entry")),
             "map_038": mp(door("s", "map_323", dead=False)),
             "map_323": mp(door("back", "map_038", dead=False))}
    assert not graph(inner), graph(inner)


# --- §3 unknown-field gate on NESTED rows (map.schema / monster.schema sub-fields) ---
def test_nested_row_unknown_field():
    """A one-character typo in a portal was a silent no-op: `level_gates: 70` for
    `level_gate: 70` opens arc-2 to a Lv 1 character with a green build."""
    def mapf(**kw):
        return run(V.validate_map, dict({"id": "map_318"}, **kw))

    gate = {"id": "p", "kind": "door", "target_map": "map_319",
            "target_spawn": "main", "level_gate": 70}
    assert not fires(mapf(portals=[gate]), "unknown field"), "the real shape must pass"
    assert fires(mapf(portals=[dict(gate, level_gates=70)]),
                 "portal: unknown field 'level_gates'")
    assert fires(mapf(portals=[dict(gate, totally_bogus_key=True)]),
                 "portal: unknown field 'totally_bogus_key'")

    it = {"type": "sign", "id": "s", "at_tile": [1, 2], "params": {}}
    assert not fires(mapf(interactables=[it]), "unknown field")
    assert fires(mapf(interactables=[dict(it, at_tiles=[1, 2])]),
                 "interactable: unknown field 'at_tiles'")

    z = {"id": "z", "rect_tiles": {"x": 0, "y": 0, "w": 4, "h": 4},
         "mobs": [{"mob": "mob_001", "count": 3}], "max_concurrent": 6}
    assert not fires(mapf(spawn_zones=[z]), "unknown field")
    assert fires(mapf(spawn_zones=[dict(z, respawn_overide=5)]),
                 "spawn_zone: unknown field 'respawn_overide'")
    assert fires(mapf(spawn_zones=[dict(z, mobs=[{"mob": "mob_001", "counts": 3}])]),
                 "spawn_zone.mobs: unknown field 'counts'")

    ab = {"id": "a", "name": "A", "targeting": "melee_arc", "cooldown": 3.0,
          "telegraph_s": 0.8, "effects": []}
    assert not fires(run(V.validate_monster, _mob(tier="elite", abilities=[ab])),
                     "unknown field")
    assert fires(run(V.validate_monster,
                     _mob(tier="elite", abilities=[dict(ab, telegraph=0.8)])),
                 "abilities: unknown field 'telegraph'")


# --- §4 ID_REGISTRY.md's Authored column vs. what is on disk ----------------------
def test_registry_count_pass():
    """§4 checked that an authored ID falls inside its range, never that a range marked
    `Authored: 72` contains 72 files. The tree ships 84 equip IDs that do not exist."""
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "docs"))
        with open(os.path.join(tmp, "docs", "ID_REGISTRY.md"), "w") as fh:
            fh.write("## Items - `item_equip_0001`-`0500`\n\n"
                     "| Sub-block | Range | Authored |\n|---|---|---|\n"
                     "| Real | `0001`-`0002` | 2 |\n"
                     "| Phantom | `0401`-`0484` | 84 |\n")
        old, V.REPO = V.REPO, tmp
        try:
            rep = V.Report()
            V.check_registry_counts(rep, {"item_equip_0001": "a", "item_equip_0002": "b"})
            msgs = [i[4] for i in rep.items if i[1] == "FAIL"]
        finally:
            V.REPO = old
    assert len(msgs) == 1, ("a matching range must stay silent", msgs)
    # the direction has to be in the message: "claims N, found M", not just "mismatch"
    assert fires(msgs, "registry claims 84 authored, found 0 on disk"), msgs


def test_map_art_tags():
    """One tileset per biome, and no near-synonym bgm/ambience tags.

    Both were rules with nothing enforcing them (MAP_LAYERS.md, MAPS_SYSTEM.md).
    """
    def art(maps):
        rep = V.Report()
        V.check_map_art_tags(rep, maps)
        return [i[4] for i in rep.items if i[1] == "FAIL"]

    ok = {"map_001": ("a.yaml", {"biome": "ember", "tileset": "ts_ember",
                                 "bgm": "bgm_forge", "ambience": "amb_wind"}),
          "map_002": ("b.yaml", {"biome": "ember", "tileset": "ts_ember",
                                 "bgm": "bgm_forge", "ambience": "amb_cave"})}
    assert not art(ok), art(ok)

    split = dict(ok)
    split["map_002"] = ("b.yaml", {"biome": "ember", "tileset": "ts_other",
                                   "bgm": "bgm_forge", "ambience": "amb_cave"})
    assert fires(art(split), "MAP_LAYERS.md fixes one tileset per biome")

    synonym = dict(ok)
    synonym["map_002"] = ("b.yaml", {"biome": "ember", "tileset": "ts_ember",
                                     "bgm": "bgm_forge", "ambience": "amb_windy"})
    assert fires(art(synonym), "near-synonym")

    # a genuinely different cue in the same family is not a near-synonym
    distinct = dict(ok)
    distinct["map_002"] = ("b.yaml", {"biome": "ember", "tileset": "ts_ember",
                                      "bgm": "bgm_forge", "ambience": "amb_surf"})
    assert not art(distinct), art(distinct)


def test_flavor_length():
    """The 2-sentence house cap warns; it must not fail, and must not miscount."""
    def prose(data):
        rep = V.Report()
        V.check_flavor_length(rep, "fixture.yaml", 1, data)
        return rep.items

    assert not prose({"flavor": "Cold to the touch. Good."})
    three = prose({"flavor": "One. Two. Three."})
    assert three and all(i[1] == "WARN" for i in three), three
    assert fires([i[4] for i in three], "runs 3 sentences")

    # abbreviations and initials must not read as sentence ends
    assert not prose({"flavor": "Mr. Bram keeps the kiln. Always has."})

    # nested dialog and quest fields are covered too
    assert fires([i[4] for i in prose({"dialog": {"idle": "A. B. C."}})], "dialog.idle")
    assert fires([i[4] for i in prose({"complete_text": "A. B. C."})], "complete_text")


# --- main() intake: a file the validator could not check must FAIL, not vanish ----
# Every fixture above calls a validate_* function directly. main()'s intake loop is where
# the silent skips lived: an unparseable file, a non-mapping, or one naming no registered
# schema never entered content[], so it was never validated, never counted and never NAMED
# — 0 failures on a file nobody read. One fixture here would have caught four defects.
def _main_on(name, text):
    """Run main() over a scratch tree holding one file; return (exit_code, output)."""
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, name), "w", encoding="utf-8") as fh:
            fh.write(text)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = V.main([tmp])
        return code, buf.getvalue()


# The smallest file that legitimately passes the whole intake path — the control that
# proves these fixtures test a discriminating gate rather than an always-red one.
GOOD = ("id: drop_pools\nschema: 20_schemas/drop_table.schema.md\n"
        "references: []\npools: []\n")


def test_main_intake_reports_files_it_could_not_check():
    code, out = _main_on("pools.yaml", GOOD)
    assert code == 0, ("a well-formed file must still pass", out)

    code, out = _main_on("mob_999.yaml", "a: [1, 2\n  b: {{{\n")
    assert code == 1, ("unparseable must fail the build", out)
    # naming the file matters as much as the exit code: the old failure mode was failing
    # loudly about the *innocent* file that referenced this one.
    assert "mob_999.yaml" in out, ("must name the broken file", out)
    assert "unparseable" in out, out

    code, out = _main_on("noschema.yaml", "id: drop_pools\nreferences: []\n")
    assert code == 1, ("a missing schema: key must fail", out)
    assert "noschema.yaml" in out and "NOT checked" in out, out

    code, out = _main_on("typo.yaml", "id: drop_pools\n"
                         "schema: 20_schemas/drop_taybel.schema.md\nreferences: []\n")
    assert code == 1, ("a typo'd schema: value must fail", out)
    assert "typo.yaml" in out and "NOT checked" in out, out

    code, out = _main_on("seq.yaml", "- a\n- b\n")
    assert code == 1, ("a non-mapping must fail", out)
    assert "seq.yaml" in out and "not a YAML mapping" in out, out


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
    print("validate selftest ok (%d fixtures)" % len(tests))
    return 0


if __name__ == "__main__":
    sys.exit(main())
