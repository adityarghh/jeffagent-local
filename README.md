# NOVA // 01 (`jeffagent-local`)

A local, offline-capable AI chat interface built with **Flask** and **Ollama**, featuring a framed character cutout (`figurine.png`) with lip-sync animation, native Windows SAPI text-to-speech (`Microsoft David Desktop`), and a quick-hide privacy toggle for public use.

## Features

* **Local LLM Backend:** Streams responses from a local Ollama model (`my-agent` / `dolphin-phi`) with tuned sampling (`temperature: 0.35`, `top_p: 0.8`, `repeat_penalty: 1.2`) for concise replies.
* **Animated Character Figurine:** Displays `figurine.png` under a `YOUR AGENT` header with a nameplate caption and CSS `clip-path` jaw motion synced to `/speaking`.
* **Windows Text-to-Speech:** Uses Windows SAPI (`Microsoft David Desktop`) in a background worker thread with instant stop/cancellation support.
* **Privacy Hide Toggle:** Click **Hide Agent** above the frame or press **Alt + H** to hide the figurine and header, persisted via `localStorage`.

## Project Structure

* `app.py` — Flask server, Ollama streaming, and Windows SAPI TTS worker
* `index.html` — Dark UI, figurine lip-sync styles, and hide toggle
* `figurine.png` — Backgroundless character cutout image
* `requirements.txt` — Python packages (`flask`, `ollama`, `pywin32`)
* `.gitignore` — Ignores `venv/` and `__pycache__/`
* `README.md` — Project overview and setup guide

## Prerequisites (New Windows Device)

1. **Windows 10 / 11** for Windows SAPI (`SAPI.SpVoice`) via `pywin32`.
2. **Python 3.10+** added to `PATH`.
3. **Git** installed (`winget install Git.Git` if needed).
4. **Ollama** installed from `ollama.com` with your model ready:
   * Run `ollama pull dolphin-phi` and `ollama cp dolphin-phi my-agent` (or set `MODEL` at the top of `app.py`).

## Installation & Setup

1. Clone the repo: `git clone https://github.com/adityarghh/jeffagent-local.git`
2. Enter the folder: `cd jeffagent-local`
3. Create a virtual environment: `python -m venv venv`
4. Install dependencies: `.\venv\Scripts\pip.exe install -r requirements.txt` (or `.\venv\Scripts\pip.exe install flask ollama pywin32`)

## Running the App

1. Start **Ollama** in the background.
2. Run the server: `.\venv\Scripts\python.exe app.py`
3. Open `http://127.0.0.1:5000` in your browser.

## Controls & Shortcuts

* **VOICE: ON / OFF** (top-right) — Toggles automatic spoken replies.
* **CLEAR** (top-right) — Clears the current chat history.
* **Speak** (under a reply) — Plays that message with lip-sync animation.
* **Hide Agent / Show Agent** or **Alt + H** — Toggles visibility of the figurine and `YOUR AGENT` header.
