#!/usr/bin/env python3
"""YAML -> .tres content converter (build step, never runtime).

`docs/30_engineering/CODING_PASS_BRIEF.md` §2 owns this step:

  1. `tools/validate.py` runs first and gates. A failing validate fails the build.
  2. One `.tres` per content file, named for the content `id` so `Database` indexes without
     parsing.
  3. The conversion is one-way and reproducible; YAML is the source of truth and `.tres` is a
     committed build artifact under `data/`. Never hand-edit one.
  4. **Abort on the first failure. Never emit a stub `.tres`** (issue #51;
     `ENGINEERING_STANDARDS.md` error-contract row "Content file fails `.tres` conversion" =
     build abort).

The field list is not written here. It is parsed out of `resources/*.gd`, so the converter and
the Resource classes cannot drift apart (CLAUDE.md Law 2 — one source of truth for the shape,
and that source is the schema, transcribed once into the Resource class).

`docs/30_engineering/ENGINEERING_STANDARDS.md` requires the converter to be a tool script rather
than runtime code; `tools/convert_content.gd` is the editor-side entry point and calls this.
Godot ships no YAML parser, so the parse itself lives in Python — the same PyYAML the validator
already gates the tree with, which is what makes "validate then convert" a single toolchain
rather than two parsers that can disagree.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "docs" / "50_content"
DATA = ROOT / "data"
RESOURCES = ROOT / "resources"

# Content dir -> Resource script. CODING_PASS_BRIEF §3's table owns this mapping; `job` has no
# `50_content/` source ("generated, not 50_content/") and therefore no row here.
CONTENT_DIRS = {
    "monsters": "monster_data.gd",
    "maps": "map_data.gd",
    "items": "item_data.gd",
    "skills": "skill_data.gd",
    "quests": "quest_data.gd",
    "npcs": "npc_data.gd",
    "drop_tables": "drop_table_data.gd",
}

_EXPORT = re.compile(r"^@export var (\w+)\s*:\s*(\w+)", re.M)
_CLASS_NAME = re.compile(r"^class_name (\w+)", re.M)


class ConversionError(Exception):
    """Raised on the first bad file. Never caught to keep going — §2 aborts the build."""


def resource_fields(script: Path) -> tuple[str, dict[str, str]]:
    """(class_name, {field: declared_type}) parsed from a Resource class."""
    src = script.read_text()
    cls = _CLASS_NAME.search(src)
    if not cls:
        raise ConversionError(f"{script}: no class_name (ENGINEERING_STANDARDS naming clause)")
    return cls.group(1), dict(_EXPORT.findall(src))


def _tres_str(s: str) -> str:
    # Godot text-resource string escaping. json.dumps produces exactly the \" \\ \n \t \uXXXX
    # forms Godot's variant parser accepts.
    return json.dumps(s, ensure_ascii=False)


def to_tres_literal(value, path: str) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return repr(value)  # shortest round-tripping decimal; Godot floats are doubles
    if isinstance(value, str):
        return _tres_str(value)
    if isinstance(value, list):
        return "[" + ", ".join(to_tres_literal(v, f"{path}[{i}]") for i, v in enumerate(value)) + "]"
    if isinstance(value, dict):
        items = []
        for k, v in value.items():
            if not isinstance(k, str):
                raise ConversionError(f"{path}: non-string dict key {k!r} has no .tres spelling")
            items.append(f"{_tres_str(k)}: {to_tres_literal(v, f'{path}.{k}')}")
        return "{" + ", ".join(items) + "}"
    raise ConversionError(f"{path}: no .tres spelling for {type(value).__name__}")


def coerce(value, declared: str, path: str):
    """Match the field's declared GDScript type, so the loaded value equals the authored one."""
    if declared == "float" and isinstance(value, int) and not isinstance(value, bool):
        return float(value)
    if declared == "int" and isinstance(value, bool):
        raise ConversionError(f"{path}: bool authored into an int field")
    return value


def convert_file(src: Path, script_rel: str, cls: str, fields: dict[str, str], out_dir: Path) -> str:
    try:
        doc = yaml.safe_load(src.read_text())
    except yaml.YAMLError as exc:
        raise ConversionError(f"{src}: unparseable YAML: {exc}") from exc
    if not isinstance(doc, dict):
        raise ConversionError(f"{src}: top level is {type(doc).__name__}, expected a mapping")

    unknown = sorted(set(doc) - set(fields))
    if unknown:
        raise ConversionError(
            f"{src}: field(s) {unknown} not declared on {cls}. The schema wins and the Resource "
            f"is the bug (CODING_PASS_BRIEF §3) — fix {cls}, do not drop the field."
        )

    content_id = doc.get("id")
    if not isinstance(content_id, str) or not content_id:
        raise ConversionError(f"{src}: missing `id`; the .tres filename is the content id (§2)")

    lines = [
        f'[gd_resource type="Resource" script_class="{cls}" load_steps=2 format=3]',
        "",
        f'[ext_resource type="Script" path="res://{script_rel}" id="1_script"]',
        "",
        "[resource]",
        'script = ExtResource("1_script")',
    ]
    for key in doc:  # authored order; absent optional fields keep the class default
        lines.append(f"{key} = {to_tres_literal(coerce(doc[key], fields[key], f'{src}:{key}'), f'{src}:{key}')}")
    (out_dir / f"{content_id}.tres").write_text("\n".join(lines) + "\n")
    return content_id


def run_validator() -> None:
    """§2 step 1: validate gates. A failing validate must fail the build."""
    print("[convert] tools/validate.py (CODING_PASS_BRIEF §2 step 1 — gates the build)")
    result = subprocess.run([sys.executable, str(ROOT / "tools" / "validate.py")], cwd=ROOT)
    if result.returncode != 0:
        raise SystemExit("[convert] ABORT: validate.py failed; never import unvalidated content.")


def main(argv: list[str]) -> int:
    if "--skip-validate" not in argv:
        run_validator()

    sources = sorted(CONTENT.rglob("*.yaml"))
    seen: dict[str, Path] = {}
    emitted = 0
    for content_dir, script_name in sorted(CONTENT_DIRS.items()):
        script = RESOURCES / script_name
        cls, fields = resource_fields(script)
        out_dir = DATA / content_dir
        out_dir.mkdir(parents=True, exist_ok=True)
        for stale in out_dir.glob("*.tres"):
            stale.unlink()  # one-way and reproducible: the tree is rebuilt, never patched
        for src in sorted((CONTENT / content_dir).rglob("*.yaml")):
            content_id = convert_file(src, f"resources/{script_name}", cls, fields, out_dir)
            if content_id in seen:
                raise ConversionError(f"{src}: id {content_id} already emitted by {seen[content_id]}")
            seen[content_id] = src
            emitted += 1
        print(f"[convert] {content_dir}: {len(list(out_dir.glob('*.tres')))} .tres -> {out_dir.relative_to(ROOT)}")

    # M0's DoD is a count *equality*, not a literal target (CODING_PASS_BRIEF §5): every
    # `docs/50_content/**/*.yaml` converts, and the build fails if the two counts differ.
    if emitted != len(sources):
        missed = sorted(str(p.relative_to(ROOT)) for p in set(sources) - set(seen.values()))
        raise SystemExit(
            f"[convert] ABORT: {len(sources)} source YAML files, {emitted} resources emitted. "
            f"Unrouted: {missed[:10]}"
        )
    print(f"[convert] OK — {emitted} content files converted, matching {len(sources)} source YAML files.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except ConversionError as exc:
        # First failure aborts. A stub .tres is never emitted (issue #51): a converter that
        # skips-and-warns ships a game missing a monster while every DoD clause still passes.
        print(f"[convert] ABORT: {exc}", file=sys.stderr)
        sys.exit(1)
