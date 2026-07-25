#!/usr/bin/env python3
"""Harvest every `## Open Questions` bullet in the doc tree into one triaged index.

Why this exists: CLAUDE.md Law 4 ("flag, don't guess") means every wave adds Open
Questions to owner docs. They accrue correctly but they accrue *flat* — 500+ bullets
spread over ~90 files read as one undifferentiated pile, so nobody can answer "what
actually blocks the coding pass?" without re-reading the tree.

This emits docs/OPEN_QUESTIONS_INDEX.md: every live bullet, grouped by owner doc, each
tagged with a bucket. Buckets are guessed mechanically (see BUCKETS) and can be
overridden per-bullet via OVERRIDES — the guess is a sorting aid, the override list is
the reviewed truth.

It lives at the docs root next to VALIDATION.md / ID_REGISTRY.md. The harvest covers the
living docs only: anything .gitignore excludes is filtered out, so a locally-kept
docs/wave_reports/ never leaks into this tracked index — its questions are history, not
backlog.

Run: python3 tools/oq_index.py     (rewrites the report, prints a summary)
"""

import glob
import os
import re
import subprocess
import sys

REPORT = "docs/OPEN_QUESTIONS_INDEX.md"

# Bucket -> (ordered regex probes). First bucket whose probe matches wins, so the
# list order below IS the precedence: blocking buckets are tested before soft ones.
BUCKETS = [
    ("FUTURE-ARC", r"future arc|beyond Lv ?(8[1-9]|9\d|[12]\d\d)|Lv ?80\+|3rd[- ]tier|third tier|past the authored|to the 300 cap|later arc"),
    ("BLOCKS-ART", r"\bart\b|sprite|palette|PixelLab|atlas|spritesheet|portrait|tileset|parallax|animation frame|ART_BIBLE|UI_ART"),
    ("BLOCKS-CODE", r"before (any |the )?coding pass|coding pass|implementer|engine|Godot|runtime|server-side|client/server|authorit|net(work|code)|schema field|resource class"),
    ("BLOCKS-CONTENT", r"before .{0,30}author|authoring|content pass|Phase D|per-region|region batch|minted|content batch"),
    # `tune` is anchored: an unanchored `tune` also matched `fortune` and `attunement`,
    # filing core-stat balance questions (the dirk/fortune double-dip, raised in three
    # docs) under a bucket labelled "Never blocking".
    ("TUNE", r"first[- ]pass|placeholder|provisional|\bretune\b|\btune\b|balance|playtest|from playtesting|numbers? (here|are)"),
]
# Not "OPEN-DESIGN": membership here means only that no probe matched. Calling that
# "a real design decision nobody has made yet" made 269 unreviewed bullets read as a
# triaged category, and a live content bug (map_325's level_band) hid in it.
DEFAULT_BUCKET = "UNTRIAGED"

# Reviewed overrides: substring of the bullet -> bucket. Mechanical guessing is a
# keyword match and gets the load-bearing ones wrong often enough to matter; these
# are the ones a human/agent has actually read and placed.
OVERRIDES = {
    "Drowned Kingdom": "OPEN-DESIGN",       # matched "engine-city"; it's lore, not code
    "tone of the intro": "OPEN-DESIGN",
    # Both matched TUNE on "first-pass"/"numbers are" but are missing *rules*, not
    # numbers to retune — a party can lose a 25-minute run to the first one.
    "Nothing gates finale-arena entry": "BLOCKS-CODE",
    "`use_cooldown` has no owning pacing doc": "BLOCKS-CODE",
}

# Reviewed: the handful of live questions that genuinely gate the coding
# pass, as opposed to the ~500 that are deferrals, retunes, or future-arc notes. This
# is the list to answer first; everything else can wait for its own wave.
HEADLINE = [
    ("`10_systems/social/RAID.md`",
     "The five raid **signature mechanics** (haul/beat/thaw/orbit/tide) mostly cannot be "
     "expressed by the current interactable set. The doc's own entry works this out in "
     "detail and concludes only the **orbit** is buildable today (it is `moving_platforms`, "
     "an existing map field). Either scope the signature table down to what exists, or take "
     "scoped additions through MAP_INTERACTABLES / SPAWN / STATUS_EFFECTS / AI_BEHAVIOR. "
     "**Blocks authoring four of five raids' stage content.**"),
    ("`15_maps_system/MAP_INTERACTABLES.md`",
     "Portals have **no state/flag condition**, only `level_gate`. So RAID §8's \"bonus rooms "
     "ship unreachable\", the herald door on `map_037`, and every \"stage exit locked until the "
     "objective completes\" live in YAML comments that neither the validator nor the runtime "
     "can read. One optional `open_condition` param closes all three."),
    ("`70_integrations/TELEMETRY_ANALYTICS.md`",
     "Operational telemetry (APM) is **unowned**, and both AUTONOMOUS_MAINTENANCE §2's "
     "budget-breach triggers and ROLE_BACKEND_ENGINEER depend on it. Schedule early in the "
     "backend coding pass."),
    ("`10_systems/PERSISTENCE.md`",
     "`save_version`'s **migration framework** (§8) has no implementation and is deferred to "
     "the coding pass — but every save written before it exists is a save that has to be "
     "migrated by it."),
]

# A bullet leaves the live backlog ONLY when its owner doc says so explicitly, at the
# START of the bullet: `- ~~struck~~` or `- **Resolved (date):** …`. VALIDATION.md §7
# is the law here — "an entry may only be dropped by resolving it in the owning doc".
# This was previously a bare `\bresolved\b` substring over the first 220 chars,
# which silently deleted 82 bullets, 24 of them carrying unresolved residue ("…flagged
# in both stubs, not resolved") — including one half each of two live circular
# deferrals, which is why those cycles were invisible from the index.
RESOLVED = re.compile(r"^[-*]\s+(?:~~|\*{0,2}resolved\b)", re.I)


def bucket_for(text):
    for frag, b in OVERRIDES.items():
        if frag in text:
            return b
    for name, probe in BUCKETS:
        if re.search(probe, text, re.I):
            return name
    return DEFAULT_BUCKET


def bullets(section):
    """Split an Open Questions section into top-level bullets (continuation lines kept)."""
    return re.findall(r"^[-*] .*(?:\n(?![-*] |#).*)*", section, re.M)


def drop_gitignored(root, paths):
    """Filter out anything .gitignore excludes.

    The glob walks the filesystem, so a gitignored directory that exists locally
    (docs/wave_reports/, restored for reference) would otherwise be harvested into
    this tracked index. Ask git rather than restating .gitignore here (Law 2).
    Fails open: no git, no filtering.
    """
    if not paths:
        return paths
    rels = [os.path.relpath(p, root) for p in paths]
    try:
        r = subprocess.run(["git", "-C", root, "check-ignore", "--stdin"],
                           input="\n".join(rels), capture_output=True, text=True)
    except (OSError, subprocess.SubprocessError):
        return paths
    if r.returncode not in (0, 1):
        return paths
    ignored = set(r.stdout.split("\n")) - {""}
    return [p for p, rl in zip(paths, rels) if rl not in ignored]

def harvest(root=".", dropped=None):
    """Collect live Open-Questions bullets. `dropped`, if given, is appended with
    (path, text) for every bullet excluded as resolved, so deletions are auditable
    rather than silent."""
    out = []
    files = sorted(glob.glob(os.path.join(root, "docs/**/*.md"), recursive=True))
    files += [os.path.join(root, f) for f in ("CLAUDE.md", "README.md")]
    files = drop_gitignored(root, files)
    for path in files:
        rel = os.path.relpath(path, root)
        if not os.path.exists(path) or rel == REPORT:
            continue
        text = open(path, encoding="utf-8").read()
        m = re.search(r"^## Open Questions\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
        if not m:
            continue
        for b in bullets(m.group(1)):
            flat = " ".join(b.split())
            if RESOLVED.search(flat):
                # already answered; kept in the doc for history, not backlog
                if dropped is not None:
                    dropped.append((rel, flat))
                continue
            out.append((rel, bucket_for(flat), flat))
    return out


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dropped = []
    rows = harvest(root, dropped)
    # "OPEN-DESIGN" is no longer the default but is still reachable via OVERRIDES, so it
    # must stay in `order` — a bucket missing here is silently dropped from the output.
    order = [n for n, _ in BUCKETS] + ["OPEN-DESIGN", DEFAULT_BUCKET]
    counts = {b: sum(1 for r in rows if r[1] == b) for b in order}

    lines = [
        "# OPEN_QUESTIONS_INDEX.md — triaged Open-Questions backlog",
        "",
        "**Generated by `tools/oq_index.py` — do not hand-edit.** Re-run after any wave that",
        "adds or answers Open Questions. Bullets already marked resolved or struck through are",
        "excluded; this file is the *live* backlog only.",
        "",
        f"Live open questions: **{len(rows)}** across **{len(set(r[0] for r in rows))}** owner docs.",
        "",
        "| Bucket | Count | Meaning |",
        "|---|---|---|",
        f"| `BLOCKS-CODE` | {counts['BLOCKS-CODE']} | A rule or number the coding pass needs before it can implement the system. |",
        f"| `BLOCKS-CONTENT` | {counts['BLOCKS-CONTENT']} | Needed before more content can be authored. |",
        f"| `BLOCKS-ART` | {counts['BLOCKS-ART']} | Needed before the PixelLab art pass. |",
        f"| `OPEN-DESIGN` | {counts.get('OPEN-DESIGN', 0)} | A real design decision nobody has made yet. |",
        f"| `UNTRIAGED` | {counts['UNTRIAGED']} | **No probe matched — nobody has read these.** Not a category; a to-do. |",
        f"| `TUNE` | {counts['TUNE']} | First-pass number, retune from playtest. Never blocking. |",
        f"| `FUTURE-ARC` | {counts['FUTURE-ARC']} | Beyond the authored Lv 1–82 arcs. Out of scope this run. |",
        "",
        "Buckets are a mechanical keyword guess refined by a reviewed override list in the script.",
        "A wrong bucket is a bug in `OVERRIDES`, not in the owner doc — fix it there and re-run.",
        "",
        "## Answer these first",
        "",
        "Bucket counts alone still read as a pile. These are the live questions that genuinely",
        "gate the coding pass — the rest of `BLOCKS-CODE` is mostly \"the coding pass will decide\"",
        "notes, which is a deferral, not a blocker. Curated in `HEADLINE` in the generator.",
        "",
    ]
    for owner, text in HEADLINE:
        lines += [f"- **{owner}** — {text}", ""]

    for b in order:
        sel = [r for r in rows if r[1] == b]
        if not sel:
            continue
        lines += [f"## {b} ({len(sel)})", ""]
        for doc in sorted(set(r[0] for r in sel)):
            lines.append(f"### `{doc}`")
            lines.append("")
            for _, _, txt in [r for r in sel if r[0] == doc]:
                lines.append(f"- {txt[2:] if txt.startswith('- ') else txt}")
            lines.append("")

    lines += [
        "## Open Questions",
        "",
        "- None. This file is generated; questions about the triage itself belong in the",
        "  owning doc, or as an `OVERRIDES` entry in `tools/oq_index.py`.",
        "",
    ]

    open(os.path.join(root, REPORT), "w", encoding="utf-8").write("\n".join(lines))
    print(f"{REPORT}: {len(rows)} live open questions")
    for b in order:
        print(f"  {b:16} {counts[b]}")
    # Audit the exclusions. VALIDATION.md §7 lets an entry leave the backlog only by being
    # resolved in its owner doc, so every drop is reported — a generator that loses backlog
    # quietly is worse than no generator.
    print(f"  {'(excluded)':16} {len(dropped)} bullets marked resolved/struck")
    if os.environ.get("OQ_SHOW_DROPPED"):
        for rel, txt in dropped:
            print(f"    {rel}: {txt[:100]}")
    return 0


def _selftest():
    """One runnable check: bucketing precedence + resolved-filtering both work."""
    assert bucket_for("This blocks the coding pass") == "BLOCKS-CODE"
    assert bucket_for("first-pass number, retune later") == "TUNE"
    assert bucket_for("reserved for a future arc") == "FUTURE-ARC"
    assert bucket_for("who decides the tone of the intro") == "OPEN-DESIGN"
    # precedence: FUTURE-ARC is tested before TUNE, so a bullet with both lands FUTURE-ARC
    assert bucket_for("first-pass, revisit in a future arc") == "FUTURE-ARC"
    # a probe must not fire on a substring of an unrelated word: `fortune` is a GLOSSARY
    # primary and its balance questions are not "never blocking" tuning notes
    assert bucket_for("the fortune cap and whether it nudges shards") == "UNTRIAGED"
    assert bucket_for("attunement consumable per element") == "UNTRIAGED"
    assert bucket_for("retune the tonic ladder") == "TUNE"
    # no-probe-match is UNTRIAGED, not a reviewed category
    assert bucket_for("whether the guild hall needs a second door") == "UNTRIAGED"
    # resolved-filtering: only an explicit marker at the START of the bullet drops it
    assert RESOLVED.search("- **Resolved (AB-003):** done")
    assert RESOLVED.search("- ~~struck through~~ superseded")
    assert not RESOLVED.search("- still unowned; flagged")
    assert not RESOLVED.search("- flagged in both stubs, not resolved.")
    assert not RESOLVED.search("- the counts have since moved again (resolved earlier)")
    two = bullets("- alpha line\n  continued here\n- beta line\n")
    assert len(two) == 2 and "continued here" in two[0], two
    print("oq_index selftest ok")


if __name__ == "__main__":
    sys.exit(_selftest() if "--selftest" in sys.argv else main())
