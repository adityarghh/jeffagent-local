from pathlib import Path

p = Path("app.py")
src = p.read_text(encoding="utf-8", errors="ignore").replace("\r\n", "\n")

nl = chr(10)
clean_route = nl.join([
    '@app.route("/speak", methods=["POST"])',
    'def speak_route():',
    '    data = request.get_json(silent=True) or {}',
    '    text = (data.get("text") or "").strip()',
    '    stop_speech()',
    '    if text:',
    '        buf = ""',
    '        for ch in text:',
    '            buf += ch',
    '            if ch in ".!?" + nl and len(buf.strip()) > 2:',
    '                queue_speech(buf.strip())',
    '                buf = ""',
    '        if buf.strip():',
    '            queue_speech(buf.strip())',
    '    return jsonify({"ok": True})',
])

marker = '@app.route("/speak", methods=["POST"])'
if marker in src:
    start = src.index(marker)
    next_route = src.find("\n@app.route", start + 1)
    next_main = src.find('\nif __name__ == "__main__":', start + 1)
    candidates = [i for i in (next_route, next_main) if i != -1]
    end = min(candidates) if candidates else len(src)
    src = src[:start] + clean_route + src[end:]
else:
    anchor = '@app.route("/stop"'
    if anchor in src:
        src = src.replace(anchor, clean_route + "\n\n" + anchor, 1)
    else:
        src = src.replace('if __name__ == "__main__":', clean_route + '\n\nif __name__ == "__main__":', 1)

p.write_text(src, encoding="utf-8")
print("Repaired /speak route cleanly.")
