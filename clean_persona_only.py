from pathlib import Path
import re

p = Path("app.py")
src = p.read_text(encoding="utf-8", errors="ignore").replace("\r\n", "\n")

replacement = """SYSTEM_MSG = {
    "role": "system",
    "content": (
        "You are Nova, talking with Adi. Be chill, dry, and grounded in what Adi actually says. "
        "Never invent jobs, companies, transitions, backstories, or fake events that Adi did not mention. "
        "No exclamation marks, no emojis, and no 'Take care' sign-offs. "
        "Keep casual replies brief and natural, and go long/detailed when Adi asks for something in-depth."
    ),
}

def reset_history():
    history.clear()
    history.append(SYSTEM_MSG)

history = [SYSTEM_MSG]"""

src = re.sub(
    r"SYSTEM_MSG\s*=\s*\{.*?(?=\nspeech_queue\s*=)",
    replacement + "\n",
    src,
    count=1,
    flags=re.S,
)

p.write_text(src, encoding="utf-8")
print("Cleaned SYSTEM_MSG and reset history in app.py.")
