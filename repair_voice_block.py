from pathlib import Path

p = Path("app.py")
lines = p.read_text(encoding="utf-8", errors="ignore").replace("\r\n", "\n").splitlines()

for idx in range(max(0, 46), min(len(lines), 62)):
    print(f"{idx+1:02d}: {lines[idx]!r}")

for i, line in enumerate(lines):
    if "voice.GetVoices()" in line:
        indent = line[:len(line) - len(line.lstrip(" \t"))]
        end = i + 1
        while end < len(lines) and (
            lines[end].startswith(indent + " ")
            or lines[end].startswith(indent + "\t")
            or lines[end].strip() == ""
            or "voice.Voice = v" in lines[end]
            or "v.GetDescription()" in lines[end]
            or lines[end].strip() == "break"
        ):
            # stop before voice.Speak("", 2) if we hit it
            if 'voice.Speak("", 2)' in lines[end]:
                break
            end += 1
        replacement = [
            f"{indent}for v in voice.GetVoices():",
            f'{indent}    if "david" in v.GetDescription().lower():',
            f"{indent}        voice.Voice = v",
            f"{indent}        break",
        ]
        lines[i:end] = replacement
        break

p.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("--- After fix ---")
for idx in range(max(0, 46), min(len(lines), 60)):
    print(f"{idx+1:02d}: {lines[idx]!r}")
