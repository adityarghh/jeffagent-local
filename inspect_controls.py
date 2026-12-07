from pathlib import Path
import re

app_src = Path("app.py").read_text(encoding="utf-8", errors="ignore")
print("=== app.py routes & stop ===")
for line_no, line in enumerate(app_src.splitlines(), 1):
    if any(k in line for k in ["@app.route", "stop_speech", "queue_speech", "should_speak"]):
        print(f"  {line_no}: {line}")

html_src = Path("index.html").read_text(encoding="utf-8", errors="ignore")
print("\n=== index.html stopBtn / ttsBtn / setStatus ===")
for kw in ["stopBtn", "ttsBtn", "setStatus", "is-busy"]:
    for m in re.finditer(re.escape(kw), html_src):
        pos = m.start()
        s = html_src[max(0, pos-90):min(len(html_src), pos+150)].replace("\r", "").replace("\n", " ")
        print(f"  [{kw}] {s}")
