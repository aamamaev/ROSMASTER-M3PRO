#!/usr/bin/env python3
"""Extract a PDF into per-page Markdown fragments plus an assets/ folder.

Output layout (for --out DIR):
  DIR/pages/001.md ...   page fragments in reading order
  DIR/assets/...         images extracted from the PDF (deduplicated by content)
  DIR/manifest.json      page/image/statistics manifest

The fragment keeps the original English text; translation happens in place
before assemble.py glues the pages into a single .md file.
"""

import argparse
import hashlib
import json
import os
import re
import sys

import fitz


# ---------------------------------------------------------------- helpers


def is_mono(font_name: str) -> bool:
    f = (font_name or "").lower()
    return any(k in f for k in ("mono", "courier", "consol", "code", "terminal"))


def body_font_size(doc: fitz.Document) -> float:
    """Character-weighted median span size of the document."""
    weights = {}
    for page in doc:
        d = page.get_text("dict")
        for blk in d["blocks"]:
            if blk.get("type") != 0:
                continue
            for line in blk.get("lines", []):
                for span in line.get("spans", []):
                    size = round(span.get("size", 0), 1)
                    weights[size] = weights.get(size, 0) + len(span.get("text", ""))
    if not weights:
        return 10.0
    total = sum(weights.values())
    acc = 0
    for size in sorted(weights):
        acc += weights[size]
        if acc >= total / 2:
            return size
    return max(weights, key=weights.get)


def heading_level(size: float, body: float, text: str) -> int:
    """Map a line's font size to a markdown heading level (0 = plain text)."""
    if not text or len(text) > 90:
        return 0
    ratio = size / body if body else 1
    if ratio >= 1.85:
        return 1
    if ratio >= 1.40:
        return 2
    if ratio >= 1.22:
        return 3
    return 0


def clean(text: str) -> str:
    text = text.replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


LIST_RE = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s+\S")
SENTENCE_END = re.compile(r'[.!?:"\')\]»]$')


# -------------------------------------------------------- block -> segments
#
# A segment is one of:
#   {"kind": "heading", "level": n, "text": ..., "y0":, "y1":, "x0":}
#   {"kind": "para",    "text": ..., "y0":, "y1":, "x0":}
#   {"kind": "code",    "lines": [...], "y0":, "y1":, "x0":}


def render_text_block(block, body_size):
    """Turn a PyMuPDF text block into segments (heading/para/code)."""
    segs = []
    para = []          # (text, y)
    para_y0 = None
    para_y1 = None
    para_x0 = None
    code = []
    code_y0 = None
    code_y1 = None
    code_x0 = None

    def flush_para():
        nonlocal para, para_y0, para_y1, para_x0
        if para:
            segs.append({
                "kind": "para",
                "text": " ".join(para),
                "y0": para_y0, "y1": para_y1, "x0": para_x0,
            })
            para = []
            para_y0 = para_y1 = para_x0 = None

    def flush_code():
        nonlocal code, code_y0, code_y1, code_x0
        if code:
            segs.append({
                "kind": "code",
                "lines": code,
                "y0": code_y0, "y1": code_y1, "x0": code_x0,
            })
            code = []
            code_y0 = code_y1 = code_x0 = None

    for line in block.get("lines", []):
        spans = line.get("spans", [])
        if not spans:
            continue
        raw = "".join(s.get("text", "") for s in spans)
        if not raw.strip():
            flush_para()
            continue
        bbox = line.get("bbox") or block.get("bbox") or (0, 0, 0, 0)
        y0, y1, x0 = bbox[1], bbox[3], bbox[0]
        max_size = max(s.get("size", 0) for s in spans)
        mono_chars = sum(len(s.get("text", "")) for s in spans if is_mono(s.get("font", "")))
        mono_ratio = mono_chars / max(len(raw), 1)
        text = clean(raw)
        if not text:
            continue

        # code line: predominantly monospaced
        if mono_ratio >= 0.6:
            flush_para()
            if code:
                code_y1 = y1
            else:
                code_y0, code_y1, code_x0 = y0, y1, x0
            code.append(raw.replace("\u00a0", " ").rstrip())
            continue

        flush_code()
        level = heading_level(max_size, body_size, text)
        if level:
            flush_para()
            segs.append({
                "kind": "heading", "level": level, "text": text,
                "y0": y0, "y1": y1, "x0": x0,
            })
            continue

        # paragraph line: wrap monospaced runs in inline code
        parts = []
        for s in spans:
            t = s.get("text", "")
            if not t:
                continue
            if is_mono(s.get("font", "")) and t.strip():
                parts.append("`%s`" % t.strip())
            else:
                parts.append(t)
        joined = clean("".join(parts))
        # collapse inline-code runs broken by span boundaries
        joined = re.sub(r"`\s+`", "`", joined)
        # punctuation must hug the closing backtick
        joined = re.sub(r"` +([.,;:!?])", r"\1", joined)
        if joined:
            if para:
                para_y1 = y1
            else:
                para_y0, para_y1, para_x0 = y0, y1, x0
            para.append(joined)

    flush_para()
    flush_code()
    return segs


# --------------------------------------------------------------- tables


def table_to_md(tbl) -> str:
    rows = tbl.extract()
    if not rows:
        return ""
    width = max(len(r) for r in rows)

    def cell(v):
        if v is None:
            return ""
        # markdown tables are single-line: join wrapped cell text
        return clean(str(v).replace("\n", " ")).replace("|", "\\|")

    lines = []
    header = [cell(c) for c in rows[0]] + [""] * (width - len(rows[0]))
    lines.append("| " + " | ".join(header) + " |")
    lines.append("|" + "|".join([" --- "] * width) + "|")
    for r in rows[1:]:
        cs = [cell(c) for c in r] + [""] * (width - len(r))
        lines.append("| " + " | ".join(cs) + " |")
    return "\n".join(lines)


def is_junk_table(rows) -> bool:
    """Reject boxes that find_tables mistook for a table.

    Typical junk: one giant cell holding a whole paragraph, or a header-only
    fragment with no data rows.
    """
    if not rows:
        return True
    cells = [str(c) for r in rows for c in r if c]
    if not cells:
        return True
    if max(len(c) for c in cells) > 200:
        return True
    if len(rows) == 1:
        return True
    if sum(len(c.strip()) for c in cells) < 6:
        return True
    return False


def in_bbox(pt, bbox, pad=2) -> bool:
    x, y = pt
    return bbox[0] - pad <= x <= bbox[2] + pad and bbox[1] - pad <= y <= bbox[3] + pad


# ------------------------------------------------------------ merge pass


def merge_paras(segs, line_h):
    """Join consecutive paragraph segments that belong to the same paragraph.

    PDF generators often emit one block per visual line. Two plain-text
    segments merge when they share a left edge and either sit at tight line
    spacing, or the gap is still below paragraph spacing and the first half
    does not end a sentence. List items and TOC entries stay separate.
    """
    out = []
    for seg in segs:
        gap = (seg["y0"] - out[-1]["y1"]) if out else 999
        # consecutive code lines of one snippet: merge into a single fence
        if (
            out
            and out[-1]["kind"] == "code"
            and seg["kind"] == "code"
            and 0 <= gap <= 0.7 * line_h
        ):
            out[-1]["lines"].extend(seg["lines"])
            out[-1]["y1"] = seg["y1"]
            continue
        tight = 0 <= gap <= 0.45 * line_h
        loose = (
            0 <= gap <= 0.8 * line_h
            and out[-1]["kind"] == "para"
            and not SENTENCE_END.search(out[-1]["text"].rstrip())
        ) if out else False
        if (
            out
            and out[-1]["kind"] == "para"
            and seg["kind"] == "para"
            and not LIST_RE.match(out[-1]["text"])
            and not LIST_RE.match(seg["text"])
            and abs(seg["x0"] - out[-1]["x0"]) <= 6
            and (tight or loose)
        ):
            prev = out[-1]
            prev["text"] = prev["text"] + " " + seg["text"]
            prev["y1"] = seg["y1"]
        else:
            out.append(dict(seg))
    return out


# -------------------------------------------------------------- page pass


def extract_page(page, page_no, body_size, assets_dir, seen_images, stats):
    line_h = body_size * 1.5
    segs = []

    # tables first: their cells must not leak in as plain text blocks
    table_bboxes = []
    try:
        tabs = page.find_tables()
        for t in tabs.tables:
            if is_junk_table(t.extract()):
                continue
            md = table_to_md(t)
            if md:
                table_bboxes.append(t.bbox)
                segs.append({
                    "kind": "table", "text": md,
                    "y0": t.bbox[1], "y1": t.bbox[3], "x0": t.bbox[0],
                })
                stats["tables"] += 1
    except Exception:
        table_bboxes = []

    def inside_table(bbox):
        cx = (bbox[0] + bbox[2]) / 2
        cy = (bbox[1] + bbox[3]) / 2
        return any(in_bbox((cx, cy), tb) for tb in table_bboxes)

    data = page.get_text("dict", sort=True)
    for block in data["blocks"]:
        bbox = block.get("bbox", (0, 0, 0, 0))
        if inside_table(bbox):
            continue
        if block.get("type") == 1:
            img_bytes = block.get("image")
            ext = (block.get("ext") or "png").lower()
            if not img_bytes:
                continue
            digest = hashlib.sha1(img_bytes).hexdigest()[:16]
            name = "img_%s.%s" % (digest, ext)
            path = os.path.join(assets_dir, name)
            if digest not in seen_images:
                with open(path, "wb") as fh:
                    fh.write(img_bytes)
                seen_images.add(digest)
                stats["images_new"] += 1
            stats["image_refs"] += 1
            segs.append({
                "kind": "image", "text": "![рисунок](assets/%s)" % name,
                "y0": bbox[1], "y1": bbox[3], "x0": bbox[0],
            })
        else:
            segs.extend(render_text_block(block, body_size))

    # tables were collected first; restore the visual reading order by y-position
    segs.sort(key=lambda s: s["y0"])
    segs = merge_paras(segs, line_h)

    parts = []
    for seg in segs:
        if seg["kind"] == "heading":
            parts.append("#" * seg["level"] + " " + seg["text"])
            parts.append("")
        elif seg["kind"] == "para":
            parts.append(seg["text"])
            parts.append("")
        elif seg["kind"] == "code":
            parts.append("```")
            parts.extend(seg["lines"])
            parts.append("```")
            parts.append("")
        else:  # table / image
            parts.append(seg["text"])
            parts.append("")

    text = "\n".join(parts)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if text:
        stats["chars"] += len(text)
    return text


# ------------------------------------------------------------------ main


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    doc = fitz.open(args.pdf)
    body_size = body_font_size(doc)
    pages_dir = os.path.join(args.out, "pages")
    assets_dir = os.path.join(args.out, "assets")
    os.makedirs(pages_dir, exist_ok=True)
    os.makedirs(assets_dir, exist_ok=True)

    seen = set()
    manifest = {"pdf": os.path.abspath(args.pdf), "body_size": body_size, "pages": []}
    stats = {"tables": 0, "images_new": 0, "image_refs": 0, "chars": 0}

    for i, page in enumerate(doc, start=1):
        text = extract_page(page, i, body_size, assets_dir, seen, stats)
        fname = "%03d.md" % i
        with open(os.path.join(pages_dir, fname), "w", encoding="utf-8") as fh:
            fh.write(text + ("\n" if text else ""))
        manifest["pages"].append({"n": i, "file": fname, "chars": len(text)})

    manifest["stats"] = stats
    with open(os.path.join(args.out, "manifest.json"), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=1)
    print("extracted %s: %d pages, %d images, %d chars" %
          (os.path.basename(args.pdf), doc.page_count, stats["images_new"], stats["chars"]))


if __name__ == "__main__":
    sys.exit(main())
