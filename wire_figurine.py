from pathlib import Path

# 1. Serve figurine.png from C:\Users\adiwi\my-agent in app.py
app_p = Path("app.py")
app_src = app_p.read_text(encoding="utf-8", errors="ignore").replace("\r\n", "\n")

if "from flask import" in app_src and "send_from_directory" not in app_src:
    app_src = app_src.replace("from flask import ", "from flask import send_from_directory, ", 1)

route_code = '@app.route("/figurine/<path:filename>")\ndef figurine_asset(filename):\n    return send_from_directory(".", filename)\n'
if '@app.route("/figurine/' not in app_src:
    if 'if __name__ == "__main__":' in app_src:
        app_src = app_src.replace('if __name__ == "__main__":', route_code + '\nif __name__ == "__main__":', 1)
    else:
        app_src = app_src + "\n" + route_code

app_p.write_text(app_src, encoding="utf-8")

# 2. Place figurine.png on bottom-left in index.html and sync with /speaking
html_p = Path("index.html")
html = html_p.read_text(encoding="utf-8", errors="ignore").replace("\r\n", "\n")

css_block = """<style id="nova-figurine-style">
#nova-figurine {
  position: fixed;
  bottom: 0;
  left: 24px;
  width: 170px;
  z-index: 35;
  pointer-events: none;
  transform-origin: bottom center;
}
#nova-figurine img {
  width: 100%;
  height: auto;
  display: block;
  user-select: none;
}
#nova-figurine.speaking {
  animation: nova-fig-talk 0.22s infinite alternate ease-in-out;
}
@keyframes nova-fig-talk {
  0% { transform: translateY(0px) scaleY(1); }
  100% { transform: translateY(-5px) scaleY(1.03); }
}
</style>"""

markup_block = """<div id="nova-figurine" aria-hidden="true">
  <img src="/figurine/figurine.png" alt="" onerror="this.parentElement.style.display='none'" />
</div>
<script id="nova-figurine-sync">
(() => {
  const el = document.getElementById("nova-figurine");
  if (!el) return;
  setInterval(async () => {
    try {
      const r = await fetch("/speaking", { cache: "no-store" });
      if (!r.ok) return;
      const d = await r.json();
      el.classList.toggle("speaking", Boolean(d && d.speaking));
    } catch (_) {}
  }, 150);
})();
</script>"""

if 'id="nova-figurine-style"' not in html:
    html = html.replace("</head>", css_block + "\n</head>", 1) if "</head>" in html else css_block + "\n" + html

if 'id="nova-figurine"' not in html:
    html = html.replace("</body>", markup_block + "\n</body>", 1) if "</body>" in html else html + "\n" + markup_block

html_p.write_text(html, encoding="utf-8")
print("Wired /figurine/figurine.png onto bottom-left.")
