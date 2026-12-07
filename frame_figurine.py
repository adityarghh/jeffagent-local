from pathlib import Path
import re

html_p = Path("index.html")
html = html_p.read_text(encoding="utf-8", errors="ignore").replace("\r\n", "\n").replace("\ufeff", "")

frame_css = """<style id="nova-figurine-style">
#nova-figurine {
  position: fixed;
  left: 24px;
  bottom: 128px;
  width: 190px;
  padding: 10px 10px 0 10px;
  background: #141414;
  border: 1px solid #2a2a2a;
  border-radius: 10px;
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.45);
  overflow: hidden;
  z-index: 35;
  pointer-events: none;
  user-select: none;
}
#nova-figurine .fig-wrap {
  position: relative;
  width: 100%;
  overflow: hidden;
  border-radius: 6px;
}
#nova-figurine img {
  width: 100%;
  height: auto;
  display: block;
}
#nova-figurine .fig-top {
  position: relative;
  z-index: 2;
  clip-path: polygon(0 0, 100% 0, 100% 62%, 64% 63.5%, 36% 63.5%, 0 62%);
}
#nova-figurine .fig-jaw {
  position: absolute;
  inset: 0;
  z-index: 1;
  clip-path: polygon(0 62%, 36% 63.5%, 64% 63.5%, 100% 62%, 100% 100%, 0 100%);
  transform-origin: 50% 63%;
  transition: transform 0.06s linear;
}
#nova-figurine .fig-mouth-bg {
  position: absolute;
  left: 36%;
  top: 61.5%;
  width: 28%;
  height: 7%;
  background: #140c0c;
  border-radius: 50%;
  z-index: 0;
  opacity: 0;
}
#nova-figurine.speaking .fig-mouth-bg {
  opacity: 1;
}
#nova-figurine.speaking .fig-jaw {
  animation: nova-jaw-flap 0.14s infinite alternate ease-in-out;
}
@keyframes nova-jaw-flap {
  0%   { transform: translateY(0px); }
  100% { transform: translateY(6px); }
}

/* Hide bottom-right bear/mascot element */
[class*="mascot"],
[id*="mascot"],
[class*="bear"],
[id*="bear"],
button[aria-label*="bear" i],
button[aria-label*="mascot" i] {
  display: none !important;
}
</style>"""

hide_script = """<script id="nova-hide-bottom-right">
(() => {
  const hideCornerBadge = () => {
    document.querySelectorAll("body *").forEach((el) => {
      if (el.closest("#nova-figurine")) return;
      const s = getComputedStyle(el);
      const r = el.getBoundingClientRect();
      const nearBottomRight =
        (s.position === "fixed" || s.position === "sticky" || s.position === "absolute") &&
        r.right > window.innerWidth - 140 &&
        r.bottom > window.innerHeight - 140 &&
        r.width > 16 && r.width < 140 &&
        r.height > 16 && r.height < 140;
      if (nearBottomRight) {
        el.style.display = "none";
      }
    });
  };
  hideCornerBadge();
  new MutationObserver(hideCornerBadge).observe(document.body, { childList: true, subtree: true });
})();
</script>"""

if '<style id="nova-figurine-style">' in html:
    html = re.sub(r'<style id="nova-figurine-style">.*?</style>', frame_css, html, count=1, flags=re.S)
else:
    html = html.replace("</head>", frame_css + "\n</head>", 1) if "</head>" in html else frame_css + "\n" + html

if '<script id="nova-hide-bottom-right">' in html:
    html = re.sub(r'<script id="nova-hide-bottom-right">.*?</script>', hide_script, html, count=1, flags=re.S)
else:
    html = html.replace("</body>", hide_script + "\n</body>", 1) if "</body>" in html else html + "\n" + hide_script

html_p.write_text(html, encoding="utf-8")
print("Framed #nova-figurine on the left and hid bottom-right badge.")
