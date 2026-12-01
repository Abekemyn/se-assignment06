#!/usr/bin/env bash
# Build the single submission PDF: report/Assignment06.pdf
# Markdown -> HTML (pandoc, images embedded) -> PDF (headless Chrome). No LaTeX needed.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
R="$ROOT/report"
TMP="$(mktemp -d)"
CHROME="/usr/bin/google-chrome-stable"

cat > "$TMP/report.css" <<'CSS'
body{font-family:-apple-system,"Segoe UI",Roboto,Arial,sans-serif;font-size:12px;line-height:1.5;color:#141414;max-width:860px;margin:18px auto;padding:0 20px}
h1{font-size:19px;border-bottom:2px solid #333;padding-bottom:4px;margin:0 0 10px;page-break-before:always}
h1:first-of-type{page-break-before:avoid}
h2{font-size:14px;margin-top:16px}
h3{font-size:12.5px;color:#333}
table{border-collapse:collapse;width:100%;font-size:10px;margin:8px 0}
th,td{border:1px solid #bbb;padding:3px 6px;text-align:left;vertical-align:top}
th{background:#f0f0f0}
code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:10.5px}
pre{background:#f5f5f5;padding:8px;border-radius:4px;white-space:pre-wrap;word-wrap:break-word;font-size:9.5px}
a{color:#2244cc;text-decoration:none}
img{max-width:88%;display:block;margin:10px auto;border:1px solid #ddd;border-radius:6px}
.title{text-align:center;padding:60px 0 20px}
.title h1{border:0;page-break-before:avoid;font-size:30px}
.title h3{font-size:16px;color:#555;font-weight:600}
CSS

ORDER=( "$R/title.md" "$R/overview.md" "$ROOT/docs/T1_contract.md" "$ROOT/docs/T2_code.md"
        "$R/screenshots.md" "$ROOT/docs/T3_lowcode.md" "$ROOT/docs/T4_tests.md"
        "$ROOT/docs/T5_review.md" "$ROOT/docs/T6_security.md" "$ROOT/docs/T7_comparison.md"
        "$ROOT/docs/T8_decision.md" "$ROOT/docs/ai_use.md" )

MD="$TMP/report.md"; : > "$MD"
for f in "${ORDER[@]}"; do cat "$f" >> "$MD"; printf '\n\n' >> "$MD"; done

pandoc "$MD" -f gfm -s --embed-resources --metadata title="Assignment #06 — Abubakir Yntykbayev (20B030905)" \
  -c "$TMP/report.css" -o "$TMP/report.html"

"$CHROME" --headless --no-sandbox --disable-gpu --no-pdf-header-footer \
  --virtual-time-budget=6000 --run-all-compositor-stages-before-draw \
  --print-to-pdf="$R/Assignment06.pdf" "file://$TMP/report.html" 2>/dev/null

echo "built $R/Assignment06.pdf ($(du -h "$R/Assignment06.pdf" | cut -f1))"
rm -rf "$TMP"
