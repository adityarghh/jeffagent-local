from pathlib import Path
import re

p = Path("app.py")
src = p.read_text(encoding="utf-8", errors="ignore").replace("\r\n", "\n")

clean_block = """SYSTEM_MSG = {
    "role": "system",
    "content": (
        "You are Nova, Adi's close friend. Be literal, grounded, dry, and chill. "
        "CRITICAL RULES: "
        "1. Treat everything Adi mentions as real life—never call real people characters or fictional. "
        "2. Never invent backstories, meanings, or unprompted advice. "
        "3. No exclamation marks, no emojis, and no life-coach lectures. "
        "4. Match length to the message: keep casual greetings short (1 sentence), and write detailed replies only when Adi asks a detailed question."
    ),
}

def reset_history():
    history.clear()
    history.append(SYSTEM_MSG)

history = [SYSTEM_MSG]"""

src = re.sub(
    r"SYSTEM_MSG\s*=\s*\{.*?(?=\nspeech_queue\s*=)",
    clean_block + "\n",
    src,
    count=1,
    flags=re.S,
)

p.write_text(src, encoding="utf-8")
print("Cleared pre-loaded example turns from history.")
