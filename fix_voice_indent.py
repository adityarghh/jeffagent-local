from pathlib import Path
import re

p = Path("app.py")
src = p.read_text(encoding="utf-8", errors="ignore").replace("\r\n", "\n")

def fix_voice_loop(m):
    indent = m.group(1)
    return (
        f'{indent}for v in voice.GetVoices():\n'
        f'{indent}    if "david" in v.GetDescription().lower():\n'
        f'{indent}        voice.Voice = v\n'
        f'{indent}        break'
    )

src = re.sub(
    r'^([ \t]*)for v in voice\.GetVoices\(\):.*?(?=\n[ \t]*voice\.Speak\("", 2\))',
    fix_voice_loop,
    src,
    count=1,
    flags=re.M | re.S,
)

p.write_text(src, encoding="utf-8")
print("Fixed indentation and set Microsoft David Desktop.")
