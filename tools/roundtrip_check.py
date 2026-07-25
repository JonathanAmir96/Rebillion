#!/usr/bin/env python3
"""Issue #51 — the lossless YAML -> .tres round-trip test.

Converting is not the test. A converter that drops `evasion`, writes `enhance_max` as a string,
or silently skips an unknown field produces a `.tres` that loads fine, resolves every reference,
boots without `push_error`, and is quietly wrong — every M0 DoD clause still passes.

So: load each `.tres` back through Godot (`tests/dump_resources.gd`), re-serialize it to a dict,
and assert deep equality against the source YAML. One test, all content files, every schema.

Usage:
    godot --headless --script tests/dump_resources.gd -- dump.json
    python3 tools/roundtrip_check.py dump.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "docs" / "50_content"


def compare(path: str, source, loaded, failures: list[str]) -> None:
    """Deep-compare an authored value against what came back out of Godot.

    Only keys the YAML actually authored are compared: an absent optional field legitimately
    reads back as the Resource's declared default, and the schema — not this file — decides what
    that default is. A *dropped* field is still caught, because the YAML has it and the loaded
    resource does not (or holds the default where the YAML holds a value).
    """
    if isinstance(source, dict):
        if not isinstance(loaded, dict):
            failures.append(f"{path}: authored a mapping, loaded {type(loaded).__name__}")
            return
        for key in source:
            if key not in loaded:
                failures.append(f"{path}.{key}: authored but absent after the round trip")
                continue
            compare(f"{path}.{key}", source[key], loaded[key], failures)
        extra = sorted(set(loaded) - set(source))
        if extra:
            failures.append(f"{path}: keys invented by the converter: {extra}")
        return

    if isinstance(source, list):
        if not isinstance(loaded, list):
            failures.append(f"{path}: authored a list, loaded {type(loaded).__name__}")
            return
        if len(source) != len(loaded):
            failures.append(f"{path}: {len(source)} authored entries, {len(loaded)} loaded")
            return
        for i, (a, b) in enumerate(zip(source, loaded)):
            compare(f"{path}[{i}]", a, b, failures)
        return

    if isinstance(source, bool) or isinstance(loaded, bool):
        # Guarded separately: in Python `True == 1`, which would let a bool/int swap slip past.
        if type(source) is not type(loaded) or source != loaded:
            failures.append(f"{path}: authored {source!r}, loaded {loaded!r}")
        return

    if isinstance(source, (int, float)) and isinstance(loaded, (int, float)):
        # `120` authored into a field declared `float` legitimately loads as `120.0`; the
        # converter's coercion is deliberate and typed by the Resource class. A *value* change is
        # still a failure.
        if source != loaded:
            failures.append(f"{path}: authored {source!r}, loaded {loaded!r}")
        return

    if source != loaded:
        failures.append(f"{path}: authored {source!r}, loaded {loaded!r}")


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 2
    dump = json.loads(Path(argv[0]).read_text())["resources"]
    sources = sorted(CONTENT.rglob("*.yaml"))

    failures: list[str] = []
    checked = 0
    for src in sources:
        doc = yaml.safe_load(src.read_text())
        content_id = doc["id"]
        rel = src.relative_to(ROOT)
        if content_id not in dump:
            failures.append(f"{rel}: id '{content_id}' never loaded back from data/")
            continue
        compare(str(rel), doc, {k: v for k, v in dump[content_id].items() if k in doc}, failures)
        checked += 1

    # The count equality M0's DoD gates on, restated from the loaded side rather than the emitted
    # side, so a converter that writes two files for one source is caught too.
    if len(dump) != len(sources):
        failures.append(f"{len(sources)} source YAML files but {len(dump)} resources loaded back")

    for line in failures[:40]:
        print(f"  [FAIL] {line}")
    if len(failures) > 40:
        print(f"  ... and {len(failures) - 40} more")
    print(f"roundtrip: {checked}/{len(sources)} content files compared, {len(failures)} failure(s).")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
