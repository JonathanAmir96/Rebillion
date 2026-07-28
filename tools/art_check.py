#!/usr/bin/env python3
"""Machine pre-filter for the ROLE_ART_DIRECTOR QA gate.

`docs/70_integrations/ART_GENERATION_RUNBOOK.md` §5 is a human checklist, and it is the thing
that decides. What it cannot do is see a 1 px anchor drift, an off-palette anti-aliased edge, or
a frame count one short — those survive a static screenshot and cost a review cycle each. This
runs first, offline and free, so the art director only ever looks at assets that already pass the
mechanical lines.

    python3 tools/art_check.py <sheet.png> --class small
    python3 tools/art_check.py <sheet.png> --class small --state walk --frames 6
    python3 tools/art_check.py <part.png>  --class small --anchor 21,20
    python3 tools/art_check.py --selftest

Exit 0 = every check passed, 1 = at least one failed (each named), 2 = bad invocation.

Every number comes from `docs/40_assets/ART_BIBLE.yaml`; this file mints none. Stdlib only —
no Pillow, no numpy, no PyYAML (hence the targeted regex read of the bible rather than a parse).
"""

import os
import re
import struct
import sys
import tempfile
import zlib

BIBLE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                     "docs", "40_assets", "ART_BIBLE.yaml")
HEX = re.compile(r"#[0-9a-fA-F]{6}")


# --------------------------------------------------------------------------- PNG

def read_png(data):
    """Decode 8-bit RGBA (color type 6), non-interlaced. Returns (w, h, rows of RGBA tuples).

    Anything else raises: `export_contract.format` is "PNG 32-bit RGBA", so a sheet this cannot
    read is failing the export contract, not outrunning the reader.
    """
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    pos, idat, w, h = 8, [], 0, 0
    while pos + 8 <= len(data):
        ln, typ = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + ln]
        if typ == b"IHDR":
            w, h, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", body)
            if (depth, ctype) != (8, 6):
                raise ValueError("not 8-bit RGBA (depth %d, color type %d); export_contract.format"
                                 " requires PNG 32-bit RGBA" % (depth, ctype))
            if interlace:
                raise ValueError("interlaced PNG; export_contract.format requires a plain sheet")
        elif typ == b"IDAT":
            idat.append(body)
        elif typ == b"IEND":
            break
        pos += 12 + ln
    raw = zlib.decompress(b"".join(idat))
    stride = w * 4
    if len(raw) != h * (stride + 1):
        raise ValueError("truncated image data")
    rows, prev = [], bytearray(stride)
    for y in range(h):
        f = raw[y * (stride + 1)]
        line = bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        if f:
            for i in range(stride):
                a = line[i - 4] if i >= 4 else 0
                b = prev[i]
                c = prev[i - 4] if i >= 4 else 0
                if f == 1:
                    line[i] = (line[i] + a) & 0xFF
                elif f == 2:
                    line[i] = (line[i] + b) & 0xFF
                elif f == 3:
                    line[i] = (line[i] + (a + b) // 2) & 0xFF
                elif f == 4:
                    p = a + b - c
                    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                    pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                    line[i] = (line[i] + pr) & 0xFF
                else:
                    raise ValueError("unknown PNG filter %d on row %d" % (f, y))
        prev = line
        rows.append([tuple(line[x * 4:x * 4 + 4]) for x in range(w)])
    return w, h, rows


def write_png(w, h, rows):
    """Encode 8-bit RGBA, filter 0. Used only by --selftest, which builds its own fixtures."""
    raw = b"".join(b"\x00" + bytes(v for px in row for v in px) for row in rows)

    def chunk(typ, body):
        return (struct.pack(">I", len(body)) + typ + body
                + struct.pack(">I", zlib.crc32(typ + body) & 0xFFFFFFFF))

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


# --------------------------------------------------------------------------- ART_BIBLE

def load_bible(path=BIBLE):
    """Read the four things this tool needs out of ART_BIBLE.yaml.

    Regex rather than a YAML parse because PyYAML is not stdlib and this file takes no
    dependency. Each pattern is anchored on the key it reads, so a reshuffle of the file
    surfaces as an empty result and a loud failure, never as a silently wrong number.
    """
    text = open(path, encoding="utf-8").read()

    def block(key):
        m = re.search(key + r"\s*:\s*\{(.*?)\}", text, re.S)
        return m.group(1) if m else ""

    classes = {k: (int(a), int(b)) for k, a, b in
               re.findall(r"(\w+)\s*:\s*\[\s*(\d+)\s*,\s*(\d+)\s*\]", block("size_classes"))}
    budgets = {k: (int(a), int(b)) for k, a, b in
               re.findall(r"(\w+)\s*:\s*\[\s*(\d+)\s*,\s*(\d+)\s*\]", block("frame_budgets"))}
    steps = re.search(r"^\s*ramp_steps\s*:\s*(\d+)", text, re.M)
    # A ramp is any `<name> ... [ ...two or more hexes... ]` line: `ember: [...]` in palette.ramps
    # and AB-002's `skin_00 fair [...]` / `hair_black [ink #241726, ...]` prose forms alike.
    ramps = {}
    for name, inner in re.findall(r"^\s*([A-Za-z_][A-Za-z_0-9]*)\b[^\[\]\n]*\[([^\]\n]*)\]",
                                  text, re.M):
        hexes = [h.lower() for h in HEX.findall(inner)]
        if len(hexes) >= 2:
            ramps[name] = hexes
    bible = {"classes": classes, "budgets": budgets, "ramps": ramps,
             "ramp_steps": int(steps.group(1)) if steps else 0,
             "colors": {h.lower() for h in HEX.findall(text)}}
    for k in ("classes", "budgets", "ramps", "colors"):
        if not bible[k]:
            raise ValueError("ART_BIBLE.yaml read found no %s — the file moved out from under "
                             "this tool's patterns" % k)
    return bible


# --------------------------------------------------------------------------- checks

def check_sheet(path, size_class, state=None, frames=None, anchor=None, bible=None):
    """Run every applicable check. Returns a list of failure strings; empty means pass."""
    bible = bible or load_bible()
    fails = []
    if size_class not in bible["classes"]:
        return ["--class %r is not an ART_BIBLE sizing.size_classes key (%s)"
                % (size_class, ", ".join(sorted(bible["classes"])))]
    fw, fh = bible["classes"][size_class]
    try:
        w, h, rows = read_png(open(path, "rb").read())
    except (ValueError, struct.error) as e:
        return ["export contract: %s" % e]

    # 1. Frame dimensions match the declared size_class.
    if w % fw or h % fh:
        fails.append("check 1 frame dimensions: %dx%d sheet is not a whole grid of %dx%d "
                     "(size_class %s)" % (w, h, fw, fh, size_class))
        return fails                      # every later check indexes by that grid
    cols, sheet_rows = w // fw, h // fh

    # 2. Sheet width == frame_count * frame_w; height a whole multiple of frame_h.
    if frames is not None and w != frames * fw:
        fails.append("check 2 grid: sheet is %d frames wide (%d px), brief declared %d"
                     % (cols, w, frames))

    def frame(i):
        cx, cy = (i % cols) * fw, (i // cols) * fh
        return [row[cx:cx + fw] for row in rows[cy:cy + fh]]

    count = cols * sheet_rows
    opaque = [px for row in rows for px in row if px[3]]

    # 3. Palette conformance, and no anti-aliasing.
    partial = {px for row in rows for px in row if 0 < px[3] < 255}
    if partial:
        fails.append("check 3 palette: %d semi-transparent value(s) (e.g. alpha=%d) — alpha is "
                     "binary in this tree; a soft edge is anti-aliasing "
                     "(export_contract.forbidden)" % (len(partial), sorted(partial)[0][3]))
    used = {"#%02x%02x%02x" % px[:3] for px in opaque}
    off = sorted(used - bible["colors"])
    if off:
        fails.append("check 3 palette: %d off-palette color(s) not in ART_BIBLE: %s%s"
                     % (len(off), ", ".join(off[:8]), " ..." if len(off) > 8 else ""))
    if len(used) > len(bible["colors"]):
        fails.append("check 3 palette: %d distinct colors exceeds the ART_BIBLE palette's %d"
                     % (len(used), len(bible["colors"])))

    # 4. Ramp step count per hue matches ramp_steps (AB-004: a per-surface shading budget,
    #    not a ramp's length — the ramps themselves are 5/4/3-entry pools).
    for name, ramp in sorted(bible["ramps"].items()):
        hit = used & set(ramp)
        if len(hit) > bible["ramp_steps"]:
            fails.append("check 4 ramp steps: %d values from ramp %r, budget is ramp_steps=%d (%s)"
                         % (len(hit), name, bible["ramp_steps"], ", ".join(sorted(hit))))

    # 5. The pivot row is non-transparent — the sprite stands on the content box's bottom edge
    #    (SPRITESHEET_SPEC §5) instead of floating inside it.
    #    Ceiling: satisfied by ANY frame, because jump/fall/die legitimately leave the ground and
    #    a per-frame rule would false-fail them. Catches the real defect (a sheet cropped to the
    #    sprite's bounding box, or art centered in the box) without punishing airborne states.
    grounded = []
    for i in range(count):
        bottom = frame(i)[fh - 1]
        if any(px[3] for px in bottom):
            grounded.append(i)
    if not grounded:
        fails.append("check 5 pivot: no frame touches the content box's bottom row — the sprite "
                     "floats above its feet-center pivot in all %d frames" % count)
    else:
        # ANY-frame, like the grounding rule above: the defect this hunts (a bbox-cropped or
        # centered-in-box sheet) offsets EVERY frame, while a legitimate stride extreme plants
        # its foot off-center in SOME frames under stable-camera registration. Two legal shapes:
        # contact inside the middle third (upright support gathered under the body), or contact
        # STRADDLING the center column (prone/wide support — a crawl grounds hands at the front
        # and knees at the rear, never in the middle). A mis-registered sheet has neither.
        def over_pivot(g):
            xs = [x for x, px in enumerate(frame(g)[fh - 1]) if px[3]]
            return (any(fw // 3 <= x <= fw * 2 // 3 for x in xs)
                    or (min(xs) < fw // 2 < max(xs)))
        if not any(over_pivot(g) for g in grounded):
            fails.append("check 5 pivot: no grounded frame's bottom-row contact is inside the "
                         "middle third or straddling the center — the sprite never stands over "
                         "its feet-center pivot (%d grounded frames)" % len(grounded))

    # 6. The corner pixel is fully transparent.
    if rows[0][0][3]:
        fails.append("check 6 background: corner pixel (0,0) has alpha=%d, expected 0 — the "
                     "background is not transparent" % rows[0][0][3])

    # 7. Frame count against the state's budget.
    if state is not None:
        if state not in bible["budgets"]:
            fails.append("check 7 frame count: %r is not an ART_BIBLE animation.frame_budgets "
                         "state (%s)" % (state, ", ".join(sorted(bible["budgets"]))))
        else:
            lo, hi = bible["budgets"][state]
            n = frames if frames is not None else count
            if not lo <= n <= hi:
                fails.append("check 7 frame count: %d frames for state %r, budget is [%d, %d]"
                             % (n, state, lo, hi))

    # 8. Anchored part: the anchor exists in the art and its mirror lands on the art too.
    #    Ceiling: this validates the stored origin_px against the pixels, not the engine's
    #    formula. It is still what makes A2 un-regressable — an anchor computed as `cw - x`
    #    is out of [0, cw-1] at x=0 and lands one column off the part everywhere else.
    if anchor is not None:
        ax, ay = anchor
        if not (0 <= ax < fw and 0 <= ay < fh):
            fails.append("check 8 anchor: origin_px (%d,%d) is outside the %dx%d content box — "
                         "anchors are sampled indices in [0, cw-1] (CHARACTER_COMPOSITING §1); "
                         "a value of cw is what `cw - x` produces at x=0" % (ax, ay, fw, fh))
        else:
            f0 = frame(0)
            mx = fw - 1 - ax
            if not f0[ay][ax][3]:
                fails.append("check 8 anchor: origin_px (%d,%d) is transparent in frame 0 — the "
                             "anchor does not exist in the art" % (ax, ay))
            elif not [row[::-1] for row in f0][ay][mx][3]:
                fails.append("check 8 anchor: the mirrored anchor cw-1-x = %d is transparent in "
                             "the flipped frame — the part will drift on facing-flip" % mx)
    return fails


# --------------------------------------------------------------------------- self-check

def demo():
    """One good sheet and one of each failure mode, asserted. No framework, no fixtures dir."""
    bible = load_bible()
    fw, fh = bible["classes"]["small"]
    ink, ember = "#241726", bible["ramps"]["ember"]

    def rgba(hexstr, a=255):
        return (int(hexstr[1:3], 16), int(hexstr[3:5], 16), int(hexstr[5:7], 16), a)

    # The blob is sized as a FRACTION of the frame, never in literal pixels: it has to land inside
    # check 5's middle third at whatever sizing.size_classes currently says, and ART_BIBLE.yaml
    # rescaled those once already (AB-005). Hardcoded coordinates made this selftest fail on the
    # amendment rather than on a real defect.
    bx0, bx1 = fw * 2 // 5, fw * 3 // 5
    by0 = fh // 4

    def sheet(n=2, colors=None, ground=True, corner=None, alpha=255):
        colors = colors or [ink] + ember[:3]
        rows = [[(0, 0, 0, 0)] * (fw * n) for _ in range(fh)]
        for i in range(n):
            ox = i * fw
            for y in range(by0, fh):                    # a blob standing on the bottom edge
                for x in range(bx0, bx1 + 1):
                    if not ground and y >= fh - 1:
                        continue
                    rows[y][ox + x] = rgba(colors[(x + y) % len(colors)], alpha)
        if corner:
            rows[0][0] = rgba(corner)
        return write_png(fw * n, fh, rows)

    fd, tmp = tempfile.mkstemp(suffix=".png")
    os.close(fd)

    def run(png, **kw):
        with open(tmp, "wb") as fh_:
            fh_.write(png)
        return check_sheet(tmp, "small", bible=bible, **kw)

    ok = run(sheet(), state="idle", frames=2, anchor=(fw // 2, fh * 5 // 8))
    assert ok == [], ok

    bad = [
        # (label, failures, kwargs)
        ("off-palette", run(sheet(colors=[ink, "#ff00ff"])), "check 3 palette"),
        ("anti-aliased edge", run(sheet(alpha=128)), "check 3 palette"),
        ("too many ramp steps", run(sheet(colors=ember)), "check 4 ramp steps"),
        ("floating sprite", run(sheet(ground=False)), "check 5 pivot"),
        ("opaque background", run(sheet(corner=ink)), "check 6 background"),
    ]
    for label, fails, want in bad:
        assert any(f.startswith(want) for f in fails), (label, fails)

    # Grid, frame count and anchor failures ride the same good sheet with wrong declarations.
    assert any(f.startswith("check 2 grid") for f in run(sheet(2), frames=6))
    assert any(f.startswith("check 7 frame count") for f in run(sheet(2), state="walk"))
    assert any(f.startswith("check 8 anchor") for f in run(sheet(), anchor=(fw, 20))), "cw - x"
    assert any(f.startswith("check 8 anchor") for f in run(sheet(), anchor=(2, 2))), "empty px"

    # A sheet whose width is not a whole number of frames.
    odd = write_png(fw + 3, fh, [[(0, 0, 0, 0)] * (fw + 3) for _ in range(fh)])
    assert any(f.startswith("check 1 frame dimensions") for f in run(odd))
    # A non-RGBA sheet fails the export contract rather than crashing.
    assert run(b"not a png at all")[0].startswith("export contract")
    os.remove(tmp)

    print("art_check selftest: ok (%d colors, %d ramps, ramp_steps=%d, %d states)"
          % (len(bible["colors"]), len(bible["ramps"]), bible["ramp_steps"], len(bible["budgets"])))


def main(argv):
    if "--selftest" in argv:
        demo()
        return 0
    path, kw = None, {}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("--class", "--state", "--frames", "--anchor"):
            if i + 1 >= len(argv):
                print("%s needs a value" % a)
                return 2
            kw[a[2:]] = argv[i + 1]
            i += 2
            continue
        if a.startswith("-"):
            print(__doc__)
            return 2
        path, i = a, i + 1
    if not path or "class" not in kw:
        print(__doc__)
        return 2
    try:
        frames = int(kw["frames"]) if "frames" in kw else None
        anchor = tuple(int(v) for v in kw["anchor"].split(",")) if "anchor" in kw else None
        if anchor is not None and len(anchor) != 2:
            raise ValueError("--anchor takes x,y")
        fails = check_sheet(path, kw["class"], kw.get("state"), frames, anchor)
    except (OSError, ValueError) as e:
        print("art_check: %s" % e)
        return 2
    for f in fails:
        print("FAIL %s" % f)
    if fails:
        print("\n%s: %d check(s) failed — reject, do not send to the §5 human gate"
              % (os.path.basename(path), len(fails)))
        return 1
    print("%s: all checks passed — ready for the ART_GENERATION_RUNBOOK §5 review"
          % os.path.basename(path))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
