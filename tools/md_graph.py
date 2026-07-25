#!/usr/bin/env python3
"""Markdown connectivity graph for Rebillion docs.

Builds an undirected graph over all *.md files. An edge A—B exists when file A
references file B (by markdown link or inline path/filename), or vice-versa.
Runs BFS to find connected components and reports orphans / islands.

Usage: python3 tools/md_graph.py [--json out.json] [--dot out.dot]
Stdlib only.
"""
import os
import re
import sys
import json
import subprocess
import bisect
from collections import deque, defaultdict

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def _drop_gitignored(paths):
    """Filter out anything .gitignore excludes.

    We walk the filesystem rather than `git ls-files` on purpose: a doc that has been
    authored but not yet `git add`ed must still show up, since catching those is the
    whole point of the tool. But the walk must not count files git would never track --
    gitignored report dirs, build output, nested checkouts. Ask git instead of
    restating .gitignore here (Law 2). Fails open: no git, no filtering.
    """
    if not paths:
        return paths
    try:
        p = subprocess.run(["git", "-C", REPO, "check-ignore", "--stdin"],
                           input="\n".join(paths), capture_output=True, text=True)
    except (OSError, subprocess.SubprocessError):
        return paths
    if p.returncode not in (0, 1):        # 0 = some ignored, 1 = none; 128 = not a repo
        return paths
    ignored = set(p.stdout.split("\n")) - {""}
    return [f for f in paths if f not in ignored]

def find_md_files():
    out = []
    for root, dirs, files in os.walk(REPO):
        # Prune .git and any nested checkout. A linked worktree's .git is a *file*,
        # not a dir, so a name-only skip walks straight into .claude/worktrees/ and
        # counts every doc once per worktree.
        dirs[:] = [d for d in dirs
                   if d != ".git" and not os.path.exists(os.path.join(root, d, ".git"))]
        for f in files:
            if f.endswith(".md"):
                out.append(os.path.relpath(os.path.join(root, f), REPO))
    return sorted(_drop_gitignored(out))

MD_LINK = re.compile(r'\]\(([^)]+)\)')           # markdown link targets
# Inline references: a path ending in .md, or a bare FILENAME.md, possibly in backticks.
# The basename must start with an alphanumeric and must not be the TAIL of a longer token:
# without the lookbehind, `20_schemas/*.schema.md` (a glob) and `<entity>.schema.md` (a
# placeholder) both invent a target literally named `schema.md`. Harmless while an
# unresolvable target was silently dropped; pure noise once they are reported.
PATH_REF = re.compile(
    r'(?<![A-Za-z0-9_.\-*])((?:[A-Za-z0-9_.\-]+/)*[A-Za-z0-9_][A-Za-z0-9_.\-]*\.md)')

# --- Deliberately-absent citations -------------------------------------------------
# Some paths are cited precisely BECAUSE they do not exist: "**Resolved — no
# `player.schema.md`**", "kept outside this repo", "owed at the schema pass". Those
# sentences are rulings, and rewording one to satisfy a linter deletes the information the
# ruling exists to carry. Recognize them instead.
NEGATION_PHRASES = ("not exist", "does not exist", "never written", "removed", "reserved",
                    "unauthored", "owed", "outside this repo", "future home",
                    "do not recreate")

# Sentence boundaries: a sentence terminator, a blank line, a table-cell pipe, or a list-item
# bullet. A BARE newline is deliberately NOT a boundary — these docs are hard-wrapped at ~95
# columns, and splitting on every newline cuts CLAUDE.md's "...went stale, and was / removed
# — do not recreate it" in half, hiding the very negation being looked for.
SENTENCE_SPLIT = re.compile(r'(?<=[.!?])[ \t\n]|\n[ \t]*\n|\||\n[ \t]*[-*+][ \t]')

# A dated filename (`*-YYYY-MM-DD.md`) is a point-in-time report, not a living doc: its whole
# job is describing the tree at a moment, including what was missing then. CLAUDE.md keeps
# report artifacts out of the canon for exactly this reason ("Wave history is `git log`, and
# nothing else"). Named class, not a filename special-case. Such a file stays a NODE in the
# graph and keeps its edges — it is excluded only as a SOURCE of missing-target claims,
# because its citations are historical assertions rather than live links.
POINT_IN_TIME = re.compile(r'-\d{4}-\d{2}-\d{2}\.md$')

# A metavariable, not a path. The repo's convention is `map_NNN` / `mob_NNN` / `ROLE_X`
# ("Act as ROLE_X per docs/60_agents/roles/ROLE_X.md"). Same family as the `<entity>` and
# `*` placeholders the PATH_REF lookbehind above already excludes.
PLACEHOLDER = re.compile(r'_(?:[A-Z]|N{2,})\.md$')


def sentence_at(text, bounds, pos):
    """The sentence (or table cell) of `text` containing offset `pos`."""
    i = bisect.bisect_right(bounds, pos)
    return text[(bounds[i - 1] if i else 0):(bounds[i] if i < len(bounds) else len(text))]


def negated(sentence, target):
    """True when this sentence says its own citation does not exist."""
    s = " ".join(sentence.lower().split())
    if any(p in s for p in NEGATION_PHRASES):
        return True
    # "no <path>" — `no` immediately before the citation, backticks/dirs optional. Checked
    # against the cited path rather than as a bare "no ", which would match "no free warps".
    return re.search(r"\bno\s+`?[\w./\-]*" + re.escape(target.lower()), s) is not None


def resolve(src_rel, target):
    """Resolve a link/reference target from src file to a repo-relative path."""
    target = target.split('#')[0].strip()
    if not target or not target.endswith('.md'):
        return None
    if target.startswith('/'):
        cand = os.path.normpath(target.lstrip('/'))
    else:
        # try relative to source dir, then relative to repo root
        srcdir = os.path.dirname(src_rel)
        cand = os.path.normpath(os.path.join(srcdir, target))
    return cand

def main():
    files = find_md_files()
    fileset = set(files)
    # basename index for bare-filename references (e.g. "WORLD_PLAN.md")
    by_base = defaultdict(list)
    for f in files:
        by_base[os.path.basename(f)].append(f)

    adj = defaultdict(set)          # undirected
    directed = defaultdict(set)     # A -> B (A references B)
    # An edge was recorded only when the target resolved IN the fileset; a link to a file
    # that does not exist was silently dropped, so the tool reported "Dead-ends: 0" over a
    # tree citing OPERATIONS_RUNBOOK.md 16 times, INCIDENTS.md 4 and LIVE_OPS.md 3 — none of
    # which exist. A graph tool that cannot see a broken edge is not checking connectivity.
    missing = defaultdict(set)      # unresolvable target -> {citing files}
    # Targets some sentence in the tree explicitly rules absent. Aggregated per TARGET, not
    # per citation: once the canon records "no `player.schema.md`" or "`season.schema.md` is
    # owed at the schema pass", ordinary prose elsewhere may cite it plainly. Demanding that
    # every mention restate the ruling is precisely what CLAUDE.md Law 2 forbids — single
    # source of truth, link never restate. The MATCH is still per sentence, so a doc that
    # mentions absence in one paragraph earns no free pass on a rotted link in another.
    acknowledged = set()
    for f in files:
        adj[f]  # ensure node exists
        with open(os.path.join(REPO, f), encoding='utf-8', errors='replace') as fh:
            text = fh.read()
        targets = defaultdict(list)     # target text -> offsets it was cited at
        for rx in (MD_LINK, PATH_REF):
            for m in rx.finditer(text):
                targets[m.group(1)].append(m.start())
        bounds = None
        for t in targets:
            resolved = resolve(f, t)
            hit = None
            if resolved and resolved in fileset:
                hit = resolved
            else:
                base = os.path.basename(t.split('#')[0].strip())
                cands = by_base.get(base, [])
                if len(cands) == 1:
                    hit = cands[0]
                elif len(cands) > 1 and resolved in cands:
                    hit = resolved
                elif not cands and base.endswith(".md"):
                    # Nothing anywhere in the tree carries this basename: the target does
                    # not exist. (An ambiguous basename with several candidates is a
                    # different problem — the file IS there — so it is not reported here.)
                    if PLACEHOLDER.search(base):
                        continue
                    if bounds is None:
                        bounds = [m.end() for m in SENTENCE_SPLIT.finditer(text)]
                    if any(negated(sentence_at(text, bounds, p), base)
                           for p in targets[t]):
                        acknowledged.add(base)
                    elif not POINT_IN_TIME.search(f):
                        missing[base].add(f)
            if hit and hit != f:
                directed[f].add(hit)
                adj[f].add(hit)
                adj[hit].add(f)

    # BFS components on undirected graph
    seen = set()
    comps = []
    for f in files:
        if f in seen:
            continue
        comp = []
        q = deque([f])
        seen.add(f)
        while q:
            n = q.popleft()
            comp.append(n)
            for nb in sorted(adj[n]):
                if nb not in seen:
                    seen.add(nb)
                    q.append(nb)
        comps.append(sorted(comp))
    comps.sort(key=len, reverse=True)

    # Directed BFS from README.md — the property CLAUDE.md's connectivity law actually states
    # ("every markdown doc must be reachable from README.md by following links"). The
    # undirected components above cannot measure it: a doc that merely *mentions* README
    # joins the component while being unreachable by following links FROM README, which is
    # exactly the failure the law describes ("that is how the F/G/H reports and the role
    # files first slipped in undiscoverable").
    root = "README.md"
    reachable = set()
    if root in fileset:
        q = deque([root])
        reachable.add(root)
        while q:
            n = q.popleft()
            for nb in sorted(directed[n]):
                if nb not in reachable:
                    reachable.add(nb)
                    q.append(nb)
    unreachable = sorted(f for f in files if f not in reachable)

    orphans = [f for f in files if not adj[f]]
    indeg = defaultdict(int)
    outdeg = {f: len(directed[f]) for f in files}
    for a, bs in directed.items():
        for b in bs:
            indeg[b] += 1
    unreferenced = [f for f in files if indeg[f] == 0]  # nobody links TO it
    deadend = [f for f in files if outdeg[f] == 0]      # links to nobody

    print(f"# Markdown Connectivity Graph")
    print(f"Files: {len(files)}   Edges (undirected): {sum(len(v) for v in adj.values())//2}")
    print(f"README-reachable (directed, the CLAUDE.md law): "
          f"{len(reachable)}/{len(files)}")
    for f in unreachable:
        print(f"  UNREACHABLE from {root}: {f}")
    print(f"Connected components: {len(comps)}")
    # Non-zero exit on a real violation, so CI can gate on the law instead of on a human
    # reading the output. This is how the F/G/H reports and the role files first slipped in.
    # A target ruled absent anywhere in the canon is not a broken link anywhere.
    missing = {t: v for t, v in missing.items() if t not in acknowledged}
    print(f"Unresolvable targets (cited, but no such file): {len(missing)}")
    for t in sorted(missing):
        print(f"  MISSING: {t}  <- cited by {', '.join(sorted(missing[t]))}")
    exit_code = 1 if (unreachable or missing) else 0
    for i, c in enumerate(comps):
        head = c[0] if len(c) <= 3 else f"{c[0]} ... ({len(c)} files)"
        print(f"  [{i}] size={len(c)}: {head}")
        if len(c) < len(files) and len(c) <= 8:
            for x in c:
                print(f"        - {x}")
    print(f"\nOrphans (0 edges): {len(orphans)}")
    for o in orphans:
        print(f"  - {o}")
    print(f"\nUnreferenced (nobody links TO, but may link out): {len(unreferenced)}")
    for u in unreferenced:
        print(f"  - {u}  (out={outdeg[u]})")
    print(f"\nDead-ends (links to nobody): {len(deadend)}")
    for d in deadend:
        print(f"  - {d}  (in={indeg[d]})")

    if "--json" in sys.argv:
        out = sys.argv[sys.argv.index("--json")+1]
        data = {
            "files": files,
            "edges": sorted([sorted([a,b]) for a in adj for b in adj[a] if a < b]),
            "directed": {a: sorted(bs) for a, bs in directed.items()},
            "components": comps,
            "orphans": orphans,
            "unreferenced": unreferenced,
            "deadend": deadend,
            "indegree": dict(indeg),
            "outdegree": outdeg,
        }
        with open(out, "w") as fh:
            json.dump(data, fh, indent=2)
        print(f"\nWrote {out}")

    if "--dot" in sys.argv:
        out = sys.argv[sys.argv.index("--dot")+1]
        with open(out, "w") as fh:
            fh.write("digraph docs {\n  rankdir=LR;\n  node [shape=box,fontsize=9];\n")
            for a, bs in directed.items():
                for b in bs:
                    fh.write(f'  "{a}" -> "{b}";\n')
            fh.write("}\n")
        print(f"Wrote {out}")

    return exit_code


def selftest():
    """Both polarities of the deliberately-absent discriminator.

    A discriminator with only positive fixtures is how a check quietly stops checking:
    every suppression rule below is one broken link away from suppressing real breakage.
    """
    import io
    import contextlib
    import tempfile

    # --- unit: the negation vocabulary, both ways -------------------------------
    yes = [
        ("- **Resolved - no `player.schema.md`.** Player data lives in `GameState`.",
         "player.schema.md"),
        ("Generated per the master brief `GENERATE.md` (kept outside this repo).",
         "GENERATE.md"),
        ("a `20_schemas/season.schema.md` that is **owed at the schema pass**.",
         "season.schema.md"),
        ("`0485`-`0500` is reserved growth, tracked in `GROWTH.md`.", "GROWTH.md"),
    ]
    for sentence, target in yes:
        assert negated(sentence, target), ("must be read as deliberately absent", sentence)
    no = [
        ("See [the runbook](docs/OPERATIONS_RUNBOOK.md) for rollback steps.",
         "OPERATIONS_RUNBOOK.md"),
        ("Full details live in `docs/60_agents/HANDOFF.md`.", "HANDOFF.md"),
        # "no" belongs to another noun entirely - must not launder the citation
        ("There are no free warps; see `docs/TRAVEL.md`.", "TRAVEL.md"),
    ]
    for sentence, target in no:
        assert not negated(sentence, target), ("must still be reported", sentence)

    # A negation split across a hard wrap must still be seen: these docs wrap at ~95
    # columns, so a bare newline is not a sentence boundary.
    wrapped = "There is no decisions-log doc: `memory.md` duplicated the history,\nand was removed - do not recreate it."
    b = [m.end() for m in SENTENCE_SPLIT.finditer(wrapped)]
    assert negated(sentence_at(wrapped, b, wrapped.index("`memory.md`")), "memory.md")

    # --- end to end: one tree, four verdicts ------------------------------------
    def run(readme_extra):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "docs"))
            w = lambda p, t: open(os.path.join(tmp, p), "w").write(t)
            w("README.md", "# Root\n\n[a](docs/A.md) and [r](report-2026-01-01.md)\n\n"
                           "There is no `NOPE.md` in this tree.\n\n"
                           "Act as ROLE_X per `docs/roles/ROLE_X.md`.\n" + readme_extra)
            w("docs/A.md", "# A\n[root](../README.md)\n")
            w("report-2026-01-01.md", "# Snapshot\n[root](README.md)\n\n"
                                      "`HISTORICAL.md` was cited and missing.\n")
            global REPO
            old, REPO = REPO, tmp
            try:
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    code = main()
                return code, buf.getvalue()
            finally:
                REPO = old

    code, out = run("")
    assert code == 0, ("a negated citation, a placeholder and a dated report must all "
                       "pass", out)
    for absent in ("NOPE.md", "ROLE_X.md", "HISTORICAL.md"):
        assert absent not in out, (absent, out)

    # ...and the negative polarity: a genuinely broken link still fails, in the same tree
    code, out = run("\nRollback steps live in `docs/BROKEN.md`.\n")
    assert code == 1, ("a genuinely broken link must still fail the build", out)
    assert "MISSING: BROKEN.md" in out, out
    for absent in ("NOPE.md", "ROLE_X.md", "HISTORICAL.md"):
        assert absent not in out, ("suppression must survive a real failure", absent, out)

    print("md_graph selftest ok")
    return 0


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else main())
