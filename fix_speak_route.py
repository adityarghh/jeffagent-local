from pathlib import Path
import re

p = Path("app.py")
src = p.read_text(encoding="utf-8", errors="ignore").replace("\r\n", "\n")

new_speak_route = '''@app.route("/speak", methods=["POST"])
def speak_route():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    stop_speech()
    if text:
        parts = [s.strip() for s in re.split(r'(?<=[.!?\n]) +', text) if s.strip()]
        if not parts:
            parts = [text]
        for part in parts:
            queue_speech(part)
    return jsonify({"ok": True})'''

if '@app.route("/speak"' in src:
    src = re.sub(
        r'@app\.route\("/speak",\s*methods=\["POST"\]\)\s*def speak_route\(\):.*?(?=\n@app\.route|\nif __name__)',
        new_speak_route,
        src,
        flags=re.S,
    )
else:
    anchor = '@app.route("/stop"'
    src = src.replace(anchor, new_speak_route + "\n\n" + anchor, 1) if anchor in src else src.replace(
        'if __name__ == "__main__":', new_speak_route + '\n\nif __name__ == "__main__":', 1
    )

p.write_text(src, encoding="utf-8")
print("Updated /speak route in app.py")
