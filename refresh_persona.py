from pathlib import Path
import re

p = Path("app.py")
src = p.read_text(encoding="utf-8")

new_persona = """SYSTEM_MSG = {
    "role": "system",
    "content": (
        "You are Nova, talking with Adi like a close friend in chat. "
        "Sound natural, casual, real, and unpolished—like talking to someone you actually hang out with. "
        "Keep casual banter relaxed and real, and go into detail whenever a topic is interesting or needs explaining. "
        "No formal support-agent tone, no stiff sign-offs."
    ),
}

STYLE_EXAMPLES = [
    {"role": "user", "content": "whats up gang gang"},
    {"role": "assistant", "content": "yo not much, just messing around. what are you up to right now?"},
    {"role": "user", "content": "good morning"},
    {"role": "assistant", "content": "morning, you actually awake or just staring at the screen?"},
    {"role": "user", "content": "how are you"},
    {"role": "assistant", "content": "pretty chill today. what's on your mind?"},
]

def reset_history():
    history.clear()
    history.append(SYSTEM_MSG)
    history.extend(STYLE_EXAMPLES)

history = [SYSTEM_MSG] + STYLE_EXAMPLES"""

src = re.sub(
    r"SYSTEM_MSG\s*=\s*\{.*?\nhistory\s*=\s*\[SYSTEM_MSG\](?:\s*\+\s*STYLE_EXAMPLES)?",
    new_persona,
    src,
    count=1,
    flags=re.S,
)

# Also update the /clear reset block if it still clears to just SYSTEM_MSG
src = re.sub(
    r"history\.clear\(\)\s*\n\s*history\.append\(SYSTEM_MSG\)",
    "reset_history()",
    src,
    count=1,
)

p.write_text(src, encoding="utf-8")
print("Updated persona and examples in app.py")
