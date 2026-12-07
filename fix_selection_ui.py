from pathlib import Path

p = Path("index.html")
html = p.read_text(encoding="utf-8", errors="ignore").replace("\r\n", "\n")

popover_css = """
  #selectionMenu {
    position: fixed;
    display: none;
    z-index: 9999;
    background: var(--surface);
    border: 1px solid var(--border-strong);
    border-radius: 10px;
    padding: 4px;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.5);
  }
  #selectionMenu.visible {
    display: block;
  }
  #readSelectionBtn {
    background: transparent;
    border: none;
    color: var(--text);
    font-family: 'Inter', sans-serif;
    font-size: 12px;
    font-weight: 500;
    padding: 6px 11px;
    border-radius: 7px;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    white-space: nowrap;
  }
  #readSelectionBtn:hover {
    background: var(--surface-hover);
  }
"""

if "#selectionMenu" not in html and "</style>" in html:
    html = html.replace("</style>", popover_css + "\n</style>", 1)

popover_el = """<div id="selectionMenu" role="menu">
  <button type="button" id="readSelectionBtn" role="menuitem">Read this part out loud</button>
</div>"""

if 'id="selectionMenu"' not in html and "</body>" in html:
    html = html.replace("</body>", popover_el + "\n</body>", 1)

selection_script = """<script>
(() => {
  const menu = document.getElementById('selectionMenu');
  const btn = document.getElementById('readSelectionBtn');
  if (!menu || !btn) return;
  let currentText = '';

  function hideMenu() {
    currentText = '';
    menu.classList.remove('visible');
  }

  function getSelectedAgentText() {
    const sel = window.getSelection();
    if (!sel || sel.isCollapsed || !sel.rangeCount) return null;
    const text = sel.toString().trim();
    if (!text) return null;
    const range = sel.getRangeAt(0);
    const node = range.commonAncestorContainer;
    const el = node.nodeType === 1 ? node : node.parentElement;
    if (!el || !el.closest('.entry.agent .entry-body')) return null;
    return { text, rect: range.getBoundingClientRect() };
  }

  async function speakSnippet(snippet) {
    if (!snippet) return;
    document.body.classList.add('is-busy');
    await fetch('/speak', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: snippet })
    }).catch(() => {});
  }

  function showAt(x, y, text) {
    currentText = text;
    const left = Math.max(12, Math.min(window.innerWidth - 200, x));
    const top = Math.max(58, Math.min(window.innerHeight - 50, y));
    menu.style.left = left + 'px';
    menu.style.top = top + 'px';
    menu.classList.add('visible');
  }

  document.addEventListener('mouseup', (e) => {
    if (menu.contains(e.target)) return;
    if (e.button === 2) return;
    setTimeout(() => {
      const info = getSelectedAgentText();
      if (!info || !info.rect) { hideMenu(); return; }
      showAt(info.rect.left + info.rect.width / 2 - 80, info.rect.top - 42, info.text);
    }, 10);
  });

  document.addEventListener('contextmenu', (e) => {
    const info = getSelectedAgentText();
    if (!info) { hideMenu(); return; }
    e.preventDefault();
    showAt(e.clientX, e.clientY, info.text);
  });

  document.addEventListener('mousedown', (e) => {
    if (!menu.contains(e.target)) hideMenu();
  });

  btn.addEventListener('click', async () => {
    const snippet = currentText;
    hideMenu();
    await speakSnippet(snippet);
  });
})();
</script>"""

if "readSelectionBtn" not in html.split("</body>")[0]:
    pass

if "speakSnippet" not in html and "</body>" in html:
    html = html.replace("</body>", selection_script + "\n</body>", 1)

p.write_text(html, encoding="utf-8")
print("Updated selection popover and right-click handler in index.html")
