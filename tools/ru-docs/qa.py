#!/usr/bin/env python3
"""Quality gate for the Russian documentation tree.

Checks:
  1. every PDF under the source dir has a mirrored .md (when --require-all)
  2. every image referenced by a .md exists on disk
  3. untranslated ratio: prose paragraphs with no Cyrillic, excluding code,
     URLs, identifiers and table rows

Exit code is non-zero when hard failures (1, 2) occur; untranslated lines are
reported as warnings unless --strict-untranslated is given.
"""

import argparse
import os
import re
import sys


CYR = re.compile(r"[\u0400-\u04FF]")
IMG = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
URL = re.compile(r"https?://|www\.")
CODE_FENCE = re.compile(r"^```|^~~~")


def looks_foreign(line):
    """True when an English-only prose line deserves attention."""
    s = line.strip()
    if not s or CYR.search(s):
        return False
    if s.startswith(("#", "|", "!", "<!--", "```")):
        return False
    if URL.search(s):
        return False
    # pure identifiers / commands / paths / numbers
    words = re.findall(r"[A-Za-z]{4,}", s)
    if not words:
        return False
    # lines that are mostly lowercase code-ish tokens are fine
    letters = re.findall(r"[A-Za-z]", s)
    upper = [c for c in letters if c.isupper()]
    if letters and len(upper) / len(letters) > 0.5:
        return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", help="source tree root (pdf mirror)")
    ap.add_argument("--ru", required=True, help="translated tree root")
    ap.add_argument("--require-all", action="store_true")
    ap.add_argument("--strict-untranslated", action="store_true")
    args = ap.parse_args()

    errors = []
    warns = []
    md_files = []
    for root, _dirs, files in os.walk(args.ru):
        for f in files:
            if f.endswith(".md"):
                md_files.append(os.path.join(root, f))

    if args.require_all and args.src:
        for root, _dirs, files in os.walk(args.src):
            for f in files:
                if not f.lower().endswith(".pdf"):
                    continue
                pdf = os.path.join(root, f)
                rel = os.path.relpath(pdf, args.src)
                md = os.path.join(args.ru, rel[:-4] + ".md")
                if not os.path.isfile(md):
                    errors.append("missing md for %s" % rel)

    untranslated_total = 0
    prose_total = 0
    for md in sorted(md_files):
        base = os.path.dirname(md)
        in_code = False
        fence_marks = 0
        with open(md, encoding="utf-8") as fh:
            for n, line in enumerate(fh, 1):
                if CODE_FENCE.match(line.strip()):
                    fence_marks += 1
                    in_code = not in_code
                    continue
                if in_code:
                    continue
                for m in IMG.finditer(line):
                    ref = m.group(1).strip()
                    if ref.startswith(("http://", "https://")):
                        continue
                    target = os.path.normpath(os.path.join(base, ref.split()[0]))
                    if not os.path.isfile(target):
                        errors.append("broken image %s:%d -> %s" % (md, n, ref))
                if looks_foreign(line):
                    untranslated_total += 1
                    if len(warns) < 60:
                        warns.append("%s:%d: %s" % (os.path.relpath(md, args.ru), n, line.strip()[:90]))
                if line.strip():
                    prose_total += 1
        if fence_marks % 2:
            errors.append("unbalanced code fences (%d) in %s" %
                          (fence_marks, os.path.relpath(md, args.ru)))

    print("md files: %d" % len(md_files))
    print("prose lines: %d, untranslated: %d (%.1f%%)" %
          (prose_total, untranslated_total,
           100.0 * untranslated_total / prose_total if prose_total else 0))
    if warns:
        print("\n-- untranslated sample --")
        for w in warns:
            print("  " + w)
    if errors:
        print("\n-- errors (%d) --" % len(errors))
        for e in errors[:60]:
            print("  " + e)
        return 1
    if args.strict_untranslated and untranslated_total:
        return 2
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
