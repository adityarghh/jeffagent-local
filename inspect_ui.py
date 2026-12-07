from pathlib import Path
import re

html = Path("index.html").read_text(encoding="utf-8", errors="ignore")
for kw in ["stop", "voice", "/chat", "speak"]:
    matches = [m.start() for m in re.finditer(re.escape(kw), html, re.I)]
    print(f"=== {kw} ({len(matches)} matches) ===")
    for pos in matches[:6]:
        snippet = html[max(0, pos - 120):min(len(html), pos + 180)].replace("\r", "").replace("\n", " ")
        print("  ", snippet)
