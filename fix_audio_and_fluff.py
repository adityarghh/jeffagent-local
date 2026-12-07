from pathlib import Path
import re

p = Path("app.py")
src = p.read_text(encoding="utf-8", errors="ignore").replace("\r\n", "\n")

# 1. Ensure pythoncom is imported and CoInitialized in the speech worker
if "import pythoncom" not in src:
    src = "import pythoncom\n" + src

if "pythoncom.CoInitialize()" not in src:
    src = re.sub(
        r'(win32com\.client\.Dispatch\("SAPI\.SpVoice"\))',
        r'pythoncom.CoInitialize()\n        \1',
        src,
    )

# 2. Replace SYSTEM_MSG and reset/init history cleanly without touching routes or figurine code
strict_sys = '''SYSTEM_MSG = {
    "role": "system",
    "content": (
        "You are Nova, talking to Adi. Stay dry, literal, and grounded. "
        "Strict rules: "
        "- Never use emojis. "
        "- Never invent past chats, hobbies like photography, jobs, or fake stories. "
        "- Never say 'Take care' or 'talk to you soon'. "
        "- Keep casual messages like 'hi' to a few words or one short sentence. "
        "- Only write long responses when Adi asks for something detailed."
    ),
}'''

if "SYSTEM_MSG =" in src:
    src = re.sub(
        r'SYSTEM_MSG\s*=\s*\{.*?\n\}',
        strict_sys,
        src,
        count=1,
        flags=re.S,
    )
else:
    src = strict_sys + "\n\n" + src

# Ensure reset_history / initial history uses SYSTEM_MSG
src = re.sub(
    r'history\s*=\s*\[.*?\]',
    'history = [SYSTEM_MSG]',
    src,
    count=1,
    flags=re.S,
)

p.write_text(src, encoding="utf-8")
print("Updated app.py with pythoncom.CoInitialize() and anti-fluff SYSTEM_MSG.")
