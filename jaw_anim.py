from pathlib import Path
import re

html_p = Path("index.html")
html = html_p.read_text(encoding="utf-8", errors="ignore").replace("\r\n", "\n")

new_css = """<style id="nova-figurine-style">
#nova-figurine {
  position: fixed;
  bottom: 0;
  left: 24px;
  width: 170px;
  z-index: 35;
  pointer-events: none;
  user-select: none;
}
#nova-figurine .fig-wrap {
  position: relative;
  width: 100%;
}
#nova-figurine img {
  width: 100%;
  height: auto;
  display: block;
}
/* Upper head stays fixed */
#nova-figurine .fig-top {
  position: relative;
  z-index: 2;
  clip-path: polygon(0 0, 100% 0, 100% 62%, 64% 63.5%, 36% 63.5%, 0 62%);
}
/* Lower jaw + neck moves down when talking */
#nova-figurine .fig-jaw {
  position: absolute;
  inset: 0;
  z-index: 1;
  clip-path: polygon(0 62%, 36% 63.5%, 64% 63.5%, 100% 62%, 100% 100%, 0 100%);
  transform-origin: 50% 63%;
  transition: transform 0.06s linear;
}
/* Dark mouth interior behind the split */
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
</style>"""

new_markup = """<div id="nova-figurine" aria-hidden="true">
  <div class="fig-wrap">
    <div class="fig-mouth-bg"></div>
    <img class="fig-top" src="/figurine/figurine.png" alt="" onerror="document.getElementById('nova-figurine').style.display='none'" />
    <img class="fig-jaw" src="/figurine/figurine.png" alt="" />
  </div>
</div>"""

html = re.sub(
    r'<style id="nova-figurine-style">.*?</style>',
    new_css,
    html,
    count=1,
    flags=re.S,
)

html = re.sub(
    r'<div id="nova-figurine"[^>]*>.*?</div>\s*(?=<script id="nova-figurine-sync">)',
    new_markup + "\n",
    html,
    count=1,
    flags=re.S,
)

html_p.write_text(html, encoding="utf-8")
print("Updated #nova-figurine with flapping jaw animation.")
