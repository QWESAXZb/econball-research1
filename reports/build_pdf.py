"""Rebuild reports/study1_english_premium.pdf from the Markdown report.

Converts the Markdown to a styled HTML page, then prints it to PDF with headless Google Chrome.
Run from the repo root:  .venv/bin/python reports/build_pdf.py
"""
import re, subprocess, tempfile
from pathlib import Path
import markdown

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "reports/study1_english_premium.md"
DST = ROOT / "reports/study1_english_premium.pdf"
GH = "https://github.com/QWESAXZb/econball-research1/blob/main/"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

text = SRC.read_text()
# links that work on GitHub need absolute URLs in a PDF; images need local file paths
text = text.replace("](../README.md)", "](https://github.com/QWESAXZb/econball-research1#readme)")
text = re.sub(r"\]\((0\d_[a-z_]+\.csv)\)", lambda m: f"]({GH}reports/{m.group(1)})", text)
text = text.replace("](../figures/", f"]({(ROOT / 'figures').as_uri()}/")

body = markdown.markdown(text, extensions=["tables"])
css = """
@page { size: A4; margin: 18mm 17mm 18mm 17mm; }
:root { --ink:#0b0b0b; --muted:#52514e; --rule:#e2e1dc; --accent:#2a78d6; --soft:#f5f5f2; }
body { font-family: Georgia, 'Times New Roman', serif; color: var(--ink); font-size: 10.5pt; line-height: 1.5; }
h1 { font-size: 21pt; line-height: 1.2; margin: 0 0 4pt; }
h1 + p strong { font-size: 12pt; font-weight: normal; color: var(--muted); }
h2 { font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 13pt; margin: 18pt 0 6pt;
     padding-bottom: 3pt; border-bottom: 1px solid var(--rule); break-after: avoid; }
h3 { font-family: -apple-system, Helvetica, Arial, sans-serif; font-size: 11pt; margin: 12pt 0 4pt; break-after: avoid; }
p, li { orphans: 3; widows: 3; }
a { color: var(--accent); text-decoration: none; }
hr { border: 0; border-top: 1px solid var(--rule); margin: 12pt 0; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 8pt; font-family: -apple-system, Helvetica, Arial, sans-serif;
        font-size: 8.8pt; break-inside: avoid; }
th, td { border-bottom: 1px solid var(--rule); padding: 3.5pt 5pt; text-align: left; vertical-align: top; }
th { background: var(--soft); font-weight: 600; }
blockquote { margin: 8pt 0; padding: 6pt 10pt; background: var(--soft); border-left: 3px solid var(--accent); break-inside: avoid; }
blockquote p { margin: 0; }
img { max-width: 100%; display: block; margin: 6pt auto; break-inside: avoid; }
code { font-size: 9pt; background: var(--soft); padding: 0 2pt; }
"""
html = (f"<!doctype html><html><head><meta charset='utf-8'><title>Do English footballers cost more?</title>"
        f"<style>{css}</style></head><body>{body}</body></html>")
with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f:
    f.write(html)
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                f"--print-to-pdf={DST}", f"file://{f.name}"], check=True, capture_output=True)
print("wrote", DST)
