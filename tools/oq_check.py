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

Run: python3 tools/oq_check.py     (exit 0 = clean, 1 = open questions found)
     python3 tools/oq_check.py --selftest
"""

import glob
import os
import re
import subprocess
import sys

# The tree's own idiom for an answered entry. `none` covers the "- **None.**" line every
# doc's section now opens with; `~~` covers struck-through history kept for provenance.
CLOSED = re.compile(r"^[-*]\s+(?:~~|\*{0,2}(?:resolved|none)\b)", re.I)

SECTION = re.compile(r"^## Open Questions\s*$(.*?)(?=^## |\Z)", re.M | re.S)
# A top-level bullet plus its continuation lines.
BULLET = re.compile(r"^[-*] .*(?:\n(?![-*] |#).*)*", re.M)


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


def open_questions(root="."):
    """Return [(relative path, bullet text)] for every unresolved bullet in the tree."""
    out = []
    files = sorted(glob.glob(os.path.join(root, "docs/**/*.md"), recursive=True))
    # memory/ is the tree's live-state memory and is read by every future session, so an
    # unresolved question there costs exactly what one in docs/ does.
    files += sorted(glob.glob(os.path.join(root, "memory/**/*.md"), recursive=True))
    files += [os.path.join(root, f) for f in ("CLAUDE.md", "README.md")]
    for path in drop_gitignored(root, files):
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        m = SECTION.search(text)
        if not m:
            continue
        for b in BULLET.findall(m.group(1)):
            flat = " ".join(b.split())
            if not CLOSED.search(flat):
                out.append((os.path.relpath(path, root), flat))
    return out


def selftest():
    assert CLOSED.search("- **Resolved — x.** y")
    assert CLOSED.search("- Resolved: x")
    assert CLOSED.search("- **None.** nothing open")
    assert CLOSED.search("- ~~struck~~ history")
    assert not CLOSED.search("- Should the validator lint flavor length?")
    # 'none'/'resolved' must anchor at the bullet, not match anywhere in it
    assert not CLOSED.search("- Whether none of these apply is unresolved")
    print("oq_check selftest ok")
    return 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    found = open_questions()
    if not found:
        print("no open questions (%s)" % "every doc's section is closed")
        return 0
    print("%d unresolved Open-Questions bullet(s):\n" % len(found))
    for path, text in found:
        print("  %s\n    %s\n" % (path, text[:160]))
    print("Rule each one in its owner doc, or reword it as a '- **Resolved — ...**' entry.")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
