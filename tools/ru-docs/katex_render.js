// Pre-render data-tex placeholders in generated HTML with KaTeX (offline).
// Placeholders look like @@K0:<base64(utf8 tex)>@@ (inline) and @@K1:...@@ (display).
"use strict";
const fs = require("fs");
const path = require("path");
const kdir = process.env.KATEX_DIR || path.join(process.cwd(), "node_modules", "katex");
const katex = require(kdir);

const files = process.argv.slice(2);
if (!files.length) {
  console.error("usage: katex_render.js <file.html>...");
  process.exit(2);
}
const RE = /@@K([01]):([A-Za-z0-9+/=]+)@@/g;
let total = 0, failed = 0;
for (const file of files) {
  let html = fs.readFileSync(file, "utf8");
  if (!html.includes("@@K")) continue;
  html = html.replace(RE, (m, mode, b64) => {
    try {
      const tex = Buffer.from(b64, "base64").toString("utf8");
      total++;
      return katex.renderToString(tex, {
        displayMode: mode === "1",
        throwOnError: false,
        strict: false,
      });
    } catch (e) {
      failed++;
      return '<span class="katex-error">' + m + "</span>";
    }
  });
  fs.writeFileSync(file, html);
}
console.log("katex: rendered " + total + " formulas in " + files.length + " files, " + failed + " failed");
