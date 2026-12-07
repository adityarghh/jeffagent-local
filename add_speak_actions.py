from pathlib import Path

p = Path("index.html")
html = p.read_text(encoding="utf-8")

extra_css = """
  /* Always show meta row slightly on touch/hover and keep Speak accessible */
  .entry.agent .entry-meta {
    opacity: 0.72;
  }
  .entry.agent:hover .entry-meta {
    opacity: 1;
  }

  /* Floating selection popover for "Read this part out loud" */
  #selectionMenu {
    position: fixed;
    display: none;
    z-index: 60;
    background: var(--surface);
    border: 1px solid var(--border-strong);
    border-radius: 10px;
    padding: 4px;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.45);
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
    transition: background 0.14s ease;
  }
  #readSelectionBtn:hover {
    background: var(--surface-hover);
  }
</style>"""

if "/* Floating selection popover" not in html:
    html = html.replace("</style>", extra_css, 1)

popover_html = """
  <!-- Selection Popover -->
  <div id="selectionMenu" role="menu">
    <button type="button" id="readSelectionBtn" role="menuitem">
      <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/></svg>
      Read this part out loud
    </button>
  </div>
</body>"""

if 'id="selectionMenu"' not in html:
    html = html.replace("</body>", popover_html, 1)

old_meta_block = """      const copyBtn = document.createElement('button');
      copyBtn.type = 'button';
      copyBtn.className = 'meta-btn';
      copyBtn.textContent = 'Copy';
      copyBtn.addEventListener('click', () => {
        navigator.clipboard.writeText(body.textContent || '');
        copyBtn.textContent = 'Copied';
        setTimeout(() => { copyBtn.textContent = 'Copy'; }, 1200);
      });

      const ts = document.createElement('span');
      ts.textContent = time;

      meta.appendChild(copyBtn);
      meta.appendChild(ts);"""

new_meta_block = """      const copyBtn = document.createElement('button');
      copyBtn.type = 'button';
      copyBtn.className = 'meta-btn';
      copyBtn.textContent = 'Copy';
      copyBtn.addEventListener('click', () => {
        navigator.clipboard.writeText(body.textContent || '');
        copyBtn.textContent = 'Copied';
        setTimeout(() => { copyBtn.textContent = 'Copy'; }, 1200);
      });

      const speakBtn = document.createElement('button');
      speakBtn.type = 'button';
      speakBtn.className = 'meta-btn';
      speakBtn.title = 'Read response out loud';
      speakBtn.innerHTML = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/></svg>Speak';
      speakBtn.addEventListener('click', async () => {
        const msgText = (body.textContent || '').trim();
        if (!msgText) return;
        document.body.classList.add('is-busy');
        await fetch('/speak', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ text: msgText })
        }).catch(() => {});
      });

      const ts = document.createElement('span');
      ts.textContent = time;

      meta.appendChild(copyBtn);
      meta.appendChild(speakBtn);
      meta.appendChild(ts);"""

if old_meta_block in html and "speakBtn" not in html:
    html = html.replace(old_meta_block, new_meta_block, 1)

selection_js = """
  // Text selection popover -> "Read this part out loud"
  const selectionMenu = document.getElementById('selectionMenu');
  const readSelectionBtn = document.getElementById('readSelectionBtn');
  let selectedSnippet = '';

  function hideSelectionMenu() {
    selectedSnippet = '';
    if (selectionMenu) selectionMenu.classList.remove('visible');
  }

  document.addEventListener('mouseup', (e) => {
    if (selectionMenu && selectionMenu.contains(e.target)) return;
    setTimeout(() => {
      const sel = window.getSelection();
      const raw = sel ? sel.toString().trim() : '';
      if (!raw || !sel.rangeCount) {
        hideSelectionMenu();
        return;
      }
      const range = sel.getRangeAt(0);
      const container = range.commonAncestorContainer.nodeType === 1
        ? range.commonAncestorContainer
        : range.commonAncestorContainer.parentElement;
      const inAgent = container && container.closest && container.closest('.entry.agent .entry-body');
      if (!inAgent) {
        hideSelectionMenu();
        return;
      }
      const rect = range.getBoundingClientRect();
      if (!rect || (rect.width === 0 && rect.height === 0)) {
        hideSelectionMenu();
        return;
      }
      selectedSnippet = raw;
      const top = Math.max(58, rect.top - 42);
      const left = Math.max(12, Math.min(window.innerWidth - 190, rect.left + rect.width / 2 - 75));
      selectionMenu.style.top = top + 'px';
      selectionMenu.style.left = left + 'px';
      selectionMenu.classList.add('visible');
    }, 10);
  });

  document.addEventListener('mousedown', (e) => {
    if (selectionMenu && !selectionMenu.contains(e.target)) {
      hideSelectionMenu();
    }
  });

  if (readSelectionBtn) {
    readSelectionBtn.addEventListener('click', async () => {
      const snippet = selectedSnippet;
      hideSelectionMenu();
      if (!snippet) return;
      document.body.classList.add('is-busy');
      await fetch('/speak', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: snippet })
      }).catch(() => {});
    });
  }
</script>"""

if "readSelectionBtn" not in html:
    html = html.replace("</script>\n</body>", selection_js + "\n</body>", 1)

p.write_text(html, encoding="utf-8")
print("Added Speak button and selection popover to index.html")
