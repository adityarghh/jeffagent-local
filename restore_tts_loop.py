from pathlib import Path
import re

p = Path("app.py")
src = p.read_text(encoding="utf-8", errors="ignore").replace("\r\n", "\n")

full_tts_worker = """def tts_worker():
    pythoncom.CoInitialize()
    voice = win32com.client.Dispatch("SAPI.SpVoice")
    voice.Rate = 2
    for v in voice.GetVoices():
        if "david" in v.GetDescription().lower():
            voice.Voice = v
            break
    global speaking_active
    while True:
        phrase = speech_queue.get()
        if phrase == "__STOP__":
            speaking_active = False
            voice.Speak("", 2)
            continue
        if speech_cancel_event.is_set():
            speaking_active = False
            continue
        speaking_active = True
        voice.Speak(phrase, 1)
        while not voice.WaitUntilDone(50):
            pythoncom.PumpWaitingMessages()
            if speech_cancel_event.is_set():
                voice.Speak("", 2)
                break
        speaking_active = False

threading.Thread(target=tts_worker, daemon=True).start()"""

src, count = re.subn(
    r"def tts_worker\(\):.*?threading\.Thread\(target=tts_worker,\s*daemon=True\)\.start\(\)",
    full_tts_worker,
    src,
    count=1,
    flags=re.S,
)

p.write_text(src, encoding="utf-8")
print(f"Restored tts_worker loop (matches={count}).")
