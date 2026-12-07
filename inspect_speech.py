from pathlib import Path

lines = Path("app.py").read_text(encoding="utf-8", errors="ignore").splitlines()
for i in range(44, min(len(lines), 170)):
    print(f"{i+1:03d}: {lines[i]}")
