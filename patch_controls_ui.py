from pathlib import Path
import re

p = Path("index.html")
html = p.read_text(encoding="utf-8")

poller = """<script>
setInterval(async () => {
  try {
    const res = await fetch("/speaking", { cache: "no-store" });
    if (!res.ok) return;
    const data = await res.json();
    const active = Boolean(data.speaking);
    if (window.setNovaSpeaking) window.setNovaSpeaking(active);
    const lbl = document.getElementById("statusLabel");
    if (active) {
      document.body.classList.add("is-busy");
      if (lbl && lbl.textContent === "READY") lbl.textContent = "SPEAKING";
    } else if (!document.body.classList.contains("is-listening")) {
      const hasAbort = (typeof currentAbort !== "undefined" && currentAbort !== null);
      if (!hasAbort) {
        document.body.classList.remove("is-busy");
        if (lbl && lbl.textContent === "SPEAKING") lbl.textContent = "READY";
      }
    }
  } catch (_) {}
}, 150);
</script>"""

if re.search(r"<script>\s*setInterval\(async \(\) => \{.*?/speaking.*?\}, 150\);\s*</script>", html, flags=re.S):
    html = re.sub(
        r"<script>\s*setInterval\(async \(\) => \{.*?/speaking.*?\}, 150\);\s*</script>",
        poller,
        html,
        count=1,
        flags=re.S,
    )
else:
    html = html.replace("</body>", poller + "\n</body>", 1)

html = re.sub(
    r"ttsBtn\.addEventListener\('click',\s*\(\)\s*=>\s*\{[\s\S]*?\n\s*\}\);",
    """ttsBtn.addEventListener('click', () => {
      ttsEnabled = !ttsEnabled;
      ttsBtn.textContent = ttsEnabled ? 'VOICE: ON' : 'VOICE: OFF';
      ttsBtn.classList.toggle('active', ttsEnabled);
      if (!ttsEnabled) {
        fetch('/stop', { method: 'POST' }).catch(() => {});
        if (window.setNovaSpeaking) window.setNovaSpeaking(false);
        document.body.classList.remove('is-busy');
        const lbl = document.getElementById('statusLabel');
        if (lbl && lbl.textContent === 'SPEAKING') lbl.textContent = 'READY';
      }
    });""",
    html,
    count=1,
)

html = re.sub(
    r"async function stopEverything\(\)\s*\{[\s\S]*?\n\s*\}",
    """async function stopEverything() {
      if (currentAbort) {
        currentAbort.abort();
        currentAbort = null;
      }
      if (window.setNovaSpeaking) window.setNovaSpeaking(false);
      await fetch('/stop', { method: 'POST' }).catch(() => {});
      setStatus('', 'READY');
      input.focus();
    }""",
    html,
    count=1,
)

p.write_text(html, encoding="utf-8")
print("Updated index.html STOP and VOICE controls.")
