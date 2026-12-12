// DeckyBird Built-in Page Translator — In-place DOM translation with auto source language detection
(() => {
  if (window.__deckyBraveTranslateLoaded) return;
  window.__deckyBraveTranslateLoaded = true;

  const SKIP_TAGS = new Set(["SCRIPT", "STYLE", "NOSCRIPT", "TEXTAREA", "INPUT", "SELECT", "OPTION", "CODE", "PRE", "SVG", "MATH"]);
  const SUPPORTED_LANGS = [
    ["ru", "Русский"],
    ["en", "English"],
    ["uk", "Українська"],
    ["be", "Беларуская"],
    ["de", "Deutsch"],
    ["fr", "Français"],
    ["es", "Español"],
    ["it", "Italiano"],
    ["pt", "Português"],
    ["pl", "Polski"],
    ["tr", "Türkçe"],
    ["ja", "日本語"],
    ["ko", "한국어"],
    ["zh-CN", "简体中文"],
    ["zh-TW", "繁體中文"],
    ["cs", "Čeština"],
    ["nl", "Nederlands"],
    ["sv", "Svenska"],
    ["da", "Dansk"],
    ["fi", "Suomi"],
    ["no", "Norsk"],
    ["hu", "Magyar"],
    ["ro", "Română"],
    ["bg", "Български"],
    ["el", "Ελληνικά"],
    ["th", "ไทย"],
    ["vi", "Tiếng Việt"],
    ["id", "Bahasa Indonesia"],
  ];

  let isTranslated = false;
  let isTranslating = false;
  let originalNodes = []; // [{ node, orig }]
  let origTitle = null;
  let activeTargetLang = "ru";
  let badgeEl = null;
  let lastSeq = 0;
  let pollRunning = false;

  function showBadge(statusText, showControls) {
    if (!document.body) return;
    if (!badgeEl) {
      badgeEl = document.createElement("div");
      badgeEl.id = "deckybird-translate-badge";
      badgeEl.style.cssText = [
        "position:fixed",
        "right:16px",
        "bottom:16px",
        "z-index:2147483647",
        "display:flex",
        "align-items:center",
        "gap:8px",
        "padding:8px 12px",
        "border-radius:10px",
        "background:rgba(15,23,42,0.94)",
        "color:#f8fafc",
        "font:600 13px/1.3 system-ui,-apple-system,sans-serif",
        "box-shadow:0 8px 24px rgba(0,0,0,0.45)",
        "border:1px solid rgba(255,255,255,0.14)",
      ].join(";");
      document.body.appendChild(badgeEl);
    }
    badgeEl.innerHTML = "";

    const lbl = document.createElement("span");
    lbl.textContent = statusText;
    badgeEl.appendChild(lbl);

    if (showControls) {
      const sel = document.createElement("select");
      sel.style.cssText = "border:1px solid rgba(255,255,255,0.2);border-radius:6px;padding:3px 6px;background:#1e293b;color:#f8fafc;font:600 12px system-ui,sans-serif;cursor:pointer;";
      for (const [code, name] of SUPPORTED_LANGS) {
        const opt = document.createElement("option");
        opt.value = code;
        opt.textContent = name;
        if (code === activeTargetLang) opt.selected = true;
        sel.appendChild(opt);
      }
      sel.onchange = () => {
        const nextLang = sel.value;
        fetch("/__deckybird_ext_api/translate_config", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ target_lang: nextLang }),
        }).catch(() => {});
        startTranslate(nextLang, true);
      };
      badgeEl.appendChild(sel);

      const btn = document.createElement("button");
      btn.type = "button";
      btn.textContent = "Original";
      btn.style.cssText = "border:0;border-radius:6px;padding:4px 8px;background:#2563eb;color:#fff;font:600 12px system-ui,sans-serif;cursor:pointer;";
      btn.onclick = () => restorePage();
      badgeEl.appendChild(btn);
    }

    const close = document.createElement("button");
    close.type = "button";
    close.textContent = "×";
    close.style.cssText = "border:0;background:transparent;color:#94a3b8;font:700 16px/1 system-ui,sans-serif;cursor:pointer;padding:0 2px;";
    close.onclick = () => {
      if (badgeEl) {
        badgeEl.remove();
        badgeEl = null;
      }
    };
    badgeEl.appendChild(close);
  }

  function restorePage() {
    for (const item of originalNodes) {
      if (item.node && item.node.parentNode) {
        item.node.nodeValue = item.orig;
      }
    }
    if (origTitle !== null) {
      document.title = origTitle;
    }
    isTranslated = false;
    originalNodes = [];
    if (badgeEl) {
      badgeEl.remove();
      badgeEl = null;
    }
  }

  function collectTextNodes() {
    const out = [];
    if (!document.body) return out;
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let n;
    while ((n = walker.nextNode())) {
      const p = n.parentElement;
      if (!p) continue;
      if (badgeEl && (p === badgeEl || badgeEl.contains(p))) continue;
      if (SKIP_TAGS.has(p.tagName) || p.isContentEditable) continue;
      const val = n.nodeValue;
      if (!val || !val.trim()) continue;
      if (!/[a-zA-Z\u00C0-\u024F\u0400-\u04FF\u4E00-\u9FFF\u3040-\u30FF\uAC00-\uD7AF\u0600-\u06FF\u0E00-\u0E7F]/.test(val)) continue;
      out.push(n);
    }
    return out;
  }

  async function startTranslate(tl, forceRetranslate = false) {
    if (isTranslating) return;
    if (isTranslated && !forceRetranslate) {
      restorePage();
      return;
    }
    if (isTranslated && forceRetranslate) {
      for (const item of originalNodes) {
        if (item.node && item.node.parentNode) item.node.nodeValue = item.orig;
      }
      if (origTitle !== null) document.title = origTitle;
    }

    isTranslating = true;
    const target = (tl && tl !== "auto") ? tl : activeTargetLang;
    activeTargetLang = target;
    showBadge("Translating...", false);

    try {
      const nodes = collectTextNodes();
      if (!isTranslated || !originalNodes.length) {
        originalNodes = nodes.map((n) => ({ node: n, orig: n.nodeValue }));
        if (origTitle === null) origTitle = document.title;
      }

      const batches = [];
      let cur = [];
      let curLen = 0;
      for (let i = 0; i < nodes.length; i++) {
        const txt = nodes[i].nodeValue.trim();
        if (cur.length >= 20 || (cur.length > 0 && curLen + txt.length > 1200)) {
          batches.push(cur);
          cur = [];
          curLen = 0;
        }
        cur.push({ idx: i, text: txt });
        curLen += txt.length + 8;
      }
      if (cur.length) batches.push(cur);

      for (const batch of batches) {
        const resp = await fetch("/__deckybird_ext_api/translate_batch", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            tl: target,
            texts: batch.map((b) => b.text),
          }),
        });
        const data = await resp.json();
        if (data && data.ok && Array.isArray(data.translated)) {
          if (data.tl) activeTargetLang = data.tl;
          for (let j = 0; j < batch.length; j++) {
            const trText = data.translated[j];
            if (typeof trText === "string" && trText) {
              const node = nodes[batch[j].idx];
              const raw = node.nodeValue;
              const lead = raw.match(/^\s*/)[0];
              const trail = raw.match(/\s*$/)[0];
              node.nodeValue = lead + trText.trim() + trail;
            }
          }
        }
      }

      if (origTitle) {
        try {
          const resp = await fetch("/__deckybird_ext_api/translate_batch", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ tl: target, texts: [origTitle] }),
          });
          const data = await resp.json();
          if (data && data.ok && data.translated && data.translated[0]) {
            document.title = data.translated[0];
          }
        } catch (_) {}
      }

      isTranslated = true;
      showBadge("Translated", true);
    } catch (_) {
      showBadge("Translate error", false);
      setTimeout(() => {
        if (badgeEl) {
          badgeEl.remove();
          badgeEl = null;
        }
      }, 3000);
    } finally {
      isTranslating = false;
    }
  }

  window.__deckyTranslatePage = startTranslate;

  async function pollLoop() {
    if (pollRunning) return;
    pollRunning = true;
    while (!document.hidden) {
      try {
        const u = `/__deckybird_ext_api/translate_wait?seq=${lastSeq}&url=${encodeURIComponent(location.href)}`;
        const r = await fetch(u);
        const d = await r.json();
        if (d && typeof d.seq === "number") {
          lastSeq = d.seq;
        }
        if (d && d.translate) {
          activeTargetLang = d.tl || activeTargetLang || "ru";
          startTranslate(activeTargetLang, false);
        }
      } catch (_) {
        await new Promise((res) => setTimeout(res, 1500));
      }
    }
    pollRunning = false;
  }

  document.addEventListener("visibilitychange", () => {
    if (!document.hidden) pollLoop();
  });
  if (!document.hidden) {
    pollLoop();
  }
})();
