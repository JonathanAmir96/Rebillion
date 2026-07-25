#!/usr/bin/env python3
"""Sync the program manifests to GitHub labels, milestones, and issues.

Issues are a **derived artifact**, like `.tres` — the source of truth is
`docs/30_engineering/program/*.yaml`, and this script reproduces GitHub state from it. Rules for
the manifests live in `docs/30_engineering/PROGRAM_PLAN.md`.

Idempotent by design (PROGRAM_PLAN.md §9). Every generated issue carries an invisible marker
comment holding its manifest key; a re-run matches on that key and patches instead of creating, so
running this twice creates nothing twice. A milestone whose `issues:` list is empty is skipped on
purpose — only a milestone whose predecessors have closed gets its issues filed.

A milestone that is being worked also gets one extra generated issue: the play-it-yourself
checklist that actually closes it (PROGRAM_PLAN.md §2), as a task list so it can be ticked off in
the GitHub UI. Unfiled milestones do not get one — their gate waits in the manifest until the
milestone opens, for the same reason their work issues do.

**Milestones are always synced, issues are not.** All of them, filed or not, become GitHub
milestones: that costs nothing and gives the roadmap a visible shape. Only an open milestone's
issues get created.

Usage:
    python3 tools/gen_issues.py                       # dry run, prints the plan, touches nothing
    python3 tools/gen_issues.py --apply               # writes, needs GITHUB_TOKEN
    python3 tools/gen_issues.py --track client        # one track only
    python3 tools/gen_issues.py --apply --repo owner/name
"""

import argparse
import glob
import json
import os
import re
import sys
import urllib.error
import urllib.request

import yaml

API = "https://api.github.com"
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST_GLOB = os.path.join(REPO_ROOT, "docs/30_engineering/program/*.yaml")
DEFAULT_REPO = "JonathanAmir96/Rebillion"
MARKER = "<!-- rebillion-issue: {key} -->"
# The dedup key. Matched rather than string-sliced so a key ending in a dash cannot be mangled.
MARKER_RE = re.compile(r"<!--\s*rebillion-issue:\s*([A-Za-z0-9._-]+?)\s*-->")

# Label taxonomy. PROGRAM_PLAN.md §3 requires every issue to carry its ORG.md route as a tier
# label, so an agent picking work up knows its own model tier without re-deriving blast radius.
LABELS = {
    "track:client":     ("1d76db", "Godot client"),
    "track:backend":    ("5319e7", "Elixir/OTP server"),
    "track:art":        ("d93f0b", "PixelLab art pass (attended-only)"),
    "track:qa":         ("0e8a16", "Test and QA"),
    "tier:opus":        ("b60205", "ORG.md route: defines rules others consume"),
    "tier:sonnet":      ("fbca04", "ORG.md route: judgment inside a fixed contract"),
    "tier:haiku":       ("c2e0c6", "ORG.md route: low-ambiguity template fill"),
    "type:feature":     ("bfd4f2", "Gameplay or server behavior"),
    "type:test":        ("0e8a16", "Test, fixture, or vector work"),
    "type:infra":       ("bfdadc", "Tooling, pipeline, CI, or a design-debt doc"),
    "type:content":     ("fef2c0", "Authored values or geometry"),
    "role:gameplay-dev":     ("ededed", "ROLE_GAMEPLAY_DEVELOPER"),
    "role:backend-engineer": ("ededed", "ROLE_BACKEND_ENGINEER"),
    "role:art-director":     ("ededed", "ROLE_ART_DIRECTOR"),
    "role:qa-validator":     ("ededed", "ROLE_QA_VALIDATOR"),
    "slice":            ("d4c5f9", "On the CODING_PASS_BRIEF §5 critical path"),
    "owner-gate":       ("006b75", "Owner plays this to close the milestone"),
}

FOOTER = (
    "---\n"
    "**Law 2** — cite the docs above, never copy their values into this issue or into code "
    "comments. A number inlined here is a second source of truth and goes stale at the balance "
    "pass.\n"
    "**Law 4** — an unknown found while doing this goes to the owning doc's `## Open Questions`, "
    "not a decision made in code.\n"
    "**Law 5** — if this needs `ART_BIBLE.yaml`, `UI_ART_SPEC.md`, or `ENGINEERING_STANDARDS.md` "
    "to change, it blocks on that file's amendment channel. Do not work around a locked file."
)


def api(path, token, method="GET", payload=None):
    """One REST call. Returns parsed JSON, or None for an empty body."""
    url = path if path.startswith("http") else API + path
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("Authorization", "Bearer " + token)
    req.add_header("User-Agent", "rebillion-gen-issues")
    if data:
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req) as r:
        body = r.read()
    return json.loads(body) if body else None


def api_all(path, token):
    """Paginated GET. GitHub caps per_page at 100."""
    out, page = [], 1
    while True:
        sep = "&" if "?" in path else "?"
        batch = api(f"{path}{sep}per_page=100&page={page}", token)
        if not batch:
            return out
        out.extend(batch)
        if len(batch) < 100:
            return out
        page += 1


def load_manifests(track_filter):
    tracks = []
    for path in sorted(glob.glob(MANIFEST_GLOB)):
        with open(path, encoding="utf-8") as fh:
            m = yaml.safe_load(fh)
        if not m or (track_filter and m.get("track") != track_filter):
            continue
        tracks.append(m)
    if not tracks:
        sys.exit(f"no manifests matched under {MANIFEST_GLOB}")
    return tracks


def cite_block(cites):
    if not cites:
        return ""
    lines = "\n".join(f"- `{c}`" for c in cites)
    return f"### Owning docs — read these, never restate them\n{lines}\n\n"


def issue_body(track, role, ms, issue):
    blocked = ", ".join(ms.get("needs") or []) or "nothing"
    return (
        f"{MARKER.format(key=issue['key'])}\n\n"
        f"**Milestone** `{ms['key']}` — {ms['summary']}\n"
        f"**Track** `{track}` · **Role** `ROLE_{role.upper().replace('-', '_')}` · "
        f"**Tier** `{issue['tier']}`\n"
        f"**Blocked by** {blocked}\n\n"
        f"### Acceptance check (CI's job, not the owner's)\n{issue['check']}\n\n"
        f"{cite_block(ms.get('cites'))}"
        f"{FOOTER}\n"
    )


def gate_body(track, ms):
    steps = "\n".join(f"- [ ] {s}" for s in ms["owner_gate"])
    return (
        f"{MARKER.format(key=ms['key'].lower() + '-owner-gate')}\n\n"
        f"**Milestone** `{ms['key']}` — {ms['summary']}\n"
        f"**Track** `{track}`\n\n"
        f"### Play this to close the milestone\n"
        f"The mechanical checks are CI's. This one is yours: it is played, not read, and it is "
        f"allowed to fail on feel. A feel failure is a real failure — it goes back as an Open "
        f"Question against the owning design doc, never as a silent tuning change in code "
        f"(`docs/30_engineering/PROGRAM_PLAN.md` §2).\n\n"
        f"{steps}\n\n"
        f"{cite_block(ms.get('cites'))}"
        f"{FOOTER}\n"
    )


def plan(tracks):
    """Flatten manifests into the label / milestone / issue rows we intend to exist."""
    milestones, issues, labels = [], [], set()
    for m in tracks:
        track, role = m["track"], m["role"]
        labels.add(f"track:{track}")
        labels.add(f"role:{role}")
        for ms in m["milestones"]:
            milestones.append({"title": ms["title"], "description": ms["summary"]})
            base = [f"track:{track}", f"role:{role}"]
            if ms.get("slice"):
                base.append("slice")
                labels.add("slice")
            for it in ms.get("issues") or []:
                lab = base + [f"tier:{it['tier']}", f"type:{it['type']}"]
                labels.update(lab)
                issues.append({
                    "key": it["key"],
                    "title": it["title"],
                    "body": issue_body(track, role, ms, it),
                    "labels": lab,
                    "milestone_title": ms["title"],
                })
            # The gate is filed with the work, never ahead of it: an owner gate sitting alone on a
            # milestone nobody has started is a checklist for a game that does not exist yet.
            if ms.get("owner_gate") and ms.get("issues"):
                lab = base + ["owner-gate"]
                labels.update(lab)
                issues.append({
                    "key": ms["key"].lower() + "-owner-gate",
                    "title": f"{ms['key']} — owner validation gate",
                    "body": gate_body(track, ms),
                    "labels": lab,
                    "milestone_title": ms["title"],
                })
    return sorted(labels), milestones, issues


def sync(owner, repo, token, labels, milestones, issues):
    have = {lb["name"] for lb in api_all(f"/repos/{owner}/{repo}/labels", token)}
    for name in labels:
        if name in have:
            continue
        color, desc = LABELS.get(name, ("ededed", ""))
        api(f"/repos/{owner}/{repo}/labels", token, "POST",
            {"name": name, "color": color, "description": desc})
        print(f"  label + {name}")

    known = {ms["title"]: ms["number"]
             for ms in api_all(f"/repos/{owner}/{repo}/milestones?state=all", token)}
    for ms in milestones:
        if ms["title"] in known:
            continue
        made = api(f"/repos/{owner}/{repo}/milestones", token, "POST", ms)
        known[ms["title"]] = made["number"]
        print(f"  milestone + {ms['title']}")

    existing = {}
    for iss in api_all(f"/repos/{owner}/{repo}/issues?state=all", token):
        if "pull_request" in iss:
            continue
        found = MARKER_RE.search(iss.get("body") or "")
        if found:
            existing[found.group(1)] = iss["number"]

    created = updated = 0
    for it in issues:
        payload = {"title": it["title"], "body": it["body"], "labels": it["labels"],
                   "milestone": known.get(it["milestone_title"])}
        if it["key"] in existing:
            api(f"/repos/{owner}/{repo}/issues/{existing[it['key']]}", token, "PATCH", payload)
            updated += 1
        else:
            api(f"/repos/{owner}/{repo}/issues", token, "POST", payload)
            created += 1
    print(f"  issues: {created} created, {updated} updated")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--apply", action="store_true", help="write to GitHub (default is a dry run)")
    ap.add_argument("--repo", default=DEFAULT_REPO, help="owner/name")
    ap.add_argument("--track", help="client | backend | art | qa")
    args = ap.parse_args()

    labels, milestones, issues = plan(load_manifests(args.track))
    filed = sum(1 for m in load_manifests(args.track) for ms in m["milestones"] if ms.get("issues"))

    print(f"{len(labels)} labels, {len(milestones)} milestones, {len(issues)} issues "
          f"({filed} milestones filed; the rest are deliberately unfiled per PROGRAM_PLAN.md §9)")
    if not args.apply:
        for it in issues:
            gate = " [owner gate]" if "owner-gate" in it["labels"] else ""
            print(f"  {it['milestone_title'].split(' ')[0]:<6} {it['title']}{gate}")
        print("\ndry run — nothing written. Re-run with --apply and GITHUB_TOKEN set.")
        return

    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("--apply needs GITHUB_TOKEN in the environment")
    owner, _, name = args.repo.partition("/")
    try:
        sync(owner, name, token, labels, milestones, issues)
    except urllib.error.HTTPError as e:
        sys.exit(f"GitHub API {e.code}: {e.read().decode(errors='replace')[:400]}")


if __name__ == "__main__":
    main()
