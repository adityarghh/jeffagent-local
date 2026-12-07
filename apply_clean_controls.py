from pathlib import Path

p = Path("index.html")
text = p.read_text(encoding="utf-8")

old_controls = """  async function stopEverything() {
    if (currentAbort) {
      currentAbort.abort();
      currentAbort = null;
    }
    await fetch('/stop', { method: 'POST' });
    setStatus('', 'READY');
    input.focus();
  }

  stopBtn.addEventListener('click', stopEverything);

  ttsBtn.addEventListener('click', () => {
    ttsEnabled = !ttsEnabled;
    ttsBtn.textContent = ttsEnabled ? 'VOICE: ON' : 'VOICE: OFF';
    ttsBtn.classList.toggle('active', ttsEnabled);
    if (!ttsEnabled) fetch('/stop', { method: 'POST' });
  });"""

new_controls = """  async function stopEverything() {
    if (currentAbort) {
      currentAbort.abort();
      currentAbort = null;
    }
    if (window.setNovaSpeaking) window.setNovaSpeaking(false);
    await fetch('/stop', { method: 'POST' }).catch(() => {});
    setStatus('', 'READY');
    input.focus();
  }

  stopBtn.addEventListener('click', stopEverything);

  ttsBtn.addEventListener('click', () => {
    ttsEnabled = !ttsEnabled;
    ttsBtn.textContent = ttsEnabled ? 'VOICE: ON' : 'VOICE: OFF';
    ttsBtn.classList.toggle('active', ttsEnabled);
    if (!ttsEnabled) {
      fetch('/stop', { method: 'POST' }).catch(() => {});
      if (window.setNovaSpeaking) window.setNovaSpeaking(false);
      if (!currentAbort && !document.body.classList.contains('is-listening')) {
        setStatus('', 'READY');
      }
    }
  });"""

if old_controls in text:
    text = text.replace(old_controls, new_controls, 1)
else:
    raise SystemExit("Could not find exact stopEverything/ttsBtn block in index.html")

old_poller = """setInterval(async () => {
try {
const res = await fetch("/speaking", { cache: "no-store" });
if (res.ok) {
  const data = await res.json();
  if (window.setNovaSpeaking) window.setNovaSpeaking(Boolean(data.speaking));
}
} catch (_) {}
}, 150);"""

new_poller = """setInterval(async () => {
try {
  const res = await fetch("/speaking", { cache: "no-store" });
  if (res.ok) {
    const data = await res.json();
    const active = Boolean(data.speaking);
    if (window.setNovaSpeaking) window.setNovaSpeaking(active);
    const lbl = document.getElementById("statusLabel");
    if (active) {
      document.body.classList.add("is-busy");
      if (lbl && lbl.textContent === "READY") lbl.textContent = "SPEAKING";
    } else if (!document.body.classList.contains("is-listening")) {
      const streaming = (typeof currentAbort !== "undefined" && currentAbort !== null);
      if (!streaming) {
        document.body.classList.remove("is-busy");
        if (lbl && lbl.textContent === "SPEAKING") lbl.textContent = "READY";
      }
    }
  }
} catch (_) {}
}, 150);"""

if old_poller in text:
    text = text.replace(old_poller, new_poller, 1)

p.write_text(text, encoding="utf-8")
print("Successfully updated STOP and VOICE controls in index.html")
