from pathlib import Path
import re

p = Path("app.py")
src = p.read_text(encoding="utf-8", errors="ignore").replace("\r\n", "\n")

david_setter = """for v in voice.GetVoices():
    if "david" in v.GetDescription().lower():
        voice.Voice = v
        break"""

new_src, count = re.subn(
    r"for v in voice\.GetVoices\(\):.*?(?=\n[^\s])",
    david_setter,
    src,
    count=1,
    flags=re.S,
)

if count == 0:
    new_src = re.sub(
        r'(voice\s*=\s*win32com\.client\.Dispatch\("SAPI\.SpVoice"\))',
        r"\1\n" + david_setter,
        src,
        count=1,
    )

p.write_text(new_src, encoding="utf-8")
print("Switched SAPI.SpVoice to Microsoft David Desktop.")
