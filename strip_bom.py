from pathlib import Path

for fname in ["app.py", "index.html", "fix_audio_and_fluff.py"]:
    p = Path(fname)
    if p.exists():
        raw = p.read_bytes()
        clean = raw.lstrip(b"\xef\xbb\xbf").decode("utf-8", errors="ignore").replace("\ufeff", "")
        p.write_text(clean, encoding="utf-8")
        print(f"Stripped BOM from {fname}")
