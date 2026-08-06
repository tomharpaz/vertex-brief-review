#!/usr/bin/env python3
"""
extract_brief.py - turn a Vertex client-briefing .docx into review-ready artifacts.

Usage:  python extract_brief.py <path-to-brief.docx> [output-dir]

Runs on macOS, Windows and Linux. Only dependency: python-docx  (pip install python-docx)
No rendering engine, no LibreOffice, no Word - everything is computed from the file itself.

Writes into <output-dir> (default: a temp dir printed on the last line):
    text.txt       plain text with section / row / column / merge markers
    structure.json machine-readable facts the model CANNOT see in plain text:
                     - every table, column count, merged cells
                     - which cell each image lives in
                     - whether a header part exists and whether it has an image
                     - real bullet counts per section (Word list items)
                     - SIMULATED rendered line counts per cell and per bullet, using the
                       document's real column widths + font sizes (see below)
    assets.txt     human-readable summary of the same facts
Prints OUTDIR=<path> on the final line.

------------------------------------------------------------------------------------------
LINE COUNTING - how it works, and why it carries a confidence, not a promise
------------------------------------------------------------------------------------------
A .docx stores text + structure, never a rendered line count. We reconstruct it WITHOUT
rendering by simulating Word's greedy line-break algorithm:

  1. Read the real usable text width for each cell from the table grid (<w:gridCol w:w>),
     capped at the page's usable width, minus default cell margins.
  2. Read the real run font SIZE from the document.
  3. Measure each word with a generic proportional-sans width table (Arial-metric, units/1000em)
     and pack words greedily into lines of that width - exactly how Word wraps.

This is accurate to within ~1 line WHEN the font metrics match. This brief's font ("Visa
Dialect", a proprietary Visa brand face) has no public metrics, so we approximate with the
generic table. The residual error is therefore ~10-15%. That uncertainty is DATA: the skill
turns "estimated lines vs the limit" into a confidence level, and only asks a human to look
when a value sits inside the uncertainty band of its limit. Everything comfortably over or
under its limit is decided automatically.
"""

import json
import os
import sys
import tempfile

try:
    from docx import Document
    from docx.oxml.ns import qn
except ImportError:
    sys.exit("ERROR: pip install python-docx")

# --- generic proportional-sans advance widths, units per 1000 em (Arial-metric) -----------
# Used to simulate line wrapping for ANY proportional font when exact metrics are unavailable.
_W = {
    ' ': 278, '!': 278, '"': 355, '#': 556, '$': 556, '%': 889, '&': 667, "'": 191,
    '(': 333, ')': 333, '*': 389, '+': 584, ',': 278, '-': 333, '.': 278, '/': 278,
    '0': 556, '1': 556, '2': 556, '3': 556, '4': 556, '5': 556, '6': 556, '7': 556,
    '8': 556, '9': 556, ':': 278, ';': 278, '<': 584, '=': 584, '>': 584, '?': 556,
    '@': 1015, 'A': 667, 'B': 667, 'C': 722, 'D': 722, 'E': 667, 'F': 611, 'G': 778,
    'H': 722, 'I': 278, 'J': 500, 'K': 667, 'L': 556, 'M': 833, 'N': 722, 'O': 778,
    'P': 667, 'Q': 778, 'R': 722, 'S': 667, 'T': 611, 'U': 722, 'V': 667, 'W': 944,
    'X': 667, 'Y': 667, 'Z': 611, '[': 278, '\\': 278, ']': 278, '^': 469, '_': 556,
    '`': 333, 'a': 556, 'b': 556, 'c': 500, 'd': 556, 'e': 556, 'f': 278, 'g': 556,
    'h': 556, 'i': 222, 'j': 222, 'k': 500, 'l': 222, 'm': 833, 'n': 556, 'o': 556,
    'p': 556, 'q': 556, 'r': 333, 's': 500, 't': 278, 'u': 556, 'v': 500, 'w': 722,
    'x': 500, 'y': 500, 'z': 500, '{': 334, '|': 260, '}': 334, '~': 584,
}
_DEFAULT_W = 556          # unknown glyph (incl. curly quotes, dashes)
CELL_MARGIN_PT = 11.5     # Word default left+right cell margins (~0.08in each)
FALLBACK_FONT_PT = 11.0   # if no run size is found anywhere
LINE_METRIC = "arial-generic-proportional; simulated greedy wrap; ~10-15% error on unknown fonts"


def _tw_to_pt(tw):
    return tw / 20.0                      # 20 twips = 1 point


def text_width_pt(s, font_pt):
    return sum(_W.get(c, _DEFAULT_W) for c in s) / 1000.0 * font_pt


def wrap_lines(text, cell_width_pt, font_pt):
    """Simulate Word greedy line wrapping: count rendered lines for `text` in a cell of the
    given point width at the given font size. Honors hard line breaks."""
    if not text or not text.strip():
        return 0
    if cell_width_pt < 20:
        cell_width_pt = 20.0
    space = text_width_pt(' ', font_pt)
    total = 0
    for para in text.split('\n'):
        words = para.split()
        if not words:
            total += 1
            continue
        lines, cur = 1, 0.0
        for i, w in enumerate(words):
            ww = text_width_pt(w, font_pt)
            add = ww if i == 0 else space + ww
            if i == 0 or cur + add <= cell_width_pt:
                cur += add
            else:
                lines += 1
                cur = ww
        total += lines
    return total


def cell_font_pt(cell):
    """Largest run font size in the cell, in points; falls back to the document default."""
    sizes = []
    for p in cell.paragraphs:
        for r in p.runs:
            if r.font.size is not None:
                sizes.append(r.font.size.pt)
    return max(sizes) if sizes else FALLBACK_FONT_PT


def is_list_item(p):
    return p._p.find('.//' + qn('w:numPr')) is not None


VML_IMAGEDATA = '{urn:schemas-microsoft-com:vml}imagedata'


def count_images(element):
    return len(element.findall('.//' + qn('w:drawing'))) + \
           len(element.findall('.//' + VML_IMAGEDATA))


def grid_widths_tw(tbl):
    return [int(gc.get(qn('w:w'))) for gc in tbl._tbl.tblGrid.findall(qn('w:gridCol'))]


def walk_table(tbl, path, tables_out, images_out, page_usable_tw):
    grid = grid_widths_tw(tbl)
    table_tw = sum(grid) if grid else page_usable_tw
    rows = []
    for ri, row in enumerate(tbl.rows):
        seen, cells = [], []
        raw_cells = row.cells
        merged = len({id(c._tc) for c in raw_cells}) < len(raw_cells)
        for ci, cell in enumerate(raw_cells):
            if id(cell._tc) in seen:
                continue
            seen.append(id(cell._tc))

            # rendered width of this cell in points
            if merged or len(raw_cells) == 1:
                cell_tw = min(table_tw, page_usable_tw)
            elif ci < len(grid):
                cell_tw = grid[ci]
            else:
                cell_tw = table_tw / max(1, len(raw_cells))
            width_pt = max(20.0, _tw_to_pt(cell_tw) - CELL_MARGIN_PT)
            font_pt = cell_font_pt(cell)

            # group bullets under the last non-bullet heading above them (a merged cell often
            # holds two template sections; this splits their bullet counts correctly)
            groups, current, bullets = [], {"heading": "(top of cell)", "bullets": []}, []
            for p in cell.paragraphs:
                txt = p.text.strip()
                if not txt:
                    continue
                if is_list_item(p):
                    current["bullets"].append(txt)
                    bullets.append(txt)
                else:
                    if current["bullets"]:
                        groups.append(current)
                    current = {"heading": txt, "bullets": []}
            if current["bullets"]:
                groups.append(current)

            n_img = count_images(cell._tc)
            if n_img:
                images_out.append({"location": f"{path} row {ri} col {ci}", "count": n_img})

            cells.append({
                "col": ci,
                "text": cell.text.strip(),
                "images": n_img,
                "width_pt": round(width_pt, 1),
                "font_pt": round(font_pt, 1),
                "est_lines": wrap_lines(cell.text, width_pt, font_pt),
                "bullet_count": len(bullets),
                "bullet_groups": [
                    {"heading": g["heading"], "bullet_count": len(g["bullets"]),
                     "bullets": [{"text": b, "est_lines": wrap_lines(b, width_pt, font_pt)}
                                 for b in g["bullets"]]}
                    for g in groups
                ],
            })

            for ti, nested in enumerate(cell.tables):
                walk_table(nested, f"{path}>r{ri}c{ci}>nested{ti}",
                           tables_out, images_out, int(width_pt * 20))

        rows.append({"row": ri, "declared_cols": len(raw_cells),
                     "unique_cells": len(seen), "merged": merged, "cells": cells})

    tables_out.append({"path": path, "n_rows": len(tbl.rows), "n_cols": len(tbl.columns),
                       "grid_widths_tw": grid, "rows": rows})


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: extract_brief.py <brief.docx> [outdir]")
    docx_path = sys.argv[1]
    if not os.path.isfile(docx_path):
        sys.exit(f"ERROR: file not found: {docx_path}")
    out = sys.argv[2] if len(sys.argv) > 2 else tempfile.mkdtemp(prefix="brief-review-")
    os.makedirs(out, exist_ok=True)

    doc = Document(docx_path)

    sec = doc.sections[0]
    def emu_tw(v):
        return int(v) / 914400 * 1440 if v is not None else 0
    page_usable_tw = emu_tw(sec.page_width) - emu_tw(sec.left_margin) - emu_tw(sec.right_margin)
    if page_usable_tw <= 0:
        page_usable_tw = 9360  # US Letter, 1in margins

    headers = []
    for si, section in enumerate(doc.sections):
        for label, hdr in (("header", section.header),
                           ("first_page_header", section.first_page_header),
                           ("even_page_header", section.even_page_header)):
            try:
                exists = hdr is not None and not hdr.is_linked_to_previous
                n_img = count_images(hdr._element) if hdr is not None else 0
                text = hdr.paragraphs and " ".join(p.text for p in hdr.paragraphs).strip() or ""
            except Exception:
                exists, n_img, text = False, 0, ""
            headers.append({"section": si, "part": label, "defined": bool(exists),
                            "images": n_img, "text": text})
    header_has_image = any(h["images"] > 0 for h in headers)

    tables, images = [], []
    for ti, tbl in enumerate(doc.tables):
        walk_table(tbl, f"table{ti}", tables, images, page_usable_tw)

    body_paras = [{"text": p.text.strip(), "style": p.style.name,
                   "is_bullet": is_list_item(p), "images": count_images(p._p)}
                  for p in doc.paragraphs if p.text.strip() or count_images(p._p)]

    structure = {
        "file": os.path.basename(docx_path),
        "page_usable_width_pt": round(_tw_to_pt(page_usable_tw), 1),
        "line_estimate": {
            "method": LINE_METRIC,
            "note": "est_lines is a SIMULATION from real column widths + font sizes, not a "
                    "measured render. Treat as an estimate; derive confidence from the margin "
                    "between est_lines and the rule's limit (see SKILL.md).",
        },
        "headers": headers,
        "header_has_image": header_has_image,
        "images": images,
        "body_paragraphs": body_paras,
        "tables": tables,
    }
    with open(os.path.join(out, "structure.json"), "w", encoding="utf-8") as f:
        json.dump(structure, f, indent=2, ensure_ascii=False)

    lines = [p["text"] for p in body_paras]
    for t in tables:
        lines.append(f"\n=== {t['path']} ({t['n_cols']} columns) ===")
        for r in t["rows"]:
            tag = " [MERGED - single cell spanning the row]" if r["merged"] else ""
            lines.append(f"-- row {r['row']}{tag} --")
            for c in r["cells"]:
                lines.append(f"[col {c['col']}] (est_lines={c['est_lines']}) {c['text']}")
    with open(os.path.join(out, "text.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    a = ["=== HEADER ==="]
    if not headers:
        a.append("No header parts found -> icon MISSING")
    for h in headers:
        a.append(f"section {h['section']} {h['part']}: defined={h['defined']} "
                 f"images={h['images']} text={h['text'][:60]!r}")
    a.append(f"HEADER CONTAINS IMAGE: {'YES' if header_has_image else 'NO -> flag icon missing'}")
    a.append("\n=== IMAGES AND THEIR EXACT LOCATION ===")
    for i in images:
        a.append(f"{i['count']} image(s) at {i['location']}")
    if not images:
        a.append("(no images inside tables)")
    a.append(f"\n=== LINE-COUNT METHOD ===\n{LINE_METRIC}")
    a.append("\n=== TABLE SHAPES ===")
    for t in tables:
        a.append(f"{t['path']}: {t['n_rows']} rows x {t['n_cols']} cols  grid(tw)={t['grid_widths_tw']}")
        for r in t["rows"]:
            if r["merged"]:
                a.append(f"   row {r['row']}: MERGED into 1 cell (declared {r['declared_cols']} cols)")
    with open(os.path.join(out, "assets.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(a))

    print(f"OUTDIR={out}")


if __name__ == "__main__":
    main()
