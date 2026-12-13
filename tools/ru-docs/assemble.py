#!/usr/bin/env python3
"""Glue translated page fragments into the mirrored Russian .md file.

Usage:
  assemble.py <workdir> --pdf <original.pdf> --out <ru-root>

<workdir> is the extract.py output (pages/*.md already translated in place).
The result lands at <ru-root>/<mirror of pdf path with .md suffix> together
with its assets/ folder.
"""

import argparse
import json
import os
import re
import shutil
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    ap.add_argument("--pdf", required=True, help="original pdf path (repo-relative)")
    ap.add_argument("--out", required=True, help="ru docs root (repo-relative)")
    args = ap.parse_args()

    manifest_path = os.path.join(args.workdir, "manifest.json")
    with open(manifest_path, encoding="utf-8") as fh:
        manifest = json.load(fh)

    pages_dir = os.path.join(args.workdir, "pages")
    rel = args.pdf
    if rel.lower().endswith(".pdf"):
        rel = rel[:-4]
    md_rel = rel + ".md"
    md_path = os.path.join(args.out, md_rel)
    os.makedirs(os.path.dirname(md_path), exist_ok=True)

    chunks = []
    for p in manifest["pages"]:
        fpath = os.path.join(pages_dir, p["file"])
        with open(fpath, encoding="utf-8") as fh:
            body = fh.read().strip()
        if body:
            chunks.append(body)
        else:
            chunks.append("<!-- страница %d: только изображение -->" % p["n"])
    text = "\n\n".join(chunks) + "\n"
    text = re.sub(r"\n{3,}", "\n\n", text)

    with open(md_path, "w", encoding="utf-8") as fh:
        fh.write(text)

    # copy assets next to the md file
    src_assets = os.path.join(args.workdir, "assets")
    dst_assets = os.path.join(os.path.dirname(md_path), "assets")
    if os.path.isdir(src_assets):
        os.makedirs(dst_assets, exist_ok=True)
        for name in os.listdir(src_assets):
            shutil.copy2(os.path.join(src_assets, name), os.path.join(dst_assets, name))

    print("assembled %s (%d pages, %d chars)" %
          (md_rel, len(chunks), len(text)))


if __name__ == "__main__":
    sys.exit(main())
