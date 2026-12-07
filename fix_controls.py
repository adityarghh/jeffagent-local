from pathlib import Path
import re

# 1. Update index.html so STOP stays visible while speaking and VOICE toggle works reliably
html_path = Path("index.html")
html = html_path.read_text(encoding="utf-8")

# Make setStatus add/remove is-busy/is-listening cleanly without wiping other classes
html = re.sub(
    r"function setStatus\(cls,\s*text\)\s*\{[^}]*\}",
    """function setStatus(cls, text) {
      document.body.classList.remove('is-busy', 'is-listening');
      if (cls) document.body.classList.add(cls);
      statusLabel.textContent = text;
    }""",
    html,
    count=1,
)

# Ensure finally block only sets READY if /speaking is not still active
html = re.sub(
    r"finally\s*\{\s*currentAbort\s*=\s*null;\s*setStatus\('',\s*'READY'\);\s*\}",
    """finally {
      currentAbort = null;
      try {
        const sp = await fetch('/speaking', { cache: 'no-store' }).then(r => r.json());
        if (!sp.speaking) setStatus('', 'READY');
      } catch (_) {
        setStatus('', 'READY');
      }
    }""",
    html,
    count=1,
)

# Enhance /speaking poller to keep STOP visible while speaking and reset to READY when done
poller_replacement = """<script>
setInterval(async () => {
  try {
    const res = await fetch("/speaking", { cache: "no-store" });
    if (!res.ok) return;
    const data = await res.json();
    const isSpk = Boolean(data.speaking);
    if (window.setNovaSpeaking) window.setNovaSpeaking(isSpk);
    const lbl = document.getElementById("statusLabel");
    if (isSpk) {
      document.body.classList.add("is-busy");
      if (lbl && lbl.textContent === "READY") lbl.textContent = "SPEAKING";
    } else if (!currentAbort && !document.body.classList.contains("is-listening")) {
      document.body.classList.remove("is-busy");
      if (lbl && lbl.textContent === "SPEAKING") lbl.textContent = "READY";
    }
  } catch (_) {}
}, 150);
</script>"""

html = re.sub(
    r"<script>\s*setInterval\(async \(\) => \{.*?/speaking.*?\}, 150\);\s*</script>",
    poller_replacement,
    html,
    count=1,
    flags=re.S,
)

# Make ttsBtn toggle also clear client-side state & stop speech immediately when turned OFF
html = re.sub(
    r"ttsBtn\.addEventListener\('click',\s*\(\)\s*=>\s*\{[^}]*\}\s*\);",
    """ttsBtn.addEventListener('click', async () => {
      ttsEnabled = !ttsEnabled;
      ttsBtn.textContent = ttsEnabled ? 'VOICE: ON' : 'VOICE: OFF';
      ttsBtn.classList.toggle('active', ttsEnabled);
      if (!ttsEnabled) {
        await fetch('/stop', { method: 'POST' }).catch(() => {});
        if (window.setNovaSpeaking) window.setNovaSpeaking(false);
        if (!currentAbort) {
          document.body.classList.remove('is-busy');
          if (statusLabel && statusLabel.textContent === 'SPEAKING') statusLabel.textContent = 'READY';
        }
      }
    });""",
    html,
    count=1,
)

html_path.write_text(html, encoding="utf-8")

# 2. Ensure stop_speech() resets speaking_active & clears queue cleanly in app.py
app_path = Path("app.py")
app_src = app_path.read_text(encoding="utf-8")
app_src = re.sub(
    r"def stop_speech\(\):(?:\s*global speaking_active)?\s*with speech_queue\.mutex:\s*speech_queue\.queue\.clear\(\)\s*speech_queue\.put\(\"__STOP__\"\)",
    """def stop_speech():
    global speaking_active
    speaking_active = False
    with speech_queue.mutex:
        speech_queue.queue.clear()
    speech_queue.put("__STOP__")""",
    app_src,
    count=1,
)
app_path.write_text(app_src, encoding="utf-8")
print("Patched index.html and app.py successfully.")
