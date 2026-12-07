from pathlib import Path
import re

p = Path("app.py")
src = p.read_text(encoding="utf-8")

if "speech_cancel_event" not in src:
    src = src.replace(
        "speech_queue = queue.Queue()",
        "speech_queue = queue.Queue()\nspeech_cancel_event = threading.Event()",
        1,
    )

src = re.sub(
    r"def stop_speech\(\):(?:\s*global speaking_active)?(?:\s*speaking_active\s*=\s*False)?\s*with speech_queue\.mutex:\s*speech_queue\.queue\.clear\(\)\s*speech_queue\.put\(\"__STOP__\"\)",
    "def stop_speech():\n    global speaking_active\n    speaking_active = False\n    speech_cancel_event.set()\n    with speech_queue.mutex:\n        speech_queue.queue.clear()\n    speech_queue.put(\"__STOP__\")",
    src,
    count=1,
)

src = re.sub(
    r"def queue_speech\(text\):",
    "def queue_speech(text):\n    speech_cancel_event.clear()",
    src,
    count=1,
)

src = src.replace(
    "time.sleep(max(0.2, min(4.0, len(phrase) * 0.06)))",
    "speech_cancel_event.wait(timeout=max(0.15, min(3.5, len(phrase) * 0.05)))",
)

src = re.sub(
    r'\x40app\.route\("/stop",\s*methods=\["POST"\]\)\s*def stop_route\(\):\s*stop_speech\(\)\s*(?:return[^\n]*)?',
    '\x40app.route("/stop", methods=["POST"])\ndef stop_route():\n    stop_speech()\n    return {"ok": True}',
    src,
    count=1,
)

p.write_text(src, encoding="utf-8")
print("Updated app.py speech cancellation.")
