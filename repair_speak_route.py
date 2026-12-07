from pathlib import Path
import re

p = Path("app.py")
src = p.read_text(encoding="utf-8", errors="ignore").replace("\r\n", "\n")

clean_route = """@app.route("/speak", methods=["POST"])
def speak_route():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    stop_speech()
    if text:
        buf = ""
        for ch in text:
            buf += ch
            if ch in ".!?\\n" and len(buf.strip()) > 2:
                queue_speech(buf.strip())
                buf = ""
        if buf.strip():
            queue_speech(buf.strip())
    return jsonify({"ok": True})"""

if '@app.route("/speak"' in src:
    src = re.sub(
        r'@app\.route\("/speak",\s*methods=\["POST"\]\)\s*def speak_route\(\):.*?(?=\n@app\.route|\nif __name__)',
        clean_route,
        src,
        flags=re.S,
    )
else:
    anchor = '@app.route("/stop"'
    src = src.replace(anchor, clean_route + "\n\n" + anchor, 1) if anchor in src else src.replace(
        'if __name__ == "__main__":', clean_route + '\n\nif __name__ == "__main__":', 1
    )

p.write_text(src, encoding="utf-8")
print("Fixed /speak route cleanly.")
