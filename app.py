import pythoncom

import time

import base64, queue, re, socket, subprocess, threading, time, webbrowser

from flask import send_from_directory, Flask, request, jsonify, send_file, Response

import ollama, pythoncom, win32com.client



app = Flask(__name__)

MODEL = "my-agent"

SYSTEM_MSG = {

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

}



def reset_history():

    history.clear()

    history.append(SYSTEM_MSG)



history = [SYSTEM_MSG]



speech_queue = queue.Queue()

speech_cancel_event = threading.Event()

CREATE_NO_WINDOW = 0x08000000



def ensure_ollama():

    try:

        with socket.create_connection(("127.0.0.1", 11434), timeout=0.5):

            return

    except OSError:

        subprocess.Popen(

            ["ollama", "serve"],

            stdout=subprocess.DEVNULL,

            stderr=subprocess.DEVNULL,

            creationflags=CREATE_NO_WINDOW

        )

        for _ in range(20):

            time.sleep(0.3)

            try:

                with socket.create_connection(("127.0.0.1", 11434), timeout=0.5):

                    return

            except OSError:

                pass



def tts_worker():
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

threading.Thread(target=tts_worker, daemon=True).start()



speaking_active = False



def stop_speech():

    global speaking_active

    speaking_active = False

    speech_cancel_event.set()

    with speech_queue.mutex:

        speech_queue.queue.clear()

    speech_queue.put("__STOP__")



def queue_speech(text):

    speech_cancel_event.clear()

    clean = re.sub(r'#\w+', '', text)

    clean = re.sub(r'[^\x00-\x7F]+', '', clean)

    clean = re.sub(r'[:;=8][\-o\*\']?[\)\]\(\[dDpP/\:\}\{@\|\\]', '', clean)

    clean = clean.replace('"', "").replace("\n", " ").strip()

    if clean:

        speech_queue.put(clean)



def listen():

    ps = (

        'Add-Type -AssemblyName System.Speech; '

        '$r = New-Object System.Speech.Recognition.SpeechRecognitionEngine; '

        '$r.LoadGrammar((New-Object System.Speech.Recognition.DictationGrammar)); '

        '$r.SetInputToDefaultAudioDevice(); '

        '$res = $r.Recognize([TimeSpan]::FromSeconds(8)); '

        'if ($res) { $res.Text }'

    )

    encoded = base64.b64encode(ps.encode("utf-16le")).decode("ascii")

    out = subprocess.check_output(

        ["powershell", "-NoProfile", "-EncodedCommand", encoded],

        text=True,

        creationflags=CREATE_NO_WINDOW

    )

    return out.strip()



@app.route('/speaking')

def is_speaking():

    return {'speaking': bool(speaking_active or (not speech_queue.empty()))}



@app.route("/")

def home():

    return send_file("index.html")



@app.route("/chat", methods=["POST"])

def chat():

    stop_speech()

    data = request.json or {}

    msg = data.get("message", "")

    should_speak = data.get("speak", True)

    history.append({"role": "user", "content": msg})



    def generate():

        full = []

        buf = ""

        try:

            ensure_ollama()

            for chunk in ollama.chat(model=MODEL, messages=history, stream=True, keep_alive="30m",
                    options={"temperature": 0.35, "top_p": 0.8, "repeat_penalty": 1.2}):

                token = chunk["message"]["content"]

                if "#" in token:

                    break

                full.append(token)

                buf += token

                yield token

                if should_speak and re.search(r'[.!?\n]\s*$', buf) and len(buf.strip()) > 3:

                    queue_speech(buf)

                    buf = ""

            if should_speak and buf.strip():

                queue_speech(buf)

        except Exception as e:

            yield f"Connection error: {e}"

        finally:

            reply = "".join(full).strip()

            if reply:

                history.append({"role": "assistant", "content": reply})



    return Response(generate(), mimetype="text/plain")





@app.route("/speak", methods=["POST"])

def speak_route():

    data = request.get_json(silent=True) or {}

    text = (data.get("text") or "").strip()

    stop_speech()

    if text:

        buf = ""

        for ch in text:

            buf += ch

            if ch in ".!?" + nl and len(buf.strip()) > 2:

                queue_speech(buf.strip())

                buf = ""

        if buf.strip():

            queue_speech(buf.strip())

    return jsonify({"ok": True})

@app.route("/stop", methods=["POST"])

def stop():

    stop_speech()

    return jsonify({"ok": True})



@app.route("/listen", methods=["POST"])

def mic():

    stop_speech()

    text = listen()

    return jsonify({"text": text})



@app.route("/clear", methods=["POST"])

def clear():

    history.clear()

    history.append(SYSTEM_MSG)

    stop_speech()

    return jsonify({"ok": True})



@app.route("/figurine/<path:filename>")

def figurine_asset(filename):

    return send_from_directory(".", filename)



if __name__ == "__main__":

    threading.Thread(target=ensure_ollama, daemon=True).start()

    threading.Timer(1.0, lambda: webbrowser.open("http://127.0.0.1:5000")).start()

    app.run(port=5000)



