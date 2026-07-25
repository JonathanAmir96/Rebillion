#!/usr/bin/env python3
"""Fail if any doc carries an unresolved `## Open Questions` bullet.

Every question in the tree was ruled and closed (owner directive), so the backlog is
empty and `docs/OPEN_QUESTIONS_INDEX.md` — which existed to triage a 500-bullet pile —
is gone with it. What replaces it is this guard: CLAUDE.md Law 4 still says an unknown
goes to its owner doc's `## Open Questions`, and every doc still ends with that section
(`docs/VALIDATION.md` §7). This is what keeps "no open questions" true instead of
merely true-once.

A bullet is **closed** when it opens with `Resolved`, `None`, or strikethrough — the
idiom the tree already used for answered entries. Anything else is a live question and
fails the build, with the file and the text printed so it can be ruled or reworded.

Two things beyond a live bullet also fail, because each one is a way a question stays
open while the guard reports clean:

* a doc with **no** `## Open Questions` section — the guard's own precondition
  (`docs/VALIDATION.md` §7), previously skipped in silence;
* a **closed** bullet that defers the question to a file that does not exist — the word
  "Resolved" in front of a dangling path is a deferral wearing a ruling's clothes.

`--prose-flags` reports the third way: a flag written into a doc **body**, where no
section-scoped guard can see it. Same debt, no gate. Reported on request rather than
wired into the default run, because the standing hit list has to be triaged before
failing on it means anything.

Run: python3 tools/oq_check.py     (exit 0 = clean, 1 = open questions found)
     python3 tools/oq_check.py --prose-flags
     python3 tools/oq_check.py --selftest
"""

import glob
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The tree's own idiom for an answered entry. `none` covers the "- **None.**" line every
# doc's section now opens with; `~~` covers struck-through history kept for provenance.
CLOSED = re.compile(r"^[-*]\s+(?:~~|\*{0,2}(?:resolved|none)\b)", re.I)

SECTION = re.compile(r"^## Open Questions\s*$(.*?)(?=^## |\Z)", re.M | re.S)
# A bullet at any indent, plus its continuation lines. The indent is part of the match and
# the lookahead rejects an indented bullet: without that, a nested question is absorbed as
# a continuation of its parent, and a parent opening "- **Resolved" hides it entirely.
BULLET = re.compile(r"^[ \t]*[-*] .*(?:\n(?![ \t]*[-*] |#).*)*", re.M)

# A backticked path citation. Requires a real stem before the extension, so a bare `.tres`
# is not read as a file.
CITED = re.compile(r"`([\w.-]+(?:/[\w.-]+)*\.(?:md|ya?ml|json|py|gd|tscn|tres))`")

# A ruling may cite a path *because* the file deliberately does not exist — "no
# `player.schema.md`", "`cosmetics.yaml` stays reserved". Rewording those to satisfy the
# check would delete the information the ruling carries, so a citation its own sentence
# negates is skipped. Two of these are anchored to the cited path itself (%s), which is why
# the pattern is built per citation rather than compiled once.
NEGATED = (r"\bno\s+`%(p)s`|\bwhen\s+`%(p)s`\s+exists"
           r"|not\s+exist|never\s+written|\bremoved\b|\breserved\b|\bunauthored\b"
           r"|\bowed\b|\bdeliverable|outside\s+this\s+repo|future\s+home")

# Sentence scope for that negation, and only sentence scope: a negation three sentences
# away is about some other file, and honoring it would suppress real breakage. Deliberately
# has no abbreviation table — over-splitting only ever makes the check stricter, and a
# splitter that under-splits is the one that hides a dangling path.
SENTENCE_END = re.compile(r"(?<=[.!?])[*_)\]]*\s+")

# The markers the tree already uses to flag an unresolved item in prose. Short and literal
# on purpose: anything trying to detect uncertainty semantically drowns in false positives
# across 236k words. \s+ between words because a flag routinely wraps across a line break.
FLAG = re.compile(r"\bflagged\b|\bunowned\b|\(\*{0,2}Open\s+Questions\*{0,2}\)"
                  r"|\bnot\s+yet\s+fixed\b|\bTBD\b", re.I)


def drop_gitignored(root, paths):
    """Filter out anything .gitignore excludes.

    The glob walks the filesystem, so a gitignored directory that exists locally would
    otherwise be scanned. Ask git rather than restating .gitignore here (Law 2).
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


def basenames(root):
    """Every filename in the tree, for resolving a path citation.

    Citation style in the docs is inconsistent by history — repo-relative
    (`docs/ID_REGISTRY.md`), docs-relative (`00_vision/GLOSSARY.md`), and bare
    (`map.schema.md`) all appear — so resolution is by basename, the same fallback
    `md_graph.py` settles on. It misses a right-name/wrong-directory citation; it does not
    invent a failure out of a citation style, which in a build gate matters more.
    """
    out = set()
    for dirpath, dirnames, filenames in os.walk(root):
        # skip .git and any nested worktree/submodule checkout
        dirnames[:] = [d for d in dirnames if d != ".git"
                       and not os.path.exists(os.path.join(dirpath, d, ".git"))]
        out.update(filenames)
    return out


def scan_files(root):
    """The doc set the guard is responsible for, plus the two root files it also reads."""
    owned = sorted(glob.glob(os.path.join(root, "docs/**/*.md"), recursive=True))
    # memory/ is the tree's live-state memory and is read by every future session, so an
    # unresolved question there costs exactly what one in docs/ does.
    owned += sorted(glob.glob(os.path.join(root, "memory/**/*.md"), recursive=True))
    # CLAUDE.md and README.md are the repo's rules and index, not system docs: scanned for
    # live bullets, exempt from the every-doc-has-a-section requirement.
    extra = [os.path.join(root, f) for f in ("CLAUDE.md", "README.md")]
    owned = [p for p in drop_gitignored(root, owned) if os.path.exists(p)]
    extra = [p for p in drop_gitignored(root, extra) if os.path.exists(p)]
    return owned, extra


def sentence_of(text, pos):
    """The sentence of `text` containing offset `pos`."""
    start, end = 0, len(text)
    for m in SENTENCE_END.finditer(text):
        if m.end() <= pos:
            start = m.end()
        else:
            end = m.start()
            break
    return text[start:end]


def dangling(flat, names):
    """Cited paths in one bullet that resolve to nothing and are not negated in place."""
    for m in CITED.finditer(flat):
        cite = m.group(1)
        if os.path.basename(cite) in names:
            continue
        if re.search(NEGATED % {"p": re.escape(cite)},
                     sentence_of(flat, m.start(1)), re.I):
            continue
        yield cite


def open_questions(root=REPO):
    """Return (findings, files scanned): [(relative path, problem)] for the whole tree."""
    out = []
    owned, extra = scan_files(root)
    names = basenames(root)
    for path in owned + extra:
        rel = os.path.relpath(path, root)
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        sections = SECTION.findall(text)
        if not sections:
            if path in owned:
                out.append((rel, "no '## Open Questions' section (VALIDATION.md §7)"))
            continue
        for body in sections:
            for b in BULLET.findall(body):
                flat = " ".join(b.split())
                if not CLOSED.search(flat):
                    out.append((rel, flat))
                # per bullet, not per section: it bounds the sentence window to one ruling
                for cite in dangling(flat, names):
                    out.append((rel, "resolved into a file that does not exist: %s" % cite))
    return out, len(owned) + len(extra)


def prose_flags(root=REPO):
    """Return [(relative path, line no, line)] for flag markers outside an OQ section."""
    out = []
    owned, extra = scan_files(root)
    for path in owned + extra:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        skip = [m.span(1) for m in SECTION.finditer(text)]
        lines, seen = text.split("\n"), set()
        for m in FLAG.finditer(text):
            if any(s <= m.start() < e for s, e in skip):
                continue
            # one entry per line: a line carrying two markers is still one place to fix
            n = text.count("\n", 0, m.start()) + 1
            if n not in seen:
                seen.add(n)
                out.append((os.path.relpath(path, root), n, lines[n - 1].strip()))
    return out


FIXTURE = {
    # a live question nested under a closed parent: the H2 bypass
    "docs/nested.md": """# N
## Open Questions
- **Resolved — the ferry price is fixed.** See ECONOMY.
  - Should the return leg cost the same?
""",
    # a second section in one file: the finditer bypass
    "docs/two_sections.md": """# T
## Open Questions
- **None.**
## Later
text
## Open Questions
- Which island owns the longship schedule?
""",
    # the guard's own precondition
    "docs/no_section.md": "# S\nbody only\n",
    # "Resolved" into a file that was never written: the H5 bypass
    "docs/dangling.md": """# D
## Open Questions
- **Resolved — owned by a new `70_integrations/NOPE.md`.**
- **Resolved — see `docs/nested.md`.**
""",
    # a citation negated in its own sentence is a ruling, not a deferral; the same words a
    # sentence away are about some other file and must not suppress the real breakage
    "docs/negated.md": """# G
## Open Questions
- **Resolved — no `20_schemas/player.schema.md`.** Player data lives in GameState.
- **Resolved — `cosmetics.yaml` stays reserved.** It lands with the first batch.
- **Resolved — `50_content/gacha/pool.yaml` is owed at the content pass.**
- **Resolved — `30_engineering/GONE.md` was removed.** Its replacement is
  `70_integrations/ALSO_GONE.md`, which owns the contract now.
""",
    # a flag in the body, wrapped across a line break, vs. the same word inside a section
    "docs/prose.md": """# P
## Open Questions
- **Resolved — the APM gap was flagged, and is now owned.**

## Routing
Proceeds may route through MAIL (flagged,
unresolved).
""",
}


def selftest():
    import tempfile
    assert CLOSED.search("- **Resolved — x.** y")
    assert CLOSED.search("- Resolved: x")
    assert CLOSED.search("- **None.** nothing open")
    assert CLOSED.search("- ~~struck~~ history")
    assert not CLOSED.search("- Should the validator lint flavor length?")
    # 'none'/'resolved' must anchor at the bullet, not match anywhere in it
    assert not CLOSED.search("- Whether none of these apply is unresolved")

    with tempfile.TemporaryDirectory() as root:
        os.mkdir(os.path.join(root, "docs"))
        for rel, body in FIXTURE.items():
            with open(os.path.join(root, rel), "w", encoding="utf-8") as fh:
                fh.write(body)
        found, count = open_questions(root)
        assert count == len(FIXTURE), (count, found)
        hits = ["%s :: %s" % f for f in found]
        assert any("nested.md :: - Should the return leg" in h for h in hits), hits
        assert any("two_sections.md :: - Which island" in h for h in hits), hits
        assert any("no_section.md :: no '## Open Questions'" in h for h in hits), hits
        assert any("dangling.md :: resolved into a file that does not exist:"
                   " 70_integrations/NOPE.md" in h for h in hits), hits
        # a citation that does resolve is not a finding, and neither is a closed bullet
        assert not any("nested.md`" in h for h in hits), hits
        # both polarities of the negation discriminator. A discriminator with only the
        # positive test is how this check quietly stops checking.
        for cleared in ("player.schema.md", "cosmetics.yaml", "pool.yaml", "GONE.md."):
            assert not any("negated.md :: resolved into" in h and cleared in h
                           for h in hits), (cleared, hits)
        assert any("negated.md :: resolved into a file that does not exist:"
                   " 70_integrations/ALSO_GONE.md" in h for h in hits), hits
        assert len(found) == 5, hits

        # the body flag is caught across its line break; the same word inside the
        # section is not, and neither is the `## Open Questions` heading itself
        assert prose_flags(root) == [
            ("docs/prose.md", 6, "Proceeds may route through MAIL (flagged,")
        ], prose_flags(root)

    # H1: the default root is the repo, not the cwd — a run from anywhere scans the tree
    assert open_questions()[1] > 100
    print("oq_check selftest ok")
    return 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if "--prose-flags" in argv:
        # Reported, not gated: this list is a backlog to triage, not a build to break.
        flags = prose_flags()
        for path, line, text in flags:
            print("  %s:%d: %s" % (path, line, text[:130]))
        print("\n%d flag marker(s) outside an Open Questions section, in %d doc(s)."
              % (len(flags), len({f[0] for f in flags})))
        return 1 if flags else 0
    found, count = open_questions()
    if not found:
        print("scanned %d docs: no open questions" % count)
        return 0
    print("scanned %d docs, %d problem(s):\n" % (count, len(found)))
    for path, text in found:
        print("  %s\n    %s\n" % (path, text[:160]))
    print("Rule each one in its owner doc, or reword it as a '- **Resolved — ...**' entry.")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
