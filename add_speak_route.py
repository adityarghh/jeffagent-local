from pathlib import Path

p = Path("app.py")
src = p.read_text(encoding="utf-8")

speak_route = """
@app.route("/speak", methods=["POST"])
def speak_route():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    stop_speech()
    if text:
        queue_speech(text)
    return jsonify({"ok": True})
"""

if '@app.route("/speak"' not in src:
    anchor = '@app.route("/stop"'
    if anchor in src:
        src = src.replace(anchor, speak_route + "\n" + anchor, 1)
    else:
        src = src.replace('if __name__ == "__main__":', speak_route + '\nif __name__ == "__main__":', 1)

p.write_text(src, encoding="utf-8")
print("Added /speak route to app.py")
