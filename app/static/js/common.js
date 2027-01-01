// Shared by every page: KaTeX rendering and small form behaviours.
// The server's `tex` filter (app/__init__.py) sends the questions' maths already typeset
// (data-rendered="1", see app/mathrender.py) and leaves anything else in
// <span class="math" data-display="0|1"> for this script to typeset. KaTeX itself is only
// downloaded when a page has such a span.

(function () {
  "use strict";

  var katexUrl = document.currentScript && document.currentScript.dataset.katex;
  var katexWaiting = null;      // callbacks to run once katex.min.js has loaded

  function loadKatex(done) {
    if (katexWaiting) { katexWaiting.push(done); return; }
    katexWaiting = [done];
    var s = document.createElement("script");
    s.src = katexUrl;
    s.onload = function () { katexWaiting.forEach(function (f) { f(); }); };
    document.head.appendChild(s);
  }

  var MACROS = {
    "\\C": "\\mathbb{C}", "\\R": "\\mathbb{R}", "\\N": "\\mathbb{N}", "\\Z": "\\mathbb{Z}",
    "\\Q": "\\mathbb{Q}", "\\F": "\\mathbb{F}", "\\E": "\\mathbb{E}", "\\Rn": "\\mathbb{R}^{#1}",
    "\\abs": "\\left|#1\\right|", "\\norm": "\\left\\|#1\\right\\|", "\\set": "\\left\\{#1\\right\\}",
    "\\floor": "\\left\\lfloor #1\\right\\rfloor", "\\ceil": "\\left\\lceil #1\\right\\rceil",
    "\\ip": "\\left\\langle #1,#2\\right\\rangle",
    "\\conj": "\\overline{#1}", "\\Re": "\\operatorname{Re}", "\\Im": "\\operatorname{Im}",
    "\\Arg": "\\operatorname{Arg}", "\\cis": "\\operatorname{cis}", "\\ii": "\\mathrm{i}", "\\ee": "\\mathrm{e}",
    "\\dd": "\\mathrm{d}", "\\dv": "\\frac{\\mathrm{d}#1}{\\mathrm{d}#2}", "\\pd": "\\frac{\\partial #1}{\\partial #2}",
    "\\eps": "\\varepsilon", "\\inv": "^{-1}", "\\T": "^{\\top}", "\\tr": "\\operatorname{tr}",
    "\\rank": "\\operatorname{rank}", "\\sgn": "\\operatorname{sgn}", "\\lcm": "\\operatorname{lcm}",
    "\\Var": "\\operatorname{Var}", "\\Cov": "\\operatorname{Cov}", "\\id": "\\operatorname{id}",
    "\\im": "\\operatorname{im}", "\\span": "\\operatorname{span}", "\\Hom": "\\operatorname{Hom}",
    "\\Aut": "\\operatorname{Aut}",
  };

  function renderMath(root) {
    var pending = (root || document).querySelectorAll(".math:not([data-rendered])");
    if (!pending.length) return;
    if (!window.katex) {
      if (katexUrl) loadKatex(function () { renderMath(document); });
      return;
    }
    pending.forEach(function (el) {
      try {
        katex.render(el.textContent, el, {
          displayMode: el.dataset.display === "1", throwOnError: false, output: "html",
          macros: Object.assign({}, MACROS),
        });
      } catch (e) {
        el.classList.add("katex-error");
      }
      el.dataset.rendered = "1";
    });
  }

  // Client-side twin of the server's `tex` filter, for the live preview on Review.
  var MATH_RE = /\$\$([\s\S]+?)\$\$|\$([^$]+?)\$/g;
  function escapeHtml(s) {
    return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function textHtml(s) {
    return escapeHtml(s).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>").replace(/\n/g, "<br>");
  }
  function texToHtml(src, offsets) {
    var out = [], last = 0, m;
    function text(from, to) {
      var html = textHtml(src.slice(from, to));
      return offsets && to > from ? '<span class="tx" data-o="' + from + '">' + html + "</span>" : html;
    }
    src = src || "";
    MATH_RE.lastIndex = 0;
    while ((m = MATH_RE.exec(src))) {
      out.push(text(last, m.index));
      var display = m[1] !== undefined;
      out.push('<span class="math" data-display="' + (display ? 1 : 0) + '"' +
               (offsets ? ' data-o="' + m.index + '" data-e="' + (m.index + m[0].length) + '"' : "") + ">" +
               escapeHtml(display ? m[1] : m[2]) + "</span>");
      last = m.index + m[0].length;
    }
    out.push(text(last, src.length));
    return out.join("");
  }

  function mathSpans(src) {
    var re = new RegExp(MATH_RE.source, "g"), out = [], m;
    while ((m = re.exec(src || ""))) out.push([m.index, m.index + m[0].length]);
    return out;
  }

  window.MathPractice = { renderMath: renderMath, texToHtml: texToHtml, mathSpans: mathSpans };

  document.addEventListener("DOMContentLoaded", function () {
    renderMath(document);

    // Account and subject menus (base.html): close on a click elsewhere, or on Escape.
    document.querySelectorAll("details.user-menu, details.subject-menu").forEach(function (menu) {
      document.addEventListener("click", function (e) { if (!menu.contains(e.target)) menu.open = false; });
      menu.addEventListener("keydown", function (e) {
        if (e.key === "Escape") { menu.open = false; menu.querySelector("summary").focus(); }
      });
    });

    // Filters and selects that apply as soon as they change.
    document.querySelectorAll("[data-autosubmit]").forEach(function (el) {
      el.addEventListener("change", function () { el.form.submit(); });
    });

    // Checklist dropdowns: tick several, and the page reloads once the dropdown is closed
    // (click elsewhere, Escape, or click its button again).
    var multis = document.querySelectorAll("details[data-multi-filter]");
    multis.forEach(function (box) {
      var summary = box.querySelector("summary"), dirty = false;
      box.addEventListener("change", function () {
        dirty = true;
        var n = box.querySelectorAll("input:checked").length;
        summary.textContent = n ? n + " selected" : box.dataset.any;
      });
      box.addEventListener("toggle", function () {
        if (box.open) {
          multis.forEach(function (o) { if (o !== box) o.open = false; });
          // On a narrow screen a dropdown in the right-hand column would run off the edge: open it leftwards.
          var panel = box.querySelector(".multi-panel");
          panel.classList.remove("align-right");
          if (panel.getBoundingClientRect().right > document.documentElement.clientWidth - 8) panel.classList.add("align-right");
        } else if (dirty && !box.hasAttribute("data-stay")) box.closest("form").submit();
      });
      box.addEventListener("keydown", function (e) {
        if (e.key === "Escape") { box.open = false; summary.focus(); }
      });
    });
    document.addEventListener("click", function (e) {
      multis.forEach(function (box) { if (box.open && !box.contains(e.target)) box.open = false; });
    });

    // Problem bank: "View more" appends the next page of cards instead of reloading.
    var more = document.getElementById("view-more");
    if (more) {
      var list = document.getElementById("problem-list");
      var fragment = new URL(more.dataset.url, window.location.href);
      var label = more.innerHTML;
      more.addEventListener("click", function (e) {
        e.preventDefault();
        if (more.getAttribute("aria-busy")) return;
        more.setAttribute("aria-busy", "true");
        more.textContent = "Loading…";
        fetch(fragment, { headers: { "X-Requested-With": "fetch" } })
          .then(function (r) { if (!r.ok) throw new Error(r.status); return r.text().then(function (html) {
            return { html: html, left: parseInt(r.headers.get("X-Remaining") || "0", 10) };
          }); })
          .then(function (res) {
            var before = list.children.length;
            list.insertAdjacentHTML("beforeend", res.html);
            renderMath(list);
            fragment.searchParams.set("offset", String(list.children.length));
            if (res.left > 0) {
              more.innerHTML = label.replace(/\(\d+ left\)/, "(" + res.left + " left)");
              more.removeAttribute("aria-busy");
              if (list.children[before]) list.children[before].querySelector("a").focus();
            } else {
              more.parentNode.remove();
            }
          })
          .catch(function () {
            more.innerHTML = label;
            more.removeAttribute("aria-busy");
            window.location.href = more.href;      // fall back to the plain link
          });
      });
    }

    // Buttons that need a confirmation first (e.g. starting a timed mock).
    document.querySelectorAll("form[data-confirm]").forEach(function (form) {
      form.addEventListener("submit", function (e) {
        if (!window.confirm(form.dataset.confirm)) e.preventDefault();
      });
    });

    // "Show hint" on Solve.
    document.querySelectorAll("[data-reveal]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var target = document.getElementById(btn.dataset.reveal);
        if (target) { target.hidden = false; renderMath(target); }
        btn.hidden = true;
        var used = document.querySelector("form[data-answer-form] input[name=hint_used]");
        if (used) used.value = "1";
      });
    });

    // Enable "Check answer" only once something is chosen.
    document.querySelectorAll("form[data-answer-form]").forEach(function (form) {
      var button = form.querySelector("button[type=submit]");
      function update() {
        var picked = form.querySelector("input[name=choice]:checked");
        var nat = form.querySelector("input[name=value]");
        button.disabled = !(picked || (nat && nat.value.trim() !== ""));
      }
      form.addEventListener("input", update);
      form.addEventListener("change", update);
      update();
    });
  });

  // Back/Forward settings staleness reload.
  var stamp = document.querySelector('meta[name="settings-stamp"]');
  if (stamp) {
    var stampKey = "settings-stamp";
    if (location.pathname === "/settings") {
      try { localStorage.setItem(stampKey, stamp.content); } catch (e) { /* private mode */ }
    }
    window.addEventListener("pageshow", function (e) {
      var nav = window.performance && performance.getEntriesByType && performance.getEntriesByType("navigation")[0];
      if (!(e.persisted || (nav && nav.type === "back_forward"))) return;
      var latest = null;
      try { latest = localStorage.getItem(stampKey); } catch (err) { /* private mode */ }
      if (latest && latest !== stamp.content) location.reload();
    });
  }

  // Time on site heartbeat for Review > Site stats (app/sitestats.py).
  var beatUrl = document.body && document.body.dataset.beat;
  if (beatUrl && navigator.sendBeacon) {
    var IDLE_MS = 120000;
    var lastUse = Date.now(), pending = 0, since = document.hidden ? null : Date.now();
    var markUse = function () { lastUse = Date.now(); };
    ["pointerdown", "pointermove", "keydown", "scroll", "touchstart", "input"].forEach(function (ev) {
      window.addEventListener(ev, markUse, { passive: true, capture: true });
    });
    var collect = function () {
      var now = Date.now();
      if (since !== null) pending += Math.max(0, Math.min(now, lastUse + IDLE_MS) - since);
      since = document.hidden ? null : now;
    };
    var send = function () {
      collect();
      var sec = Math.round(pending / 1000);
      if (sec < 1) return;
      var body = new FormData();
      body.append("s", sec);
      if (navigator.sendBeacon(beatUrl, body)) pending = 0;
    };
    setInterval(function () { if (!document.hidden) send(); }, 60000);
    document.addEventListener("visibilitychange", function () {
      if (document.hidden) send(); else { since = Date.now(); markUse(); }
    });
    window.addEventListener("pagehide", send);
  }
})();
