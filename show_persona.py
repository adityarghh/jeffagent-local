from pathlib import Path

lines = Path("app.py").read_text(encoding="utf-8", errors="ignore").splitlines()
for i, line in enumerate(lines, 1):
    if any(k in line for k in ["SYSTEM", "system", "MODEL", "ollama.chat", "voice"]):
        start = max(0, i - 2)
        end = min(len(lines), i + 8)
        print(f"--- Lines {start+1}..{end} ---")
        for j in range(start, end):
            print(f"{j+1}: {lines[j]}")
