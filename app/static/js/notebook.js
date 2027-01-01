// The notebook panel (templates/_notebook_panel.html, app/notes.py). Each problem
// has pages; a page has text with $maths$ (previewed with KaTeX), a sketch kept as
// pen strokes in a 1000-unit-wide coordinate space, and attached images. Running
// notes are pages that belong to no problem; on Solve the panel switches between the
// two, and the Notebook screen embeds it with the running notes only. Changes
// autosave a moment after you stop; images are resized here before upload.

(function () {
  "use strict";

  var layout = document.getElementById("solve-layout");     // absent on the Notebook screen
  var panel = document.getElementById("notebook");
  var toggle = document.getElementById("nb-toggle");
  if (!panel) return;

  // ------------------------------------------------------------ open / close

  var OPEN_KEY = "notebook-open";
  function storedOpen() {
    try { var v = localStorage.getItem(OPEN_KEY); return v === null ? null : v === "1"; } catch (e) { return null; }
  }
  function setOpen(open, remember) {
    if (!open && panel.classList.contains("nb-full")) setFull(false);
    if (layout) layout.classList.toggle("notebook-open", open);
    panel.hidden = !open;
    if (toggle) toggle.setAttribute("aria-pressed", open ? "true" : "false");
    if (remember) { try { localStorage.setItem(OPEN_KEY, open ? "1" : "0"); } catch (e) { /* private mode */ } }
    if (open && typeof onShow === "function") onShow();
  }
  var onShow = null;
  var handle = document.getElementById("nb-resize");
  if (handle) handle.hidden = false;      // CSS hides it unless the panel is open beside the problem
  if (toggle) toggle.addEventListener("click", function () { setOpen(panel.hidden, true); });
  var api_ = window.MathNotebook = { toggle: function () { setOpen(panel.hidden, true); }, newPage: null };

  // ------------------------------------------------------------ resizing

  // Drag the bar between the problem and the notebook (or use the arrow keys) to set the
  // notebook's width; double-click resets it. The width is remembered in this browser.
  var WIDTH_KEY = "notebook-width", DEFAULT_WIDTH = 460, MIN_WIDTH = 320, MIN_PROBLEM = 320, MAX_WIDTH = 1100;

  function widthLimit() {
    return Math.max(MIN_WIDTH, Math.min(MAX_WIDTH, layout.clientWidth - MIN_PROBLEM - 24));
  }
  function setWidth(px, remember) {
    px = Math.round(Math.min(Math.max(px, MIN_WIDTH), widthLimit()));
    layout.style.setProperty("--nb-width", px + "px");
    if (handle) {
      handle.setAttribute("aria-valuemin", MIN_WIDTH);
      handle.setAttribute("aria-valuemax", widthLimit());
      handle.setAttribute("aria-valuenow", px);
    }
    if (remember) { try { localStorage.setItem(WIDTH_KEY, String(px)); } catch (e) { /* private mode */ } }
    return px;
  }
  function currentWidth() { return panel.getBoundingClientRect().width; }

  if (handle) {
    var storedWidth = NaN;
    try { storedWidth = parseInt(localStorage.getItem(WIDTH_KEY), 10); } catch (e) { /* private mode */ }
    setWidth(isNaN(storedWidth) ? DEFAULT_WIDTH : storedWidth, false);

    var startX = 0, startW = 0;
    handle.addEventListener("pointerdown", function (e) {
      if (e.button !== 0) return;
      e.preventDefault();
      handle.setPointerCapture(e.pointerId);
      startX = e.clientX; startW = currentWidth();
      handle.classList.add("dragging");
      document.body.classList.add("nb-resizing");
    });
    handle.addEventListener("pointermove", function (e) {
      if (!handle.classList.contains("dragging")) return;
      setWidth(startW + (startX - e.clientX), false);      // the notebook is on the right: dragging left widens it
    });
    function endDrag() {
      if (!handle.classList.contains("dragging")) return;
      handle.classList.remove("dragging");
      document.body.classList.remove("nb-resizing");
      setWidth(currentWidth(), true);
    }
    handle.addEventListener("pointerup", endDrag);
    handle.addEventListener("pointercancel", endDrag);
    handle.addEventListener("dblclick", function () { setWidth(DEFAULT_WIDTH, true); });
    handle.addEventListener("keydown", function (e) {
      var step = e.shiftKey ? 80 : 20;
      if (e.key === "ArrowLeft") setWidth(currentWidth() + step, true);
      else if (e.key === "ArrowRight") setWidth(currentWidth() - step, true);
      else if (e.key === "Home") setWidth(MIN_WIDTH, true);
      else if (e.key === "End") setWidth(widthLimit(), true);
      else if (e.key === "Enter") setWidth(DEFAULT_WIDTH, true);
      else return;
      e.preventDefault();
    });
    // A stored width must still fit if the window gets narrower.
    window.addEventListener("resize", function () {
      if (!panel.hidden && handle.offsetParent !== null) setWidth(currentWidth(), false);   // not when stacked on a narrow screen
    });
  }
  panel.querySelectorAll("[data-nb-close]").forEach(function (b) {
    b.addEventListener("click", function () { setOpen(false, true); });
  });

  var S = JSON.parse(document.getElementById("notebook-state").textContent);
  var prefs = S.prefs || {};       // from Settings: notebook_open, notebook_mode, running_mode
  var initialOpen = !layout || (prefs.open === "open" ? true : prefs.open === "closed" ? false : storedOpen());
  if (initialOpen === null) initialOpen = S.loggedIn && S.pages.length > 0 ? true : window.innerWidth >= 1100;
  if (!S.loggedIn) { setOpen(initialOpen, false); return; }

  // ------------------------------------------------------------ elements and state

  var $ = function (id) { return document.getElementById(id); };
  var tabs = $("nb-tabs"), pageEl = $("nb-page"), emptyEl = $("nb-empty"), saveEl = $("nb-save");
  var titleIn = $("nb-title"), bodyIn = $("nb-body");
  var editor = LiveEditor.create(bodyIn, {
    placeholder: bodyIn.dataset.placeholder,
    onChange: function (text) {
      var p = page();
      if (!p) return;
      p.body = text;
      markDirty("body");
    },
  });
  var canvas = $("nb-canvas"), wrap = $("nb-canvas-wrap"), imagesEl = $("nb-images"), fileIn = $("nb-file");
  var ctx = canvas.getContext("2d");
  var L = S.limits, W = L.sketchWidth;

  // Two sets of pages: this problem's ("problem", Solve only) and the running notes. pages and
  // current always belong to the scope on show; the other keeps its place in scopes[name].current.
  var NOTE_KEY = "notebook-running-note";
  function rememberedNote() {
    try {
      var id = Number(localStorage.getItem(NOTE_KEY));
      return S.running.pages.findIndex(function (p) { return p.id === id; });
    } catch (e) { return -1; }
  }
  function rememberNote(p) {
    try { if (p) localStorage.setItem(NOTE_KEY, p.id); else localStorage.removeItem(NOTE_KEY); } catch (e) { /* private mode */ }
  }
  var scopes = {
    problem: S.pages ? { pages: S.pages, createUrl: S.createUrl, limit: L.pages, current: S.pages.length ? 0 : -1 } : null,
    running: { pages: S.running.pages, createUrl: S.running.createUrl, limit: S.running.limit, current: rememberedNote() },
  };
  // Each kind of note has its own side to open on (Settings): problem pages and running notes.
  if (scopes.problem) scopes.problem.mode = prefs.mode === "sketch" ? "sketch" : "write";
  scopes.running.mode = prefs.runningMode === "sketch" ? "sketch" : "write";
  var SCOPE_KEY = "notebook-scope", scope = "problem";
  if (!scopes.problem) scope = "running";
  else { try { if (localStorage.getItem(SCOPE_KEY) === "running") scope = "running"; } catch (e) { /* private mode */ } }

  var pages = scopes[scope].pages;
  var current = scopes[scope].current;
  var dirty = {};            // page id -> {title, body, sketch: true}
  var saveTimer = null, saving = false, retryTimer = null;
  var mode = "write";
  var tool = { kind: "pen", color: "ink", width: 3 };
  var undoStack = [], redoStack = [];

  function page() { return current >= 0 && !pages[current].stub ? pages[current] : null; }
  function findPage(id) {
    var all = scopes.running.pages.concat(scopes.problem ? scopes.problem.pages : []);
    return all.find(function (x) { return x.id === id; });
  }

  function setStatus(text, cls) {
    saveEl.textContent = text;
    saveEl.className = "save-state" + (cls ? " " + cls : "");
  }

  function api(method, url, body) {
    var opts = { method: method, credentials: "same-origin", headers: {} };
    if (body instanceof FormData) opts.body = body;
    else if (body !== undefined) { opts.headers["Content-Type"] = "application/json"; opts.body = JSON.stringify(body); }
    return fetch(url, opts).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (data) {
        if (!r.ok) {
          var err = new Error(data.error || (r.status === 401 ? "Log in again to save." : "Couldn't save (" + r.status + ")."));
          err.status = r.status;
          throw err;
        }
        return data;
      });
    });
  }

  // ------------------------------------------------------------ saving

  function markDirty(field) {
    var p = page();
    if (!p) return;
    (dirty[p.id] = dirty[p.id] || {})[field] = true;
    setStatus("Unsaved…");
    clearTimeout(saveTimer);
    saveTimer = setTimeout(flush, 800);
  }

  function payloadFor(id) {
    var p = findPage(id);
    var d = dirty[id], out = {};
    if (!p || !d) return null;
    Object.keys(d).forEach(function (k) { out[k] = p[k]; });
    return out;
  }

  function flush() {
    clearTimeout(saveTimer);
    if (saving) { saveTimer = setTimeout(flush, 400); return Promise.resolve(); }
    var ids = Object.keys(dirty);
    if (!ids.length) return Promise.resolve();
    saving = true;
    setStatus("Saving…");
    var batch = ids.map(function (id) {
      var body = payloadFor(Number(id));
      delete dirty[id];
      if (!body) return Promise.resolve();
      return api("PATCH", S.pageBase + id, body).then(function (res) {
        var p = findPage(Number(id));
        if (p) p.updated_at = res.updated_at;
      }).catch(function (err) {
        // Keep the change so it is sent again; a 4xx won't fix itself, so say why.
        var d = dirty[id] = dirty[id] || {};
        Object.keys(body).forEach(function (k) { d[k] = true; });
        throw err;
      });
    });
    return Promise.all(batch).then(function () {
      saving = false;
      setStatus(Object.keys(dirty).length ? "Unsaved…" : "Saved");
    }, function (err) {
      saving = false;
      if (err.status && err.status >= 400 && err.status < 500) {
        setStatus(err.message, "offline");
      } else {
        setStatus("Offline — retrying", "offline");
        clearTimeout(retryTimer);
        retryTimer = setTimeout(flush, 5000);
      }
    });
  }

  window.addEventListener("beforeunload", function (e) {
    if (!Object.keys(dirty).length) return;
    // Small changes can still go out with the page closing; big sketches get a prompt.
    var allSent = Object.keys(dirty).every(function (id) {
      var body = JSON.stringify(payloadFor(Number(id)));
      if (body.length > 60000) return false;
      fetch(S.pageBase + id, { method: "PATCH", credentials: "same-origin", keepalive: true,
                               headers: { "Content-Type": "application/json" }, body: body });
      return true;
    });
    if (!allSent) { e.preventDefault(); e.returnValue = ""; }
  });
  document.addEventListener("visibilitychange", function () { if (document.hidden) flush(); });

  // ------------------------------------------------------------ full screen

  var fullBtn = $("nb-full");
  function setFull(on) {
    panel.classList.toggle("nb-full", on);
    document.body.classList.toggle("nb-fullscreen", on);
    fullBtn.setAttribute("aria-pressed", on ? "true" : "false");
    var label = on ? "Exit full screen (Esc)" : "Full screen";
    fullBtn.title = label;
    fullBtn.setAttribute("aria-label", on ? "Exit full screen" : "Full screen");
    if (!on && typeof unpeek === "function") unpeek();
    if (mode === "sketch") layoutCanvas();
  }
  fullBtn.addEventListener("click", function () { setFull(!panel.classList.contains("nb-full")); });

  var peekBtn = $("nb-peek"), peekBox = null, peekPinned = false, peekDownAt = 0, peekSwallowUp = false;
  function pageOptions() {
    return document.querySelector("[data-answer-form] .options") ||
           document.querySelector(".options:not(.print-options)");
  }
  function realOptionInputs() { var o = pageOptions(); return o ? o.querySelectorAll("input") : []; }
  function syncPeekOptions() {
    if (!peekBox) return;
    var real = realOptionInputs();
    Array.prototype.forEach.call(peekBox.querySelectorAll(".option"), function (el, i) {
      el.classList.toggle("picked", !!(real[i] && real[i].checked));
    });
  }
  function unpeek() {
    peekPinned = false;
    if (peekBox) { peekBox.hidden = true; peekBox.classList.remove("pinned"); }
  }
  function peek() {
    var src = document.querySelector(".statement");
    if (!src) return;
    if (!peekBox) {
      peekBox = document.createElement("div");
      peekBox.className = "nb-peek";
      peekBox.setAttribute("role", "note");
      peekBox.addEventListener("click", function (e) {
        var opt = e.target.closest && e.target.closest(".option");
        if (!opt || !peekPinned) return;
        var i = Array.prototype.indexOf.call(peekBox.querySelectorAll(".option"), opt);
        var input = realOptionInputs()[i];
        if (input && !input.disabled) { input.click(); syncPeekOptions(); }
      });
      panel.appendChild(peekBox);
    }
    peekBox.innerHTML = src.innerHTML;
    var opts = pageOptions();
    if (opts && !panel.contains(opts)) {
      var copy = opts.cloneNode(true);
      Array.prototype.forEach.call(copy.querySelectorAll("input, .option-tag"), function (n) { n.remove(); });
      copy.classList.add("nb-peek-options");
      peekBox.appendChild(copy);
      syncPeekOptions();
    }
    peekBox.hidden = false;
  }
  if (peekBtn) {
    peekBtn.addEventListener("pointerdown", function (e) {
      e.preventDefault();
      if (peekPinned) { unpeek(); peekSwallowUp = true; return; }
      peekDownAt = Date.now();
      peek();
    });
    peekBtn.addEventListener("pointerup", function () {
      if (peekSwallowUp) { peekSwallowUp = false; return; }
      if (Date.now() - peekDownAt < 350 && peekBox && !peekBox.hidden) {
        peekPinned = true; peekBox.classList.add("pinned");
      } else unpeek();
    });
    ["pointercancel", "pointerleave", "blur"].forEach(function (ev) {
      peekBtn.addEventListener(ev, function () { if (!peekPinned) unpeek(); });
    });
    peekBtn.addEventListener("keydown", function (e) { if (e.key === " " || e.key === "Enter") { e.preventDefault(); if (!e.repeat && !peekPinned) peek(); } });
    peekBtn.addEventListener("keyup", function () { if (!peekPinned) unpeek(); });
    peekBtn.addEventListener("contextmenu", function (e) { e.preventDefault(); });
  }
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape" || !panel.classList.contains("nb-full")) return;
    if (/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName) || sel.length) return;
    setFull(false);
  });

  // ------------------------------------------------------------ pages and tabs

  var runPick = $("nb-running-pick"), runSelect = $("nb-running-select"), runAdd = $("nb-running-add");
  var findIn = $("nb-find"), countEl = $("nb-running-count"), fromEl = $("nb-from"), printLink = $("nb-print");
  var problemPrintHref = printLink ? printLink.getAttribute("href") : "";
  var problemPlaceholder = bodyIn.dataset.placeholder;
  var FIND_FROM = 6;

  function matchesFind(p) {
    var q = findIn.hidden ? "" : findIn.value.trim().toLowerCase();
    return !q || (p.title || "Untitled").toLowerCase().indexOf(q) >= 0;
  }

  function renderRunningPicker() {
    runSelect.innerHTML = "";
    if (current < 0) {
      var ph = new Option(pages.length ? "Choose a note…" : "No notes yet", "");
      ph.disabled = !pages.length;
      runSelect.appendChild(ph);
    }
    pages.forEach(function (p, i) {
      if (i !== current && !matchesFind(p)) return;
      runSelect.appendChild(new Option(p.title || "Untitled", String(i)));
    });
    runSelect.value = current >= 0 ? String(current) : "";
    runSelect.disabled = !pages.length;
    runAdd.disabled = pages.length >= scopes.running.limit;
  }

  function renderTabs() {
    tabs.innerHTML = "";
    if (countEl) countEl.textContent = scopes.running.pages.length ? "(" + scopes.running.pages.length + ")" : "";
    findIn.hidden = scope !== "running" || scopes.running.pages.length < FIND_FROM;
    tabs.hidden = scope === "running";
    runPick.hidden = scope !== "running";
    if (scope === "running") { renderRunningPicker(); return; }
    pages.forEach(function (p, i) {
      if (i !== current && !matchesFind(p)) return;
      var b = document.createElement("button");
      b.type = "button";
      b.className = "nb-tab" + (i === current ? " active" : "");
      b.dataset.i = i;
      b.setAttribute("role", "tab");
      b.setAttribute("aria-selected", i === current ? "true" : "false");
      b.textContent = p.title || "Untitled";
      b.addEventListener("click", function () { select(i); });
      tabs.appendChild(b);
    });
    var add = document.createElement("button");
    add.type = "button";
    add.className = "nb-tab nb-add";
    add.title = scope === "running" ? "New note" : "New page";
    add.setAttribute("aria-label", add.title);
    add.textContent = "+";
    add.disabled = pages.length >= scopes[scope].limit;
    add.addEventListener("click", createPage);
    tabs.appendChild(add);
  }

  function select(i) {
    if (i !== current) flush();
    current = i;
    if (scope === "running") rememberNote(i >= 0 ? pages[i] : null);
    undoStack = []; redoStack = [];
    forgetSelection();
    renderTabs();
    var raw = current >= 0 ? pages[current] : null;
    if (raw && raw.stub) { loadNote(raw); return; }
    var p = page();
    emptyEl.hidden = !!p;
    pageEl.hidden = !p;
    paintLinks();
    if (!p) return;
    titleIn.value = p.title;
    editor.setValue(p.body);
    renderFrom(p);
    renderImages();
    var hasInk = !!(p.sketch && p.sketch.strokes && p.sketch.strokes.length), hasText = /\S/.test(p.body);
    var want = hasInk ? (hasText ? mode : "sketch") : hasText ? "write" : scopes[scope].mode;
    if (want !== mode) setMode(want);
    else if (mode === "sketch") layoutCanvas();
  }

  function loadNote(stub) {
    emptyEl.hidden = pageEl.hidden = true;
    paintLinks();
    setStatus("Loading…");
    api("GET", S.pageBase + stub.id).then(function (res) {
      Object.assign(stub, res.page);
      delete stub.stub;
      if (pages[current] !== stub) return;
      setStatus(Object.keys(dirty).length ? "Unsaved…" : "Saved");
      select(current);
    }).catch(function (err) {
      setStatus(err.message, "offline");
      if (pages[current] === stub) { current = -1; renderTabs(); emptyEl.hidden = false; }
    });
  }

  // Where a running note was started, linked unless it is the problem on screen.
  function renderFrom(p) {
    fromEl.hidden = !p.from;
    if (!p.from) return;
    fromEl.textContent = "Started on ";
    if (p.from.id === S.pid) { fromEl.appendChild(document.createTextNode("this problem")); return; }
    var a = document.createElement("a");
    a.href = p.from.url; a.textContent = p.from.label;
    fromEl.appendChild(a);
  }

  function createPage() {
    flush();
    var list = pages, inScope = scope;
    api("POST", scopes[inScope].createUrl, inScope === "running" && S.pid ? { from: S.pid } : {}).then(function (res) {
      list.push(res.page);
      if (scope === inScope) {
        findIn.value = "";
        select(list.length - 1);
        (mode === "write" ? editor : titleIn).focus();
      } else {
        scopes[inScope].current = list.length - 1;
        renderTabs();
      }
      setStatus("Saved");
    }).catch(function (err) { setStatus(err.message, "offline"); });
  }

  function setScope(name) {
    if (!scopes[name] || name === scope) return;
    flush();
    scopes[scope].current = current;
    scope = name;
    pages = scopes[name].pages;
    current = -2;                  // so select() sees a change of page
    try { localStorage.setItem(SCOPE_KEY, name); } catch (e) { /* private mode */ }
    paintScope();
    setMode(scopes[name].mode);
    select(scopes[name].current);
  }

  function paintScope() {
    var running = scope === "running";
    panel.querySelectorAll("[data-nb-scope]").forEach(function (b) {
      b.classList.toggle("active", b.dataset.nbScope === scope);
      b.setAttribute("aria-pressed", b.dataset.nbScope === scope ? "true" : "false");
    });
    panel.querySelectorAll("[data-nb-empty]").forEach(function (el) { el.hidden = el.dataset.nbEmpty !== scope; });
    $("nb-start").textContent = running ? "Start a note" : "Start a page";
    $("nb-delete").textContent = running ? "Delete note" : "Delete page";
    editor.setPlaceholder(running ? bodyIn.dataset.runningPlaceholder : problemPlaceholder);
    tabs.setAttribute("aria-label", running ? "Running notes" : "Pages");
  }

  // The header links act on what is open: this problem's pages, or the one running note on screen.
  function paintLinks() {
    var p = page(), note = scope === "running" && p;
    if (printLink) {
      printLink.hidden = scope === "running" && !p;
      printLink.href = note ? printLink.dataset.runningHref + "&note=" + p.id : problemPrintHref;
    }
    texLink.hidden = overleafLink.hidden = !note;
    if (note) {
      texLink.href = texBase + "?id=" + p.id;
      overleafLink.href = overleafBase + "?id=" + p.id;
    }
  }

  // LaTeX download and Overleaf: send any unsaved edits first, so the file has them. Overleaf opens
  // in a new tab; that tab is opened right away (a later window.open would be blocked as a pop-up).
  var texLink = $("nb-tex"), overleafLink = $("nb-overleaf");
  var texBase = texLink.getAttribute("href"), overleafBase = overleafLink.getAttribute("href");
  [printLink, texLink, overleafLink].forEach(function (a) {
    if (!a) return;
    a.addEventListener("click", function (e) {
      if (!Object.keys(dirty).length) return;
      e.preventDefault();
      var tab = a.target === "_blank" ? window.open("", "_blank") : null;
      flush().then(function () {
        if (tab) tab.location.href = a.href;
        else window.location.href = a.href;
      });
    });
  });

  panel.querySelectorAll("[data-nb-scope]").forEach(function (b) {
    b.addEventListener("click", function () { setScope(b.dataset.nbScope); });
  });
  runSelect.addEventListener("change", function () { if (runSelect.value !== "") select(Number(runSelect.value)); });
  runAdd.addEventListener("click", createPage);
  findIn.addEventListener("input", renderTabs);
  findIn.addEventListener("keydown", function (e) {
    if (e.key !== "Enter") return;
    e.preventDefault();            // open the first match
    var i = pages.findIndex(matchesFind);
    if (i >= 0) select(i);
  });

  $("nb-start").addEventListener("click", createPage);

  $("nb-delete").addEventListener("click", function () {
    var p = page();
    if (!p || !window.confirm("Delete “" + (p.title || "this page") + "” with its sketch and images?")) return;
    delete dirty[p.id];
    var list = pages, inScope = scope;
    api("DELETE", S.pageBase + p.id).then(function () {
      var i = list.indexOf(p);
      if (i >= 0) list.splice(i, 1);
      var next = inScope === "running" ? -1 : Math.min(inScope === scope ? current : scopes[inScope].current, list.length - 1);
      if (scope === inScope) select(next);
      else { scopes[inScope].current = next; renderTabs(); }
      setStatus("Deleted");
    }).catch(function (err) { setStatus(err.message, "offline"); });
  });

  titleIn.addEventListener("input", function () {
    var p = page();
    p.title = titleIn.value;
    var tab = scope === "running" ? runSelect.selectedOptions[0] : tabs.querySelector('[data-i="' + current + '"]');
    if (tab) tab.textContent = p.title || "Untitled";
    markDirty("title");
  });
  titleIn.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); editor.focus(); } });

  // ------------------------------------------------------------ write mode

  panel.querySelectorAll("[data-nb-mode]").forEach(function (b) {
    b.addEventListener("click", function () { setMode(b.dataset.nbMode); });
  });
  function setMode(m) {
    mode = m;
    panel.querySelectorAll("[data-nb-mode]").forEach(function (b) {
      b.classList.toggle("active", b.dataset.nbMode === m);
      b.setAttribute("aria-pressed", b.dataset.nbMode === m ? "true" : "false");
    });
    panel.querySelectorAll("[data-nb-pane]").forEach(function (el) { el.hidden = el.dataset.nbPane !== m; });
    if (m === "sketch") layoutCanvas();
  }

  // ------------------------------------------------------------ sketch mode

  var scale = 1, drawing = null, erasing = false;
  var ERASE_PX = 10;               // eraser reach, in screen pixels whatever the notebook width
  var INK_VARS = { ink: "--text", blue: "--accent", red: "--bad", green: "--ok" };
  var inkCache = {};               // reading computed style per stroke on every redraw is slow; reset on theme change

  function inkColor(name) {
    if (!inkCache[name]) {
      inkCache[name] = getComputedStyle(document.documentElement).getPropertyValue(INK_VARS[name] || "--text").trim() || "#000";
    }
    return inkCache[name];
  }
  function sketch() {
    var p = page();
    if (!p.sketch || !p.sketch.strokes) p.sketch = { h: 600, strokes: [] };
    return p.sketch;
  }

  function layoutCanvas() {
    var p = page();
    if (!p || wrap.clientWidth === 0) return;
    var dpr = window.devicePixelRatio || 1, cssW = wrap.clientWidth, h = sketch().h;
    scale = cssW / W;
    canvas.style.height = (h * scale) + "px";
    canvas.width = Math.round(cssW * dpr);
    canvas.height = Math.round(h * scale * dpr);
    ctx.setTransform(dpr * scale, 0, 0, dpr * scale, 0, 0);
    redraw();
    $("nb-extend").disabled = h >= L.sketchMaxH;
  }

  // Curves run through the midpoints between samples, so a hand-drawn line comes out smooth
  // rather than as a chain of straight segments. The print view uses the same shape (notes.py).
  function tracePath(p) {
    ctx.beginPath();
    ctx.moveTo(p[0], p[1]);
    for (var i = 2; i < p.length - 2; i += 2) {
      ctx.quadraticCurveTo(p[i], p[i + 1], (p[i] + p[i + 2]) / 2, (p[i + 1] + p[i + 3]) / 2);
    }
    if (p.length >= 4) ctx.lineTo(p[p.length - 2], p[p.length - 1]);
  }

  function drawStroke(s) {
    var p = s.p;
    ctx.strokeStyle = ctx.fillStyle = inkColor(s.c);
    ctx.lineWidth = s.w;
    if (p.length === 2) {
      ctx.beginPath(); ctx.arc(p[0], p[1], s.w / 2, 0, Math.PI * 2); ctx.fill();
      return;
    }
    tracePath(p);
    ctx.stroke();
  }

  function redraw() {
    ctx.clearRect(0, 0, W, sketch().h);
    ctx.lineCap = "round"; ctx.lineJoin = "round";
    sketch().strokes.forEach(drawStroke);
    drawSelection();
  }

  // Points keep a tenth of a unit: whole units are about half a screen pixel at the default width,
  // which is what made strokes look jagged.
  function tenth(v) { return Math.round(v * 10) / 10; }

  function pointFrom(e) {
    var r = canvas.getBoundingClientRect();
    return [tenth((e.clientX - r.left) / scale), tenth((e.clientY - r.top) / scale)];
  }

  function snapshot() {
    undoStack.push(sketch().strokes.slice());
    if (undoStack.length > 100) undoStack.shift();
    redoStack = [];
  }

  function distToSegment(px, py, ax, ay, bx, by) {
    var dx = bx - ax, dy = by - ay, len = dx * dx + dy * dy;
    var t = len ? Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / len)) : 0;
    var x = ax + t * dx - px, y = ay + t * dy - py;
    return Math.sqrt(x * x + y * y);
  }

  function touches(s, pt, r) {
    var p = s.p, reach = r + s.w / 2;
    if (p.length === 2) return Math.hypot(p[0] - pt[0], p[1] - pt[1]) <= reach;
    for (var i = 2; i < p.length; i += 2) {
      if (distToSegment(pt[0], pt[1], p[i - 2], p[i - 1], p[i], p[i + 1]) <= reach) return true;
    }
    return false;
  }

  function eraseAt(pt) {
    var sk = sketch(), before = sk.strokes.length;
    sk.strokes = sk.strokes.filter(function (s) { return !touches(s, pt, ERASE_PX / scale); });
    if (sk.strokes.length !== before) { redraw(); markDirty("sketch"); }
  }

  // ---- cursors: a pen tipped with the ink colour while drawing, and an eraser marker that
  // follows the pointer (the back end of a stylus too), sized to what it rubs out.

  function penCursor(color) {
    var svg = "<svg xmlns='http://www.w3.org/2000/svg' width='24' height='24' viewBox='0 0 24 24'>" +
      "<path d='M3 21l1.6-5.2L15.8 4.6a2.1 2.1 0 0 1 3 3L7.6 18.8z' fill='white' stroke='#222' stroke-width='1.4' stroke-linejoin='round'/>" +
      "<path d='M3 21l1.6-5.2 3 3z' fill='" + color + "' stroke='#222' stroke-width='1' stroke-linejoin='round'/>" +
      "<path d='M13.6 6.8l3 3' stroke='#222' stroke-width='1.2'/></svg>";
    return 'url("data:image/svg+xml,' + encodeURIComponent(svg) + '") 3 21, crosshair';
  }

  var ghost = document.createElement("div");
  ghost.className = "nb-eraser-ghost";
  ghost.hidden = true;
  ghost.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><g transform="rotate(-45 12 12)">' +
    '<rect x="3" y="8" width="18" height="8" rx="2"/><path d="M10 8v8"/></g></svg>';
  wrap.appendChild(ghost);

  function isEraser(e) { return tool.kind === "eraser" || e.button === 5 || (e.buttons & 32) !== 0; }

  function showGhost(e) {
    var r = canvas.getBoundingClientRect(), d = 2 * ERASE_PX;
    ghost.style.width = ghost.style.height = d + "px";
    ghost.style.left = (e.clientX - r.left - d / 2) + "px";
    ghost.style.top = (e.clientY - r.top - d / 2) + "px";
    ghost.classList.toggle("pressed", !!erasing);
    ghost.hidden = false;
    canvas.style.cursor = "none";
  }
  function hideGhost() { ghost.hidden = true; }

  function updateCursor(e) {
    if (e && isEraser(e)) { showGhost(e); return; }
    hideGhost();
    if (tool.kind === "select") {
      var hit = e ? selectionHit(pointFrom(e)) : null;
      canvas.style.cursor = hit === "resize" ? "nwse-resize" : hit === "move" ? "move" : "crosshair";
    } else if (tool.kind === "eraser") {
      canvas.style.cursor = "none";
    } else {
      canvas.style.cursor = penCursor(inkColor(tool.color));
    }
  }

  // ---- lasso selection, as in OneNote: loop round some ink (or tap a stroke), then drag it,
  // resize it from the corner handle, or delete / cut / copy / paste it.
  // sel holds indexes into sketch().strokes.

  var sel = [], lasso = null, action = null, clipboard = [];
  var selDelete = $("nb-sel-delete");
  var PAD = 6;

  function setSelection(idx) {
    sel = idx;
    selDelete.hidden = !sel.length;
    redraw();
  }
  function clearSelection() { if (sel.length) setSelection([]); }
  function forgetSelection() { sel = []; lasso = null; action = null; selDelete.hidden = true; }

  function boxOf(strokes) {
    var b = null;
    strokes.forEach(function (s) {
      var half = s.w / 2;
      for (var i = 0; i < s.p.length; i += 2) {
        var x = s.p[i], y = s.p[i + 1];
        if (!b) b = { x0: x - half, y0: y - half, x1: x + half, y1: y + half };
        else {
          b.x0 = Math.min(b.x0, x - half); b.y0 = Math.min(b.y0, y - half);
          b.x1 = Math.max(b.x1, x + half); b.y1 = Math.max(b.y1, y + half);
        }
      }
    });
    return b;
  }
  function selectedStrokes() { var all = sketch().strokes; return sel.map(function (i) { return all[i]; }); }
  function selBox() { return sel.length ? boxOf(selectedStrokes()) : null; }
  function handleSize() { return 12 / scale; }

  function drawSelection() {
    var b = selBox();
    if (!b && !(lasso && lasso.length > 2)) return;
    ctx.save();
    ctx.lineWidth = 1.2 / scale;
    ctx.strokeStyle = ctx.fillStyle = inkColor("blue");
    ctx.setLineDash([5 / scale, 4 / scale]);
    if (lasso && lasso.length > 2) {
      ctx.beginPath();
      ctx.moveTo(lasso[0][0], lasso[0][1]);
      lasso.forEach(function (q) { ctx.lineTo(q[0], q[1]); });
      ctx.stroke();
    }
    if (b) {
      ctx.strokeRect(b.x0 - PAD, b.y0 - PAD, b.x1 - b.x0 + 2 * PAD, b.y1 - b.y0 + 2 * PAD);
      var hs = handleSize();
      ctx.fillRect(b.x1 + PAD - hs / 2, b.y1 + PAD - hs / 2, hs, hs);
    }
    ctx.restore();
  }

  function selectionHit(pt) {
    var b = selBox();
    if (!b) return null;
    var hs = handleSize();
    if (Math.abs(pt[0] - (b.x1 + PAD)) <= hs && Math.abs(pt[1] - (b.y1 + PAD)) <= hs) return "resize";
    if (pt[0] >= b.x0 - PAD && pt[0] <= b.x1 + PAD && pt[1] >= b.y0 - PAD && pt[1] <= b.y1 + PAD) return "move";
    return null;
  }

  function inPolygon(x, y, poly) {
    var inside = false;
    for (var i = 0, j = poly.length - 1; i < poly.length; j = i++) {
      var xi = poly[i][0], yi = poly[i][1], xj = poly[j][0], yj = poly[j][1];
      if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) inside = !inside;
    }
    return inside;
  }

  function finishLasso() {
    var poly = lasso, strokes = sketch().strokes, picked = [];
    lasso = null;
    var b = boxOf([{ w: 0, p: [].concat.apply([], poly) }]);
    if (b.x1 - b.x0 < 6 && b.y1 - b.y0 < 6) {
      // A tap rather than a loop: pick the topmost stroke under it.
      for (var k = strokes.length - 1; k >= 0; k--) if (touches(strokes[k], poly[0], 4)) { picked = [k]; break; }
    } else {
      strokes.forEach(function (s, k) {
        var n = 0;
        for (var i = 0; i < s.p.length; i += 2) if (inPolygon(s.p[i], s.p[i + 1], poly)) n++;
        if (n * 4 >= s.p.length) picked.push(k);       // at least half its points are inside the loop
      });
    }
    setSelection(picked);
  }

  // Swap the selected strokes for moved / scaled copies of the originals rather than editing
  // them in place, since undo snapshots share the stroke objects.
  function transformSelection(orig, fn) {
    var all = sketch().strokes;
    sel.forEach(function (idx, n) {
      var s = orig[n], p = [];
      for (var i = 0; i < s.p.length; i += 2) {
        var q = fn(s.p[i], s.p[i + 1]);
        p.push(tenth(q[0]), tenth(q[1]));
      }
      all[idx] = { c: s.c, w: s.w, p: p };
    });
  }

  function moveAction(pt) {
    var a = action, b = a.box, h = sketch().h;
    if (a.kind === "move") {
      var dx = Math.max(-b.x0, Math.min(W - b.x1, pt[0] - a.start[0]));
      var dy = Math.max(-b.y0, Math.min(h - b.y1, pt[1] - a.start[1]));
      transformSelection(a.orig, function (x, y) { return [x + dx, y + dy]; });
      a.changed = a.changed || dx !== 0 || dy !== 0;
    } else {
      var bw = Math.max(1, b.x1 - b.x0), bh = Math.max(1, b.y1 - b.y0);
      var f = Math.max((pt[0] - b.x0 - PAD) / bw, (pt[1] - b.y0 - PAD) / bh);
      f = Math.max(0.2, Math.min(f, (W - b.x0) / bw, (h - b.y0) / bh));     // stays on the page
      transformSelection(a.orig, function (x, y) { return [b.x0 + (x - b.x0) * f, b.y0 + (y - b.y0) * f]; });
      a.changed = a.changed || Math.abs(f - 1) > 0.001;
    }
    redraw();
  }

  function deleteSelection() {
    if (!sel.length) return;
    snapshot();
    var drop = {};
    sel.forEach(function (i) { drop[i] = true; });
    sketch().strokes = sketch().strokes.filter(function (s, i) { return !drop[i]; });
    setSelection([]);
    markDirty("sketch");
  }

  function pasteClipboard() {
    if (!clipboard.length) return;
    var b = boxOf(clipboard), h = sketch().h;
    var dx = Math.max(0, Math.min(20, W - b.x1)), dy = Math.max(0, Math.min(20, h - b.y1));
    snapshot();
    var all = sketch().strokes, start = all.length;
    clipboard.forEach(function (s) {
      var p = [];
      for (var i = 0; i < s.p.length; i += 2) p.push(s.p[i] + dx, s.p[i + 1] + dy);
      all.push({ c: s.c, w: s.w, p: p });
    });
    clipboard = all.slice(start);      // pasting again steps further along
    setSelection(all.map(function (s, i) { return i; }).slice(start));
    markDirty("sketch");
  }

  // ---- snap to shape: with "Snap shapes" on, pause at the end of a stroke and a rough line or
  // ellipse is replaced by a clean one (like OneNote's ink-to-shape). Pure geometry on the points
  // already collected, so it costs next to nothing.

  var SNAP_MS = 550, snapKey = "nb-snap", snapOn = false, holdTimer = null;
  try { snapOn = localStorage.getItem(snapKey) === "1"; } catch (e) { /* private mode */ }
  var snapBtn = $("nb-snap");
  function paintSnapBtn() {
    snapBtn.classList.toggle("active", snapOn);
    snapBtn.setAttribute("aria-pressed", snapOn ? "true" : "false");
  }
  paintSnapBtn();
  snapBtn.addEventListener("click", function () {
    snapOn = !snapOn;
    try { localStorage.setItem(snapKey, snapOn ? "1" : "0"); } catch (e) { /* private mode */ }
    paintSnapBtn();
  });

  function recognise(p) {
    var n = p.length / 2;
    if (n < 8) return null;
    var x0 = p[0], y0 = p[1], x1 = p[p.length - 2], y1 = p[p.length - 1];
    var len = 0, minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity, i;
    for (i = 0; i < p.length; i += 2) {
      if (i) len += Math.hypot(p[i] - p[i - 2], p[i + 1] - p[i - 1]);
      minX = Math.min(minX, p[i]); maxX = Math.max(maxX, p[i]);
      minY = Math.min(minY, p[i + 1]); maxY = Math.max(maxY, p[i + 1]);
    }
    var chord = Math.hypot(x1 - x0, y1 - y0);

    // A straight line: every point stays close to the line from the first to the last.
    if (chord >= 24 && chord / len > 0.8) {
      var worst = 0;
      for (i = 2; i < p.length - 2; i += 2) worst = Math.max(worst, distToSegment(p[i], p[i + 1], x0, y0, x1, y1));
      if (worst <= Math.max(4, chord * 0.05)) return { kind: "line", x0: x0, y0: y0, x1: x1, y1: y1 };
    }

    // A closed loop that hugs an ellipse (axis-aligned) and goes all the way round.
    var rx = (maxX - minX) / 2, ry = (maxY - minY) / 2, cx = (minX + maxX) / 2, cy = (minY + maxY) / 2;
    if (rx < 12 || ry < 12 || chord > 0.35 * len) return null;
    var sum = 0, worstR = 0, seen = {};
    for (i = 0; i < p.length; i += 2) {
      var dx = (p[i] - cx) / rx, dy = (p[i + 1] - cy) / ry, r = Math.hypot(dx, dy);
      sum += Math.abs(r - 1); worstR = Math.max(worstR, Math.abs(r - 1));
      seen[Math.floor(((Math.atan2(dy, dx) + Math.PI) / (2 * Math.PI)) * 8) % 8] = true;
    }
    if (Object.keys(seen).length < 8 || sum / n > 0.1 || worstR > 0.3) return null;
    if (Math.abs(rx - ry) / Math.max(rx, ry) < 0.12) rx = ry = (rx + ry) / 2;      // near-round: a true circle
    return { kind: "ellipse", cx: cx, cy: cy, rx: rx, ry: ry };
  }

  function ellipsePoints(cx, cy, rx, ry) {
    var h = sketch().h, out = [];
    for (var i = 0; i <= 48; i++) {
      var a = (i % 48) * Math.PI * 2 / 48;
      out.push(tenth(Math.max(0, Math.min(W, cx + rx * Math.cos(a)))),
               tenth(Math.max(0, Math.min(h, cy + ry * Math.sin(a)))));
    }
    return out;
  }

  // Once a shape has snapped, dragging on keeps editing it: the line's far end follows the
  // pointer, and an ellipse grows or shrinks (keeping its proportions) so its edge meets the pointer.
  function adjustShape(pt) {
    var s = drawing.shape;
    if (s.kind === "line") {
      drawing.p = [s.x0, s.y0, Math.max(0, Math.min(W, pt[0])), Math.max(0, Math.min(sketch().h, pt[1]))];
    } else {
      var f = Math.max(0.1, Math.hypot((pt[0] - s.cx) / s.rx, (pt[1] - s.cy) / s.ry));
      drawing.p = ellipsePoints(s.cx, s.cy, s.rx * f, s.ry * f);
    }
    redraw(); drawStroke(drawing);
  }

  function stopHold() { clearTimeout(holdTimer); holdTimer = null; }
  function armHold() {
    stopHold();
    if (!snapOn) return;
    holdTimer = setTimeout(function () {
      if (!drawing || drawing.snapped) return;
      var shape = recognise(drawing.p);
      if (!shape) return;
      drawing.shape = shape; drawing.snapped = true;
      adjustShape(shape.kind === "line" ? [shape.x1, shape.y1] : [shape.cx + shape.rx, shape.cy]);
    }, SNAP_MS);
  }

  // ---- pointer handling

  canvas.addEventListener("pointerdown", function (e) {
    if ((e.button !== 0 && e.button !== 5) || !page()) return;
    e.preventDefault();
    canvas.setPointerCapture(e.pointerId);
    var pt = pointFrom(e);
    // The back end of a stylus erases, like on paper.
    if (isEraser(e)) {
      clearSelection();
      snapshot();
      erasing = { before: sketch().strokes.length };
      showGhost(e); eraseAt(pt);
      return;
    }
    if (tool.kind === "select") {
      var hit = selectionHit(pt);
      if (hit) {
        snapshot();
        action = { kind: hit, start: pt, box: selBox(), orig: selectedStrokes(), changed: false };
      } else {
        sel = []; selDelete.hidden = true;
        lasso = [pt];
      }
      return;
    }
    clearSelection();
    snapshot();
    drawing = { c: tool.color, w: tool.width, p: pt.slice() };
    ctx.lineCap = "round"; ctx.lineJoin = "round";
    drawStroke(drawing);
    armHold();
  });

  canvas.addEventListener("pointermove", function (e) {
    if (!drawing && !erasing && !lasso && !action) { updateCursor(e); return; }
    if (erasing) showGhost(e);
    if (action) { moveAction(pointFrom(e)); return; }
    if (drawing && drawing.snapped) { adjustShape(pointFrom(e)); return; }
    var events = e.getCoalescedEvents ? e.getCoalescedEvents() : [e], moved = false;
    events.forEach(function (ev) {
      var pt = pointFrom(ev);
      if (erasing) { eraseAt(pt); return; }
      var last = lasso ? lasso[lasso.length - 1] : drawing.p.slice(-2);
      if (Math.abs(pt[0] - last[0]) + Math.abs(pt[1] - last[1]) < 1) return;   // skip jitter, keeps strokes small
      if (lasso) { lasso.push(pt); return; }
      drawing.p.push(pt[0], pt[1]);
      moved = true;
      armHold();
    });
    // The stroke in progress is redrawn as a curve, so it looks the same as it will once saved.
    if (moved) { redraw(); drawStroke(drawing); }
    else if (lasso) redraw();
  });

  function endStroke(e) {
    stopHold();
    if (drawing) {
      delete drawing.snapped; delete drawing.shape;
      sketch().strokes.push(drawing);
      drawing = null;
      markDirty("sketch");
    } else if (erasing) {
      // An eraser pass that touched nothing shouldn't fill the undo history.
      if (sketch().strokes.length === erasing.before) undoStack.pop();
      erasing = false;
    } else if (lasso) {
      finishLasso();
    } else if (action) {
      if (action.changed) markDirty("sketch");
      else undoStack.pop();
      action = null;
      redraw();
    }
    if (e.type === "pointerup" && e.pointerType === "mouse") updateCursor(e);
    else hideGhost();
  }
  canvas.addEventListener("contextmenu", function (e) { e.preventDefault(); });
  canvas.addEventListener("pointerup", endStroke);
  canvas.addEventListener("pointercancel", endStroke);
  canvas.addEventListener("pointerleave", function () { if (!erasing) hideGhost(); });

  function undo() {
    if (!undoStack.length) return;
    redoStack.push(sketch().strokes.slice());
    sketch().strokes = undoStack.pop();
    forgetSelection();
    redraw(); markDirty("sketch");
  }
  function redo() {
    if (!redoStack.length) return;
    undoStack.push(sketch().strokes.slice());
    sketch().strokes = redoStack.pop();
    forgetSelection();
    redraw(); markDirty("sketch");
  }
  $("nb-undo").addEventListener("click", undo);
  $("nb-redo").addEventListener("click", redo);
  selDelete.addEventListener("click", deleteSelection);
  $("nb-clear").addEventListener("click", function () {
    if (!sketch().strokes.length || !window.confirm("Clear the whole sketch on this page?")) return;
    snapshot();
    sketch().strokes = [];
    forgetSelection();
    redraw(); markDirty("sketch");
  });
  $("nb-extend").addEventListener("click", function () {
    var sk = sketch();
    sk.h = Math.min(L.sketchMaxH, sk.h + 400);
    layoutCanvas(); markDirty("sketch");
  });

  panel.querySelectorAll("[data-nb-tool]").forEach(function (b) {
    b.addEventListener("click", function () {
      var t = b.dataset.nbTool;
      if (t === "eraser" || t === "select") tool.kind = t;
      else { tool.kind = "pen"; tool.color = t; }
      if (tool.kind !== "select" && page()) clearSelection();
      updateCursor(null);
      panel.querySelectorAll("[data-nb-tool]").forEach(function (x) {
        var on = x === b;
        x.classList.toggle("active", on);
        x.setAttribute("aria-pressed", on ? "true" : "false");
      });
    });
  });
  var WIDTH_PEN_KEY = "nb-pen-width", widthSelect = $("nb-width");
  try {
    var savedPen = localStorage.getItem(WIDTH_PEN_KEY);
    if (savedPen && widthSelect.querySelector('option[value="' + savedPen + '"]')) {
      widthSelect.value = savedPen;
      tool.width = Number(savedPen);
    }
  } catch (e) { /* private mode */ }
  widthSelect.addEventListener("change", function (e) {
    tool.width = Number(e.target.value);
    try { localStorage.setItem(WIDTH_PEN_KEY, e.target.value); } catch (err) { /* private mode */ }
  });

  document.addEventListener("keydown", function (e) {
    if (mode !== "sketch" || panel.hidden || !page()) return;
    if (/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)) return;
    var k = e.key.toLowerCase();
    if (!(e.ctrlKey || e.metaKey)) {
      if ((k === "delete" || k === "backspace") && sel.length) { e.preventDefault(); deleteSelection(); }
      else if (k === "escape" && sel.length) clearSelection();
      return;
    }
    if (k === "z" && !e.shiftKey) { e.preventDefault(); undo(); }
    else if (k === "y" || (k === "z" && e.shiftKey)) { e.preventDefault(); redo(); }
    else if (k === "a" && tool.kind === "select") {
      e.preventDefault();
      setSelection(sketch().strokes.map(function (s, i) { return i; }));
    } else if ((k === "c" || k === "x") && sel.length) {
      e.preventDefault();
      clipboard = selectedStrokes();
      if (k === "x") deleteSelection();
    } else if (k === "v" && clipboard.length) { e.preventDefault(); pasteClipboard(); }
  });

  updateCursor(null);

  if (window.ResizeObserver) new ResizeObserver(function () { if (mode === "sketch") layoutCanvas(); }).observe(wrap);
  if (window.matchMedia) {
    var mq = window.matchMedia("(prefers-color-scheme: dark)");
    if (mq.addEventListener) mq.addEventListener("change", function () {
      inkCache = {}; updateCursor(null); if (page()) redraw();
    });
  }

  // ------------------------------------------------------------ images

  var MAX_SIDE = 1600, KEEP_AS_IS = 400 * 1024;

  function loadImage(file) {
    return new Promise(function (resolve, reject) {
      var url = URL.createObjectURL(file), img = new Image();
      img.onload = function () { URL.revokeObjectURL(url); resolve(img); };
      img.onerror = function () { URL.revokeObjectURL(url); reject(new Error("That file isn't an image the browser can read.")); };
      img.src = url;
    });
  }

  function toBlob(c, type, quality) {
    return new Promise(function (resolve) { c.toBlob(resolve, type, quality); });
  }

  // Downscale to MAX_SIDE and re-encode as WebP (JPEG where the browser can't).
  function shrink(file) {
    return loadImage(file).then(function (img) {
      var w = img.naturalWidth, h = img.naturalHeight, k = Math.min(1, MAX_SIDE / Math.max(w, h));
      if (k === 1 && file.size <= KEEP_AS_IS && /^image\/(png|jpeg|webp)$/.test(file.type)) return file;
      var c = document.createElement("canvas");
      c.width = Math.max(1, Math.round(w * k)); c.height = Math.max(1, Math.round(h * k));
      var g = c.getContext("2d");
      g.drawImage(img, 0, 0, c.width, c.height);
      return toBlob(c, "image/webp", 0.82).then(function (blob) {
        if (blob && blob.type === "image/webp") return blob;
        g.globalCompositeOperation = "destination-over";      // JPEG has no transparency
        g.fillStyle = "#fff"; g.fillRect(0, 0, c.width, c.height);
        return toBlob(c, "image/jpeg", 0.85);
      });
    });
  }

  function addImages(files) {
    var p = page();
    if (!p) return;
    Array.prototype.forEach.call(files, function (file) {
      if (!/^image\//.test(file.type)) return;
      setStatus("Adding image…");
      shrink(file).then(function (blob) {
        if (blob.size > L.imageBytes) throw new Error("That image is too large, even after resizing.");
        var fd = new FormData();
        fd.append("image", blob, "image");
        return api("POST", S.pageBase + p.id + "/images", fd);
      }).then(function (res) {
        p.images.push(res.image);
        if (page() === p) renderImages();
        setStatus("Saved");
      }).catch(function (err) { setStatus(err.message, "offline"); });
    });
  }

  function renderImages() {
    var p = page();
    imagesEl.innerHTML = "";
    p.images.forEach(function (im, i) {
      var li = document.createElement("li");
      var a = document.createElement("a");
      a.href = im.url; a.target = "_blank"; a.rel = "noopener";
      var img = document.createElement("img");
      img.src = im.url; img.alt = "Attached image " + (i + 1); img.loading = "lazy";
      a.appendChild(img);
      var del = document.createElement("button");
      del.type = "button"; del.className = "nb-image-del"; del.textContent = "×";
      del.setAttribute("aria-label", "Remove image " + (i + 1));
      del.addEventListener("click", function () {
        if (!window.confirm("Remove this image?")) return;
        api("DELETE", S.imageBase + im.id).then(function () {
          p.images = p.images.filter(function (x) { return x.id !== im.id; });
          if (page() === p) renderImages();
          setStatus("Saved");
        }).catch(function (err) { setStatus(err.message, "offline"); });
      });
      li.appendChild(a); li.appendChild(del);
      imagesEl.appendChild(li);
    });
    imagesEl.hidden = p.images.length === 0;
  }

  fileIn.addEventListener("change", function () { addImages(fileIn.files); fileIn.value = ""; });
  panel.addEventListener("paste", function (e) {
    var files = Array.prototype.filter.call((e.clipboardData && e.clipboardData.files) || [], function (f) {
      return /^image\//.test(f.type);
    });
    if (files.length && page()) { e.preventDefault(); addImages(files); }
  });
  panel.addEventListener("dragover", function (e) {
    if (page() && e.dataTransfer && Array.prototype.indexOf.call(e.dataTransfer.types, "Files") >= 0) {
      e.preventDefault(); panel.classList.add("nb-drop");
    }
  });
  panel.addEventListener("dragleave", function (e) { if (e.target === panel) panel.classList.remove("nb-drop"); });
  panel.addEventListener("drop", function (e) {
    panel.classList.remove("nb-drop");
    if (e.dataTransfer && e.dataTransfer.files.length && page()) { e.preventDefault(); addImages(e.dataTransfer.files); }
  });

  // ------------------------------------------------------------ start

  onShow = function () { if (mode === "sketch") layoutCanvas(); };
  api_.newPage = function () {
    if (panel.hidden) setOpen(true, true);
    if (pages.length >= scopes[scope].limit) { setStatus(scope === "running" ? "No room for another note" : "No room for another page", "offline"); return; }
    createPage();
  };
  setMode(scopes[scope].mode);
  paintScope();
  select(current);
  setStatus(pages.length ? "Saved" : "");
  setOpen(initialOpen, false);
})();
