from pathlib import Path

lines = Path("index.html").read_text(encoding="utf-8", errors="ignore").splitlines()
keys = ["stopEverything", "ttsBtn", "sendMessage", "/speaking"]
for i, line in enumerate(lines, 1):
    if any(k in line for k in keys):
        start = max(0, i - 3)
        end = min(len(lines), i + 12)
        print(f"--- Lines {start+1}..{end} ---")
        for j in range(start, end):
            print(f"{j+1}: {lines[j]}")
