#!/usr/bin/env python3
"""Build a static offline HTML site from the Russian Markdown tree.

  build_html.py --ru <ru-root> [--katex <katex-render-dir>]

For every <page>.md a sibling <page>.html is written, plus:
  <ru-root>/index.html          full table of contents
  <ru-root>/site-assets/style.css

Formulas: $...$ (inline) and $$...$$ (display) outside code blocks become
@@K0/K1:<base64>@@ placeholders that tools/ru-docs/katex_render.js replaces
with pre-rendered KaTeX HTML, so pages work fully offline.
"""

import argparse
import base64
import html as html_mod
import os
import re
import subprocess
import sys

import markdown


# ----------------------------------------------------------------- utils


def natural_key(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def collect_pages(root):
    """Return [(rel_md_path, section, ...)] sorted naturally."""
    pages = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted([d for d in dirnames if d not in ("assets", "site-assets")],
                             key=natural_key)
        for f in filenames:
            if not f.endswith(".md"):
                continue
            rel = os.path.relpath(os.path.join(dirpath, f), root)
            parts = rel.split(os.sep)
            section = parts[0] if len(parts) > 1 else ""
            pages.append((rel, section))
    pages.sort(key=lambda p: natural_key(p[0]))
    return pages


def first_heading(text):
    return re.search(r"^#{1,6}\s+(.+)$", text, re.M)


def page_title(rel, text):
    m = first_heading(text)
    if m:
        return m.group(1).strip()
    return os.path.splitext(os.path.basename(rel))[0]


# --------------------------------------------------------------- formulas


def extract_formulas(md_text):
    """Replace TeX formulas with placeholders, skipping code."""
    out_lines = []
    in_fence = False
    in_display = False
    buf = []

    def convert(seg):
        def inline_repl(m):
            b = base64.b64encode(m.group(1).encode("utf-8")).decode()
            return "@@K0:%s@@" % b

        seg = re.sub(r"\$([^$\n]+?)\$", inline_repl, seg)
        return seg

    for line in md_text.split("\n"):
        stripped = line.strip()
        if in_display:
            if "$$" in stripped:
                before, _, rest = stripped.partition("$$")
                buf.append(before)
                tex = "\n".join(buf).strip()
                b = base64.b64encode(tex.encode("utf-8")).decode()
                out_lines.append(before + "@@K1:%s@@" % b + rest)
                in_display = False
                buf = []
            else:
                buf.append(line)
            continue
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            out_lines.append(line)
            continue
        if in_fence:
            out_lines.append(line)
            continue
        if "$$" in line:
            before, _, rest = line.partition("$$")
            if "$$" in rest:
                tex, _, after = rest.partition("$$")
                b = base64.b64encode(tex.encode("utf-8")).decode()
                out_lines.append(convert(before) + "@@K1:%s@@" % b + after)
            else:
                out_lines.append(convert(before) + "$$")
                in_display = True
                buf = []
            continue
        # protect inline code spans
        parts = re.split(r"(`[^`]*`)", line)
        for i, part in enumerate(parts):
            if i % 2 == 0:
                parts[i] = convert(part)
        out_lines.append("".join(parts))
    if in_display and buf:
        tex = "\n".join(buf).strip()
        b = base64.b64encode(tex.encode("utf-8")).decode()
        out_lines.append("@@K1:%s@@" % b)
    return "\n".join(out_lines)


# ---------------------------------------------------------------- template


STYLE = """
:root{
  --bg:#ffffff; --bg2:#f6f8fa; --panel:#ffffff; --panel2:#f6f8fa;
  --text:#1f2328; --muted:#656d76; --accent:#0969da;
  --green:#1a7f37; --orange:#9a6700; --red:#cf222e;
  --border:#d0d7de; --border-soft:#d8dee4;
  --mono:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,monospace;
  --font-body:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif;
  --radius:6px; --nav-hover:#eaeef2;
  --badge-bg:#ddf4ff; --badge-border:#b6e3ff;
  --callout-blue-bg:#ddf4ff; --callout-blue-border:#b6e3ff;
  --callout-green-bg:#dafbe1; --callout-green-border:#aceebb;
  --callout-orange-bg:#fff8c5; --callout-orange-border:#eac54f;
  color-scheme:light;
}
@media(prefers-color-scheme:dark){
  :root:not([data-theme="light"]){
    --bg:#0d1117; --bg2:#161b22; --panel:#0d1117; --panel2:#161b22;
    --text:#e6edf3; --muted:#8b949e; --accent:#58a6ff;
    --green:#3fb950; --orange:#d29922; --red:#f85149;
    --border:#30363d; --border-soft:#21262d;
    --nav-hover:#21262d;
    --badge-bg:#121d2f; --badge-border:#1f4d78;
    --callout-blue-bg:#121d2f; --callout-blue-border:#1f4d78;
    --callout-green-bg:#0f2d1a; --callout-green-border:#1b7f37;
    --callout-orange-bg:#272115; --callout-orange-border:#9e6a03;
    color-scheme:dark;
  }
}
[data-theme="dark"]{
  --bg:#0d1117; --bg2:#161b22; --panel:#0d1117; --panel2:#161b22;
  --text:#e6edf3; --muted:#8b949e; --accent:#58a6ff;
  --green:#3fb950; --orange:#d29922; --red:#f85149;
  --border:#30363d; --border-soft:#21262d;
  --nav-hover:#21262d;
  --badge-bg:#121d2f; --badge-border:#1f4d78;
  --callout-blue-bg:#121d2f; --callout-blue-border:#1f4d78;
  --callout-green-bg:#0f2d1a; --callout-green-border:#1b7f37;
  --callout-orange-bg:#272115; --callout-orange-border:#9e6a03;
  color-scheme:dark;
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);font-family:var(--font-body);
  font-size:14.5px;line-height:1.6;-webkit-font-smoothing:antialiased;padding-left:264px}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
.sidebar{position:fixed;top:0;left:0;bottom:0;width:264px;background:var(--bg2);
  border-right:1px solid var(--border);overflow-y:auto;z-index:100;display:flex;flex-direction:column}
.sidebar-header{display:flex;align-items:center;justify-content:space-between;gap:8px;
  padding:12px 16px;border-bottom:1px solid var(--border);position:sticky;top:0;background:var(--bg2);z-index:1}
.sidebar-header .title{font-size:13px;font-weight:600;letter-spacing:.02em}
.sidebar nav{padding:6px 0;flex:1}
.sidebar .sec{padding:8px 16px 2px;font-size:11px;font-weight:600;color:var(--muted);
  text-transform:uppercase;letter-spacing:.05em}
.sidebar nav a{display:block;padding:4px 16px;color:var(--muted);font-size:13px;line-height:1.4}
.sidebar nav a:hover{color:var(--text);background:var(--nav-hover);text-decoration:none}
.sidebar nav a.active{color:var(--accent);font-weight:600;background:var(--nav-hover)}
.sidebar nav a.pg{padding-left:28px}
.theme-btn,.sidebar-toggle{background:var(--bg2);border:1px solid var(--border);
  border-radius:var(--radius);padding:4px 9px;cursor:pointer;color:var(--text);font-size:13px}
.sidebar-toggle{display:none;position:fixed;top:10px;left:10px;z-index:110}
main{max-width:920px;margin:0 auto;padding:24px 32px 80px}
.crumbs{font-size:12.5px;color:var(--muted);margin-bottom:6px}
.crumbs a{color:var(--muted)}
.crumbs a:hover{color:var(--accent)}
h1{font-size:26px;font-weight:600;line-height:1.3;margin:8px 0 14px}
h2{font-size:20px;font-weight:600;margin:26px 0 10px;padding-bottom:5px;border-bottom:1px solid var(--border-soft)}
h3{font-size:16.5px;font-weight:600;margin:20px 0 8px}
h4{font-size:15px;font-weight:600;margin:16px 0 6px}
p{margin:9px 0}
img{max-width:100%;height:auto;border:1px solid var(--border-soft);border-radius:4px;background:#fff}
li{margin:4px 0}
code{font-family:var(--mono);font-size:.9em;background:var(--panel2);padding:1.5px 5px;
  border-radius:4px;border:1px solid var(--border-soft)}
pre{background:var(--panel2);border:1px solid var(--border);border-radius:var(--radius);
  padding:12px 14px;overflow-x:auto;line-height:1.45}
pre code{background:none;border:none;padding:0;font-size:12.5px}
blockquote{margin:10px 0;padding:6px 14px;border-left:3px solid var(--accent);
  background:var(--panel2);color:var(--muted);border-radius:0 var(--radius) var(--radius) 0}
table{border-collapse:collapse;width:100%;margin:12px 0;font-size:13.5px}
.tbl-scroll{overflow-x:auto}
th,td{border:1px solid var(--border);padding:6px 10px;text-align:left;vertical-align:top}
th{background:var(--panel2);font-weight:600}
tr:nth-child(even) td{background:color-mix(in srgb,var(--panel2) 45%,transparent)}
.formula{background:var(--panel2);border:1px solid var(--border);border-left:3px solid var(--accent);
  border-radius:var(--radius);padding:12px 16px;margin:12px 0;overflow-x:auto}
.formula .katex-display{margin:.35em 0}
.katex-error{color:var(--red);font-family:var(--mono)}
nav.pager{display:flex;justify-content:space-between;gap:12px;margin-top:36px;
  padding-top:16px;border-top:1px solid var(--border)}
nav.pager a{display:block;padding:8px 12px;border:1px solid var(--border);
  border-radius:var(--radius);max-width:48%;font-size:13px}
nav.pager .next{text-align:right}
.badge{display:inline-block;font-size:11.5px;font-weight:600;letter-spacing:.05em;
  text-transform:uppercase;color:var(--accent);background:var(--badge-bg);
  border:1px solid var(--badge-border);padding:2px 9px;border-radius:9999px}
.sec-index{margin:10px 0 26px}
.sec-index h2{border:none;margin:22px 0 6px;font-size:17px}
.sec-index ul{list-style:none;padding-left:0}
.sec-index li{padding:3px 0}
.sec-index .count{color:var(--muted);font-size:12.5px}
.muted{color:var(--muted)}
@media(max-width:900px){
  body{padding-left:0}
  .sidebar{transform:translateX(-100%);transition:transform .18s}
  body.nav-open .sidebar{transform:none}
  .sidebar-toggle{display:block}
  main{padding:44px 18px 60px}
}
"""

THEME_JS = """
(function(){
  var KEY="ru-docs-theme";
  try{var t=localStorage.getItem(KEY); if(t) document.documentElement.setAttribute("data-theme",t);}catch(e){}
  window.toggleTheme=function(){
    var cur=document.documentElement.getAttribute("data-theme");
    var next = cur==="dark" ? "light" : (cur==="light" ? "dark" :
      (matchMedia("(prefers-color-scheme: dark)").matches ? "light" : "dark"));
    document.documentElement.setAttribute("data-theme",next);
    try{localStorage.setItem(KEY,next);}catch(e){}
  };
  window.toggleSidebar=function(){document.body.classList.toggle("nav-open");};
})();
"""

PAGE_TMPL = """<!doctype html>
<html lang="ru"><head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>__TITLE__</title>
<link rel="stylesheet" href="__ROOT__site-assets/style.css">
<script>__THEME_JS__</script>
</head><body>
<button class="sidebar-toggle" onclick="toggleSidebar()">☰</button>
<aside class="sidebar">
  <div class="sidebar-header">
    <span class="title">ROSMASTER M3 Pro · RU</span>
    <button class="theme-btn" onclick="toggleTheme()" title="Светлая/тёмная тема">◐</button>
  </div>
  <nav>__SIDEBAR__</nav>
</aside>
<main>
<div class="crumbs">__CRUMBS__</div>
__BODY__
<nav class="pager">__PREV__ __NEXT__</nav>
</main>
</body></html>
"""


# Display titles for the 24 section folders (paths stay English per glossary §5)
SECTION_TITLES = {
    "": "README",
    "00.Configuration and Operation Guide": "00. Настройка и эксплуатация",
    "01.Chassis Control Course": "01. Управление шасси",
    "02.Lidar Course": "02. Лидар: SLAM и навигация",
    "03.Depth Camera Course": "03. Глубинная камера",
    "04.Robotic Arm and 3D Space Gripping Course": "04. Манипулятор и 3D-захват",
    "05.Road network planning and navigation": "05. Планирование дорожной сети",
    "06.OpenClaw Basic Course": "06. OpenClaw: основы",
    "07.OpenClaw Interaction Method": "07. OpenClaw: взаимодействие",
    "08.OpenClaw Development": "08. OpenClaw: разработка",
    "09.OpenClaw Embodied intelligent application": "09. OpenClaw: приложения",
    "10.OpenClaw scenario sandbox": "10. OpenClaw: песочница",
    "11.AI Model Basics": "11. Основы ИИ-моделей",
    "12.AI Model Development": "12. Разработка ИИ-моделей",
    "13.AI Model - Voice Version": "13. ИИ-модели: голосовая версия",
    "14.AI Model - Text Version": "14. ИИ-модели: текстовая версия",
    "15.Mediapipe Visual Course": "15. Распознавание жестов MediaPipe",
    "16.MoveIt2 Simulation Course": "16. Симуляция MoveIt2",
    "17.Multi-vehicle Course": "17. Многомашинные системы",
    "18.Control Board Course": "18. Плата управления",
    "19.Docker Course": "19. Docker",
    "20.Image Processing Basics Course": "20. Основы обработки изображений",
    "21.Main Control Course": "21. Главные платы: Jetson и Raspberry Pi",
    "22.Linux System Course": "22. Linux",
    "23.ROS Basic Course": "23. Основы ROS2",
}


def section_title(sec):
    return SECTION_TITLES.get(sec, sec)


def page_title_of(rel, titles):
    if rel in titles:
        return titles[rel]
    return os.path.splitext(os.path.basename(rel))[0]


def sidebar_html(pages, active_rel, root_link, titles):
    """Sections with pages of the ACTIVE section expanded."""
    from collections import OrderedDict
    secs = OrderedDict()
    for rel, sec in pages:
        secs.setdefault(sec, []).append(rel)
    out = ['<a href="%sindex.html"%s>📜 Оглавление</a>' %
           (root_link, "" if not active_rel else "")]
    for sec, rels in secs.items():
        label = html_mod.escape(section_title(sec))
        if active_rel and any(active_rel == r for r in rels):
            out.append('<div class="sec">%s</div>' % label)
            for r in rels:
                cls = "pg active" if r == active_rel else "pg"
                name = page_title_of(r, titles)
                out.append('<a class="%s" href="%s%s">%s</a>' %
                           (cls, root_link, r[:-3] + ".html", html_mod.escape(name)))
        else:
            first = rels[0]
            out.append('<a href="%s%s">%s</a>' % (root_link, first[:-3] + ".html", label))
    return "".join(out)


def pager_html(rels, idx, root_link, titles):
    prev_l = next_l = ""
    if idx > 0:
        p = rels[idx - 1]
        prev_l = '<a class="prev" href="%s%s">← %s</a>' % (
            root_link, p[:-3] + ".html", html_mod.escape(page_title_of(p, titles)))
    if idx < len(rels) - 1:
        n = rels[idx + 1]
        next_l = '<a class="next" href="%s%s">%s →</a>' % (
            root_link, n[:-3] + ".html", html_mod.escape(page_title_of(n, titles)))
    return prev_l, next_l


def build_index(pages, readme_html, out_path, titles):
    from collections import OrderedDict
    secs = OrderedDict()
    for rel, sec in pages:
        secs.setdefault(sec, []).append(rel)
    parts = []
    if readme_html:
        parts.append(readme_html)
    parts.append('<h1>ROSMASTER M3 Pro — документация на русском</h1>')
    parts.append('<p class="muted">Неофициальный перевод документации '
                 '<a href="https://github.com/YahboomTechnology/ROSMASTER-M3PRO">YahboomTechnology/ROSMASTER-M3PRO</a> '
                 '(раздел ROSMASTER-M3PRO-V2.0). Оригинальные имена файлов сохранены.</p>')
    parts.append('<div class="sec-index">')
    for sec, rels in secs.items():
        label = html_mod.escape(section_title(sec))
        parts.append('<h2><a href="%s">%s</a> <span class="count">— %d стр.</span></h2>' % (
            rels[0][:-3] + ".html", label, len(rels)))
        parts.append("<ul>")
        for r in rels:
            name = page_title_of(r, titles)
            parts.append('<li>• <a href="%s">%s</a></li>' % (r[:-3] + ".html", html_mod.escape(name)))
        parts.append("</ul>")
    parts.append("</div>")
    body = "\n".join(parts)
    page = PAGE_TMPL.replace("__TITLE__", "ROSMASTER M3 Pro — документация на русском") \
                    .replace("__ROOT__", "") \
                    .replace("__THEME_JS__", THEME_JS) \
                    .replace("__SIDEBAR__", sidebar_html(pages, None, "", titles)) \
                    .replace("__CRUMBS__", '<span class="badge">RU</span>') \
                    .replace("__BODY__", body) \
                    .replace("__PREV__", "").replace("__NEXT__", "")
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(page)


# ------------------------------------------------------------------- main


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ru", required=True)
    ap.add_argument("--katex", help="dir containing node_modules/katex (for formula rendering)")
    args = ap.parse_args()
    root = os.path.abspath(args.ru)

    pages = collect_pages(root)
    if not pages:
        print("no .md files under", root)
        return 1
    rels = [p[0] for p in pages]

    # Russian display titles for navigation: take each document's first heading
    titles = {}
    for rel, _ in pages:
        try:
            with open(os.path.join(root, rel), encoding="utf-8") as fh:
                titles[rel] = page_title(rel, fh.read())
        except OSError:
            titles[rel] = os.path.splitext(os.path.basename(rel))[0]

    # shared assets
    assets = os.path.join(root, "site-assets")
    os.makedirs(assets, exist_ok=True)
    with open(os.path.join(assets, "style.css"), "w", encoding="utf-8") as fh:
        fh.write(STYLE)

    md_conv = markdown.Markdown(extensions=["tables", "fenced_code", "toc", "sane_lists"])
    html_files = []
    for rel, sec in pages:
        src = os.path.join(root, rel)
        with open(src, encoding="utf-8") as fh:
            text = fh.read()
        title = page_title(rel, text)
        # the template renders its own <h1>; drop the document's first heading line
        m = first_heading(text)
        if m:
            line_end = text.find("\n", m.start())
            text = text[:m.start()] + (text[line_end + 1:] if line_end >= 0 else "")
        depth = rel.count(os.sep)
        root_link = "../" * depth
        body_md = extract_formulas(text)
        md_conv.reset()
        body = md_conv.convert(body_md)
        # scrollable tables
        body = body.replace("<table>", '<div class="tbl-scroll"><table>').replace(
            "</table>", "</table></div>")
        idx = rels.index(rel)
        prev_l, next_l = pager_html(rels, idx, root_link, titles)
        sec_label = html_mod.escape(section_title(sec))
        crumbs = '<a href="%sindex.html">Главная</a> / %s' % (root_link, sec_label)
        page = PAGE_TMPL.replace("__TITLE__", html_mod.escape(title) + " — ROSMASTER M3 Pro (RU)") \
                        .replace("__ROOT__", root_link) \
                        .replace("__THEME_JS__", THEME_JS) \
                        .replace("__SIDEBAR__", sidebar_html(pages, rel, root_link, titles)) \
                        .replace("__CRUMBS__", crumbs) \
                        .replace("__BODY__", '<h1>%s</h1>\n%s' % (html_mod.escape(title), body)) \
                        .replace("__PREV__", prev_l).replace("__NEXT__", next_l)
        out = src[:-3] + ".html"
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(page)
        html_files.append(out)

    readme = os.path.join(root, "README.md")
    readme_html = ""
    if os.path.isfile(readme):
        with open(readme, encoding="utf-8") as fh:
            md_conv.reset()
            readme_html = md_conv.convert(extract_formulas(fh.read()))
    build_index(pages, readme_html, os.path.join(root, "index.html"), titles)
    html_files.append(os.path.join(root, "index.html"))
    print("generated %d html files" % len(html_files))

    # KaTeX pass
    if args.katex:
        node = os.path.join(args.katex, "render_node")
        js = os.path.join(os.path.dirname(os.path.abspath(__file__)), "katex_render.js")
        node_bins = [
            "/Users/alexmamaev/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/node/bin/node",
            "node",
        ]
        node_bin = next((b for b in node_bins if which(b)), None)
        if node_bin:
            env = dict(os.environ)
            env["KATEX_DIR"] = os.path.join(args.katex, "node_modules", "katex")
            r = subprocess.run([node_bin, js] + html_files, cwd=args.katex,
                               capture_output=True, text=True, env=env)
            print((r.stdout or r.stderr).strip())
        else:
            print("WARN: node not found, formulas left as placeholders")

    # link check
    bad = []
    link_re = re.compile(r'(?:href|src)="([^"]+)"')
    for f in html_files:
        base = os.path.dirname(f)
        with open(f, encoding="utf-8") as fh:
            content = fh.read()
        for m in link_re.finditer(content):
            u = m.group(1)
            if u.startswith(("http://", "https://", "#", "mailto:", "data:")):
                continue
            target = os.path.normpath(os.path.join(base, u.split("#")[0]))
            if not os.path.exists(target):
                bad.append("%s -> %s" % (os.path.relpath(f, root), u))
    if bad:
        print("BROKEN LINKS: %d" % len(bad))
        for b in bad[:40]:
            print("  " + b)
        return 2
    print("link check OK")
    return 0


def which(cmd):
    for d in os.environ.get("PATH", "").split(os.pathsep):
        p = os.path.join(d, cmd)
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    return None


if __name__ == "__main__":
    sys.exit(main())
