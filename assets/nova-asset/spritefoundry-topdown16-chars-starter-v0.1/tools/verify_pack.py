#!/usr/bin/env python3
"""SpriteFoundry - Top-Down 16 Chars Starter: pack verifier.

Python 3, standard library only. Deliberately independent of
tools/build_pack.py: this script reads the files that ship and the pack's own
claims in README.md, and fails loudly whenever the two disagree.

Checks
  1  every frame PNG is exactly 16x16, 8-bit RGBA, non-interlaced
  2  every opaque pixel is a colour from Pack 1's palette, re-read at run time
     (from Pack 1's builder when it sits next to this pack, otherwise from
     tools/palette_reference.txt) - there is no second, hardcoded copy of the
     colours anywhere in this file
  3  no anti-aliasing: alpha is only ever 0 or 255
  4  every archetype x state x direction exists, with the frame count the
     README declares for that state, and nothing unexpected in chars/
  5  README.md vs disk: the Contents counts, the state and archetype tables,
     the file index, the frame-count claims and the slicing geometry all
     agree with the files actually present
  6  every sheet - the six per-animation sheets and the combined sheet - is
     compared against its frame files pixel by pixel, and the combined
     sheet's CSV index is checked against the sheet's pixels and the frames
  7  no scratch files: no .DS_Store, editor backups, __pycache__, *.pyc

Run:   python3 tools/verify_pack.py      exit 0 = every check passed
       python3 tools/verify_pack.py -v   also list every file that was checked
"""
import csv
import re
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIRS = ["down", "left", "right", "up"]     # canonical order, also sheet row order
TILE = 16
PACK1_BUILDER = "topdown16-complete/tools/build_pack.py"
PALETTE_REF = "tools/palette_reference.txt"
VERBOSE = "-v" in sys.argv[1:]

FAILS = []
CHECKS = [0]


def fail(msg):
    FAILS.append(msg)
    print("  FAIL " + msg)


def ok(msg):
    CHECKS[0] += 1
    print("  ok   " + msg)


def head(title):
    print("\n== %s ==" % title)


def expect(cond, good, bad):
    if cond:
        ok(good)
    else:
        fail(bad)
    return cond


# --------------------------------------------------------------- PNG codec ---
class Img(object):
    __slots__ = ("w", "h", "d", "depth", "ctype", "interlace", "path")

    def px(self, x, y):
        i = (y * self.w + x) * 4
        return tuple(self.d[i:i + 4])


def read_png(path):
    """Decode an 8-bit PNG into RGBA bytes. Raises ValueError with a reason."""
    path = Path(path)
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("%s is not a PNG (bad signature)" % path.name)
    pos, idat = 8, b""
    w = h = depth = ctype = interlace = None
    while pos + 8 <= len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + ln]
        if len(body) != ln:
            raise ValueError("%s: truncated %s chunk" % (path.name, tag))
        crc = struct.unpack(">I", data[pos + 8 + ln:pos + 12 + ln])[0]
        if zlib.crc32(tag + body) & 0xFFFFFFFF != crc:
            raise ValueError("%s: bad CRC in %s chunk" % (path.name, tag))
        pos += 12 + ln
        if tag == b"IHDR":
            w, h, depth, ctype, _comp, _filt, interlace = struct.unpack(
                ">IIBBBBB", body)
        elif tag == b"IDAT":
            idat += body
        elif tag == b"IEND":
            break
    if w is None or w == 0 or h == 0:
        raise ValueError("%s: no usable IHDR" % path.name)
    if depth != 8 or ctype != 6:
        raise ValueError("%s: %d-bit colortype %d, not 8-bit RGBA"
                         % (path.name, depth, ctype))
    if interlace != 0:
        raise ValueError("%s: interlaced, not supported" % path.name)
    raw = zlib.decompress(idat)
    stride = w * 4
    if len(raw) != (stride + 1) * h:
        raise ValueError("%s: IDAT is %d bytes, expected %d"
                         % (path.name, len(raw), (stride + 1) * h))
    im = Img()
    im.w, im.h = w, h
    im.depth, im.ctype, im.interlace = depth, ctype, interlace
    im.path = str(path)
    im.d = bytearray(stride * h)
    prev = bytearray(stride)
    p = 0
    for y in range(h):
        f = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if f == 1:
            for i in range(4, stride):
                line[i] = (line[i] + line[i - 4]) & 0xFF
        elif f == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif f == 3:
            for i in range(stride):
                a = line[i - 4] if i >= 4 else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif f == 4:
            for i in range(stride):
                a = line[i - 4] if i >= 4 else 0
                b = prev[i]
                c = prev[i - 4] if i >= 4 else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        elif f != 0:
            raise ValueError("%s: row %d uses unknown filter %d"
                             % (path.name, y, f))
        im.d[y * stride:(y + 1) * stride] = line
        prev = line
    return im


# ----------------------------------------------------------------- palette ---
def parse_pairs(text):
    return [(m.group(1), m.group(2).lower()) for m in re.finditer(
        r'\(\s*"([A-Za-z0-9_]+)"\s*,\s*"(#[0-9a-fA-F]{6})"\s*\)', text)]


def read_palette_ref(path):
    base, extra = [], []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[0] in ("base", "ext"):
            (base if parts[0] == "base" else extra).append(
                (parts[1], parts[2].lower()))
    return base, extra


def load_palette(root):
    """Pack 1's palette, re-read at run time. Nothing is hardcoded here.

    Preferred source: Pack 1's own builder next to this pack (the same source
    tools/build_pack.py paints from). Fallback: tools/palette_reference.txt,
    the frozen copy that ships with this pack, so verification still runs on a
    freshly extracted zip with Pack 1 nowhere near it.
    """
    from_builder = None
    builder_path = None
    for cand in (root.parent / PACK1_BUILDER, root / ".." / PACK1_BUILDER):
        try:
            if cand.is_file():
                builder_path = cand
                break
        except OSError:
            pass
    if builder_path is not None:
        text = builder_path.read_text(encoding="utf-8")
        cut = text.find("PALETTE +=")
        from_builder = parse_pairs(text[:cut] if cut > 0 else text)
    ref_base, ref_extra = ([], [])
    if (root / PALETTE_REF).is_file():
        ref_base, ref_extra = read_palette_ref(root / PALETTE_REF)
    if from_builder:
        if ref_base:
            if from_builder == ref_base:
                ok("%s agrees with Pack 1's builder (%d colours)"
                   % (PALETTE_REF, len(ref_base)))
            else:
                bad = set(from_builder) ^ set(ref_base)
                fail("%s has drifted from Pack 1's builder: %d colour(s) differ,"
                     " e.g. %s" % (PALETTE_REF, len(bad), sorted(bad)[:4]))
        return from_builder, "Pack 1's builder %s" % PACK1_BUILDER
    if ref_base:
        return ref_base, PALETTE_REF
    fail("no palette source: neither %s nor %s is readable"
         % (PACK1_BUILDER, PALETTE_REF))
    return [], "none"


# ------------------------------------------------------------------ README ---
def flat(text):
    """README with its line breaks collapsed, for claims that wrap."""
    return re.sub(r"\s+", " ", text)


def section(text, title):
    """The body of one '## title' section."""
    m = re.search(r"^## %s\b(.*?)(?=^## |\Z)" % re.escape(title), text,
                  re.S | re.M)
    return m.group(1) if m else ""


def parse_contents(text):
    got = {}
    for line in text.splitlines():
        m = re.match(r"^\|\s*`([a-z]+)/`\s*\|\s*(\d+)\s*\|", line)
        if m:
            got[m.group(1)] = int(m.group(2))
        m = re.match(r"^\|\s*root\s*\|\s*(\d+)\s*\|", line)
        if m:
            got["root"] = int(m.group(1))
    return got


def parse_states(text):
    out = []
    for line in text.splitlines():
        m = re.match(r"^\|\s*`([a-z_]+)`\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|"
                     r"\s*(.+?)\s*\|\s*(\d+) of (\d+)\s*\|", line)
        if m:
            out.append(dict(name=m.group(1), frames=int(m.group(2)),
                            fps=int(m.group(3)),
                            dirs=re.findall(r"`([a-z]+)`", m.group(4)),
                            coverage=(int(m.group(5)), int(m.group(6)))))
    return out


def parse_archetypes(text):
    out = []
    for line in text.splitlines():
        m = re.match(r"^\|\s*`([a-z_]+)` \(([^)]+)\)\s*\|\s*`chars/([a-z_]+)/`"
                     r"\s*\|\s*(.+?)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|", line)
        if m:
            out.append(dict(key=m.group(1), label=m.group(2),
                            folder=m.group(3),
                            states=re.findall(r"`([a-z_]+)`", m.group(4)),
                            per_dir=int(m.group(5)), total=int(m.group(6))))
    return out


def parse_anim_sheets(text):
    """The per-animation sheet rows of the file index, with their geometry."""
    out = []
    for line in text.splitlines():
        m = re.match(r"^\|\s*`(sheets/([a-z_]+)_([a-z_]+)_sheet\.png)`\s*\|\s*"
                     r"([^|]+?)\s*\|", line)
        if not m or m.group(2) == "combined":
            continue
        desc = m.group(4)
        g = re.search(r"(\d+) columns x (\d+) rows", desc)
        wh = re.search(r"(\d+)x(\d+) px", desc)
        order = None
        om = re.search(r"row order (.*)$", desc)
        if om:
            order = []
            for tok in om.group(1).split(","):
                tok = tok.strip()
                if tok in DIRS:
                    order.append(tok)
                else:
                    break
        out.append(dict(
            path=m.group(1), arch=m.group(2), state=m.group(3),
            cols=int(g.group(1)) if g else None,
            rows=int(g.group(2)) if g else None,
            w=int(wh.group(1)) if wh else None,
            h=int(wh.group(2)) if wh else None,
            order=order or None))
    return out


def index_paths(section_text):
    """Every file path the file index names, as pack-relative posix paths."""
    out = set()
    for tok in re.findall(r"`([^`]+)`", section_text):
        tok = tok.strip()
        if "<" in tok or ">" in tok or "..." in tok:
            continue
        if not re.search(r"\.(png|csv|py|txt|md)$", tok):
            continue
        if "/" not in tok and not (ROOT / tok).is_file():
            continue          # placeholders like frame_NN.png
        out.add(tok)
    return out


FRAME_RANGE = re.compile(r"`(chars/[^`]+/frame_)(\d\d)\.png`\s*\.\.\.\s*"
                         r"`frame_(\d\d)\.png`")


def index_implied(section_text):
    """Paths the index stands for, with its 'frame_01.png ... frame_04.png'
    shorthand expanded into the frames it implies."""
    out = set(index_paths(section_text))
    for m in FRAME_RANGE.finditer(section_text):
        prefix, first, last = m.group(1), int(m.group(2)), int(m.group(3))
        for i in range(first, last + 1):
            out.add("%s%02d.png" % (prefix, i))
    return out


def claim(pattern, text, what):
    m = re.search(pattern, text)
    if not m:
        fail("README has no '%s' claim I can find (pattern %s)" % (what, pattern))
        return None
    return m


# -------------------------------------------------------------------- main ---
def main():
    global PALETTE_RGB
    print("SpriteFoundry - Top-Down 16 Chars Starter: verifying %s" % ROOT)

    head("palette source")
    pairs, pal_source = load_palette(ROOT)
    if not pairs:
        print("\n== summary ==\n  cannot verify without a palette")
        return 1
    PALETTE_RGB = set((int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
                      for _n, h in pairs)
    ok("%d colours from %s" % (len(pairs), pal_source))
    want_colours = len(pairs)

    head("README")
    readme_path = ROOT / "README.md"
    if not readme_path.is_file():
        fail("README.md is missing from the pack root")
        return 1
    readme = readme_path.read_text(encoding="utf-8")
    fl = flat(readme)
    contents = parse_contents(readme)
    states = parse_states(readme)
    arches = parse_archetypes(readme)
    anim_idx = parse_anim_sheets(readme)
    idx_section = section(
        readme, "File index - what each file is, and where you can see it")
    idx = index_paths(idx_section)
    idx_all = index_implied(idx_section)
    for name, got, want in (
            ("Contents table rows", len(contents), 5),
            ("state rows", len(states), None),
            ("archetype rows", len(arches), None),
            ("per-animation sheet rows in the index", len(anim_idx), None),
            ("file index path count", len(idx), None)):
        expect(got > 0 and (want is None or got == want),
               "%s parsed: %d" % (name, got),
               "%s did not parse (%d found)" % (name, got))
    if FAILS:
        print("\n== summary ==\n  %d failure(s) before the file checks could run"
              % len(FAILS))
        return 1

    head("frames on disk")
    on_disk = {}
    for f in sorted((ROOT / "chars").rglob("*")):
        if f.is_file():
            on_disk[f.relative_to(ROOT).as_posix()] = f
    expect((ROOT / "chars").is_dir(), "chars/ exists", "chars/ is missing")
    stray = [p for p in on_disk
             if not re.match(r"^chars/[a-z_]+/[a-z_]+/[a-z_]+/frame_\d\d\.png$", p)]
    expect(not stray, "every file under chars/ is <arch>/<state>/<dir>/frame_NN.png",
           "unexpected file(s) under chars/: %s" % sorted(stray)[:5])

    # ---- 4. coverage: every archetype x state x direction, declared count ----
    declared = dict((s["name"], s) for s in states)
    combos = 0
    for a in arches:
        per_dir = 0
        for st in a["states"]:
            if st not in declared:
                fail("%s: archetype %s claims state %s, which the states table "
                     "does not describe" % (readme_path.name, a["key"], st))
                continue
        if sorted(a["states"]) != sorted(declared):
            fail("archetype %s ships states %s, the states table declares %s"
                 % (a["key"], a["states"], sorted(declared)))
        for st in a["states"]:
            n = declared[st]["frames"]
            per_dir += n
            for d in DIRS:
                got = [p for p in on_disk
                       if p.startswith("chars/%s/%s/%s/" % (a["key"], st, d))]
                want = ["chars/%s/%s/%s/frame_%02d.png" % (a["key"], st, d, i + 1)
                        for i in range(n)]
                if sorted(got) != sorted(want):
                    fail("%s/%s/%s: %d frame file(s), README declares %d"
                         % (a["key"], st, d, len(got), n))
                else:
                    combos += 1
        if per_dir != a["per_dir"]:
            fail("archetype %s: README says %d frames per direction, its state "
                 "list sums to %d" % (a["key"], a["per_dir"], per_dir))
        if a["total"] != per_dir * len(DIRS):
            fail("archetype %s: README says %d frame PNGs, %dx%d = %d"
                 % (a["key"], a["total"], per_dir, len(DIRS), per_dir * len(DIRS)))
        n_got = len([p for p in on_disk if p.startswith("chars/%s/" % a["key"])])
        if n_got != a["total"]:
            fail("archetype %s: README says %d frame PNGs, disk has %d"
                 % (a["key"], a["total"], n_got))
    expect(combos == len(arches) * len(declared) * len(DIRS),
           "all %d archetype x state x direction combos present with the declared "
           "frame count" % combos,
           "only %d of %d combos are complete"
           % (combos, len(arches) * len(declared) * len(DIRS)))
    for s in states:
        expect(s["dirs"] == DIRS and s["coverage"] == (len(DIRS), len(DIRS)),
               "state %s declares all four directions" % s["name"],
               "state %s declares %s, not all four directions"
               % (s["name"], s["dirs"]))

    # ---- 1/2/3. size, RGBA, palette, alpha -----------------------------------
    head("frames: 16x16, RGBA, palette, no anti-aliasing")
    frames = {}
    bad_size = bad_pal = bad_alpha = 0
    used_colours = set()
    for rel, path in sorted(on_disk.items()):
        try:
            im = read_png(path)
        except ValueError as e:
            fail(str(e))
            bad_size += 1
            continue
        frames[rel] = im
        if (im.w, im.h) != (TILE, TILE):
            bad_size += 1
            fail("%s is %dx%d, not 16x16" % (rel, im.w, im.h))
        outside = set()
        for i in range(0, len(im.d), 4):
            a = im.d[i + 3]
            if a not in (0, 255):
                bad_alpha += 1
                if bad_alpha <= 3:
                    fail("%s has an anti-aliased pixel at alpha %d" % (rel, a))
            elif a:
                rgb = (im.d[i], im.d[i + 1], im.d[i + 2])
                used_colours.add(rgb)
                if rgb not in PALETTE_RGB:
                    outside.add(rgb)
        if outside:
            bad_pal += 1
            fail("%s uses %d colour(s) outside Pack 1's palette: %s"
                 % (rel, len(outside), sorted(outside)[:4]))
    if not bad_size:
        ok("all %d frames are exactly 16x16, 8-bit RGBA (colortype 6)"
           % len(frames))
    if not bad_alpha:
        ok("no anti-aliased pixels: alpha is only 0 or 255 in all %d frames"
           % len(frames))
    if not bad_pal:
        ok("every opaque pixel in all %d frames is one of Pack 1's %d colours"
           % (len(frames), want_colours))

    # ---- palette claims in the README ---------------------------------------
    m = claim(r"one of the \*\*(\d+) colours of Pack 1", fl,
              "every colour is one of Pack 1's N")
    if m:
        expect(int(m.group(1)) == want_colours,
               "README's intro bullet names the %d-colour palette" % want_colours,
               "README says N=%s, Pack 1's palette has %d"
               % (m.group(1), want_colours))
    m = claim(r"same (\d+) colours as Pack 1", fl, "same N colours as Pack 1")
    if m:
        expect(int(m.group(1)) == want_colours,
               "README's palette section names the same %d colours" % want_colours,
               "README says the same %s colours, Pack 1 has %d"
               % (m.group(1), want_colours))
    m = claim(r"This version uses (\d+) of the (\d+)", fl,
              "this version uses N of the M colours")
    if m:
        expect((int(m.group(1)), int(m.group(2))) == (len(used_colours), want_colours),
               "README is accurate about how many colours the frames use: "
               "%d of %d" % (len(used_colours), want_colours),
               "README says %s of %s colours are used, the frames use %d of %d"
               % (m.group(1), m.group(2), len(used_colours), want_colours))

    # ---- 6. sheets vs frames ------------------------------------------------
    head("sheets vs frames: pixel by pixel")
    if len(anim_idx) != len(arches) * len(declared):
        fail("index lists %d per-animation sheets, but %d archetypes x %d states "
             "= %d" % (len(anim_idx), len(arches), len(declared),
                       len(arches) * len(declared)))
    sheet_fails = 0
    for s in anim_idx:
        n = declared.get(s["state"], {}).get("frames")
        if n is None:
            fail("index names sheet %s for an undeclared state" % s["path"])
            continue
        if s["order"] != DIRS:
            sheet_fails += 1
            fail("%s claims row order %s, not %s"
                 % (s["path"], s["order"], DIRS))
        if (s["cols"], s["rows"]) != (n, len(DIRS)):
            sheet_fails += 1
            fail("%s claims %sx%s cells, but %s has %d frames per direction"
                 % (s["path"], s["cols"], s["rows"], s["state"], n))
        path = ROOT / s["path"]
        if not path.is_file():
            sheet_fails += 1
            fail("%s is in the index but not on disk" % s["path"])
            continue
        try:
            sheet = read_png(path)
        except ValueError as e:
            sheet_fails += 1
            fail(str(e))
            continue
        if (sheet.w, sheet.h) != (s["w"], s["h"]):
            sheet_fails += 1
            fail("%s is %dx%d, the index says %dx%d"
                 % (s["path"], sheet.w, sheet.h, s["w"], s["h"]))
        if (sheet.w, sheet.h) != (TILE * n, TILE * len(DIRS)):
            sheet_fails += 1
            fail("%s is %dx%d, expected %dx%d for %d frames x %d directions"
                 % (s["path"], sheet.w, sheet.h, TILE * n, TILE * len(DIRS),
                    n, len(DIRS)))
        diffs = 0
        for r, d in enumerate(DIRS):
            for i in range(n):
                rel = "chars/%s/%s/%s/frame_%02d.png" % (s["arch"], s["state"], d, i + 1)
                fr = frames.get(rel)
                if fr is None:
                    diffs += 1
                    fail("%s cell (row %s, frame %d) has no frame file %s"
                         % (s["path"], d, i + 1, rel))
                    continue
                if not block_matches(sheet, i * TILE, r * TILE, fr):
                    diffs += 1
                    if diffs <= 3:
                        fail("%s cell (row %s, frame %d) does not match %s"
                             % (s["path"], d, i + 1, rel))
        if not diffs:
            ok("%s: %d cells match their frame files exactly"
               % (s["path"], n * len(DIRS)))
        else:
            sheet_fails += 1

    # ---- combined sheet + CSV ----------------------------------------------
    comb_path = ROOT / "sheets/combined_chars_sheet.png"
    csv_path = ROOT / "sheets/combined_chars_sheet.csv"
    m = claim(r"Combined sheet\*\*[^*]*\*\*(\d+) columns x (\d+) rows = "
              r"(\d+)x(\d+) px", fl, "combined sheet geometry")
    comb_geo = None
    if m:
        comb_geo = tuple(int(m.group(i)) for i in (1, 2, 3, 4))
        want_rows = len(arches) * len(declared) * len(DIRS)
        expect(comb_geo == (max(s["frames"] for s in states), want_rows,
                            TILE * max(s["frames"] for s in states),
                            TILE * want_rows),
               "README's combined-sheet geometry %dx%d cells = %dx%d px matches "
               "%d archetypes x %d states x %d directions"
               % (comb_geo + (len(arches), len(declared), len(DIRS))),
               "README's combined-sheet geometry %s does not match the pack"
               % (comb_geo,))
    if comb_path.is_file() and csv_path.is_file() and comb_geo:
        try:
            comb = read_png(comb_path)
        except ValueError as e:
            comb = None
            fail(str(e))
        if comb is not None:
            expect((comb.w, comb.h) == (comb_geo[2], comb_geo[3]),
                   "combined_chars_sheet.png really is %dx%d px"
                   % (comb.w, comb.h),
                   "combined_chars_sheet.png is %dx%d, README says %dx%d"
                   % (comb.w, comb.h, comb_geo[2], comb_geo[3]))
            rows = list(csv.reader(csv_path.open(newline="", encoding="utf-8")))
            hdr = rows[0] if rows else []
            expect(hdr == ["index", "file", "col", "row", "x", "y", "width",
                           "height"],
                   "CSV header is index,file,col,row,x,y,width,height",
                   "CSV header is %s" % (hdr,))
            want_sequence = []
            for a in arches:
                for st in a["states"]:
                    for d in DIRS:
                        for i in range(declared[st]["frames"]):
                            want_sequence.append(
                                "chars/%s/%s/%s/frame_%02d.png"
                                % (a["key"], st, d, i + 1))
            body = rows[1:]
            csv_ok = True
            if len(body) != len(want_sequence):
                csv_ok = False
                fail("CSV lists %d cells, the pack has %d frames"
                     % (len(body), len(want_sequence)))
            covered = set()
            cell_diffs = missing = 0
            for k, row in enumerate(body):
                try:
                    idx_n, rel, col, rw, x, y, w, h = (
                        int(row[0]), row[1], int(row[2]), int(row[3]),
                        int(row[4]), int(row[5]), int(row[6]), int(row[7]))
                except (IndexError, ValueError):
                    csv_ok = False
                    fail("CSV line %d is malformed: %s" % (k + 2, row))
                    continue
                if idx_n != k:
                    csv_ok = False
                    fail("CSV line %d has index %d, expected %d"
                         % (k + 2, idx_n, k))
                if k < len(want_sequence) and rel != want_sequence[k]:
                    csv_ok = False
                    fail("CSV line %d is %s, the README row order says %s"
                         % (k + 2, rel, want_sequence[k]))
                if (col, rw, x, y, w, h) != (col, rw, (col - 1) * TILE,
                                             (rw - 1) * TILE, TILE, TILE):
                    csv_ok = False
                    fail("CSV line %d cell geometry x,y,w,h = %d,%d,%d,%d does "
                         "not match col %d row %d" % (k + 2, x, y, w, h, col, rw))
                covered.add((rw, col))
                fr = frames.get(rel)
                if fr is None:
                    missing += 1
                    csv_ok = False
                    fail("CSV names %s, which is not on disk" % rel)
                elif not block_matches(comb, x, y, fr):
                    cell_diffs += 1
                    csv_ok = False
                    if cell_diffs <= 3:
                        fail("combined sheet cell %d,%d does not match %s"
                             % (x, y, rel))
            if sorted(set(want_sequence)) != sorted(frames):
                csv_ok = False
                fail("CSV does not list every frame exactly once")
            blank_diffs = 0
            for rw in range(1, comb_geo[1] + 1):
                for col in range(1, comb_geo[0] + 1):
                    if (rw, col) in covered:
                        continue
                    if not block_transparent(comb, (col - 1) * TILE,
                                             (rw - 1) * TILE):
                        blank_diffs += 1
                        if blank_diffs <= 3:
                            fail("combined sheet cell col %d row %d is not in "
                                 "the CSV but is not empty" % (col, rw))
            if csv_ok and sheet_fails == 0:
                ok("combined sheet: %d CSV cells match their frame files pixel "
                   "for pixel, and every cell not in the CSV is empty"
                   % len(body))
            if blank_diffs:
                sheet_fails += 1
    else:
        fail("combined sheet, CSV or its README geometry line is missing")

    # ---- 5. README vs disk --------------------------------------------------
    head("README vs disk")
    disk_files = set(f.relative_to(ROOT).as_posix()
                     for f in ROOT.rglob("*") if f.is_file())
    for name, folder in (("chars", "chars"), ("sheets", "sheets"),
                         ("preview", "preview"), ("tools", "tools")):
        if name not in contents:
            fail("Contents table has no `%s/` row" % folder)
            continue
        n_disk = len([p for p in disk_files if p.startswith(folder + "/")])
        expect(contents[name] == n_disk,
               "Contents table: %s/ holds %d files" % (folder, n_disk),
               "Contents table says %s/ holds %d files, disk has %d"
               % (folder, contents[name], n_disk))
    if "root" in contents:
        n_root = len([p for p in disk_files if "/" not in p])
        expect(contents["root"] == n_root,
               "Contents table: pack root holds %d files" % n_root,
               "Contents table says the root holds %d files, disk has %d"
               % (contents["root"], n_root))
    else:
        fail("Contents table has no `root` row")

    m = claim(r"\*\*(\d+) frame PNGs\*\* in `chars/`", fl, "N frame PNGs in chars/")
    if m:
        n_chars = len([p for p in disk_files if p.startswith("chars/")])
        expect(int(m.group(1)) == n_chars,
               "README's frame count (%d frame PNGs) matches chars/"
               % n_chars,
               "README says %s frame PNGs, chars/ holds %d"
               % (m.group(1), n_chars))
    m = claim(r"plus (\d+) per-animation sheets", fl, "plus N per-animation sheets")
    if m:
        n_sheets = len([p for p in disk_files
                        if re.match(r"^sheets/(?!combined)[a-z_]+_[a-z_]+_sheet\.png$", p)])
        expect(int(m.group(1)) == n_sheets,
               "README's sheet count (%d per-animation sheets) matches sheets/"
               % n_sheets,
               "README says %s per-animation sheets, sheets/ holds %d"
               % (m.group(1), n_sheets))

    m = claim(r"A walk sheet is therefore (\d+) columns x (\d+) rows = (\d+)x(\d+) px",
              fl, "walk sheet geometry")
    if m:
        walk = declared.get("walk")
        want = (walk["frames"] if walk else None, len(DIRS),
                TILE * (walk["frames"] if walk else 0), TILE * len(DIRS))
        got = tuple(int(m.group(i)) for i in (1, 2, 3, 4))
        walk_files = [p for p in disk_files
                      if p.startswith("sheets/") and p.endswith("_walk_sheet.png")]
        dims_ok = True
        for p in walk_files:
            im_w, im_h = png_dims(ROOT / p)
            if (im_w, im_h) != (got[2], got[3]):
                dims_ok = False
                fail("%s is %dx%d, README says a walk sheet is %dx%d"
                     % (p, im_w, im_h, got[2], got[3]))
        expect(got == want and dims_ok,
               "README's walk-sheet geometry %dx%d px matches every walk sheet"
               % (got[2], got[3]),
               "README says a walk sheet is %s, the states table implies %s"
               % (got, want))

    # the file index must name exactly the files on disk
    missing_on_disk = sorted(p for p in idx if p not in disk_files)
    missing_in_index = sorted(p for p in disk_files if p not in idx_all)
    expect(not missing_on_disk,
           "every path in the file index exists on disk (%d paths)" % len(idx),
           "file index names %d path(s) that are not on disk: %s"
           % (len(missing_on_disk), missing_on_disk[:5]))
    expect(not missing_in_index,
           "every file in the pack is named in the file index (%d files)"
           % len(disk_files),
           "file index omits %d file(s) that are on disk: %s"
           % (len(missing_in_index), missing_in_index[:5]))
    n_frame_rows = len(FRAME_RANGE.findall(idx_section))
    expect(n_frame_rows == len(arches) * len(declared) * len(DIRS),
           "the file index documents all %d frame folders" % n_frame_rows,
           "the file index documents %d frame folders, the pack has %d"
           % (n_frame_rows, len(arches) * len(declared) * len(DIRS)))

    # per-file dimensions the index states, and the dimensions in filenames
    head("README vs disk: declared dimensions")
    dim_bad = 0
    for line in section(readme, "File index - what each file is, and where you can see it").splitlines():
        mm = re.match(r"^\|\s*`([^`]+\.png)`\s*\|\s*([^|]+?)\s*\|", line)
        if not mm:
            continue
        rel, desc = mm.group(1), mm.group(2)
        path = ROOT / rel
        if not path.is_file():
            continue
        w, h = png_dims(path)
        wh = re.search(r"(\d+)x(\d+) px", desc)
        if wh and (w, h) != (int(wh.group(1)), int(wh.group(2))):
            dim_bad += 1
            fail("%s is %dx%d, the index says %sx%s px"
                 % (rel, w, h, wh.group(1), wh.group(2)))
        nm = re.search(r"_(\d+)x(\d+)\.png$", rel)
        if nm and (w, h) != (int(nm.group(1)), int(nm.group(2))):
            dim_bad += 1
            fail("%s is %dx%d, its filename says %sx%s"
                 % (rel, w, h, nm.group(1), nm.group(2)))
    if not dim_bad:
        ok("every PNG's real size matches the size the index states for it")
    m = re.search(r"labelled \((\d+)x(\d+)\)", fl)
    if m:
        cs = ROOT / "preview/contact_sheet_zoom.png"
        if cs.is_file():
            w, h = png_dims(cs)
            expect((w, h) == (int(m.group(1)), int(m.group(2))),
                   "the contact sheet really is %dx%d as the index says"
                   % (w, h),
                   "contact_sheet_zoom.png is %dx%d, the index says %sx%s"
                   % (w, h, m.group(1), m.group(2)))
    else:
        fail("README does not state the contact sheet's size")

    # ---- 7. scratch files ---------------------------------------------------
    head("palette chart")
    chart = ROOT / "sheets/palette.png"
    if chart.is_file():
        try:
            cim = read_png(chart)
            seen = set()
            for i in range(0, len(cim.d), 4):
                if cim.d[i + 3]:
                    seen.add((cim.d[i], cim.d[i + 1], cim.d[i + 2]))
            missing = PALETTE_RGB - seen
            extra = seen - PALETTE_RGB
            expect(not missing and not extra,
                   "sheets/palette.png charts all %d palette colours and no others"
                   % len(PALETTE_RGB),
                   "sheets/palette.png is wrong: %d palette colour(s) missing, "
                   "%d colour(s) outside the palette"
                   % (len(missing), len(extra)))
        except ValueError as e:
            fail(str(e))
    else:
        fail("sheets/palette.png is missing")

    head("no scratch files")
    junk = [p for p in disk_files
            if (p.endswith((".pyc", ".pyo", ".bak", ".orig", ".rej", ".tmp",
                            ".swp", ".swo", "~", ".DS_Store"))
                or "__pycache__" in p or "/." in "/" + p)]
    junk += [p for p in disk_files if Path(p).name in (".DS_Store", "Thumbs.db")]
    expect(not junk, "no scratch files, editor backups, .DS_Store or __pycache__",
           "scratch file(s) in the pack: %s" % sorted(set(junk))[:5])
    for need in ("README.md", "LICENSE.txt", "tools/verify_pack.py",
                 "tools/build_pack.py", "tools/palette_reference.txt"):
        expect((ROOT / need).is_file(), "%s is present" % need,
               "%s is missing" % need)
    for need in ("chars", "sheets", "preview", "tools"):
        expect((ROOT / need).is_dir(), "%s/ is present at the pack root" % need,
               "%s/ is missing" % need)

    if VERBOSE:
        head("files checked")
        for p in sorted(disk_files):
            print("       %s" % p)

    problem_count = len(FAILS)
    print("\n== summary ==")
    print("  %d checks passed, %d failed  (%d frames, %d colours from %s)"
          % (CHECKS[0], problem_count, len(frames), len(used_colours), pal_source))
    if problem_count:
        print("\n  FAILED")
        for f in FAILS:
            print("    - " + f)
        return 1
    print("  ALL CHECKS PASSED")
    return 0


def block_matches(sheet, sx, sy, frame):
    """Is the 16x16 block at (sx, sy) of `sheet` byte-identical to `frame`?"""
    if sx < 0 or sy < 0 or sx + frame.w > sheet.w or sy + frame.h > sheet.h:
        return False
    for y in range(frame.h):
        s = ((sy + y) * sheet.w + sx) * 4
        f = y * frame.w * 4
        if sheet.d[s:s + frame.w * 4] != frame.d[f:f + frame.w * 4]:
            return False
    return True


def block_transparent(sheet, sx, sy):
    """Is the 16x16 block at (sx, sy) of `sheet` fully transparent?"""
    if sx < 0 or sy < 0 or sx + TILE > sheet.w or sy + TILE > sheet.h:
        return False
    for y in range(TILE):
        s = ((sy + y) * sheet.w + sx) * 4 + 3
        for x in range(TILE):
            if sheet.d[s + x * 4]:
                return False
    return True


def png_dims(path):
    """(w, h) from a PNG's IHDR, without decoding the pixels."""
    d = Path(path).read_bytes()
    if d[:8] != b"\x89PNG\r\n\x1a\n":
        return (0, 0)
    return struct.unpack(">II", d[16:24])


PALETTE_RGB = None   # Pack 1's colours as (r, g, b), filled in by main()


if __name__ == "__main__":
    sys.exit(main())
