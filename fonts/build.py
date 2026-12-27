#!/usr/bin/env python3
# Copyright (C) 2026 Motrani Abdelouahab
# SPDX-License-Identifier: LGPL-3.0-or-later
"""Build Bayan Mono from Kawkab Mono (SIL Open Font License 1.1).

Run: uv run --with fonttools --with skia-pathops python fonts/build.py SOURCE_DIR OUT_DIR [SCALE]

VTE shapes Arabic with presentation forms. Kawkab Mono has no glyphs for the
isolated forms, so an isolated letter with a vowel mark vanished. This points
each isolated form at the base letter's glyph. It also draws the font a little
smaller than Kawkab, with the regular strokes thickened so that Arabic looks as
bright as the Latin text beside it.
"""
import sys
import unicodedata

import pathops
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

NOTICE = ("Bayan Mono modifications copyright (c) 2026 Motrani Abdelouahab, "
          "with Reserved Font Name 'Bayan Mono'.")

# Which Kawkab weight each style is drawn from, and the size relative to Kawkab.
STYLES = {"Regular": ("Regular", 12), "Bold": ("Bold", 0)}
SCALE = 9.5 / 11  # Arabic at 9.5 pt beside 11 pt Latin text


def add_isolated_forms(font):
    cmap = font.getBestCmap()
    added = {}
    for code in range(0xFE80, 0xFEFD):
        parts = unicodedata.decomposition(chr(code)).split()
        if code in cmap or len(parts) != 2 or parts[0] != "<isolated>":
            continue
        base = int(parts[1], 16)
        if base in cmap:
            added[code] = cmap[base]
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap.update(added)
    return len(added)


def thicken(font, width):
    """Widen the strokes of the Arabic glyphs by @width font units."""
    if not width:
        return
    glyphs = font.getGlyphSet()
    cmap = font.getBestCmap()
    arabic = [c for c in cmap if 0x0600 <= c <= 0x06FF or 0xFB50 <= c <= 0xFEFF]
    # Include the shapes reached only through substitution, such as joined forms.
    names = {cmap[c] for c in arabic}
    names |= {n for n in font.getGlyphOrder() if n.startswith(("uni06", "uniFB", "uniFD", "uniFE"))}
    drawn = {}
    for name in sorted(names):
        outline = pathops.Path()
        glyphs[name].draw(outline.getPen(glyphSet=glyphs))
        if not list(outline.segments):
            continue
        edge = pathops.Path(outline)
        edge.stroke(width, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
        edge.convertConicsToQuads()
        result = pathops.op(outline, edge, pathops.PathOp.UNION, fix_winding=True,
                            clockwise=True)
        pen = TTGlyphPen(None)
        result.draw(Cu2QuPen(pen, max_err=1.0))
        drawn[name] = pen.glyph()
    for name, glyph in drawn.items():
        font["glyf"][name] = glyph
        font["glyf"][name].recalcBounds(font["glyf"])
        font["hmtx"][name] = (font["hmtx"][name][0], getattr(glyph, "xMin", 0))


def resize(font, scale):
    """Draw the whole font smaller by enlarging its em square."""
    upem = round(font["head"].unitsPerEm / scale)
    font["head"].unitsPerEm = upem
    if "CFF " in font:
        cff = font["CFF "].cff
        cff[cff.fontNames[0]].FontMatrix = [1 / upem, 0, 0, 1 / upem, 0, 0]


def rename(font, style):
    names = font["name"]
    for record in names.names:
        if record.nameID == 0:  # keep the original notice and add ours
            record.string = f"{record.toUnicode()} {NOTICE}"
    for name_id in (16, 17):
        names.removeNames(nameID=name_id)
    new = {1: "Bayan Mono", 2: style, 3: f"BayanMono-{style}",
           4: f"Bayan Mono {style}", 6: f"BayanMono-{style}"}
    for record in names.names:
        if record.nameID in new:
            record.string = new[record.nameID]
    font["OS/2"].usWeightClass = 700 if style == "Bold" else 400
    if "CFF " in font:
        font["CFF "].cff.fontNames[0] = f"BayanMono-{style}"


def main():
    source, out = sys.argv[1], sys.argv[2]
    scale = float(sys.argv[3]) if len(sys.argv) > 3 else SCALE
    for style, (weight, width) in STYLES.items():
        font = TTFont(f"{source}/KawkabMono-{weight}.ttf")
        count = add_isolated_forms(font)
        thicken(font, width)
        resize(font, scale)
        rename(font, style)
        path = f"{out}/BayanMono-{style}.ttf"
        font.save(path)
        print(path, f"added {count} isolated forms, from {weight} at {scale}")


if __name__ == "__main__":
    main()
