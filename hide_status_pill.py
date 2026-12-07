from pathlib import Path

p = Path("index.html")
html = p.read_text(encoding="utf-8")

# Hide the status pill next to NOVA // 01 without breaking JS references to #statusLabel
target = '<span id="statusLabel">'
if target in html:
    # Wrap or hide the parent pill containing statusLabel via CSS
    css_patch = """
  /* Hide top-left status pill */
  header .brand > div:has(#statusLabel),
  header .status-pill,
  #statusLabel { display: none !important; }
</style>"""
    html = html.replace("</style>", css_patch, 1)
    p.write_text(html, encoding="utf-8")
    print("Hidden the READY pill cleanly.")
else:
    print("Could not find #statusLabel in index.html")
