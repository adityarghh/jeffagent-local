from pathlib import Path
import re

p = Path("app.py")
src = p.read_text(encoding="utf-8", errors="ignore").replace("\r\n", "\n")

clean_history_block = """SYSTEM_MSG = {
    "role": "system",
    "content": (
        "You are Nova, talking with Adi like a close friend in chat. "
        "Keep it real, casual, and grounded in what Adi actually says—never invent fake past conversations, "
        "imaginary projects, coffee chats, or made-up plans. "
        "Do not cap your length: give short, natural replies for quick check-ins, and write long, detailed responses "
        "whenever a topic is meaty or needs full breakdown."
    ),
}

def reset_history():
    history.clear()
    history.append(SYSTEM_MSG)

history = [SYSTEM_MSG]"""

src = re.sub(
    r"SYSTEM_MSG\s*=\s*\{.*?\nhistory\s*=\s*\[SYSTEM_MSG\](?:\s*\+\s*STYLE_EXAMPLES)?",
    clean_history_block,
    src,
    count=1,
    flags=re.S,
)

# Also remove STYLE_EXAMPLES definition if present
src = re.sub(r"\n*STYLE_EXAMPLES\s*=\s*\[.*?\]\s*\n*", "\n\n", src, count=1, flags=re.S)

# Ensure /clear calls reset_history()
src = re.sub(
    r"history\.clear\(\)\s*\n\s*history\.append\(SYSTEM_MSG\)",
    "reset_history()",
    src,
    count=1,
)

# Keep high creativity without capping tokens
src = src.replace('options={"num_predict": 45, "temperature": 0.9}', 'options={"temperature": 0.85}')
src = src.replace('options={"temperature": 0.9}', 'options={"temperature": 0.85}')

p.write_text(src, encoding="utf-8")
print("Updated app.py: removed fake examples, kept uncapped length, grounded context.")
