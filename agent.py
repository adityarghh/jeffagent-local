import os, glob, subprocess
import ollama
from pypdf import PdfReader

STUDY_DIR = r"C:\Users\adiwi\my-agent\study_docs"
MODEL = "my-agent"

def speak(text):
    clean = text.replace('"', ' ').replace("'", " ").replace("\n", ". ").replace(",", ", ")
    ps_cmd = f'Add-Type -AssemblyName System.Speech;  = New-Object System.Speech.Synthesis.SpeechSynthesizer; .Rate = 1; .Speak("{clean}")'
    subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def listen_mic():
    print("listening... (speak now)")
    ps_cmd = '''
    Add-Type -AssemblyName System.Speech
     = New-Object System.Speech.Recognition.SpeechRecognitionEngine
    .LoadGrammar((New-Object System.Speech.Recognition.DictationGrammar))
    .SetInputToDefaultAudioDevice()
     = .Recognize([TimeSpan]::FromSeconds(8))
    if () { Write-Output .Text }
    '''
    out = subprocess.check_output(["powershell", "-NoProfile", "-Command", ps_cmd], text=True).strip()
    return out

def search_notes(query):
    words = [w.lower() for w in query.split() if len(w) > 3]
    if not words:
        return ""
    snippets = []
    for path in glob.glob(os.path.join(STUDY_DIR, "*")):
        content = ""
        if path.lower().endswith(".pdf"):
            try:
                reader = PdfReader(path)
                content = "\n".join(p.extract_text() or "" for p in reader.pages)
            except Exception:
                pass
        elif path.lower().endswith((".txt", ".md")):
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
        for chunk in content.split("\n\n"):
            if any(w in chunk.lower() for w in words):
                snippets.append(f"[{os.path.basename(path)}]: {chunk.strip()[:600]}")
                if len(snippets) >= 3:
                    break
    return "\n".join(snippets)

history = []
print("agent ready. type your message, press Enter alone to speak via mic, or type 'exit'.")

while True:
    user_in = input("\nyou: ").strip()
    if user_in.lower() in ("exit", "quit"):
        break
    if user_in == "":
        user_in = listen_mic()
        if not user_in:
            print("(didn't catch anything, try again)")
            continue
        print(f"you (voice): {user_in}")

    notes = search_notes(user_in)
    prompt = f"Relevant study notes:\n{notes}\n\nUser: {user_in}" if notes else user_in
    history.append({"role": "user", "content": prompt})

    reply = ""
    print("agent: ", end="", flush=True)
    for part in ollama.chat(model=MODEL, messages=history, stream=True):
        token = part["message"]["content"]
        print(token, end="", flush=True)
        reply += token
    print()

    history.append({"role": "assistant", "content": reply})
    speak(reply)
